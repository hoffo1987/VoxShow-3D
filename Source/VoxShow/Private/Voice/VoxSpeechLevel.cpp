#include "Voice/VoxSpeechLevel.h"

#include "Sound/SoundEffectSource.h"

void FVoxSpeechMeter::Init(float SampleRate, int32 Channels)
{
	// Come FVoxMouthFollower::Envelope: il blocco si arrotonda ai campioni interi e conta tutti i canali.
	BlockSamples = FMath::Max(1, FMath::RoundToInt(SampleRate * BlockSeconds)) * FMath::Max(1, Channels);
	Filled = 0;
	Counted = 0;
	Sum = 0.0;
}

void FVoxSpeechMeter::Process(TConstArrayView<float> Samples, float StartGain, float EndGain, TFunctionRef<void(float)> OnBlock)
{
	const int32 Num = Samples.Num();
	if (Num <= 0)
	{
		return;
	}
	// Lo stesso guadagno di Audio::ArrayFade, campione per campione.
	const bool bRamp = !FMath::IsNearlyEqual(StartGain, EndGain);
	const float Delta = bRamp ? (EndGain - StartGain) / static_cast<float>(Num) : 0.f;
	for (int32 Index = 0; Index < Num; ++Index)
	{
		const float Gain = bRamp ? static_cast<float>(Index) * Delta + StartGain : StartGain;
		if (Gain >= MinGain)
		{
			const double Value = static_cast<double>(Samples[Index]) / Gain;
			Sum += Value * Value;
			++Counted;
		}
		if (++Filled >= BlockSamples)
		{
			if (Counted > 0)
			{
				OnBlock(static_cast<float>(FMath::Sqrt(Sum / Counted)));
			}
			Filled = 0;
			Counted = 0;
			Sum = 0.0;
		}
	}
}

static_assert(std::atomic<float>::is_always_lock_free && std::atomic<double>::is_always_lock_free
	&& std::atomic<uint64>::is_always_lock_free, "il thread dell'audio non deve mai aspettare");

void FVoxSpeechCell::Push(float Level, double Time)
{
	const float Clean = FMath::IsFinite(Level) ? FMath::Max(Level, 0.f) : 0.f;
	// Ogni scrittore prende il suo posto: due sorgenti della stessa voce non si pestano.
	const uint64 Index = Next.fetch_add(1, std::memory_order_relaxed);
	FSlot& Slot = Slots[Index % Capacity];
	// Prima si segna che il posto si sta scrivendo, poi i dati, poi il numero: chi legge a metà se ne accorge.
	Slot.Seq.store(0, std::memory_order_relaxed);
	std::atomic_thread_fence(std::memory_order_release);
	Slot.Level.store(Clean, std::memory_order_relaxed);
	Slot.Time.store(Time, std::memory_order_relaxed);
	Slot.Seq.store(Index + 1, std::memory_order_release);
}

bool FVoxSpeechCell::Take(double Now, float& OutLevel, double& OutTime)
{
	const uint64 End = Next.load(std::memory_order_acquire);
	// Quelli più indietro di Capacity sono già stati riscritti.
	uint64 Index = FMath::Max(Taken, End > Capacity ? End - Capacity : uint64(0));
	bool bFound = false;
	float Peak = 0.f;
	double Newest = 0.0;
	for (; Index < End; ++Index)
	{
		FSlot& Slot = Slots[Index % Capacity];
		const uint64 Seq = Slot.Seq.load(std::memory_order_acquire);
		if (Seq != Index + 1)
		{
			if (Seq < Index + 1)
			{
				// Il mixer lo sta ancora scrivendo: lui e quelli dopo si leggono la prossima volta.
				break;
			}
			// Già riscritto da uno più nuovo: era vecchio.
			continue;
		}
		const float Level = Slot.Level.load(std::memory_order_relaxed);
		const double Time = Slot.Time.load(std::memory_order_relaxed);
		std::atomic_thread_fence(std::memory_order_acquire);
		if (Slot.Seq.load(std::memory_order_relaxed) != Seq || Now - Time > FreshSeconds)
		{
			// Riscritto mentre lo leggevo, oppure scaduto: il gioco è rimasto fermo più di un decimo di secondo.
			continue;
		}
		Peak = bFound ? FMath::Max(Peak, Level) : Level;
		Newest = bFound ? FMath::Max(Newest, Time) : Time;
		bFound = true;
	}
	Taken = Index;
	if (bFound)
	{
		OutLevel = Peak;
		OutTime = Newest;
	}
	return bFound;
}

void FVoxSpeechLevel::Init(const FSoundEffectSourceInitData& InInitData)
{
	Meter.Init(InInitData.SampleRate, InInitData.NumSourceChannels);
	LastGain = -1.f;
}

void FVoxSpeechLevel::OnPresetChanged()
{
	GET_EFFECT_SETTINGS(VoxSpeechLevel);
	Cell = Settings.Cell;
}

void FVoxSpeechLevel::ProcessAudio(const FSoundEffectSourceInputData& InData, float* OutAudioBufferData)
{
	const float* Input = InData.InputSourceEffectBufferPtr;
	if (!Input || InData.NumSamples <= 0)
	{
		return;
	}
	FMemory::Memcpy(OutAudioBufferData, Input, sizeof(float) * InData.NumSamples);
	// Il mixer ha già messo il volume di chi ascolta: una rampa dal volume del buffer prima a quello di adesso.
	const float EndGain = InData.CurrentVolume;
	const float StartGain = LastGain < 0.f ? EndGain : LastGain;
	LastGain = EndGain;
	if (FVoxSpeechCell* Target = Cell.Get())
	{
		// I blocchi chiusi in questo buffer sono misurati adesso: è da qui che il gioco conta il decimo di secondo.
		const double Now = FPlatformTime::Seconds();
		Meter.Process(MakeArrayView(Input, InData.NumSamples), StartGain, EndGain, [Target, Now](float Level) { Target->Push(Level, Now); });
	}
}

USoundEffectSourcePresetChain* UVoxSpeechLevelPreset::MakeChain(UObject* Outer, const TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe>& Cell)
{
	UVoxSpeechLevelPreset* Meter = NewObject<UVoxSpeechLevelPreset>(Outer);
	Meter->Settings.Cell = Cell;
	Meter->Init();
	USoundEffectSourcePresetChain* Chain = NewObject<USoundEffectSourcePresetChain>(Outer);
	FSourceEffectChainEntry& Entry = Chain->Chain.AddDefaulted_GetRef();
	Entry.Preset = Meter;
	Entry.bBypass = false;
	// Il misuratore non ha coda: quando la voce finisce, finisce.
	Chain->bPlayEffectChainTails = false;
	return Chain;
}
