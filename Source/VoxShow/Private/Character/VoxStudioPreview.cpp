#include "VoxStudioPreview.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/Paths.h"
#include "Sound/SoundWave.h"
#include "Styling/CoreStyle.h"
#include "UnrealClient.h"
#include "VoxShow.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"
#include "World/VoxRoom.h"

bool UVoxStudioPreview::ShouldCreateSubsystem(UObject* Outer) const
{
	// Il lanciatore usa -game nell'installazione di sviluppo. Nessun avvio in editor o in una serata.
	const UWorld* World = Cast<UWorld>(Outer);
	return WITH_EDITOR && World && World->WorldType == EWorldType::Game && FParse::Param(FCommandLine::Get(), TEXT("VoxDemo"));
}

bool UVoxStudioPreview::IsTickable() const
{
	return IsInitialized() && !bFinished && GetWorld() && GetWorld()->HasBegunPlay();
}

TStatId UVoxStudioPreview::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UVoxStudioPreview, STATGROUP_Tickables);
}

bool UVoxStudioPreview::Start(AVoxPlayerController* Controller, AVoxCharacter* Character)
{
	PC = Controller;
	Player = Character;
	Lens = Player->FindComponentByClass<UCameraComponent>();
	Mouth = Player->FindComponentByClass<UVoxMouthComponent>();
	if (!Lens.IsValid() || !Mouth.IsValid() || !GetWorld()->GetGameViewport() || !Player->GetMesh()->GetSkeletalMeshAsset())
	{
		return false;
	}
	FBox Bounds(ForceInit);
	for (TActorIterator<AVoxRoom> It(GetWorld()); It; ++It)
	{
		if (It->RoomId == TEXT("stanza_1"))
		{
			Bounds = It->GetSpaceBounds();
			break;
		}
	}
	if (!Bounds.IsValid || !Room.Create(GetWorld(), Bounds))
	{
		return false;
	}
	Origin = Bounds.GetCenter();
	Origin.Z = Bounds.Min.Z;
	Eye = Lens->GetRelativeLocation();
	Fov = Lens->FieldOfView;
	Boom = NewObject<USpringArmComponent>(Character);
	Boom->SetupAttachment(Character->GetRootComponent());
	Boom->SetRelativeLocation(FVector(0, 0, 9));
	Boom->TargetArmLength = 284.f;
	Boom->SocketOffset = FVector(0, 62, 0);
	Boom->bUsePawnControlRotation = true;
	Boom->ProbeSize = 12.f;
	Boom->RegisterComponent();
	Lens->PostProcessSettings.bOverride_MotionBlurAmount = true;
	Lens->PostProcessSettings.MotionBlurAmount = 0.f;
	Lens->PostProcessSettings.bOverride_AutoExposureBias = true;
	Lens->PostProcessSettings.AutoExposureBias = -1.75f;
	Lens->PostProcessSettings.bOverride_LocalExposureShadowContrastScale = true;
	Lens->PostProcessSettings.LocalExposureShadowContrastScale = .84f;
	Lens->PostProcessSettings.bOverride_LocalExposureHighlightContrastScale = true;
	Lens->PostProcessSettings.LocalExposureHighlightContrastScale = .83f;
	Lens->PostProcessSettings.bOverride_VignetteIntensity = true;
	Lens->PostProcessSettings.VignetteIntensity = .33f;
	Lens->PostProcessSettings.bOverride_BloomIntensity = true;
	Lens->PostProcessSettings.BloomIntensity = .3f;
#if WITH_EDITOR
	// Stessa voce sintetica del 007. Nessun ingresso, acquisizione o file di take.
	USoundWave* Sample = LoadObject<USoundWave>(nullptr, TEXT("/Game/VoxShow/Modelli/Prova/S_ProvaVoce.S_ProvaVoce"));
	Speech.BuildFromWave(Sample);
	if (Speech.GetDuration() > 0)
	{
		Voice = NewObject<UAudioComponent>(Character);
		Voice->bAutoActivate = false;
		Voice->SetSound(Sample);
		Voice->SetVolumeMultiplier(.32f);
		Voice->RegisterComponent();
	}
#endif
	PC->SetMenuOpen(false);
	ReturnToStart();
	CreateOverlay();
	UE_LOG(LogVoxShow, Display, TEXT("sala: pronta, stanza_1, durata prova %.2f s"), Speech.GetDuration());
	return true;
}

void UVoxStudioPreview::ReturnToStart()
{
	SetPlayback(false);
	Player->GetCharacterMovement()->StopMovementImmediately();
	Player->SetActorLocationAndRotation(Origin + FVector(-115, -54, 90), FRotator(0, 8, 0), false, nullptr, ETeleportType::TeleportPhysics);
	PC->SetControlRotation(FRotator(-9, 8, 0));
	SetFirstPerson(true);
}

void UVoxStudioPreview::SetFirstPerson(bool bFirst)
{
	bFirstPerson = bFirst;
	Player->bUseControllerRotationYaw = bFirst;
	UCharacterMovementComponent* Move = Player->GetCharacterMovement();
	Move->bOrientRotationToMovement = !bFirst;
	Move->RotationRate = FRotator(0, 540, 0);
	Lens->bUsePawnControlRotation = bFirst;
	Lens->SetFieldOfView(bFirst ? Fov : 78.f);
	if (bFirst)
	{
		Lens->AttachToComponent(Player->GetRootComponent(), FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		Lens->SetRelativeLocation(Eye);
	}
	else
	{
		Lens->AttachToComponent(Boom.Get(), FAttachmentTransformRules::SnapToTargetNotIncludingScale, USpringArmComponent::SocketName);
	}
	Player->GetMesh()->SetOwnerNoSee(bFirst);
}

void UVoxStudioPreview::SetPlayback(bool bPlay)
{
	bSpeaking = bPlay && Voice.IsValid();
	Room.SetOnAir(bSpeaking);
	VoiceTime = 0.f;
	if (bSpeaking)
	{
		Mouth->ListenTo(Voice.Get(), Speech);
		Voice->Play();
	}
	else
	{
		if (Voice.IsValid())
		{
			Voice->Stop();
		}
		Mouth->ListenTo(nullptr, {});
	}
}

UVoxStudioPreview::EStation UVoxStudioPreview::Nearby() const
{
	const FVector Here = Player->GetActorLocation();
	EStation Nearest = EStation::None;
	// Se i raggi si sovrappongono, favorire l'oggetto verso cui si guarda.
	const FVector View = FRotator(0, PC->GetControlRotation().Yaw, 0).Vector();
	double Best = TNumericLimits<double>::Max();
	auto Consider = [&](EStation Item, const FVector& Position, double Range)
	{
		const double Distance = FVector::Dist2D(Here, Position) / Range;
		if (Distance >= 1. || FMath::Abs(Here.Z - Origin.Z) >= 280.) { return; }
		const double Facing = FVector::DotProduct(View, (Position - Here).GetSafeNormal2D());
		const double Score = Distance - .35 * Facing;
		if (Score < Best)
		{
			Best = Score;
			Nearest = Item;
		}
	};
	Consider(EStation::Mic, Room.Mic, 150.);
	Consider(EStation::Desk, Room.Desk, 158.);
	Consider(EStation::Screen, Room.Screen, 195.);
	return Nearest;
}

void UVoxStudioPreview::Interact()
{
	switch (Nearby())
	{
	case EStation::Mic:
		SetPlayback(!bSpeaking);
		break;
	case EStation::Desk:
		Lighting = (Lighting + 1) % 3;
		Room.SetLighting(Lighting);
		break;
	case EStation::Screen:
		bScreen = !bScreen;
		Room.SetScreen(bScreen);
		break;
	default:
		break;
	}
}

void UVoxStudioPreview::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (GetWorld()->GetNetMode() != NM_Standalone)
	{
		bFinished = true;
		return;
	}
	if (!bStarted)
	{
		bChecking = FParse::Param(FCommandLine::Get(), TEXT("VoxDemoVerifica"));
		AVoxPlayerController* Controller = Cast<AVoxPlayerController>(GetWorld()->GetFirstPlayerController());
		AVoxCharacter* Character = Controller ? Controller->GetPawn<AVoxCharacter>() : nullptr;
		if (!Character || !Controller->HasActorBegunPlay())
		{
			if (GetWorld()->GetTimeSeconds() > 15.f)
			{
				FinishCheck(false, TEXT("giocatore non disponibile"));
			}
			return;
		}
		if (!Start(Controller, Character))
		{
			FinishCheck(false, TEXT("verificare stanza_1 e modelli generati"));
			return;
		}
		bStarted = true;
		StartedAt = Since = FPlatformTime::Seconds();
	}
	if (!Player.IsValid() || !PC.IsValid() || !Lens.IsValid() || !Mouth.IsValid())
	{
		FinishCheck(false, TEXT("giocatore non disponibile"));
		return;
	}
	if (bSpeaking)
	{
		VoiceTime += DeltaSeconds;
		if (VoiceTime >= Speech.GetDuration())
		{
			SetPlayback(false);
		}
	}
	const bool bMenu = PC->IsMenuOpen();
	Overlay->SetVisibility(bMenu || (bChecking && Phase >= 12) ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
	if (bMenu)
	{
		return;
	}
	if (PC->WasInputKeyJustPressed(EKeys::R)) { ReturnToStart(); }
	if (PC->WasInputKeyJustPressed(EKeys::V)) { SetFirstPerson(!bFirstPerson); }
	if (PC->WasInputKeyJustPressed(EKeys::F)) { Interact(); }
	if (PC->WasInputKeyJustPressed(EKeys::H)) { bShowControls = !bShowControls; }
	Player->GetCharacterMovement()->MaxWalkSpeed = PC->IsInputKeyDown(EKeys::LeftShift) ? 350.f : 155.f;
	const bool bTooClose = FVector::Dist2D(Lens->GetComponentLocation(), Player->GetActorLocation()) < 50.;
	Player->GetMesh()->SetOwnerNoSee(bFirstPerson || bTooClose);
	UpdateOverlay();
	if (bChecking)
	{
		CheckDemo();
	}
}

void UVoxStudioPreview::Deinitialize()
{
	if (Overlay && GetWorld() && GetWorld()->GetGameViewport())
	{
		GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Overlay.ToSharedRef());
	}
	if (Voice.IsValid()) { Voice->Stop(); }
	Overlay.Reset();
	Super::Deinitialize();
}

void UVoxStudioPreview::CreateOverlay()
{
	// Indicazioni riservate alla sala prove, con i colori dei token del 005.
	const FLinearColor Ink(.006f, .013f, .016f, .91f);
	const FLinearColor Paper(.965f, .913f, .807f);
	const FLinearColor Gold(.871f, .371f, .042f);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const auto Bold = FCoreStyle::GetDefaultFontStyle("Bold", 12);
	const auto Small = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	Overlay = SNew(SOverlay)
	+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(24)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SBorder).BorderImage(White).BorderBackgroundColor(Gold).Padding(FMargin(13, 9))
			[SNew(STextBlock).Text(FText::FromString(TEXT("01"))).Font(Bold).ColorAndOpacity(Ink)]
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(FMargin(15, 9))
			[SAssignNew(Status, STextBlock).Font(Bold).ColorAndOpacity(Paper)]
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(24)
	[
		SAssignNew(Controls, SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(FMargin(16, 11))
		[
			SNew(STextBlock).Text(FText::FromString(TEXT("WASD   Muoviti     ·     Maiusc   Corri     ·     Mouse   Guarda\nV    Cambia vista    ·    R    Torna qui    ·    H    Nascondi")))
			.Font(Small).LineHeightPercentage(1.35f).ColorAndOpacity(Paper)
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 27)
	[
		SNew(SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(FMargin(21, 12))
		[SAssignNew(Prompt, STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 14)).ColorAndOpacity(Paper)]
	];
	GetWorld()->GetGameViewport()->AddViewportWidgetContent(Overlay.ToSharedRef(), 4);
}

void UVoxStudioPreview::UpdateOverlay()
{
	const TCHAR* Moods[] = { TEXT("Lavanda"), TEXT("Laguna"), TEXT("Tramonto") };
	Controls->SetVisibility(bShowControls ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
	const FString Label = bSpeaking ? TEXT("IN ONDA     ·     Voce simulata") :
		FString::Printf(TEXT("SALA PROVE     ·     %s"), Moods[Lighting]);
	if (Status->GetText().ToString() != Label) { Status->SetText(FText::FromString(Label)); }
	FString Hint;
	switch (Nearby())
	{
	case EStation::Mic:
		Hint = bSpeaking ? TEXT("F    Ferma la voce di prova") :
			Voice.IsValid() ? TEXT("F    Avvia la voce di prova") : TEXT("Manca la voce di prova");
		break;
	case EStation::Desk:
		Hint = FString::Printf(TEXT("F    Passa alle luci %s"), Moods[(Lighting+1)%3]);
		break;
	case EStation::Screen:
		Hint = bScreen ? TEXT("F    Spegni lo schermo") : TEXT("F    Accendi lo schermo");
		break;
	default:
		Hint = FVector::Dist2D(Player->GetActorLocation(), Origin) > 500. ?
			TEXT("R    Rientra in sala") : TEXT("Avvicinati al microfono, al computer o allo schermo e premi F");
		break;
	}
	if (Prompt->GetText().ToString() != Hint) { Prompt->SetText(FText::FromString(Hint)); }
}

void UVoxStudioPreview::FinishCheck(bool bSuccess, const TCHAR* Reason)
{
	bFinished = true;
	UE_LOG(LogVoxShow, Display, TEXT("sala: %s, %s"), bSuccess ? TEXT("OK") : TEXT("ERRORE"), Reason);
	if (bChecking)
	{
		UKismetSystemLibrary::QuitGame(GetWorld(), nullptr, EQuitPreference::Quit, false);
	}
	else if (PC.IsValid())
	{
		PC->ShowHint(FString::Printf(TEXT("Sala non disponibile. %s"), Reason), 12.f);
	}
}

// Eseguito solo con -VoxDemoVerifica. Le foto comprendono anche le istruzioni della prova.
void UVoxStudioPreview::CheckDemo()
{
	const double Now = FPlatformTime::Seconds();
	const double Time = Now - Since;
	if (Now - StartedAt > 70.)
	{
		FinishCheck(false, TEXT("tempo esaurito"));
		return;
	}
	if (!PendingPhoto.IsEmpty())
	{
		if (FScreenshotRequest::IsScreenshotRequested() || IFileManager::Get().FileSize(*PendingPhoto) <= 0) { return; }
		PendingPhoto.Reset();
	}
	// Passare dal controller prova sia le associazioni di movimento sia i tasti della sala.
	auto Key = [&](const FKey& Button, bool bDown)
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
	};
	auto Tap = [&](const FKey& Button) { Key(Button, true); Key(Button, false); };
	auto Next = [&]() { ++Phase; Since = Now; };
	auto Photo = [&](const TCHAR* Name)
	{
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Foto/Sala"));
		IFileManager::Get().MakeDirectory(*Folder, true);
		PendingPhoto = Folder / Name;
		FScreenshotRequest::RequestScreenshot(PendingPhoto, true, false);
		Next();
	};
	auto Place = [&](double X, double Y, float Yaw, float Pitch = -7.f)
	{
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(Origin + FVector(X, Y, 90), false, nullptr, ETeleportType::TeleportPhysics);
		PC->SetControlRotation(FRotator(Pitch, Yaw, 0));
	};
	// Fotografie dal basso con le vere luci della stanza e senza aggiungere una luce sulla camera.
	auto Detail = [&](FVector Offset, double Height, float Angle)
	{
		const FVector Feet = Player->GetActorLocation() - FVector(0, 0, 90);
		Lens->SetFieldOfView(Angle);
		Lens->SetWorldLocationAndRotation(Feet + Offset, (FVector(0, 0, Height) - Offset).Rotation());
	};
	switch (Phase)
	{
	case 0:
		if (Time < 4.) { return; }
		if (!bFirstPerson || !Player->GetMesh()->bOwnerNoSee) { FinishCheck(false, TEXT("avvio in prima persona")); return; }
		Photo(TEXT("1-ingresso.png"));
		break;
	case 1:
		Tap(EKeys::V);
		PC->SetControlRotation(FRotator(-9, 14, 0));
		Key(EKeys::W, true);
		Next();
		break;
	case 2:
		if (Nearby() == EStation::Mic)
		{
			Key(EKeys::W, false);
			Tap(EKeys::F);
			PC->SetControlRotation(FRotator(-7, 162, 0));
			Next();
		}
		else if (Time > 4.) { FinishCheck(false, TEXT("cammino verso il microfono interrotto")); }
		break;
	case 3:
		if (Time > .6 && bSpeaking && Mouth->GetOpening() > .35f)
		{
			Photo(TEXT("2-microfono.png"));
		}
		else if (Time > 4.) { FinishCheck(false, TEXT("la bocca non si apre")); }
		break;
	case 4:
		if (Time < .4) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 5:
		if (Time < .2) { return; }
		if (bSpeaking) { FinishCheck(false, TEXT("arresto voce")); return; }
		// In questo punto i raggi di microfono e computer si sovrappongono.
		Place(26, -100, -96, -19);
		Tap(EKeys::V);
		Tap(EKeys::F);
		Next();
		break;
	case 6:
		if (Time < 1.) { return; }
		if (Lighting != 1 || !Player->GetMesh()->bOwnerNoSee) { FinishCheck(false, TEXT("luci o prima persona")); return; }
		Photo(TEXT("3-banco.png"));
		break;
	case 7:
		if (Time < .4) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 8:
		if (Time < .2) { return; }
		Place(277, 0, 0);
		Tap(EKeys::F);
		Next();
		break;
	case 9:
		if (Time < .5) { return; }
		if (bScreen || Lighting != 2) { FinishCheck(false, TEXT("spegnimento schermo o terza luce")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 10:
		if (Time < .2) { return; }
		Tap(EKeys::R);
		Tap(EKeys::H);
		Next();
		break;
	case 11:
		if (Time < 1.) { return; }
		if (!bScreen || bShowControls || !bFirstPerson || !Player->GetMesh()->bOwnerNoSee ||
			FVector::Dist2D(Player->GetActorLocation(), Origin + FVector(-115, -54, 0)) > 2.)
		{
			FinishCheck(false, TEXT("riaccensione schermo, guida o rientro"));
			return;
		}
		Photo(TEXT("4-tramonto.png"));
		break;
	case 12:
		Place(75, -46, 0, -39);
		Overlay->SetVisibility(EVisibility::Collapsed);
		Next();
		break;
	case 13:
		if (Time > 1.) { Photo(TEXT("5-leggio.png")); }
		break;
	case 14:
		Place(49, 5, 0, -6);
		Next();
		break;
	case 15:
		if (Time > 1.) { Photo(TEXT("6-microfono.png")); }
		break;
	case 16:
		Place(-115, -54, 0);
		SetFirstPerson(false);
		Player->SetActorRotation(FRotator::ZeroRotator);
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Detail({57, 48, 111}, 158, 44);
		Next();
		break;
	case 17:
		if (Time > 1.) { Photo(TEXT("7-mento.png")); }
		break;
	case 18:
		Detail({-65, 24, 126}, 148, 51);
		Next();
		break;
	case 19:
		if (Time > 1.) { Photo(TEXT("8-nuca.png")); }
		break;
	case 20:
		Detail({83, 8, 46}, 83, 63);
		Next();
		break;
	case 21:
		if (Time > 1.) { Photo(TEXT("9-pantaloni.png")); }
		break;
	case 22:
		Detail({-83, -8, 40}, 77, 63);
		Next();
		break;
	case 23:
		if (Time > 1.) { Photo(TEXT("10-retro.png")); }
		break;
	case 24:
		if (Time > .4)
		{
			FinishCheck(true, TEXT("cammino, voce fittizia, luci, schermo, due visuali, rientro e dettagli"));
		}
		break;
	}
}
