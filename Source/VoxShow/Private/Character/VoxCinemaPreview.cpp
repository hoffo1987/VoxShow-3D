#include "VoxStudioPreview.h"
#include "VoxAuditorium.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Engine/PointLight.h"
#include "EngineUtils.h"
#include "FileMediaSource.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MediaPlayer.h"
#include "MediaSoundComponent.h"
#include "MediaTexture.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "VoxShow.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBackgroundBlur.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SOverlay.h"

void UVoxStudioPreview::StartCinema()
{
	for (TActorIterator<APointLight> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("VoxGenerato")) && It->GetLightComponent()->IsVisible())
		{
			Upstairs.Add(It->GetLightComponent());
		}
	}
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		for (auto* C : It->GetComponentsByTag(UStaticMeshComponent::StaticClass(), TEXT("VoxDemoCinema")))
		{
			CinemaScreen = CastChecked<UStaticMeshComponent>(C);
			CinemaOrigin = CinemaScreen->GetComponentLocation()-VoxAuditorium::Screen;
			StudioExposure = Lens->PostProcessSettings.AutoExposureBias;
			for (auto* Component : It->GetComponentsByTag(ULightComponent::StaticClass(), TEXT("CinemaLight")))
			{
				auto* Source = CastChecked<ULightComponent>(Component);
				Downstairs.Add(Source);
				Source->SetVisibility(false);
				if (!Source->ComponentHasTag(TEXT("CinemaBounce"))) { CinemaLights.Add(Source,Source->Intensity); }
			}
			return;
		}
	}
}

void UVoxStudioPreview::EnterCinema()
{
	SetFirstPerson(true);
	Player->GetCharacterMovement()->StopMovementImmediately();
	Player->SetActorLocation(CinemaOrigin+FVector(4610,0,-339),false,nullptr,ETeleportType::TeleportPhysics);
	PC->SetControlRotation(FRotator(-6,180,0));
}

bool UVoxStudioPreview::InCinema() const
{
	if (!CinemaScreen.IsValid() || !Player.IsValid()) { return false; }
	const FVector P = Player->GetActorLocation()-CinemaOrigin;
	return P.Z < -120 && P.X > 2280 && P.X < 5256 && FMath::Abs(P.Y)<1040;
}

bool UVoxStudioPreview::CinemaChair(FVector& Place) const
{
	using namespace VoxAuditorium;
	const FVector Here = Player->GetActorLocation()-CinemaOrigin;
	const FVector Forward = PC->GetControlRotation().Vector().GetSafeNormal2D();
	double Best = 201.;
	for (int32 I=0;I<Rows;++I)
	{
		if (FMath::Abs(Here.X-Chair(I,9).X)>219) { continue; }
		for (int32 N=0;N<Seats;++N)
		{
			const FVector Pos = Chair(I,N);
			const double Distance = FVector::Dist2D(Here,Pos);
			if (Distance>174 || FMath::Abs(Here.Z-88-Pos.Z)>40 || HasSnack(I,N)) { continue; }
			const double Score = Distance+88*(1-FVector::DotProduct(Forward,(Pos-Here).GetSafeNormal2D()));
			if (Score < Best) { Best=Score; Place=CinemaOrigin+Pos; }
		}
	}
	return Best<201.;
}

void UVoxStudioPreview::SitInCinema()
{
	FVector Place;
	if (!CinemaChair(Place)) { return; }
	if (!bFirstPerson) { SetFirstPerson(true); }
	BeforeSeat = PC->GetControlRotation();
	Player->GetCharacterMovement()->StopMovementImmediately();
	Player->GetCharacterMovement()->DisableMovement();
	bCinemaSeat = bSeated = true;
	Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Lens->SetWorldLocation(Place+FVector(-4,0,124));
	const auto Rotation = (CinemaScreen->GetComponentLocation()-Lens->GetComponentLocation()).Rotation();
	PC->SetControlRotation(Rotation);
	SeatYaw = Rotation.Yaw;
}

bool UVoxStudioPreview::UpdateCinema(float Delta,bool bMenu)
{
	const bool bInside=InCinema();
	// I due piani sono separati da una soletta opaca. Sulla scala si vedono entrambi.
	const bool bLowerFloor = Lens->GetComponentLocation().Z < CinemaOrigin.Z-46.;
	if (bLowerFloor!=bBelow)
	{
		bBelow=bLowerFloor;
		for (auto& Lamp : Downstairs) { if (Lamp.IsValid()) { Lamp->SetVisibility(bBelow); } }
		for (auto& Lamp : Upstairs) { if (Lamp.IsValid()) { Lamp->SetVisibility(!bBelow); } }
	}
	if (bInside!=bAtCinema)
	{
		bAtCinema=bInside;
		if (bInside && !FilmPlayer)
		{
			FString File;
			if (!FParse::Value(FCommandLine::Get(),TEXT("VoxCinemaVideo="),File))
			{
				File=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Cinema/StellaSette.mp4"));
			}
			auto* Base = LoadObject<UMaterialInterface>(nullptr,TEXT("/MediaPlate/M_MediaPlate_Opaque.M_MediaPlate_Opaque"));
			if (FPaths::FileExists(File) && Base)
			{
				FilmPlayer=NewObject<UMediaPlayer>(this);
				FilmPlayer->SetDesiredPlayerName(TEXT("ElectraProtron"));
				FilmPlayer->NativeAudioOut=false;
				FilmPlayer->PlayOnOpen=true;
				FilmPlayer->SetLooping(true);
				FilmTexture=NewObject<UMediaTexture>(this);
				FilmTexture->NewStyleOutput=true;
				FilmTexture->SetMediaPlayer(FilmPlayer);
				FilmTexture->UpdateResource();
				FilmFile=NewObject<UFileMediaSource>(this);
				FilmFile->SetFilePath(File);
				FilmBrush=MakeShared<FSlateBrush>();
				FilmBrush->SetResourceObject(FilmTexture);
				FilmBrush->DrawAs=ESlateBrushDrawType::Image;
				FilmBrush->SetImageSize(FVector2D(1920,1080));
				if (!FParse::Param(FCommandLine::Get(),TEXT("nosound")))
				{
					FilmSound=NewObject<UMediaSoundComponent>(CinemaScreen->GetOwner(),NAME_None,RF_Transient);
					FilmSound->bAllowSpatialization=false;
					FilmSound->SetMediaPlayer(FilmPlayer);
					FilmSound->RegisterComponent();
					FilmSound->Start();
				}
				FilmPlayer->OpenSource(FilmFile);
				UE_LOG(LogVoxShow,Display,TEXT("cinema: avvio lettore locale, audio=%d"),FilmSound!=nullptr);
			}
			else { UE_LOG(LogVoxShow,Warning,TEXT("cinema: film assente, resta il fotogramma")); }
		}
		else if (FilmPlayer)
		{
			if (bInside) { FilmPlayer->Play(); }
			else { FilmPlayer->Pause(); }
		}
	}
	if (!bMenu && bInside && FocusTime==0 && PC->WasInputKeyJustPressed(EKeys::L))
	{
		bHouseLights=!bHouseLights;
	}
	// Lampade sulla platea e riflesso del film sono indipendenti.
	const float Fade = FMath::FInterpConstantTo(CinemaFade,bInside && FilmMaterial && !bHouseLights ? 1.f : 0.f,Delta,.55f);
	if (CinemaFade!=Fade)
	{
		CinemaFade=Fade;
		const float Amount=FMath::SmoothStep(0.f,1.f,Fade);
		for (const auto& Lamp : CinemaLights)
		{
			if (auto* Light=Lamp.Key.Get()) { Light->SetIntensity(Lamp.Value*FMath::Lerp(1.f,.24f,Amount)); }
		}
		Lens->PostProcessSettings.AutoExposureBias=StudioExposure+Amount*.63f;
	}
	if (!FilmPlayer || !CinemaScreen.IsValid()) { return false; }
	if (bInside && !FilmMaterial && FilmPlayer->IsPlaying() && FilmTexture->GetWidth()>1)
	{
		const FIntPoint Size = FilmPlayer->GetVideoTrackDimensions(INDEX_NONE, INDEX_NONE);
		const double Aspect = Size.Y>0 ? double(Size.X)/Size.Y : 16./9.;
		FilmBrush->SetImageSize(FVector2D(1080*Aspect,1080));
		const double Width = FMath::Min(VoxAuditorium::Width,630.*Aspect);
		CinemaScreen->SetRelativeScale3D(FVector(Width/100.,Width/Aspect/100.,1));
		FilmMaterial=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,
			TEXT("/MediaPlate/M_MediaPlate_Opaque.M_MediaPlate_Opaque")),this);
		FilmMaterial->SetTextureParameterValue(TEXT("MediaTexture"),FilmTexture);
		CinemaScreen->SetMaterial(0,FilmMaterial);
		UE_LOG(LogVoxShow,Display,TEXT("cinema: video %dx%d audio=%d"),Size.X,Size.Y,FilmPlayer->GetNumTracks(EMediaPlayerTrack::Audio));
		// Il film è sopra alla sfocatura di Slate. Entrambe le viste leggono la stessa texture.
		FilmLayer=SNew(SOverlay)
		+SOverlay::Slot()[SAssignNew(CinemaBlur,SBackgroundBlur).BlurStrength(0.f)]
		+SOverlay::Slot()[SAssignNew(CinemaMask,SBorder).BorderImage(FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"))).BorderBackgroundColor(FLinearColor::Black)]
		+SOverlay::Slot()[SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
			[SAssignNew(FilmImage,SImage).Image(FilmBrush.Get()).RenderTransformPivot(FVector2D(.5,.5))]];
		FilmLayer->SetVisibility(EVisibility::Collapsed);
		GetWorld()->GetGameViewport()->AddViewportWidgetContent(FilmLayer.ToSharedRef(),5);
	}
	if (!FilmLayer) { return false; }
	if (bMenu) { FilmLayer->SetVisibility(EVisibility::Collapsed); return bWatching || FocusTime>0; }
	if (bInside && PC->WasInputKeyJustPressed(EKeys::G) && !Hands.IsHolding())
	{
		if (FocusTime==0)
		{
			bFromThirdPerson=!bFirstPerson;
			if (bFromThirdPerson) { SetFirstPerson(true); }
			BeforeFilm=PC->GetControlRotation();
			Player->GetCharacterMovement()->StopMovementImmediately();
			PC->SetIgnoreMoveInput(true);
			PC->SetIgnoreLookInput(true);
		}
		bWatching=!bWatching;
		UE_LOG(LogVoxShow,Display,TEXT("cinema: focus=%d tempo=%.3f"),bWatching,FilmPlayer->GetTime().GetTotalSeconds());
	}
	if (!bInside) { bWatching=false; }
	if (!bWatching && FocusTime==0) { return false; }
	FocusTime=FMath::Clamp(FocusTime+(bWatching ? Delta : -Delta)/1.22f,0.f,1.f);
	if (!FocusTime)
	{
		PC->SetIgnoreMoveInput(false);
		PC->SetIgnoreLookInput(false);
		PC->SetControlRotation(BeforeFilm);
		Lens->SetFieldOfView(Fov);
		if (bFromThirdPerson) { SetFirstPerson(false); }
		FilmLayer->SetVisibility(EVisibility::Collapsed);
		return true;
	}
	const FVector To=CinemaScreen->GetComponentLocation()-Lens->GetComponentLocation();
	const float Center=FMath::SmoothStep(0.f,.44f,FocusTime);
	PC->SetControlRotation(FQuat::Slerp(BeforeFilm.Quaternion(),To.Rotation().Quaternion(),Center).Rotator());
	const float Zoom = FMath::SmoothStep(.14f,1.f,FocusTime);
	const float Mix = FMath::SmoothStep(.27f,.53f,FocusTime);
	const float Angle = FMath::Lerp(Fov, Fov*.78f,Zoom);
	Lens->SetFieldOfView(Angle);
	const double Span=2.*To.Size()*FMath::Tan(FMath::DegreesToRadians(Angle*.5));
	const float Initial=FMath::Clamp(100.*CinemaScreen->GetRelativeScale3D().X/FMath::Max(1.,Span),.15,.84);
	const float Size=FMath::Lerp(Initial,1.f,FMath::SmoothStep(.34f,1.f,FocusTime));
	FilmLayer->SetVisibility(EVisibility::HitTestInvisible);
	CinemaBlur->SetBlurStrength(32.f*FMath::SmoothStep(.15f,.78f,FocusTime));
	CinemaMask->SetRenderOpacity(.22f*Mix+.78f*FMath::SmoothStep(.64f,1.f,FocusTime));
	FilmImage->SetRenderOpacity(Mix);
	FilmImage->SetRenderTransform(FSlateRenderTransform(FScale2f(Size,Size)));
	return true;
}

void UVoxStudioPreview::CloseCinema()
{
	if (FilmLayer && GetWorld() && GetWorld()->GetGameViewport())
	{
		GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(FilmLayer.ToSharedRef());
	}
	if (FilmSound) { FilmSound->Stop(); }
	if (FilmPlayer) { FilmPlayer->Close(); }
	FilmLayer.Reset();
	FilmImage.Reset();
	FilmBrush.Reset();
}
