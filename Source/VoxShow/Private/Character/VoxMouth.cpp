#include "Character/VoxMouth.h"

#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundWave.h"
#include "VoxShow.h"

namespace
{
	// Un volume che nessuno rinnova vale questo tempo, poi è silenzio: una voce in rete che smette non manda zeri.
	constexpr double MouthLevelHold = 0.1;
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
		Face = GetOwner()->FindComponentByClass<USkeletalMeshComponent>();
	}
}

void UVoxMouthComponent::SetFace(USkeletalMeshComponent* InFace)
{
	Face = InFace;
	Apply();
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
}

void UVoxMouthComponent::Apply()
{
	if (USkeletalMeshComponent* Mesh = Face.Get())
	{
		Mesh->SetMorphTarget(MorphName, Held >= 0.f ? FMath::Min(Held, 1.f) : Follower.GetOpening());
	}
}
