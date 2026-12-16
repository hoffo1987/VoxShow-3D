#include "Voice/VoxSpeechLevel.h"

#include "Sound/SoundEffectSource.h"

namespace
{
	uint32 BitsOf(float Value)
	{
		uint32 Bits;
		FMemory::Memcpy(&Bits, &Value, sizeof(Bits));
		return Bits;
	}

	float FloatOf(uint32 Bits)
	{
		float Value;
		FMemory::Memcpy(&Value, &Bits, sizeof(Value));
		return Value;
	}
}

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

void FVoxSpeechCell::Push(float Level)
{
	const float Clean = FMath::IsFinite(Level) ? FMath::Max(Level, 0.f) : 0.f;
	uint64 Old = State.load(std::memory_order_relaxed);
	for (;;)
	{
		const uint32 Count = static_cast<uint32>(Old >> 32) + 1;
		const float Peak = FMath::Max(FloatOf(static_cast<uint32>(Old)), Clean);
		const uint64 New = (static_cast<uint64>(Count) << 32) | BitsOf(Peak);
		if (State.compare_exchange_weak(Old, New, std::memory_order_release, std::memory_order_relaxed))
		{
			return;
		}
	}
}

bool FVoxSpeechCell::Take(float& OutLevel)
{
	uint64 Old = State.load(std::memory_order_acquire);
	for (;;)
	{
		const uint32 Count = static_cast<uint32>(Old >> 32);
		if (Count == Taken)
		{
			return false;
		}
		// Il conto resta, il più forte torna a zero: il prossimo blocco riparte da sé.
		const uint64 New = static_cast<uint64>(Count) << 32;
		if (State.compare_exchange_weak(Old, New, std::memory_order_acq_rel, std::memory_order_acquire))
		{
			Taken = Count;
			OutLevel = FloatOf(static_cast<uint32>(Old));
			return true;
		}
	}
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
		Meter.Process(MakeArrayView(Input, InData.NumSamples), StartGain, EndGain, [Target](float Level) { Target->Push(Level); });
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
