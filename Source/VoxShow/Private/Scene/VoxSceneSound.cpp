#include "Scene/VoxSceneSound.h"

#include "AudioDevice.h"
#include "Misc/ScopeLock.h"

void FVoxSceneClock::Restart(double FromScene, double InLatency, double Now)
{
	FScopeLock Guard(&Lock);
	++Generation;
	Latency = InLatency;
	NextFrame = FMath::RoundToInt64(FromScene * FVoxPcm::Rate);
	Base = FromScene - InLatency;
	Time = Now;
	bStarted = false;
	bAnchorPending = false;
}

void FVoxSceneClock::RestartAt(double LocalStart, double InLatency, double Now)
{
	FScopeLock Guard(&Lock);
	++Generation;
	Latency = InLatency;
	Anchor = LocalStart;
	bAnchorPending = true;
	// Fino al primo blocco la scena è dove deve essere adesso.
	NextFrame = FMath::RoundToInt64((Now + InLatency - LocalStart) * FVoxPcm::Rate);
	Base = Now - LocalStart;
	Time = Now;
	bStarted = false;
}

FVoxSceneClock::FBlock FVoxSceneClock::BeginBlock(int32 Frames, double Now)
{
	FScopeLock Guard(&Lock);
	if (bAnchorPending)
	{
		// Questo blocco si sentirà tra Latency secondi: a quell'istante la scena deve essere a (istante - Anchor).
		bAnchorPending = false;
		const double At = Now >= 0.0 ? Now : FPlatformTime::Seconds();
		NextFrame = FMath::RoundToInt64((At + Latency - Anchor) * FVoxPcm::Rate);
	}
	FBlock Block;
	Block.Generation = Generation;
	Block.First = NextFrame;
	Block.Latency = Latency;
	NextFrame += Frames;
	return Block;
}

bool FVoxSceneClock::EndBlock(const FBlock& Block, double Now)
{
	// Questo blocco si comincerà a sentire tra Latency secondi: a quel punto la scena sarà al fotogramma First.
	const double Heard = static_cast<double>(Block.First) / FVoxPcm::Rate - Block.Latency;
	FScopeLock Guard(&Lock);
	if (Block.Generation != Generation)
	{
		return false;
	}
	if (!bStarted)
	{
		bStarted = true;
		Base = Heard;
		Time = Now;
		return true;
	}
	const double Predicted = Base + (Now - Time);
	const double Error = Heard - Predicted;
	Time = Now;
	// Le letture arrivano a scatti (due di fila, poi una pausa): si corregge piano; uno scarto grande si prende subito.
	Base = FMath::Abs(Error) > 0.2 ? Heard : Predicted + Error * 0.05;
	return true;
}

double FVoxSceneClock::GetPosition(double Now) const
{
	FScopeLock Guard(&Lock);
	// Prima della prima lettura l'orologio è fermo al punto di partenza (meno il ritardo).
	return bStarted ? Base + (Now - Time) : Base;
}

bool FVoxSceneClock::HasStarted() const
{
	FScopeLock Guard(&Lock);
	return bStarted;
}

double FVoxSceneClock::GetLatency() const
{
	FScopeLock Guard(&Lock);
	return Latency;
}

UVoxSceneSound::UVoxSceneSound(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	NumChannels = FVoxPcm::Channels;
	bAutoActivate = false;
	// Per ora il suono della scena non sta nello spazio: lo schermo della stanza lo avrà con le stanze del 004.
	bAllowSpatialization = false;
}

bool UVoxSceneSound::Init(int32& SampleRate)
{
	SampleRate = FVoxPcm::Rate;
	NumChannels = FVoxPcm::Channels;
	return true;
}

void UVoxSceneSound::SetMix(TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> InMix)
{
	FScopeLock Lock(&MixLock);
	Mix = MoveTemp(InMix);
}

double UVoxSceneSound::EstimateLatency() const
{
	double Latency = 0.0;
	if (FAudioDevice* Device = GetAudioDevice())
	{
		const double DeviceRate = FMath::Max(1.f, Device->GetSampleRate());
		Latency = Device->GetBufferLength() * FMath::Max(1, Device->GetNumBuffers()) / DeviceRate;
	}
	return Latency + FMath::Max(PreferredBufferLength, 256) / static_cast<double>(FVoxPcm::Rate);
}

void UVoxSceneSound::StartAt(double FromScene)
{
	Clock.Restart(FromScene, EstimateLatency(), FPlatformTime::Seconds());
	bRunning.store(true);
	if (!IsPlaying())
	{
		Start();
	}
}

void UVoxSceneSound::StartAtTime(double LocalStart)
{
	Clock.RestartAt(LocalStart, EstimateLatency(), FPlatformTime::Seconds());
	bRunning.store(true);
	if (!IsPlaying())
	{
		Start();
	}
}

void UVoxSceneSound::StopScene()
{
	StoppedAt = GetPosition();
	bRunning.store(false);
	Stop();
}

double UVoxSceneSound::GetPosition() const
{
	if (!bRunning.load())
	{
		return StoppedAt;
	}
	return Clock.GetPosition(FPlatformTime::Seconds());
}

float UVoxSceneSound::TakePeak()
{
	return Peak.exchange(0.f);
}

int32 UVoxSceneSound::OnGenerateAudio(float* OutAudio, int32 NumSamples)
{
	const int32 Frames = NumSamples / FVoxPcm::Channels;
	TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Current;
	{
		FScopeLock Lock(&MixLock);
		Current = Mix;
	}
	if (!bRunning.load() || !Current.IsValid())
	{
		FMemory::Memzero(OutAudio, sizeof(float) * NumSamples);
		return NumSamples;
	}
	// Se la scena riparte mentre il blocco si calcola, lo si rifà dal punto nuovo: niente suono né orologio vecchi.
	for (int32 Attempt = 0; Attempt < 3; ++Attempt)
	{
		const FVoxSceneClock::FBlock Block = Clock.BeginBlock(Frames, FPlatformTime::Seconds());
		Current->Render(Block.First, Frames, OutAudio);
		if (Clock.EndBlock(Block, FPlatformTime::Seconds()))
		{
			break;
		}
	}
	float BlockPeak = 0.f;
	for (int32 Index = 0; Index < NumSamples; ++Index)
	{
		BlockPeak = FMath::Max(BlockPeak, FMath::Abs(OutAudio[Index]));
	}
	float Old = Peak.load();
	while (BlockPeak > Old && !Peak.compare_exchange_weak(Old, BlockPeak))
	{
	}
	return NumSamples;
}
