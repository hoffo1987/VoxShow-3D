#include "Scene/VoxSceneSound.h"

#include "AudioDevice.h"
#include "Misc/ScopeLock.h"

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

void UVoxSceneSound::StartAt(double FromScene)
{
	// Il ritardo: i buffer della scheda audio, più un blocco del sintetizzatore.
	Latency = 0.0;
	if (FAudioDevice* Device = GetAudioDevice())
	{
		const double DeviceRate = FMath::Max(1.f, Device->GetSampleRate());
		Latency = Device->GetBufferLength() * FMath::Max(1, Device->GetNumBuffers()) / DeviceRate;
	}
	Latency += FMath::Max(PreferredBufferLength, 256) / static_cast<double>(FVoxPcm::Rate);
	{
		FScopeLock Lock(&ClockLock);
		ClockBase = FromScene - Latency;
		ClockTime = FPlatformTime::Seconds();
		bClockStarted = false;
	}
	NextFrame.store(FMath::RoundToInt64(FromScene * FVoxPcm::Rate));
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
	FScopeLock Lock(&ClockLock);
	// Prima della prima lettura l'orologio è fermo al punto di partenza (meno il ritardo).
	return bClockStarted ? ClockBase + (FPlatformTime::Seconds() - ClockTime) : ClockBase;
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
	const int64 First = NextFrame.fetch_add(Frames);
	Current->Render(First, Frames, OutAudio);
	float BlockPeak = 0.f;
	for (int32 Index = 0; Index < NumSamples; ++Index)
	{
		BlockPeak = FMath::Max(BlockPeak, FMath::Abs(OutAudio[Index]));
	}
	float Old = Peak.load();
	while (BlockPeak > Old && !Peak.compare_exchange_weak(Old, BlockPeak))
	{
	}

	// Questo blocco si comincerà a sentire tra Latency secondi: a quel punto la scena sarà al fotogramma First.
	const double Now = FPlatformTime::Seconds();
	const double Heard = static_cast<double>(First) / FVoxPcm::Rate - Latency;
	FScopeLock Lock(&ClockLock);
	if (!bClockStarted)
	{
		bClockStarted = true;
		ClockBase = Heard;
		ClockTime = Now;
		return NumSamples;
	}
	const double Predicted = ClockBase + (Now - ClockTime);
	const double Error = Heard - Predicted;
	ClockTime = Now;
	// Le letture arrivano a scatti (due di fila, poi una pausa): si corregge piano; uno scarto grande si prende subito.
	ClockBase = FMath::Abs(Error) > 0.2 ? Heard : Predicted + Error * 0.05;
	return NumSamples;
}
