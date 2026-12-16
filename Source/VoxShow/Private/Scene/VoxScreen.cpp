#include "Scene/VoxScreen.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "FileMediaSource.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/RotationMatrix.h"
#include "MediaPlayer.h"
#include "MediaTexture.h"
#include "Scene/VoxSceneSound.h"
#include "UObject/ConstructorHelpers.h"
#include "VoxShow.h"

namespace
{
	// Il quadro: il piano di base di Unreal (100 × 100 cm) e il materiale del Media Plate di Unreal, che mostra il video
	// così com'è, senza luci: niente asset nostri da fare a mano.
	const TCHAR* const PlaneMesh = TEXT("/Engine/BasicShapes/Plane.Plane");
	const TCHAR* const PanelMaterial = TEXT("/MediaPlate/M_MediaPlate_Opaque.M_MediaPlate_Opaque");
	const FName TextureParameter(TEXT("MediaTexture"));
}

AVoxScreen::AVoxScreen()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
	Panel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Quadro"));
	Panel->SetupAttachment(RootComponent);
	Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Panel->CastShadow = false;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Mesh(PlaneMesh);
	if (Mesh.Succeeded())
	{
		Panel->SetStaticMesh(Mesh.Object);
	}
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Base(PanelMaterial);
	if (Base.Succeeded())
	{
		Panel->SetMaterial(0, Base.Object);
	}
	// Sul piano la texture va da sinistra a destra lungo la sua X e dall'alto in basso lungo la sua Y (visto con una
	// prova contro un fotogramma estratto con ffmpeg). Chi guarda sta davanti all'attore (+X) e guarda indietro: la sua
	// destra è -Y, il suo basso è -Z. Così il piano gli mostra la faccia davanti, con il video dritto.
	Panel->SetRelativeRotation(FRotationMatrix::MakeFromXY(FVector(0.0, -1.0, 0.0), FVector(0.0, 0.0, -1.0)).Rotator());
	Sound = CreateDefaultSubobject<UVoxSceneSound>(TEXT("Suono"));
	Sound->SetupAttachment(RootComponent);
	ApplySize();
}

void AVoxScreen::SetWidth(float Centimeters)
{
	Width = FMath::Max(10.f, Centimeters);
	ApplySize();
}

void AVoxScreen::ApplySize()
{
	// Il piano misura 100 cm: dopo la rotazione la sua X è la larghezza, la Y l'altezza.
	Panel->SetRelativeScale3D(FVector(Width / 100.f, Width / Aspect / 100.f, 1.f));
}

void AVoxScreen::OpenVideo(const FString& Mp4, double ShowAt)
{
	if (!Player)
	{
		Player = NewObject<UMediaPlayer>(this, TEXT("Lettore"));
		Player->PlayOnOpen = false;
		Player->SetLooping(false);
		Player->NativeAudioOut = false;
		Player->SetDesiredPlayerName(TEXT("ElectraProtron"));
		Texture = NewObject<UMediaTexture>(this, TEXT("Immagine"));
		// Il modo d'uscita dei lettori nuovi (Electra), come nel Media Plate.
		Texture->NewStyleOutput = true;
		Texture->AutoClear = true;
		Texture->ClearColor = FLinearColor::Black;
		Texture->SetMediaPlayer(Player);
		Texture->UpdateResource();
		Material = UMaterialInstanceDynamic::Create(Panel->GetMaterial(0), this);
		Material->SetTextureParameterValue(TextureParameter, Texture);
		Panel->SetMaterial(0, Material);
		Source = NewObject<UFileMediaSource>(this, TEXT("File"));
	}
	Source->SetFilePath(Mp4);
	PendingShow = FMath::Max(0.0, ShowAt);
	bWasReady = false;
	bAspectKnown = false;
	HalfFrame = 0.0;
	OpenedPath = Mp4;
	if (!Player->OpenSource(Source))
	{
		OpenedPath.Reset();
		UE_LOG(LogVoxShow, Warning, TEXT("schermo: non riesco ad aprire %s"), *Mp4);
	}
}

bool AVoxScreen::HasVideo(const FString& Mp4) const
{
	// Un errore del lettore arriva anche dopo (il file c'è ma non si legge): allora il lettore è chiuso o in errore.
	return Player && !OpenedPath.IsEmpty() && OpenedPath == Mp4 && !Player->HasError() && (Player->IsPreparing() || Player->IsReady());
}

void AVoxScreen::SetMix(TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Mix)
{
	Sound->SetMix(MoveTemp(Mix));
}

void AVoxScreen::StartAt(double FromScene)
{
	Meter = FVoxDriftMeter();
	StartTime = FPlatformTime::Seconds();
	LastMediaTime = -1.0;
	Sound->StartAt(FromScene);
}

void AVoxScreen::StartAtTime(double LocalStart)
{
	Meter = FVoxDriftMeter();
	StartTime = FPlatformTime::Seconds();
	LastMediaTime = -1.0;
	Sound->StartAtTime(LocalStart);
}

void AVoxScreen::StopScene()
{
	Sound->StopScene();
	PlayRequested = -1000.0;
	if (Player && Player->IsPlaying())
	{
		Player->Pause();
	}
}

bool AVoxScreen::IsRunning() const
{
	return Sound->IsRunning();
}

double AVoxScreen::GetScenePosition() const
{
	return Sound->GetPosition();
}

double AVoxScreen::GetVideoTime() const
{
	if (!Player)
	{
		return 0.0;
	}
	// Il fotogramma che si vede, se il lettore lo sa; se no il punto in cui è il lettore. Il lettore dice quando il
	// fotogramma comincia: si prende il suo centro, se no lo scarto esce in media mezzo fotogramma più basso del vero.
	const FTimespan Display = Player->GetDisplayTime();
	const double Start = Display >= FTimespan::Zero() && Display != FTimespan::MinValue() ? Display.GetTotalSeconds() : Player->GetTime().GetTotalSeconds();
	return Start + HalfFrame;
}

double AVoxScreen::GetPlayerTime() const
{
	return Player ? Player->GetTime().GetTotalSeconds() : 0.0;
}

bool AVoxScreen::IsVideoReady() const
{
	return Player && Player->IsReady();
}

double AVoxScreen::GetVideoDuration() const
{
	return Player && Player->IsReady() ? Player->GetDuration().GetTotalSeconds() : 0.0;
}

void AVoxScreen::SeekVideo(double Seconds)
{
	Player->Seek(FTimespan::FromSeconds(FMath::Max(0.0, Seconds)));
	LastSeekTime = FPlatformTime::Seconds();
}

void AVoxScreen::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Player || !Player->IsReady())
	{
		return;
	}
	if (!bAspectKnown)
	{
		const FIntPoint Size = Player->GetVideoTrackDimensions(INDEX_NONE, INDEX_NONE);
		if (Size.X > 0 && Size.Y > 0)
		{
			Aspect = static_cast<float>(Size.X) / Size.Y;
			bAspectKnown = true;
			ApplySize();
			const float Rate = Player->GetVideoTrackFrameRate(INDEX_NONE, INDEX_NONE);
			HalfFrame = Rate > 1.f ? 0.5 / Rate : 0.0;
		}
	}
	if (!bWasReady)
	{
		bWasReady = true;
		if (!Sound->IsRunning() && PendingShow >= 0.0)
		{
			SeekVideo(PendingShow); // il quadro d'attacco, fermo
		}
	}
	if (!Sound->IsRunning())
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	const double Clock = Sound->GetPosition();
	const double MediaTime = GetVideoTime();
	const bool bPlaying = Player->IsPlaying() || Now - PlayRequested < 1.0;
	const double SinceSeek = Now - LastSeekTime;
	if (Meter.Stats.FirstMotion < 0.0 && Player->IsPlaying() && LastMediaTime >= 0.0 && MediaTime > LastMediaTime)
	{
		Meter.Stats.FirstMotion = Now - StartTime;
	}
	LastMediaTime = MediaTime;
	Meter.Sample(Now, MediaTime - Clock, bPlaying, SinceSeek, Follow);
	FVoxVideoState State;
	State.Clock = Clock;
	State.MediaTime = MediaTime;
	State.bPlaying = bPlaying;
	State.VideoDuration = GetVideoDuration();
	State.SinceSeek = SinceSeek;
	Meter.Fill(State, Now);
	const FVoxVideoDecision Decision = Follow.Decide(State);
	Meter.OnMove(Decision.Move);
	switch (Decision.Move)
	{
	case EVoxVideoMove::Pause:
		Player->Pause();
		PlayRequested = -1000.0;
		break;
	case EVoxVideoMove::Play:
		SeekVideo(Decision.Target);
		Player->Play();
		PlayRequested = Now;
		break;
	case EVoxVideoMove::Seek:
		SeekVideo(Decision.Target);
		break;
	default:
		break;
	}
}

void AVoxScreen::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Player)
	{
		Player->Close();
	}
	Super::EndPlay(Reason);
}
