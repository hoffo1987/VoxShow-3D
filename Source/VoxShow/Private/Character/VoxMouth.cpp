#include "Character/VoxMouth.h"

#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundWave.h"
#include "VoxShow.h"

namespace
{
	// Un volume che nessuno rinnova vale questo tempo, poi è silenzio: una voce in rete che smette non manda zeri.
	constexpr double MouthLevelHold = 0.1;

	namespace VoxExpression
	{
		const FName Blink(TEXT("OcchiChiusi"));
		const FName Left(TEXT("Sguardo_L")), Right(TEXT("Sguardo_R"));
		const FName Up(TEXT("SguardoSu")), Down(TEXT("SguardoGiu"));
		const FName SmileL(TEXT("Sorriso_L")), SmileR(TEXT("Sorriso_R"));
		const FName BrowL(TEXT("SopracciglioAlto_L")), BrowR(TEXT("SopracciglioAlto_R"));
		const FName Channels[] = { Blink, Left, Right, Up, Down, SmileL, SmileR, BrowL, BrowR };
	}
}

float FVoxMouthFollower::Target(float Level) const
{
	const float Db = 20.f * FMath::LogX(10.f, FMath::Max(Level, 1e-6f));
	return FMath::Clamp((Db - QuietDb) / (LoudDb - QuietDb), 0.f, 1.f);
}

float FVoxMouthFollower::Update(float Level, float DeltaSeconds)
{
	const float Wanted = Target(Level);
	const float Time = Wanted > Opening ? Attack : Release;
	const float Step = Time > 0.f ? 1.f - FMath::Exp(-FMath::Max(DeltaSeconds, 0.f) / Time) : 1.f;
	Opening += (Wanted - Opening) * Step;
	return Opening;
}

TArray<float> FVoxMouthFollower::Envelope(TConstArrayView<float> Samples, int32 SampleRate, float Seconds, int32 Channels)
{
	TArray<float> Out;
	if (SampleRate <= 0 || Channels <= 0 || Samples.Num() % Channels != 0 || Seconds <= 0.f)
	{
		return Out;
	}
	const int32 Block = FMath::Max(1, FMath::RoundToInt(SampleRate * Seconds)) * Channels;
	for (int32 Start = 0; Start < Samples.Num(); Start += Block)
	{
		const int32 End = FMath::Min(Samples.Num(), Start + Block);
		double Sum = 0.0;
		for (int32 i = Start; i < End; ++i)
		{
			Sum += double(Samples[i]) * Samples[i];
		}
		Out.Add(float(FMath::Sqrt(Sum / (End - Start))));
	}
	return Out;
}

#if WITH_EDITOR
void FVoxMouthTrack::BuildFromWave(const USoundWave* Wave)
{
	*this = FVoxMouthTrack();
	if (!Wave)
	{
		return;
	}
	TArray<uint8> PCM;
	uint32 Rate = 0;
	uint16 Channels = 0;
	if (!Wave->GetImportedSoundWaveData(PCM, Rate, Channels) || PCM.IsEmpty())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("Bocca: nessun campione nella voce %s"), *Wave->GetName());
		return;
	}
	// Il PCM originale a 16 bit è disponibile solo nell'editor. Nel livello bastano 100 valori al secondo.
	const int16* Data = reinterpret_cast<const int16*>(PCM.GetData());
	TArray<float> Samples;
	Samples.SetNumUninitialized(PCM.Num() / sizeof(int16));
	for (int32 Index = 0; Index < Samples.Num(); ++Index)
	{
		Samples[Index] = Data[Index] / 32768.f;
	}
	Build(Samples, Rate, Channels);
}
#endif

void FVoxMouthTrack::Build(TConstArrayView<float> Samples, int32 SampleRate, int32 Channels)
{
	constexpr float Window = 0.01f;
	Levels = FVoxMouthFollower::Envelope(Samples, SampleRate, Window, Channels);
	// L'ultimo blocco può essere più corto. Il giro riparte alla fine esatta del PCM.
	Duration = Levels.IsEmpty() ? 0.0 : double(Samples.Num() / Channels) / SampleRate;
	Step = Levels.IsEmpty() ? 0.0 : double(FMath::Max(1, FMath::RoundToInt(SampleRate * Window))) / SampleRate;
}

float FVoxMouthTrack::LevelAt(double Seconds, bool bLoop) const
{
	if (Levels.IsEmpty() || Seconds < 0.0 || (!bLoop && Seconds >= Duration))
	{
		return 0.f;
	}
	const double Time = bLoop ? FMath::Fmod(Seconds, Duration) : Seconds;
	return Levels[FMath::Min(int32(Time / Step), Levels.Num() - 1)];
}

UVoxMouthComponent::UVoxMouthComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// Dopo l'animazione del corpo: la forma si mette sulla posa di questo fotogramma.
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UVoxMouthComponent::BeginPlay()
{
	Super::BeginPlay();
	if (!Face.IsValid() && GetOwner())
	{
		SetFace(GetOwner()->FindComponentByClass<USkeletalMeshComponent>());
	}
}

void UVoxMouthComponent::SetFace(USkeletalMeshComponent* InFace)
{
	ResetExpression();
	Face = InFace;
	const USkeletalMesh* Model = InFace ? InFace->GetSkeletalMeshAsset() : nullptr;
	bHasExpression = Model && MorphName == TEXT("BoccaAperta");
	if (bHasExpression)
	{
		for (FName Name : VoxExpression::Channels)
		{
			if (!Model->FindMorphTarget(Name))
			{
				bHasExpression = false;
				break;
			}
		}
		UE_LOG(LogVoxShow, Verbose, TEXT("viso: %s, %d forme, mimica=%d"),
			*Model->GetName(), Model->GetMorphTargets().Num(), int32(bHasExpression));
		ExpressionRandom.Initialize(GetOwner() ? GetOwner()->GetFName() : InFace->GetFName());
		BlinkTime = -1.f - 1.4f * ExpressionRandom.FRand();
		FixationTime = .3f + .5f * ExpressionRandom.FRand();
	}
	Apply();
}

void UVoxMouthComponent::ResetExpression()
{
	if (bHasExpression && Face.IsValid())
	{
		for (FName Name : VoxExpression::Channels) { Face->SetMorphTarget(Name, 0.f); }
	}
	Gaze = GazeTarget = FVector2f::ZeroVector;
	Emphasis = 0.f;
	BlinkTime = -1.f;
	FixationTime = .5f;
}

void UVoxMouthComponent::UpdateExpression(float DeltaTime)
{
	USkeletalMeshComponent* Mesh = Face.Get();
	if (!bHasExpression || !Mesh || Held >= 0.f) { return; }

	// Palpebre veloci in discesa, brevemente a contatto, più lente nella riapertura.
	BlinkTime += DeltaTime;
	if (BlinkTime >= .23f) { BlinkTime -= 2.6f + 2.8f * ExpressionRandom.FRand(); }
	const float Closure = FMath::SmoothStep(0.f, .073f, BlinkTime) *
		(1.f - FMath::SmoothStep(.112f, .23f, BlinkTime));
	Mesh->SetMorphTarget(VoxExpression::Blink, Closure);

	// Fissazioni separate da brevi spostamenti di entrambi gli occhi. La forma verticale
	// muove anche il bordo della palpebra, quindi si annulla mentre l'occhio si chiude.
	FixationTime -= DeltaTime;
	if (FixationTime <= 0.f)
	{
		if (GazeTarget.IsNearlyZero())
		{
			const float Side = ExpressionRandom.FRand() < .5f ? -1.f : 1.f;
			GazeTarget.X = Side * (.1f + .22f * ExpressionRandom.FRand());
			GazeTarget.Y = -.2f + .31f * ExpressionRandom.FRand();
			FixationTime = .32f + .57f * ExpressionRandom.FRand();
		}
		else
		{
			GazeTarget = FVector2f::ZeroVector;
			FixationTime = .64f + 1.18f * ExpressionRandom.FRand();
		}
	}
	Gaze += (GazeTarget - Gaze) * (1.f - FMath::Exp(-38.f * DeltaTime));
	const FVector2f Look = Gaze * (1.f - Closure);
	Mesh->SetMorphTarget(VoxExpression::Left, FMath::Max(0.f, Look.X));
	Mesh->SetMorphTarget(VoxExpression::Right, FMath::Max(0.f, -Look.X));
	Mesh->SetMorphTarget(VoxExpression::Up, FMath::Max(0.f, Look.Y));
	Mesh->SetMorphTarget(VoxExpression::Down, FMath::Max(0.f, -Look.Y));

	// L'inviluppo non identifica fonemi. Le commessure accompagnano l'accento con
	// un po' di ritardo e si distendono quando la mandibola è alla massima apertura.
	const float Opening = Follower.GetOpening();
	const float Rate = Opening > Emphasis ? 11.f : 4.f;
	Emphasis += (Opening - Emphasis) * (1.f - FMath::Exp(-Rate * DeltaTime));
	const float Corner = Emphasis * (1.f - .58f * Opening);
	const float Brow = FMath::SmoothStep(.12f, .82f, Emphasis);
	Mesh->SetMorphTarget(VoxExpression::SmileL, .26f * Corner);
	Mesh->SetMorphTarget(VoxExpression::SmileR, .14f * Corner);
	Mesh->SetMorphTarget(VoxExpression::BrowL, .19f * Brow);
	Mesh->SetMorphTarget(VoxExpression::BrowR, .08f * Brow);
}

void UVoxMouthComponent::SetLevel(float InLevel)
{
	Level = FMath::Max(InLevel, 0.f);
	LevelTime = FPlatformTime::Seconds();
}

void UVoxMouthComponent::ListenTo(UAudioComponent* Audio, const FVoxMouthTrack& Track)
{
	if (UAudioComponent* Old = Voice.Get())
	{
		Old->OnAudioPlaybackPercentNative.RemoveAll(this);
	}
	Voice.Reset();
	Position = 0.0;
	LastPercent = -1.f;
	bPositionUpdated = false;
	Level = 0.f;
	LevelTime = -1.0;
	const USoundWave* Wave = Audio ? Cast<USoundWave>(Audio->GetSound()) : nullptr;
	if (Wave && Track.GetDuration() > 0.0)
	{
		Voice = Audio;
		Playback = Track;
		bLoop = Wave->bLooping;
		Audio->OnAudioPlaybackPercentNative.AddUObject(this, &UVoxMouthComponent::OnProgress);
	}
}

void UVoxMouthComponent::OnProgress(const UAudioComponent* Audio, const USoundWave* Wave, float Percent)
{
	// Il mixer comunica solo la posizione. Nei suoni ciclici può superare 1.
	if (Audio == Voice.Get() && Percent >= 0.f && Percent != LastPercent)
	{
		LastPercent = Percent;
		Position = double(Percent) * Playback.GetDuration();
		bPositionUpdated = true;
	}
}

void UVoxMouthComponent::Hold(float InOpening)
{
	if (InOpening >= 0.f && Held < 0.f) { ResetExpression(); }
	Held = InOpening;
	Apply();
}

void UVoxMouthComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (const UAudioComponent* Audio = Voice.Get())
	{
		// In secondo piano o con -nosound possono mancare gli aggiornamenti del mixer.
		// Continua col tempo della scena, mantenendo invece le pause esplicite.
		const bool bPaused = Audio->GetPlayState() == EAudioComponentPlayState::Paused;
		if (!bPaused && !bPositionUpdated)
		{
			Position += double(DeltaTime) * Audio->PitchMultiplier;
		}
		bPositionUpdated = false;
		SetLevel(bPaused ? 0.f : Playback.LevelAt(Position, bLoop));
	}
	const bool bFresh = LevelTime >= 0.0 && FPlatformTime::Seconds() - LevelTime <= MouthLevelHold;
	Follower.Update(bFresh ? Level : 0.f, DeltaTime);
	Apply();
	UpdateExpression(DeltaTime);
}

void UVoxMouthComponent::Apply()
{
	if (USkeletalMeshComponent* Mesh = Face.Get())
	{
		Mesh->SetMorphTarget(MorphName, Held >= 0.f ? FMath::Min(Held, 1.f) : Follower.GetOpening());
	}
}
