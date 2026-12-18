#include "VoxStudioPreview.h"
#include "VoxAuditorium.h"
#include "HAL/IConsoleManager.h"

#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/SpringArmComponent.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/KismetSystemLibrary.h"
#include "MediaPlayer.h"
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
#include "World/VoxStudioWindow.h"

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
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	if (!Lens.IsValid() || !Mouth.IsValid() || !Viewport || !Player->GetMesh()->GetSkeletalMeshAsset())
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
	Origin = Bounds.GetCenter() + FVector(0, 60, 0);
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
	Hands.Create(Character);
	// La chiusura del menu riattiva gli eventi della finestra.
	const bool bWasIgnoring = Viewport->IgnoreInput();
	PC->SetMenuOpen(false);
	if (bChecking)
	{
		// Fuori schermo mouse e tastiera del PC possono ancora cambiare la mira,
		// il posto o la guida. Il copione manda i tasti direttamente al controller.
		if (!bWasIgnoring) { MutedViewport = Viewport; }
		Viewport->SetIgnoreInput(true);
		Controller->FlushPressedKeys();
	}
	ReturnToStart();
	CreateOverlay();
	StartCinema();
	if (!bChecking && FParse::Param(FCommandLine::Get(),TEXT("VoxCinema"))) { EnterCinema(); }
	if (!bChecking && FParse::Param(FCommandLine::Get(),TEXT("VoxCabina")))
	{
		SetFirstPerson(true);
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(CinemaOrigin+VoxAuditorium::PlanBooth+FVector(-166,-126,90),false,nullptr,ETeleportType::TeleportPhysics);
		PC->SetControlRotation(FRotator(-9,38,0));
	}
	UE_LOG(LogVoxShow, Display, TEXT("sala: pronta, posizione %s, durata prova %.2f s"), *Player->GetActorLocation().ToString(), Speech.GetDuration());
	return true;
}

void UVoxStudioPreview::ReturnToStart()
{
	StandUp();
	ReleaseGrip();
	SetPlayback(false);
	Player->GetCharacterMovement()->StopMovementImmediately();
	// Il giro della casa parte dal PlayerStart della mappa. Le prove degli
	// strumenti continuano invece a iniziare al fianco della regia.
	if (FParse::Param(FCommandLine::Get(),TEXT("VoxBivio")) &&
		(!bChecking || FParse::Param(FCommandLine::Get(),TEXT("VoxControllaCasa"))))
	{
		for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
		{
			if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
			const FVector At = It->GetActorLocation()-FVector(0,0,10);
			Player->SetActorLocationAndRotation(At,It->GetActorRotation(),false,nullptr,ETeleportType::TeleportPhysics);
			PC->SetControlRotation(It->GetActorRotation());
			SetFirstPerson(true);
			return;
		}
	}
	Player->SetActorLocationAndRotation(Origin + FVector(-227, -118, 90), FRotator(0, 16, 0), false, nullptr, ETeleportType::TeleportPhysics);
	PC->SetControlRotation(FRotator(-6, 16, 0));
	SetFirstPerson(true);
}

void UVoxStudioPreview::SetFirstPerson(bool bFirst)
{
	if (!bFirst)
	{
		StandUp();
		ReleaseGrip();
	}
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
	if (bSpeaking && bChecking)
	{
		// La verifica automatica gira con -nosound e usa il proprio orologio.
		Mouth->ListenTo(nullptr, {});
	}
	else if (bSpeaking)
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

AVoxStudioWindow* UVoxStudioPreview::AimedWindow() const
{
	if (!bFirstPerson) { return nullptr; }
	const FVector Sight = PC->GetControlRotation().Vector();
	const FVector Viewpoint = Lens->GetComponentLocation();
	for (const auto& Ref : Room.Windows)
	{
		if (Ref.IsValid() && Ref->CanReachShade(Viewpoint, Sight)) { return Ref.Get(); }
	}
	return nullptr;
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
		if (bFirstPerson && Facing <= 0.) { return; }
		const double Score = Distance - .35 * Facing;
		if (Score < Best)
		{
			Best = Score;
			Nearest = Item;
		}
	};
	// In prima persona la voce richiede una superficie attiva sotto la mira.
	// Fra i profili del braccio si può guardare attraverso senza dare comandi.
	if (!bFirstPerson) { Consider(EStation::Mic, Room.Arm.VoiceTarget(), 150.); }
	Consider(EStation::Desk, Room.Desk, 158.);
	Consider(EStation::Screen, Room.Screen, 195.);
	return Nearest;
}

FHitResult UVoxStudioPreview::Aim() const
{
	FHitResult Hit;
	if (!bFirstPerson || Hands.IsHolding()) { return Hit; }
	const FVector From = Lens->GetComponentLocation();
	const FVector Sight = PC->GetControlRotation().Vector();
	const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxRoomAim), false, Player.Get());
	// Prima superficie solida. Il vetro della regia vale anche per le prese, come per i lanci.
	GetWorld()->LineTraceSingleByChannel(Hit, From, From+Sight*225., ECC_PhysicsBody, Query);
	return Hit;
}

bool UVoxStudioPreview::AimLeaf(const FHitResult& Hit, bool bPush)
{
	if (!bFirstPerson || Hands.IsHolding()) { return false; }
	const double Range = Hit.bBlockingHit ? FMath::Min(160.,double(Hit.Distance)) : 160.;
	return Room.TouchLeaf(Lens->GetComponentLocation(),PC->GetControlRotation().Vector(),Range,bPush);
}

void UVoxStudioPreview::Seat(EVoxControl SeatType)
{
	const bool bCouch = SeatType == EVoxControl::Sofa;
	bOnCouch = bCouch;
	Room.LoadSeat(bOnCouch);
	bSeated = true;
	BeforeSeat = PC->GetControlRotation();
	SeatYaw = bCouch ? -53.f : -80.f;
	Player->GetCharacterMovement()->StopMovementImmediately();
	Player->GetCharacterMovement()->DisableMovement();
	// La capsula rimane dove ci si è fermati. La sola camera prende posto sulla seduta.
	Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Lens->SetWorldLocation(Origin + (bCouch ? FVector(208,304,121) : FVector(-38,-363,123)));
	PC->SetControlRotation(FRotator(-9.f,SeatYaw,0.f));
}

void UVoxStudioPreview::StandUp()
{
	if (!bSeated) { return; }
	ReleaseGrip();
	bSeated = false;
	bCinemaSeat = false;
	bOnCouch = false;
	Room.LoadSeat(false);
	Player->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	PC->SetControlRotation(BeforeSeat);
	SetFirstPerson(true);
}

void UVoxStudioPreview::AdjustMaster(int32 Step)
{
	Room.SetMaster(Step);
	if (Voice.IsValid()) { Voice->SetVolumeMultiplier(Room.Master * .107f); }
}

void UVoxStudioPreview::ReleaseGrip()
{
	Room.Arm.Release();
	Hands.Release();
}

void UVoxStudioPreview::ToggleCable()
{
	if (!bFirstPerson || Room.Arm.IsAdjusting() || Hands.Charge >= 0.f) { return; }
	// A mani libere la stessa mira di F rispetta vetro e foglie. In presa
	// conta l'oggetto impugnato, anche quando si guarda altrove.
	const auto Hit = Aim();
	const AActor* Focus = Hands.IsHolding() ? Hands.Held.Get() : Hit.GetActor();
	if (Room.Cable.IsHeadset(Focus) && !AimLeaf(Hit,false)) { Room.Cable.Toggle(); }
}

void UVoxStudioPreview::LaunchHeld()
{
	if (Hands.Charge >= 0.f && Room.Cable.IsHeadset(Hands.Held.Get())) { Room.Cable.Disconnect(); }
	Hands.Launch(PC->GetControlRotation().Vector(), Player->GetVelocity());
}

int32 UVoxStudioPreview::AimedLightPanel() const
{
	const FVector AimDirection = PC->GetControlRotation().Vector();
	const FVector PlayerEye = Player->GetPawnViewLocation();
	const FVector Camera = Lens->GetComponentLocation();
	const double Back = FMath::Max(0.,FVector::DotProduct(PlayerEye-Camera,AimDirection));
	const int32 Panel = Room.FindLightPanel(Camera+Back*AimDirection,AimDirection);
	return Room.IsNearLightPanel(Panel,PlayerEye) ? Panel : INDEX_NONE;
}

bool UVoxStudioPreview::AdjustLightPanel(int32 Step)
{
	const int32 Panel = AimedLightPanel();
	if (Panel == INDEX_NONE) { return false; }
	auto Next = Room.GetStudioLight(Panel);
	if (Next.Adjust(Step))
	{
		Room.SetStudioLight(Panel,Next);
		if (Panel == 0 && Step == 0) { Paint = Lighting = Next.Mode; }
	}
	return true;
}

void UVoxStudioPreview::UpdateHands(float Delta)
{
	const int32 Wheel = (PC->WasInputKeyJustPressed(EKeys::MouseScrollUp) ? 1 : 0)
		- (PC->WasInputKeyJustPressed(EKeys::MouseScrollDown) ? 1 : 0);
	if (Room.Arm.IsAdjusting())
	{
		if (PC->WasInputKeyJustPressed(EKeys::RightMouseButton)) { Room.Arm.Release(); return; }
		const int32 Extension = int32(PC->IsInputKeyDown(EKeys::X)) - int32(PC->IsInputKeyDown(EKeys::Z));
		Room.Arm.Adjust(Lens->GetComponentLocation(),PC->GetControlRotation().Vector(),Wheel,Extension,Delta);
		return;
	}
	if (PC->WasInputKeyJustPressed(EKeys::C))
	{
		const int32 Studio = Hands.IsHolding() ? INDEX_NONE : AimedLightPanel();
		if (Studio != INDEX_NONE)
		{
			PC->OpenLightPicker(*this, Room.StudioLighting(Studio), Studio);
			return;
		}
		ToggleCable();
	}
	if (Hands.IsHolding())
	{
		const float Turn = (PC->IsInputKeyDown(EKeys::X) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::Z) ? 1.f : 0.f);
		Hands.Update(Lens->GetComponentLocation(),PC->GetControlRotation(),Delta,Wheel,Turn);
		if (PC->WasInputKeyJustPressed(EKeys::LeftMouseButton)) { Hands.BeginThrow(); }
		if (PC->WasInputKeyJustReleased(EKeys::LeftMouseButton)) { LaunchHeld(); }
		if (PC->WasInputKeyJustPressed(EKeys::RightMouseButton)) { Hands.Release(); }
	}
	else
	{
		const int32 Tilt = int32(PC->IsInputKeyDown(EKeys::X)) - int32(PC->IsInputKeyDown(EKeys::Z));
		const int32 Dimmer = int32(Wheel>0 || PC->WasInputKeyJustPressed(EKeys::PageUp))
			- int32(Wheel<0 || PC->WasInputKeyJustPressed(EKeys::PageDown));
		if (Dimmer != 0 && AdjustLightPanel(Dimmer)) { return; }
		if (Wheel == 0 && Tilt == 0) { return; }
		const EVoxControl Control = Room.ControlAt(Aim().GetComponent());
		if (Control == EVoxControl::Lectern) { Room.Lectern.Adjust(Wheel,Tilt,Delta); }
		else if (Wheel != 0 && Control == EVoxControl::Console) { AdjustMaster(Room.Master+Wheel); }
	}
}

void UVoxStudioPreview::Interact()
{
	if (Room.Arm.IsAdjusting() || Hands.IsHolding()) { ReleaseGrip(); return; }
	if (AdjustLightPanel(0)) { return; }
	if (InCinema())
	{
		if (bSeated) { StandUp(); }
		else { SitInCinema(); }
		return;
	}
	const auto Hit = Aim();
	if (AimLeaf(Hit,true)) { return; }
	if (auto* Object = Cast<AVoxStudioProp>(Hit.GetActor()))
	{
		Hands.Take(Object, Hit);
		// Risveglia ciò che poggia sul supporto, anche subito dopo il riordino.
		// Biscotti e occhiali devono poter scivolare senza essere legati all'oggetto.
		if (!Hands.IsHolding()) { return; }
		const FBox Support = Object->Body->Bounds.GetBox().ExpandBy(2.);
		for (const auto& Ref : Room.Items)
		{
			if (Ref.IsValid() && Ref.Get() != Object && Ref->Center().Z > Object->Center().Z
				&& Support.Intersect(Ref->Body->Bounds.GetBox()))
			{
				Ref->Body->WakeAllRigidBodies();
			}
		}
		return;
	}
	const EVoxControl Control = Room.ControlAt(Hit.GetComponent());
	if (auto* Window = Control == EVoxControl::None ? AimedWindow() : nullptr)
	{
		Window->ToggleShade();
		return;
	}
	if (bSeated && (Control == EVoxControl::None || Control == EVoxControl::Chair || Control == EVoxControl::Sofa))
	{
		StandUp();
		return;
	}
	switch (Control)
	{
	case EVoxControl::Sofa:
	case EVoxControl::Chair:
		Seat(Control);
		return;
	case EVoxControl::Lamp:
		Room.ToggleLamp();
		return;
	case EVoxControl::Arm:
		Room.Arm.Take(Hit);
		return;
	case EVoxControl::Lectern:
		return; // Solo rotella e Z/X sulla colonna. F è riservato al copione.
	case EVoxControl::Script:
		Room.TurnPage();
		return;
	case EVoxControl::Console:
	case EVoxControl::Mic:
	case EVoxControl::Monitors:
		SetPlayback(!bSpeaking);
		return;
	case EVoxControl::Rack:
		Room.SetFilter(!Room.bRadioFilter);
		if (Voice.IsValid())
		{
			Voice->SetLowPassFilterEnabled(Room.bRadioFilter);
			Voice->SetLowPassFilterFrequency(Room.bRadioFilter ? 1150.f : 20000.f);
			SetPlayback(true);
		}
		return;
	case EVoxControl::Wall:
		Paint = (Paint+1)%5;
		Room.SetPaint(Paint);
		return;
	case EVoxControl::Lights:
		Paint = Lighting = (Lighting + 1) % 3;
		Room.SetLighting(Lighting);
		return;
	case EVoxControl::Screen:
		bScreen = !bScreen;
		Room.SetScreen(bScreen);
		return;
	default:
		break;
	}
	switch (Nearby())
	{
	case EStation::Mic:
		SetPlayback(!bSpeaking);
		break;
	case EStation::Desk:
		Paint = Lighting = (Lighting + 1) % 3;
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
		bFilmProps = bChecking && FParse::Param(FCommandLine::Get(), TEXT("VoxFilmOggetti"));
		bFilmLeaves = bChecking && FParse::Param(FCommandLine::Get(), TEXT("VoxFilmFoglie"));
		bFilmShade = bChecking && FParse::Param(FCommandLine::Get(), TEXT("VoxFilmTenda"));
		if (bChecking && FParse::Param(FCommandLine::Get(), TEXT("VoxSoloMicrofono")))
		{
			bFilmMic = FParse::Param(FCommandLine::Get(), TEXT("VoxFilmMicrofono"));
			const bool bLight = FParse::Param(FCommandLine::Get(), TEXT("VoxStudioLight"));
			MicFolder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
				(bLight ? TEXT("Foto/MicrofonoLeggera") : TEXT("Foto/Microfono")));
		}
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
		if (bChecking) { return; } // Scarta anche le pressioni già elaborate in questo fotogramma.
	}
	if (!Player.IsValid() || !PC.IsValid() || !Lens.IsValid() || !Mouth.IsValid())
	{
		FinishCheck(false, TEXT("giocatore non disponibile"));
		return;
	}
	Room.UpdateEntrance(Player->GetActorLocation(), DeltaSeconds);
	if (bSpeaking)
	{
		VoiceTime += DeltaSeconds;
		if (bChecking) { Mouth->SetLevel(Speech.LevelAt(VoiceTime,false)); }
		if (VoiceTime >= Speech.GetDuration())
		{
			SetPlayback(false);
		}
	}
	if (auto* Item = Room.Cable.Headset.Get())
	{
		Item->StepHeadband(DeltaSeconds,Hands.Held.Get()==Item,Hands.Charge);
		Room.Cable.SetCupMotion(FTransform(FVector(Item->Spread,0.,0.)));
	}
	Room.UpdatePanel(DeltaSeconds,bSpeaking ? Mouth->GetOpening() : 0.f);
	if (bOnCouch) { Lens->SetWorldLocation(Origin + FVector(208,304,121.-Room.SeatDrop())); }
	const bool bMenu = PC->IsMenuOpen();
	const bool bFocus = UpdateCinema(DeltaSeconds,bMenu);
	// La guida segue la dissolvenza delle luci. H la può richiamare al buio.
	const bool bDimGuide = bAtCinema && CinemaFade>.5f && !Hands.IsHolding();
	if (!bDimGuide) { bCinemaGuide=false; }
	if (!bMenu && !bFocus && PC->WasInputKeyJustPressed(EKeys::H))
	{
		if (bDimGuide)
		{
			bCinemaGuide=!bCinemaGuide;
			bShowControls=true;
		}
		else { bShowControls=!bShowControls; }
	}
	const float GuideAlpha = bDimGuide && !bCinemaGuide ? 1.f-FMath::SmoothStep(.5f,.95f,CinemaFade) : 1.f;
	Overlay->SetRenderOpacity(GuideAlpha);
	Overlay->SetVisibility(bMenu || bFocus || !bShowControls || GuideAlpha==0 ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
	if (bMenu)
	{
		ReleaseGrip();
		return;
	}
	if (bFocus)
	{
		if (bChecking) { CheckSeconds += DeltaSeconds; CheckDemo(); }
		return;
	}
	if (PC->WasInputKeyJustPressed(EKeys::BackSpace))
	{
		ReleaseGrip();
		Room.ResetItems();
	}
	if (bSeated)
	{
		auto View = PC->GetControlRotation().GetNormalized();
		View.Yaw = SeatYaw + FMath::Clamp(FMath::UnwindDegrees(View.Yaw-SeatYaw),-96.,96.);
		PC->SetControlRotation(View);
		if (PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->IsInputKeyDown(EKeys::W)
			|| PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::D))
		{
			StandUp();
		}
	}
	if (PC->WasInputKeyJustPressed(EKeys::R)) { ReturnToStart(); }
	if (PC->WasInputKeyJustPressed(EKeys::V)) { SetFirstPerson(!bFirstPerson); }
	if (PC->WasInputKeyJustPressed(EKeys::F)) { Interact(); }
	UpdateHands(DeltaSeconds);
	Player->GetCharacterMovement()->MaxWalkSpeed = PC->IsInputKeyDown(EKeys::LeftShift) ? 350.f : 155.f;
	const bool bTooClose = FVector::Dist2D(Lens->GetComponentLocation(), Player->GetActorLocation()) < 50.;
	Player->GetMesh()->SetOwnerNoSee(bFirstPerson || bTooClose);
	UpdateOverlay();
	if (bChecking)
	{
		CheckSeconds += DeltaSeconds;
		CheckDemo();
	}
}

void UVoxStudioPreview::Deinitialize()
{
	if (UGameViewportClient* Viewport = MutedViewport.Get())
	{
		Viewport->SetIgnoreInput(false);
		MutedViewport.Reset();
	}
	CloseCinema();
	if (MicSamples && GEngine) { GEngine->RemovePerformanceDataConsumer(MicSamples); }
	if (Overlay && GetWorld() && GetWorld()->GetGameViewport())
	{
		GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Overlay.ToSharedRef());
	}
	if (Voice.IsValid()) { Voice->Stop(); }
	ReleaseGrip();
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
			[SNew(STextBlock).Text(FText::FromString(FParse::Param(FCommandLine::Get(),TEXT("VoxBivio")) ? TEXT("VOX") : TEXT("01"))).Font(Bold).ColorAndOpacity(Ink)]
		]
		+ SHorizontalBox::Slot().AutoWidth()
		[
			SNew(SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(FMargin(15, 9))
			[SAssignNew(Status, STextBlock).Font(Bold).ColorAndOpacity(Paper)]
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(24)
	[
		SNew(SBorder).BorderImage(White).BorderBackgroundColor(Ink).Padding(FMargin(16, 11))
		[
			SNew(STextBlock).Text(FText::FromString(TEXT("WASD   Muoviti     ·     Maiusc   Corri     ·     Mouse   Guarda\nV    Cambia vista    ·    R    Rientra    ·    H    Nascondi\nBackspace    Riordina     ·     Spazio    Alzati")))
			.Font(Small).LineHeightPercentage(1.35f).ColorAndOpacity(Paper)
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
	[
		SAssignNew(AimPoint,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",15))
		.ShadowOffset(FVector2D(0,1)).ShadowColorAndOpacity(Ink)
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
	if (!bShowControls) { return; }
	if (InBooth() && !Hands.IsHolding())
	{
		Status->SetText(FText::FromString(TEXT("CABINA DI PROIEZIONE")));
		Prompt->SetText(FText::FromString(bBenchPreview ? TEXT("P    Ferma la prova       H    Guida")
			: TEXT("P    Prova il proiettore       H    Guida")));
		AimPoint->SetVisibility(EVisibility::Collapsed);
		return;
	}
	if (InCinema() && !Hands.IsHolding())
	{
		FVector SeatLocation;
		Status->SetText(FText::FromString(TEXT("SALA CINEMA")));
		FString Message = bCinemaSeat ? TEXT("F    Alzati       ") : CinemaChair(SeatLocation) ? TEXT("F    Siediti       ") : TEXT("");
		if (bCinemaPaused) { Message += TEXT("P    Riprendi       H    Guida"); }
		else if (FilmPlayer && !FilmPlayer->HasError()) { Message += TEXT("G    Tutto schermo / ritorno       P    Pausa       I    Luci       H    Guida"); }
		else { Message += TEXT("Proiezione in attesa       H    Guida"); }
		Prompt->SetText(FText::FromString(Message));
		AimPoint->SetVisibility(EVisibility::Collapsed);
		return;
	}
	const int32 Panel = AimedLightPanel();
	const auto Light = Room.GetStudioLight(Panel == INDEX_NONE ? 0 : Panel);
	const FString Label = bSpeaking ? TEXT("IN ONDA     ·     Voce simulata") :
		FString::Printf(TEXT("SALA PROVE     ·     %s     %d%%"), Light.Name(), Light.Level*10);
	if (Status->GetText().ToString() != Label) { Status->SetText(FText::FromString(Label)); }
	const auto Hit = Aim();
	const bool bLeaf = AimLeaf(Hit,false);
	auto* Item = Cast<AVoxStudioProp>(Hit.GetActor());
	const auto Control = Room.ControlAt(Hit.GetComponent());
	const auto* Window = Control == EVoxControl::None ? AimedWindow() : nullptr;
	AimPoint->SetVisibility(bFirstPerson ? EVisibility::HitTestInvisible : EVisibility::Collapsed);
	AimPoint->SetText(FText::FromString(TEXT("•")));
	AimPoint->SetColorAndOpacity(Panel != INDEX_NONE || Room.Arm.IsAdjusting() || bLeaf || Item || Window || Control != EVoxControl::None
		? FLinearColor(1.f,.55f,.13f) : FLinearColor(1.f,.97f,.88f,.8f));
	const TCHAR* Listen = bSpeaking ? TEXT("F    Ferma la voce di prova") : TEXT("F    Ascolta la voce di prova");
	FString Hint;
	if (Room.Arm.IsAdjusting())
	{
		const int32 Height = FMath::RoundToInt32(Room.Arm.VoiceTarget().Z-Origin.Z);
		const int32 Reach = FMath::RoundToInt32(Room.Arm.Setting().X);
		Hint = FString::Printf(TEXT("Rotella    Altezza %d cm     ·     Z / X    Ritira o estendi (%d cm)     ·     F o tasto destro    Blocca"),Height,Reach);
	}
	else if (Hands.IsHolding())
	{
		if (Hands.Charge >= 0.f)
		{
			Hint = FString::Printf(TEXT("Rilascia per lanciare    %d%%      ·      F    Lascia"), FMath::RoundToInt(Hands.Charge*100));
		}
		else if (Room.Cable.IsHeadset(Hands.Held.Get()))
		{
			Hint = FString::Printf(TEXT("F    Lascia     ·     %s     ·     Rotella    Distanza     ·     Z / X    Ruota     ·     Sinistro    Lancia"),
				Room.Cable.Hint());
		}
		else
		{
			Hint = TEXT("F    Lascia     ·     Tieni premuto il sinistro per lanciare     ·     Rotella    Distanza     ·     Z / X    Ruota");
		}
	}
	else if (Panel != INDEX_NONE)
	{
		Hint = FString::Printf(TEXT("C    Colore     ·     F    %s     ·     Rotella    Intensità %d%%"),
			Moods[Light.RGB ? Light.Mode : (Light.Mode+1)%3],Light.Level*10);
	}
	else if (bLeaf) { Hint = TEXT("F    Sfiora la foglia"); }
	else if (Room.Cable.IsHeadset(Item))
	{
		Hint = FString::Printf(TEXT("F    Prendi le cuffie     ·     %s"),Room.Cable.Hint());
	}
	else if (Item) { Hint = FString::Printf(TEXT("F    Prendi %s"), *Item->Label); }
	else if (Window)
	{
		Hint = Window->IsLowering() ? TEXT("F    Alza la tenda") : TEXT("F    Abbassa la tenda");
	}
	else if (bSeated && (Control == EVoxControl::None || Control == EVoxControl::Chair || Control == EVoxControl::Sofa))
	{
		Hint = TEXT("F    Alzati");
	}
	else
	{
		switch (Control)
		{
		case EVoxControl::Sofa:
		case EVoxControl::Chair: Hint = TEXT("F    Siediti"); break;
		case EVoxControl::Lamp: Hint = Room.bLampOn ? TEXT("F    Spegni la piantana") : TEXT("F    Accendi la piantana"); break;
		case EVoxControl::Arm: Hint = TEXT("F    Regola il braccio del microfono"); break;
		case EVoxControl::Lectern:
			if (Room.Lectern.IsTurning()) { Hint = TEXT("Cambio di scena in corso"); }
			else
			{
				const int32 Height = FMath::RoundToInt32(Room.Lectern.PaperPoint(0.,0.,0.).Z-Origin.Z);
				const int32 Tilt = FMath::RoundToInt32(Room.Lectern.Setting().Y);
				Hint = FString::Printf(TEXT("Rotella    Altezza %d cm     ·     Z / X    Inclinazione %d°"),Height,Tilt);
			}
			break;
		case EVoxControl::Script:
			Hint = Room.Lectern.IsTurning() ? TEXT("Cambio di scena in corso") :
				Room.bSecondPage ? TEXT("F    Torna alla prima scena") : TEXT("F    Leggi la seconda scena");
			break;
		case EVoxControl::Rack: Hint = Room.bRadioFilter ? TEXT("F    Ascolta senza filtro") : TEXT("F    Prova il filtro radio"); break;
		case EVoxControl::Monitors:
		case EVoxControl::Mic: Hint = Listen; break;
		case EVoxControl::Wall: Hint = TEXT("F    Cambia il colore delle pareti"); break;
		case EVoxControl::Console:
			Hint = FString::Printf(TEXT("%s     ·     Rotella    Volume %d%%"),Listen,Room.Master*25);
			break;
		default:
		{
			const auto Station = Control == EVoxControl::Lights ? EStation::Desk :
				Control == EVoxControl::Screen ? EStation::Screen : Nearby();
			switch (Station)
			{
			case EStation::Mic: Hint = Listen; break;
			case EStation::Desk: Hint = FString::Printf(TEXT("F    Passa alle luci %s"), Moods[(Lighting+1)%3]); break;
			case EStation::Screen: Hint = bScreen ? TEXT("F    Spegni lo schermo") : TEXT("F    Accendi lo schermo"); break;
			default:
				Hint = FParse::Param(FCommandLine::Get(),TEXT("VoxBivio")) && !bChecking ?
					TEXT("E    Porta     ·     L    Chiave da dentro     ·     R    Torna all'ingresso") :
					Player->GetActorLocation().Y > Origin.Y + 400. ? TEXT("R    Rientra in sala") :
					bFirstPerson ? TEXT("Guarda un oggetto da vicino e premi F") :
					TEXT("F    Microfono, computer o schermo     ·     V    Prima persona per gli oggetti");
				break;
			}
			break;
		}
		}
	}
	if (Prompt->GetText().ToString() != Hint) { Prompt->SetText(FText::FromString(Hint)); }
}

void UVoxStudioPreview::TraceShade()
{
	if ((Phase >= 55 && Phase <= 62) || Phase == 141)
	{
		// Distingue il raggio geometrico dalla priorità assegnata all'oggetto colpito.
		// Registrare anche i cambiamenti del suggerimento prima di ogni pressione.
		const bool bPressed = PC->WasInputKeyJustPressed(EKeys::F);
		const FString Hint = bShowControls ? Prompt->GetText().ToString() : TEXT("guida nascosta");
		if (bPressed || LastShadeHint != Hint || Phase != LastShadePhase ||
			GetWorld()->GetTimeSeconds() - LastShadeTrace > .1)
		{
			LastShadeHint = Hint;
			const auto Hit = Aim();
			const auto Control = Room.ControlAt(Hit.GetComponent());
			LastShadePhase = Phase;
			LastShadeTrace = GetWorld()->GetTimeSeconds();
			const auto* Reachable = AimedWindow();
			// Il raggio per gli oggetti può non incontrare niente a vano aperto.
			// Misura anche la distanza dal centro della finestra più vicina.
			double Distance = UE_DOUBLE_BIG_NUMBER;
			for (const auto& Ref : Room.Windows)
			{
				if (const auto* Frame = Ref.Get())
				{
					const FVector Center = Frame->GetActorLocation()+FVector(0,0,61);
					Distance = FMath::Min(Distance,FVector::Distance(Center,Lens->GetComponentLocation()));
				}
			}
			UE_LOG(LogVoxShow, Display, TEXT("tenda: fase %d, t %.3f, tempo reale %.3f, dt %.4f, occhio %s, mira %s, bersaglio %s/%s a %.2f cm, controllo %d, centro finestra %.1f cm, raggiungibile %s, discesa %.3f, F %d, guida %s"),
				Phase,LastShadeTrace,FPlatformTime::Seconds()-Since,GetWorld()->GetDeltaSeconds(),*(Lens->GetComponentLocation()-Origin).ToString(),
				*PC->GetControlRotation().Vector().ToString(),*GetNameSafe(Hit.GetActor()),*GetNameSafe(Hit.GetComponent()),
				Hit.Distance,int32(Control),Distance,*GetNameSafe(Reachable),Reachable ? Reachable->GetDrop() : -1.f,bPressed,*Hint);
		}
	}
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
	TraceShade();
	const double Now = FPlatformTime::Seconds();
	const double Time = Now - Since;
	const bool bWingCheck = FParse::Param(FCommandLine::Get(),TEXT("VoxBivio")) && FParse::Param(FCommandLine::Get(),TEXT("VoxControllaCasa"));
	if (Now - StartedAt > (bWingCheck ? 650. : Phase >= 154 || bFilmShade || bFilmProps || bFilmLeaves || bFilmMic ? 330. : 165.))
	{
		FinishCheck(false, TEXT("tempo esaurito"));
		return;
	}
	if (!PendingPhoto.IsEmpty())
	{
		if (FScreenshotRequest::IsScreenshotRequested() || IFileManager::Get().FileSize(*PendingPhoto) <= 0) { return; }
		PendingPhoto.Reset();
	}
	if (!MicFolder.IsEmpty() && Phase >= 6) { CheckMicrophone(); return; }
	if (Phase >= 160) { CheckCinema(); return; }
	if (Phase >= 67) { CheckProps(); return; }
	// Passare dal controller prova sia le associazioni di movimento sia i tasti della sala.
	auto Key = [&](const FKey& Button, bool bDown)
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
	};
	auto Tap = [&](const FKey& Button) { Key(Button, true); Key(Button, false); };
	auto Next = [&]() { ++Phase; Since = Now; };
	auto Photo = [&](const TCHAR* Name)
	{
		const bool bLight = FParse::Param(FCommandLine::Get(), TEXT("VoxStudioLight"));
		const FString Folder = !MicFolder.IsEmpty() ? MicFolder : FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight ? TEXT("Foto/SalaLeggera") : TEXT("Foto/Sala")));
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
	if (Phase >= 57 && !TestWindow.IsValid())
	{
		FinishCheck(false, TEXT("finestra sparita")); return;
	}
	// Sequenza facoltativa della corsa reale vista dal giocatore. Il lanciatore
	// usa un passo fisso per evitare che la scrittura delle foto alteri la cadenza.
	if (bFilmShade && Phase == 60)
	{
		if (FilmFrame == 15 || FilmFrame == 80) { Tap(EKeys::F); }
		if (FilmFrame == 70 && TestWindow->GetDrop() != 1.f) { FinishCheck(false, TEXT("discesa nel filmato")); return; }
		if (FilmFrame < 145)
		{
			const FString FramePath = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
				TEXT("Foto/Tenda") / FString::Printf(TEXT("tenda-%03d.png"), FilmFrame++));
			if (FilmFrame == 1) { IFileManager::Get().MakeDirectory(*FPaths::GetPath(FramePath), true); }
			FScreenshotRequest::RequestScreenshot(FramePath, true, false);
			return;
		}
		if (TestWindow->GetDrop() != 0.f) { FinishCheck(false, TEXT("risalita nel filmato")); return; }
	}
	switch (Phase)
	{
	case 0:
	{
		if (Time < 6.) { return; }
		// Provare i varchi con l'ingombro reale del giocatore, senza spostarlo per la foto.
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxStudioWalk), false, Player.Get());
		const FCollisionShape Capsule = Player->GetCapsuleComponent()->GetCollisionShape();
		auto IsBlocked = [&](double X)
		{
			return GetWorld()->SweepTestByChannel(Origin + FVector(X, -146, 90), Origin + FVector(X, -315, 90),
				FQuat::Identity, ECC_Pawn, Capsule, Query);
		};
		if (IsBlocked(-271.) || IsBlocked(271.) || !IsBlocked(0.))
		{
			FinishCheck(false, TEXT("passaggi laterali o divisorio della regia"));
			return;
		}
		// Il primo ostacolo all'altezza degli occhi deve essere la lastra al centro
		// del muro. Un rivestimento davanti al vano lo nasconderebbe dalla sala.
		for (double Direction : {-1., 1.})
		{
			FHitResult Hit;
			const FVector Center = Origin + FVector(213, 400, 165);
			const FVector Delta(0, 60 * Direction, 0);
			if (!GetWorld()->LineTraceSingleByChannel(Hit, Center - Delta, Center + Delta, ECC_Pawn, Query)
				|| FMath::Abs(Hit.ImpactPoint.Y - Center.Y) > 1.)
			{
				FinishCheck(false, TEXT("vetro verso il corridoio assente o coperto"));
				return;
			}
		}
		for (const TCHAR* Name : {TEXT("r.Nanite"), TEXT("r.Shadow.Virtual.Enable"), TEXT("r.DynamicGlobalIlluminationMethod"),
			TEXT("r.ReflectionMethod"), TEXT("r.Lumen.DiffuseIndirect.Allow"), TEXT("r.Lumen.Reflections.Allow"),
			TEXT("r.AntiAliasingMethod"), TEXT("r.ScreenPercentage"), TEXT("r.TSR.History.ScreenPercentage"),
			TEXT("r.TSR.History.UpdateQuality"), TEXT("r.Shadow.MaxResolution"), TEXT("r.SSR.HalfResSceneColor"),
			TEXT("sg.GlobalIlluminationQuality"), TEXT("sg.ShadowQuality"), TEXT("sg.ReflectionQuality"),
			TEXT("r.Lumen.FinalGatherMethod"), TEXT("r.Lumen.HardwareRayTracing.HitLighting.Allowed"),
			TEXT("r.Substrate"), TEXT("r.DefaultFeature.TonemappingMethod"), TEXT("r.PSOPrecaching")})
		{
			if (auto* CVar = IConsoleManager::Get().FindConsoleVariable(Name))
			{
				UE_LOG(LogVoxShow, Display, TEXT("studio: %s=%d"), Name, CVar->GetInt());
			}
		}
		if (!bFirstPerson || !Player->GetMesh()->bOwnerNoSee) { FinishCheck(false, TEXT("avvio in prima persona")); return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxControllaLuci"))) { Phase=140; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxControllaArredi"))) { Phase=143; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxFilmSeduta"))) { Phase=145; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxCinema"))) { Phase=160; EnterCinema(); bShowControls=false; CheckSeconds=0; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxCabina"))) { Phase=154; bShowControls=false; CheckSeconds=0; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxControllaCasa"))) { Phase=147; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxFilmCuffie"))) { Phase=138; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxFilmLeggio"))) { Phase=136; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxSoloOggetti"))) { Phase=67; return; }
		Photo(TEXT("1-ingresso.png"));
		break;
	}
	case 1:
		Tap(EKeys::V);
		PC->SetControlRotation(FRotator(-9, 19, 0));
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
		else if (Time > 4.)
		{
			UE_LOG(LogVoxShow, Display, TEXT("cammino: t %.3f, prima persona %d, W %d, posizione %s, velocità %s, mira %s, distanza %.2f cm"),
				Time,bFirstPerson,PC->IsInputKeyDown(EKeys::W),*(Player->GetActorLocation()-Origin).ToString(),
				*Player->GetVelocity().ToString(),*PC->GetControlRotation().ToString(),
				FVector::Dist2D(Player->GetActorLocation(),Room.Arm.VoiceTarget()));
			Key(EKeys::W,false);
			FinishCheck(false, TEXT("cammino verso il microfono interrotto"));
		}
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
		if (!MicFolder.IsEmpty())
		{
			SetFirstPerson(true);
			Lighting = 2;
			Room.SetLighting(Lighting);
			bShowControls = false;
			Place(49, 5, 0, -6);
			CheckSeconds = 0.f;
			Next();
			break;
		}
		// Davanti al banco, oltre il vetro e fuori dalla collisione della sedia.
		Place(42, -303, -104, -21);
		Tap(EKeys::V);
		Tap(EKeys::F);
		Next();
		break;
	case 6:
		if (Time < 1.) { return; }
		if (Lighting != 0 || !Player->GetMesh()->bOwnerNoSee) { FinishCheck(false, TEXT("luci o prima persona")); return; }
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
		if (bScreen || Lighting != 1) { FinishCheck(false, TEXT("spegnimento schermo o luce Laguna")); return; }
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
		if (!bScreen || bShowControls || Overlay->GetVisibility() != EVisibility::Collapsed ||
			!bFirstPerson || !Player->GetMesh()->bOwnerNoSee ||
			FVector::Dist2D(Player->GetActorLocation(), Origin + FVector(-227, -118, 0)) > 2.)
		{
			FinishCheck(false, TEXT("riaccensione schermo, guida o rientro"));
			return;
		}
		Photo(TEXT("4-tramonto.png"));
		break;
	case 12:
		Place(75, -46, 0, -39);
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
		Place(-227, -118, 0);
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
		SetFirstPerson(true);
		Lighting = 0;
		Room.SetLighting(Lighting);
		Place(-312, 194, -32, -5);
		Next();
		break;
	case 25:
		if (Time > 2.) { Photo(TEXT("11-studio.png")); }
		break;
	case 26:
		Place(-127, -342, -90, -36);
		Next();
		break;
	case 27:
		if (Time > 2.) { Photo(TEXT("12-mixer.png")); }
		break;
	case 28:
		Place(16, 160, 29, -14);
		Next();
		break;
	case 29:
		if (Time > 2.) { Photo(TEXT("13-ascolto.png")); }
		break;
	case 30:
		Place(-227, -118, 16, -6);
		Next();
		break;
	case 31:
		if (Time > 2.) { Photo(TEXT("14-sala.png")); }
		break;
	case 32:
		Place(284, -306, -153, -11);
		Next();
		break;
	case 33:
		if (Time > 2.) { Photo(TEXT("15-regia.png")); }
		break;
	case 34:
		Place(134, -343, -88, -34);
		Next();
		break;
	case 35:
		if (Time > 2.) { Photo(TEXT("16-rack.png")); }
		break;
	case 36:
		Place(261, -393, 0, -22);
		Next();
		break;
	case 37:
		if (Time > 2.) { Photo(TEXT("17-archivio.png")); }
		break;
	case 38:
		Place(39, -369, 64, -6);
		Next();
		break;
	case 39:
		if (Time > 2.) { Photo(TEXT("18-cabina.png")); }
		break;
	case 40:
		Place(39, 100, -15, -47);
		Next();
		break;
	case 41:
		if (Time > 2.) { Photo(TEXT("19-asta.png")); }
		break;
	case 42:
		Place(40, -352, -101, 4);
		Next();
		break;
	case 43:
		if (Time > 2.) { Photo(TEXT("20-stampe.png")); }
		break;
	case 44:
		Place(-207, -19, 0, 29);
		Next();
		break;
	case 45:
		if (Time > 2.) { Photo(TEXT("21-soffitto.png")); }
		break;
	case 46:
		Place(104, 189, 25, -31);
		Next();
		break;
	case 47:
		if (Time > 2.) { Photo(TEXT("22-salotto.png")); }
		break;
	case 48:
		Place(-88, 178, 69, -11);
		Next();
		break;
	case 49:
		if (Time > 2.) { Photo(TEXT("23-ingresso.png")); }
		break;
	case 50:
		Place(191, 55, 86, -4);
		Next();
		break;
	case 51:
		if (Time > 2.) { Photo(TEXT("24-finestra.png")); }
		break;
	case 52:
		Place(109, 653, -68, -2);
		Next();
		break;
	case 53:
		if (Time > 2.) { Photo(TEXT("25-corridoio.png")); }
		break;
	case 54:
		if (Time < .4) { return; }
		if (Room.Windows.Num() != 8) { FinishCheck(false, TEXT("numero di finestre")); return; }
		// Provare anche gli studi speculari e lo stato delle tende fuori dalla sala arredata.
		for (const auto& Ref : Room.Windows)
		{
			if (!Ref.IsValid()) { FinishCheck(false, TEXT("serramento assente")); return; }
			const FVector Center = Ref->GetActorLocation() + FVector(0,0,50);
			const FVector Inside = Ref->GetActorRightVector();
			if (!Ref->CanReachShade(Center + 180.*Inside, -Inside)
				|| Ref->CanReachShade(Center - 105.*Inside, Inside)
				|| Ref->CanReachShade(Center + 315.*Inside, -Inside)
				|| Ref->CanReachShade(Center + 180.*Inside, Inside)
				|| !FMath::IsNearlyEqual(Ref->GetHemHeight(), 95., .01))
			{
				FinishCheck(false, TEXT("lato, distanza o quota della tenda")); return;
			}
		}
		Place(213, 545, -90, 4);
		Tap(EKeys::H);
		Next();
		break;
	case 55:
		if (Time < .35) { return; }
		if (AimedWindow()) { FinishCheck(false, TEXT("tenda azionabile dal corridoio")); return; }
		Place(132, 186, 69, 4);
		Next();
		break;
	case 56:
		if (Time < 1.) { return; }
		if (!bShowControls) { FinishCheck(false, TEXT("tenda: H non ha riaperto la guida")); return; }
		TestWindow = AimedWindow();
		if (!TestWindow.IsValid()) { FinishCheck(false, TEXT("tenda: mira fuori portata davanti al divano")); return; }
		if (!Prompt->GetText().ToString().Contains(TEXT("Abbassa")))
		{
			FinishCheck(false, *FString::Printf(TEXT("tenda: suggerimento inatteso «%s»"), *Prompt->GetText().ToString()));
			return;
		}
		Photo(TEXT("26-tenda-aperta.png"));
		break;
	case 57:
		Tap(EKeys::F);
		Next();
		break;
	case 58:
		if (TestWindow->GetDrop() < .39f) { return; }
		if (TestWindow->GetDrop() >= 1.f || TestWindow->GetHemHeight() >= 95. || TestWindow->GetHemHeight() <= 5.
			|| !Prompt->GetText().ToString().Contains(TEXT("Alza")))
		{ FinishCheck(false, TEXT("inversione tenda non disponibile")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 59:
		if (TestWindow->GetDrop() > 0.f) { return; }
		if (TestWindow->IsLowering() || TestWindow->IsActorTickEnabled())
		{ FinishCheck(false, TEXT("arresto dopo inversione")); return; }
		Next();
		break;
	case 60:
		Tap(EKeys::F);
		Next();
		break;
	case 61:
		if (TestWindow->GetDrop() >= .5f) { Photo(TEXT("27-tenda-corsa.png")); }
		break;
	case 62:
		if (TestWindow->GetDrop() < 1.f || Time < 1.15) { return; }
		if (TestWindow->IsActorTickEnabled() || !FMath::IsNearlyEqual(TestWindow->GetHemHeight(), 5., .01))
		{ FinishCheck(false, TEXT("quota del bordo sul davanzale")); return; }
		Photo(TEXT("28-tenda-chiusa.png"));
		break;
	case 63:
		for (const auto& Ref : Room.Windows)
		{
			if (Ref != TestWindow && Ref->GetDrop() != 0.f) { FinishCheck(false, TEXT("tende collegate")); return; }
		}
		Tap(EKeys::H);
		Place(109, 653, -68, -2);
		Next();
		break;
	case 64:
		if (Time > 1.5) { Photo(TEXT("29-tenda-corridoio.png")); }
		break;
	case 65:
		Place(132, 186, 69, 4);
		Tap(EKeys::F);
		Next();
		break;
	case 66:
		if (TestWindow->GetDrop() > 0.f) { return; }
		if (TestWindow->IsActorTickEnabled() || !FMath::IsNearlyEqual(TestWindow->GetHemHeight(), 95., .01))
		{ FinishCheck(false, TEXT("raccolta della tenda")); return; }
		Next();
		break;
	}
}
