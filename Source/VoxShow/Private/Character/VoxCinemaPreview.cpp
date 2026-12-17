#include "VoxStudioPreview.h"
#include "VoxAuditorium.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Engine/PointLight.h"
#include "Components/RectLightComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "RHIGPUReadback.h"
#include "RHICommandList.h"
#include "TextureResource.h"
#include "RenderingThread.h"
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
		for (auto* C : It->GetComponentsByTag(ULightComponent::StaticClass(), TEXT("VoxHouseLight")))
		{
			Upstairs.Add(CastChecked<ULightComponent>(C));
		}
	}
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		for (auto* C : It->GetComponentsByTag(ULightComponent::StaticClass(), TEXT("VoxHouseAccent")))
		{
			Upstairs.Add(CastChecked<ULightComponent>(C));
		}
		for (auto* C : It->GetComponentsByTag(UStaticMeshComponent::StaticClass(), TEXT("VoxDemoCinema")))
		{
			CinemaScreen = CastChecked<UStaticMeshComponent>(C);
			CinemaOrigin = CinemaScreen->GetComponentLocation()-VoxAuditorium::Screen;
			StudioExposure = Lens->PostProcessSettings.AutoExposureBias;
			StandbyScreen = Cast<UMaterialInstanceDynamic>(CinemaScreen->GetMaterial(0));
			BoothLens=FindObjectFast<UMaterialInstanceDynamic>(*It,TEXT("BoothLens"));
			auto Part=[&](FName Tag)->UStaticMeshComponent*
			{
				const auto Parts=It->GetComponentsByTag(UStaticMeshComponent::StaticClass(),Tag);
				return Parts.Num()==1 ? Cast<UStaticMeshComponent>(Parts[0]) : nullptr;
			};
			BoothReturn=Part(TEXT("BoothReturn"));
			const auto Spill=It->GetComponentsByTag(URectLightComponent::StaticClass(),TEXT("BoothSpill"));
			if (Spill.Num()==1) { BoothSpill=CastChecked<URectLightComponent>(Spill[0]); }
			ClockHands[0]=FindObjectFast<USceneComponent>(*It,TEXT("BoothHour"));
			ClockHands[1]=FindObjectFast<USceneComponent>(*It,TEXT("BoothMinute"));
			ClockHands[2]=FindObjectFast<USceneComponent>(*It,TEXT("BoothSecond"));
			for (int32 I=0;I<2;++I)
			{
				Needles[I]=FindObjectFast<USceneComponent>(*It,I ? TEXT("BoothRight") : TEXT("BoothLeft"));
				Pilots[I]=FindObjectFast<UMaterialInstanceDynamic>(*It,I ? TEXT("PilotRight") : TEXT("PilotLeft"));
				Reels[I]=Part(I ? TEXT("BoothTakeup") : TEXT("BoothFeed"));
				if (Reels[I].IsValid())
				{
					auto* Spindle=Reels[I]->GetAttachParent();
					if (Spindle && Spindle->ComponentHasTag(TEXT("BoothSpindle")))
					{
						Hubs[I]=Spindle->GetComponentLocation();
					}
					else { Reels[I].Reset(); }
				}
			}
			for (FName Name : {TEXT("HouseDiffuser"),TEXT("HouseCove"),TEXT("HouseSconce"),
				TEXT("HouseStep"),TEXT("HouseOptic"),TEXT("HouseExit")})
			{
				auto* Surface=FindObjectFast<UMaterialInstanceDynamic>(*It,Name);
				if (Surface) { LightSurfaces.Add(Name,Surface); }
			}
			for (auto* Item : It->GetComponentsByTag(UTextRenderComponent::StaticClass(), TEXT("CinemaLabel")))
			{
				CinemaLabels.Add(CastChecked<UTextRenderComponent>(Item));
			}
			UE_LOG(LogVoxShow,Display,TEXT("cinema: %d circuiti luminosi"),LightSurfaces.Num());
			for (auto* Component : It->GetComponentsByTag(ULightComponent::StaticClass(), TEXT("CinemaLight")))
			{
				auto* Source = CastChecked<ULightComponent>(Component);
				Downstairs.Add(Source);
				Source->SetVisibility(false);
				if (Source->ComponentHasTag(TEXT("CinemaBounce"))) { ProjectionLight=CastChecked<URectLightComponent>(Source); }
				else if (Source->ComponentHasTag(TEXT("CinemaLeft"))) { FilmWings[0]=CastChecked<URectLightComponent>(Source); }
				else if (Source->ComponentHasTag(TEXT("CinemaRight"))) { FilmWings[1]=CastChecked<URectLightComponent>(Source); }
				else { CinemaLights.Add(Source,Source->Intensity); }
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

// Il render thread legge una miniatura lineare di 32 x 18. La coda conserva
// il campione fino alla fine della copia, anche se il livello viene chiuso.
struct FVoxProjectionSample
{
	FRHIGPUTextureReadback Copy{FName(TEXT("VoxProjection"))};
	FLinearColor Mean=FLinearColor::Black;
	FLinearColor Edges[2]={FLinearColor::Black,FLinearColor::Black};
	TAtomic<bool> bReady{false};
	bool bPending=false; // solo sul render thread
};

void UVoxStudioPreview::ReadFilmLight(float Delta)
{
	auto* Source=bBenchPreview ? FeedMaterial.Get() : FilmMaterial.Get();
	if (!Source || (!bBenchPreview && !ProjectionLight.IsValid())) { return; }
	if (!ScreenMeter)
	{
		ScreenMeter=UKismetRenderingLibrary::CreateRenderTarget2D(this,32,18,RTF_RGBA8);
		if (!ScreenMeter) { return; }
	}
	MeterInterval-=Delta;
	if (FilmSample && FilmSample->bReady.Load())
	{
		MeterColor=FilmSample->Mean;
		for (int32 I=0;I<2;++I) { WingSample[I]=FilmSample->Edges[I]; }
		if (++MeterCount==3 || MeterCount%80==0)
		{
			UE_LOG(LogVoxShow,Display,TEXT("cinema: campione %d, RGB %.3f %.3f %.3f"),
				MeterCount,MeterColor.R,MeterColor.G,MeterColor.B);
		}
		FilmSample.Reset();
	}
	if (!FilmSample && MeterInterval<=0)
	{
		MeterInterval=.125f;
		UKismetRenderingLibrary::DrawMaterialToRenderTarget(this,ScreenMeter,Source);
		auto* Target=ScreenMeter->GameThread_GetRenderTargetResource();
		FilmSample=MakeShared<FVoxProjectionSample,ESPMode::ThreadSafe>();
		ENQUEUE_RENDER_COMMAND(VoxStartProjectionMeter)([Target,Sample=FilmSample](FRHICommandListImmediate& List)
		{
			Sample->Copy.EnqueueCopy(List,Target->GetRenderTargetTexture().GetReference());
			Sample->bPending=true;
		});
	}
	else if (FilmSample)
	{
		ENQUEUE_RENDER_COMMAND(VoxReadProjectionMeter)([Sample=FilmSample](FRHICommandListImmediate&)
		{
			if (!Sample->bPending || !Sample->Copy.IsReady()) { return; }
			int32 Stride=0;
			const FColor* Data=static_cast<const FColor*>(Sample->Copy.Lock(Stride));
			FLinearColor Total(0,0,0,0);
			if (Data)
			{
				for (int32 Y=0;Y<18;++Y)
				{
					for (int32 X=0;X<32;++X)
					{
						const FColor C=Data[Y*Stride+X];
						const FLinearColor Pixel(C.R,C.G,C.B,0);
						Total+=Pixel;
						if (X<11 || X>=21) { Sample->Edges[X<11?0:1]+=Pixel; }
					}
				}
				Sample->Copy.Unlock();
				for (auto& Edge : Sample->Edges) { Edge/=255.f*11*18; }
			}
			Sample->Mean=Total/(255.f*32*18);
			Sample->Mean.A=1.f;
			Sample->bPending=false;
			Sample->bReady.Store(true);
		});
	}
}

void UVoxStudioPreview::SetCinemaLighting(float Delta,bool bInside)
{
	// Prima si spegne la luce diffusa, poi la gola, per ultime le applique.
	// I modula la sala a film in corso. P mette in pausa e rialza le luci.
	if (!bInside && CinemaFade==0 && LastLightFade==0 && Ignition==0) { return; }
	const bool bReady=bInside && FilmPlayer && FilmPlayer->IsReady() && !bCinemaPaused
		&& FilmPlayer->GetNumTracks(EMediaPlayerTrack::Video)>0;
	if (bReady) { LampDelay=FMath::Max(0.f,LampDelay-Delta); }
	const bool bStart=bReady && LampDelay<=0.f;
	const float Target=bStart && !bHouseLights ? 1.f : 0.f;
	CinemaFade=FMath::FInterpConstantTo(CinemaFade,Target,Delta,Target>0 ? .43f : .65f);
	if (bStart && !bProjectorRunning && (CinemaFade>=.965f || bHouseLights))
	{
		bProjectorRunning=FilmPlayer->Play();
		if (bProjectorRunning)
		{
			UE_LOG(LogVoxShow,Display,TEXT("cinema: partenza al livello di oscuramento %.3f"),CinemaFade);
		}
	}
	const bool bSignal=bInside && bProjectorRunning && FilmMaterial && FilmPlayer->IsPlaying();
	const float Old=Ignition;
	Ignition=FMath::FInterpConstantTo(Old,bSignal?1.f:0.f,Delta,2.4f);
	const bool bChanged=LastLightFade!=CinemaFade;
	if (bChanged)
	{
		const float House=1.f-FMath::SmoothStep(.0f,.65f,CinemaFade);
		const float Cove=1.f-FMath::SmoothStep(.12f,.79f,CinemaFade);
		const float Sides=1.f-FMath::SmoothStep(.29f,.98f,CinemaFade);
		const float Low=1.f-FMath::SmoothStep(.22f,.93f,CinemaFade);
		for (const auto& Lamp : CinemaLights)
		{
			if (auto* Light=Lamp.Key.Get())
			{
				float Level=House;
				if (Light->ComponentHasTag(TEXT("CinemaSide"))) { Level=.047f+.953f*Sides; }
				else if (Light->ComponentHasTag(TEXT("CinemaVault"))) { Level=Cove; }
				else if (Light->ComponentHasTag(TEXT("CinemaFrontal"))) { Level=1.f-FMath::SmoothStep(.04f,.47f,CinemaFade); }
				Light->SetIntensity(Lamp.Value*Level);
			}
		}
		auto Dim=[&](FName Name,float Glow)
		{
			if (auto* Mat=LightSurfaces.FindRef(Name).Get()) { Mat->SetScalarParameterValue(TEXT("Glow"),Glow); }
		};
		Dim(TEXT("HouseDiffuser"),1.78f*House);
		Dim(TEXT("HouseCove"),1.14f*Cove);
		Dim(TEXT("HouseSconce"),.108f+2.28f*Sides);
		Dim(TEXT("HouseStep"),.079f+.68f*Low);
		Dim(TEXT("HouseExit"),.067f+.43f*Low);
		if (StandbyScreen) { StandbyScreen->SetScalarParameterValue(TEXT("Glow"),.52f*Low); }
		if (LastLightFade<0 || (LastLightFade<.72f)!=(CinemaFade<.72f))
		{
			for (auto& Label : CinemaLabels)
			{
				if (Label.IsValid()) { Label->SetTextRenderColor(CinemaFade<.72f?FColor(226,219,201):FColor(31,32,34)); }
			}
		}
		// Esposizione fissa durante il film, per non schiarire la stanza nei neri.
		const float Dark=FMath::SmoothStep(.1f,1.f,CinemaFade);
		auto& PP=Lens->PostProcessSettings;
		PP.AutoExposureBias=StudioExposure-.14f*Dark;
		PP.LocalExposureShadowContrastScale=.84f+.16f*Dark;
		PP.LocalExposureHighlightContrastScale=.76f+.24f*Dark;
		PP.BloomIntensity=.27f-.13f*Dark;
		LastLightFade=CinemaFade;
	}
	if (bChanged || Ignition!=Old)
	{
		if (auto* Mat=LightSurfaces.FindRef(TEXT("HouseOptic")).Get())
		{
			Mat->SetScalarParameterValue(TEXT("Glow"),.003f+1.01f*Ignition);
		}
		if (FilmMaterial)
		{
			FilmMaterial->SetScalarParameterValue(TEXT("Lamp"),Ignition*3.1f);
			if (Ignition!=Old && (Ignition==0.f || Old==0.f) && CinemaScreen.IsValid())
			{
				CinemaScreen->SetMaterial(0,Ignition==0.f ? StandbyScreen.Get() : FilmMaterial.Get());
			}
		}
	}
	if (bSignal) { ReadFilmLight(Delta); }
	if (auto* Lamp=ProjectionLight.Get())
	{
		auto Bounce=[&](URectLightComponent* Panel,FLinearColor& Color,FLinearColor Sample,float Lumens)
		{
			// Una dissolvenza esponenziale evita scatti tra due campioni a 8 Hz.
			Color=FMath::Lerp(Color,Sample,1.f-FMath::Exp(-7.5f*Delta));
			const float Peak=FMath::Max3(Color.R,Color.G,Color.B);
			FLinearColor Tint=Color/FMath::Max(.001f,Peak);
			Tint.A=1;
			Panel->SetLightColor(Tint,false);
			Panel->SetIntensity(Ignition*FMath::Min(1.f,Peak*1.98f)*Lumens);
		};
		Bounce(Lamp,ScreenColor,MeterColor,1630.f);
		for (int32 I=0;I<2;++I)
		{
			if (auto* Edge=FilmWings[I].Get()) { Bounce(Edge,WingColor[I],WingSample[I],336.f); }
		}
	}
}

bool UVoxStudioPreview::InBooth() const
{
	if (!CinemaScreen.IsValid() || !Player.IsValid()) { return false; }
	const FVector P=Player->GetActorLocation()-CinemaOrigin-VoxAuditorium::PlanBooth;
	return P.X>-300 && P.X<156 && FMath::Abs(P.Y)<350 && P.Z>0 && P.Z<320;
}

void UVoxStudioPreview::RunBooth(float Delta)
{
	if (InBooth())
	{
		const FDateTime Now=FDateTime::Now();
		const int32 Time=(Now.GetHour()*60+Now.GetMinute())*60+Now.GetSecond();
		if (Time!=ClockSecond)
		{
			ClockSecond=Time;
			const double Angles[]={(Time%43200)/120.,(Time%3600)*.1,(Time%60)*6.};
			for (int32 I=0;I<3;++I)
			{
				if (ClockHands[I].IsValid()) { ClockHands[I]->SetRelativeRotation(FRotator(0,0,-Angles[I])); }
			}
		}
	}
	const bool bRunning=(bBenchPreview || bProjectorRunning) && FilmPlayer && FilmPlayer->IsPlaying();
	if (!bRunning && MotorSpeed==0.f) { return; }
	if (bBenchPreview && bRunning && !FeedMaterial && BoothReturn.IsValid() && FilmTexture && FilmTexture->GetWidth()>1)
	{
		auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/VoxShow/Materiali/M_VoxTelaCinema.M_VoxTelaCinema"));
		if (Base)
		{
			FeedMaterial=UMaterialInstanceDynamic::Create(Base,this);
			FeedMaterial->SetTextureParameterValue(TEXT("MediaTexture"),FilmTexture);
			FeedMaterial->SetScalarParameterValue(TEXT("Lamp"),1.92f*MotorSpeed);
			// La texture di Electra può essere ancora il segnaposto quadrato.
			const FIntPoint Size=FilmPlayer->GetVideoTrackDimensions(INDEX_NONE,INDEX_NONE);
			const double Ratio=Size.X>0 && Size.Y>0 ? double(Size.X)/Size.Y : 16./9.;
			const double Width=FMath::Min(.92,.5175*Ratio);
			BoothReturn->SetRelativeScale3D(FVector(Width,Width/Ratio,1));
			BoothReturn->SetMaterial(0,FeedMaterial);
		}
	}
	const float Old=MotorSpeed;
	MotorSpeed=FMath::FInterpConstantTo(Old,bRunning ? 1.f : 0.f,Delta,bRunning ? 2.4f : 1.65f);
	if (BoothLens && Old!=MotorSpeed) { BoothLens->SetScalarParameterValue(TEXT("Glow"),.045f+2.25f*MotorSpeed); }
	if (FeedMaterial && bBenchPreview && Old!=MotorSpeed)
	{
		FeedMaterial->SetScalarParameterValue(TEXT("Lamp"),1.92f*MotorSpeed);
	}
	// Usiamo la stessa lettura asincrona delle luci in platea. Sulla
	// consolle i due quadranti leggono i terzi esterni del ritorno video.
	if (bBenchPreview && bRunning) { ReadFilmLight(Delta); }
	if (auto* Spill=BoothSpill.Get(); Spill && (bBenchPreview || ReturnColor.GetMax()>0.f))
	{
		const bool bLit=bBenchPreview && bRunning && FeedMaterial;
		ReturnColor=bLit ? FMath::Lerp(ReturnColor,MeterColor,1.f-FMath::Exp(-6.5f*Delta)) : FLinearColor::Black;
		const float Peak=FMath::Max3(ReturnColor.R,ReturnColor.G,ReturnColor.B);
		FLinearColor Tint=ReturnColor/FMath::Max(.001f,Peak);
		Tint.A=1.f;
		Spill->SetLightColor(Tint,false);
		Spill->SetIntensity(38.f*Peak*MotorSpeed);
	}
	for (int32 I=0;I<2;++I)
	{
		const float Luma=FMath::Clamp(WingSample[I].GetLuminance(),0.f,1.f);
		const float Target=FMath::Sqrt(Luma)*MotorSpeed;
		VideoLevel[I]=MotorSpeed>0 ? FMath::FInterpTo(VideoLevel[I],Target,Delta,Target>VideoLevel[I]?12.f:6.f) : 0.f;
		if (Needles[I].IsValid()) { Needles[I]->SetRelativeRotation(FRotator(0,0,54.-108.*VideoLevel[I])); }
		if (Pilots[I].IsValid()) { Pilots[I]->SetScalarParameterValue(TEXT("Glow"),.06f+1.91f*VideoLevel[I]); }
	}
	// Passo simulato da 19 mm a 24 fotogrammi/s, su due raggi diversi.
	// L'origine della bobina è al bordo inferiore. Il perno resta fisso.
	FilmTravel+=45.6*Delta*(Old+MotorSpeed)*.5;
	for (int32 I=0;I<2;++I)
	{
		if (auto* Reel=Reels[I].Get(); Reel && Reel->GetAttachParent())
		{
			const double Angle=FMath::RadiansToDegrees(FilmTravel/(I ? 13. : 18.));
			Reel->GetAttachParent()->SetRelativeRotation(FRotator(0,90,-FMath::Fmod(Angle,360.)));
		}
	}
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
	const bool bWasTesting=bBenchPreview;
	if (!InBooth()) { bBenchPreview=false; }
	else if (!bMenu && !Hands.IsHolding() && PC->WasInputKeyJustPressed(EKeys::P)) { bBenchPreview=!bBenchPreview; }
	if (bInside!=bAtCinema || bWasTesting!=bBenchPreview)
	{
		bAtCinema=bInside;
		LampDelay=2.3f;
		bHouseLights=false;
		bCinemaPaused=false;
		bProjectorRunning=false;
		if ((bInside || bBenchPreview) && !FilmPlayer)
		{
			FString File;
			if (!FParse::Value(FCommandLine::Get(),TEXT("VoxCinemaVideo="),File))
			{
				File=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Cinema/StellaSette.mp4"));
			}
			auto* Base = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/VoxShow/Materiali/M_VoxTelaCinema.M_VoxTelaCinema"));
			if (FPaths::FileExists(File) && Base)
			{
				FilmPlayer=NewObject<UMediaPlayer>(this);
				FilmPlayer->SetDesiredPlayerName(TEXT("ElectraProtron"));
				FilmPlayer->NativeAudioOut=false;
				FilmPlayer->PlayOnOpen=false;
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
		else if (FilmPlayer && !bInside && !bBenchPreview)
		{
			FilmPlayer->Pause();
			if (bWasTesting) { FilmPlayer->Rewind(); }
			if (FeedMaterial) { FeedMaterial->SetScalarParameterValue(TEXT("Lamp"),0.f); }
		}
		if (!FilmPlayer) { bBenchPreview=false; }
		if (FilmSound) { FilmSound->SetVolumeMultiplier(bInside ? 1.f : 0.f); }
	}
	if (bBenchPreview && FilmPlayer && FilmPlayer->HasError()) { bBenchPreview=false; }
	if (bBenchPreview && FilmPlayer && FilmPlayer->IsReady() && !FilmPlayer->IsPlaying()) { FilmPlayer->Play(); }
	if (!bMenu && bInside && FocusTime==0 && PC->WasInputKeyJustPressed(EKeys::I) && FilmPlayer && FilmPlayer->IsPlaying())
	{
		bHouseLights=!bHouseLights;
	}
	if (!bMenu && bInside && FocusTime==0 && FilmPlayer && FilmMaterial && PC->WasInputKeyJustPressed(EKeys::P))
	{
		if (bCinemaPaused)
		{
			bCinemaPaused=false;
			LampDelay=.2f;
		}
		else if (FilmPlayer->Pause())
		{
			bCinemaPaused=true;
			bProjectorRunning=false;
			bHouseLights=false;
		}
	}
	SetCinemaLighting(Delta,bInside);
	RunBooth(Delta);
	if (!FilmPlayer || !CinemaScreen.IsValid()) { return false; }
	if (bInside && !FilmMaterial && FilmPlayer->IsPlaying() && FilmTexture->GetWidth()>1)
	{
		const FIntPoint Size = FilmPlayer->GetVideoTrackDimensions(INDEX_NONE, INDEX_NONE);
		const double Aspect = Size.Y>0 ? double(Size.X)/Size.Y : 16./9.;
		FilmBrush->SetImageSize(FVector2D(1080*Aspect,1080));
		const double Width = FMath::Min(VoxAuditorium::Width,630.*Aspect);
		CinemaScreen->SetRelativeScale3D(FVector(Width/100.,Width/Aspect/100.,1));
		FilmMaterial=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,
			TEXT("/Game/VoxShow/Materiali/M_VoxTelaCinema.M_VoxTelaCinema")),this);
		FilmMaterial->SetTextureParameterValue(TEXT("MediaTexture"),FilmTexture);
		FilmMaterial->SetScalarParameterValue(TEXT("Lamp"),0.f);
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
	if (bInside && !bCinemaPaused && PC->WasInputKeyJustPressed(EKeys::G) && !Hands.IsHolding())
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
	FilmSample.Reset();
	FilmLayer.Reset();
	FilmImage.Reset();
	FilmBrush.Reset();
}
