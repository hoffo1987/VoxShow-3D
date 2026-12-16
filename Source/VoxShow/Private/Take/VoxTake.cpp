#include "Take/VoxTake.h"

#include "Misc/FileHelper.h"
#include "Packs/VoxAudio.h"
#include "Scene/VoxScene.h"
#include "Take/VoxVoiceOnset.h"

namespace
{
	// Math.round di JavaScript: la metà va in su.
	int64 RoundUpHalf(double Value)
	{
		return FMath::FloorToInt64(Value + 0.5);
	}

	FVoxVoiceAnalysis AnalyzeTake(TConstArrayView<float> Pcm)
	{
		return FVoxVoiceAnalysis::Analyze(FVoxVoiceAnalysis::Resample(Pcm, FVoxTake::Rate));
	}

	void PutU32(TArray<uint8>& Out, uint32 Value)
	{
		for (int32 Shift = 0; Shift < 32; Shift += 8)
		{
			Out.Add(static_cast<uint8>((Value >> Shift) & 0xFF));
		}
	}

	void PutU16(TArray<uint8>& Out, uint16 Value)
	{
		Out.Add(static_cast<uint8>(Value & 0xFF));
		Out.Add(static_cast<uint8>(Value >> 8));
	}
}

FVoxTakeReference FVoxTake::Reference(TConstArrayView<float> Mono, int32 SampleRate)
{
	FVoxTakeReference Ref;
	if (Mono.Num() == 0 || SampleRate <= 0)
	{
		return Ref;
	}
	const FVoxVoiceAnalysis An = FVoxVoiceAnalysis::Analyze(FVoxVoiceAnalysis::Resample(Mono, SampleRate));
	Ref.bValid = true;
	Ref.Duration = An.Duration;
	// Mai oltre la fine meno un quarto di secondo: la linea deve stare dentro la clip.
	const double Limit = FMath::Max(0.0, An.Duration - 0.25);
	Ref.Attack = FMath::Min(Limit, An.VoiceStart(TNumericLimits<double>::Max(), true));
	Ref.Core = FMath::Min(Limit, An.VoiceStart());
	return Ref;
}

FVoxTakeReference FVoxTake::Reference(const FVoxPcm& Pcm)
{
	const int32 Frames = static_cast<int32>(Pcm.Frames());
	TArray<float> Mono;
	Mono.SetNumUninitialized(Frames);
	for (int32 Frame = 0; Frame < Frames; ++Frame)
	{
		float Sum = 0.f;
		for (int32 Channel = 0; Channel < FVoxPcm::Channels; ++Channel)
		{
			Sum += Pcm.Samples[Frame * FVoxPcm::Channels + Channel] / 32768.f;
		}
		Mono[Frame] = Sum / FVoxPcm::Channels;
	}
	return Reference(Mono, FVoxPcm::Rate);
}

double FVoxTake::RecordSeconds(const FVoxTakeReference& Ref, double PreRollSeconds)
{
	const double Line = Ref.bValid ? Ref.Duration + RecordTail : RecordWithoutReference;
	return FMath::Min(MaxSeconds, FMath::Max(0.0, PreRollSeconds) + Line);
}

bool FVoxTake::TrimSilence(TConstArrayView<float> Samples, int32 SampleRate, float Gate, int32& OutStart, int32& OutEnd)
{
	const int32 Win = FMath::Max<int32>(1, static_cast<int32>(RoundUpHalf(SampleRate * 0.01)));
	const int32 Windows = Samples.Num() / Win;
	if (Windows < 3)
	{
		return false;
	}
	float Peak = 0.f;
	for (const float Sample : Samples)
	{
		Peak = FMath::Max(Peak, FMath::Abs(Sample));
	}
	if (Peak < 0.004f)
	{
		return false;
	}
	TArray<float> Rms;
	Rms.SetNumUninitialized(Windows);
	double MaxRms = 0.0;
	for (int32 W = 0; W < Windows; ++W)
	{
		double Sum = 0.0;
		for (int32 I = W * Win; I < (W + 1) * Win; ++I)
		{
			Sum += static_cast<double>(Samples[I]) * Samples[I];
		}
		Rms[W] = static_cast<float>(FMath::Sqrt(Sum / Win));
		MaxRms = FMath::Max<double>(MaxRms, Rms[W]);
	}
	// Soglia relativa alla voce: con un microfono basso una soglia fissa tagliava le sillabe deboli.
	const double Threshold = FMath::Max3(FMath::Min<double>(Gate, MaxRms * 0.18), MaxRms * 0.06, 0.002);
	int32 First = INDEX_NONE;
	int32 Last = INDEX_NONE;
	for (int32 W = 0; W < Windows; ++W)
	{
		if (Rms[W] > Threshold)
		{
			First = First < 0 ? W : First;
			Last = W;
		}
	}
	if (First < 0)
	{
		return false;
	}
	OutStart = FMath::Max<int32>(0, First * Win - static_cast<int32>(RoundUpHalf(SampleRate * 0.06)));
	OutEnd = FMath::Min<int32>(Samples.Num(), (Last + 1) * Win + static_cast<int32>(RoundUpHalf(SampleRate * 0.15)));
	return true;
}

void FVoxTake::FadeEdge(TArrayView<float> Samples, int32 From, int32 Count, bool bIn)
{
	const int32 M = FMath::Min(Count, Samples.Num() - From);
	for (int32 I = 0; I < M; ++I)
	{
		const double G = 0.5 - 0.5 * FMath::Cos(UE_DOUBLE_PI * (I + 0.5) / M);
		const int32 At = bIn ? From + I : From + M - 1 - I;
		if (At >= 0 && At < Samples.Num())
		{
			Samples[At] = static_cast<float>(Samples[At] * G);
		}
	}
}

TArray<float> FVoxTake::ToRate(TConstArrayView<float> Samples, int32 FromRate, int32 InToRate)
{
	if (FromRate == InToRate || Samples.Num() == 0)
	{
		return TArray<float>(Samples.GetData(), Samples.Num());
	}
	if (FromRate > InToRate)
	{
		return FVoxVoiceAnalysis::Resample(Samples, FromRate, InToRate);
	}
	const int32 Count = FMath::Max<int32>(1, static_cast<int32>(FMath::CeilToInt64(static_cast<double>(Samples.Num()) * InToRate / FromRate)));
	const double Step = static_cast<double>(FromRate) / InToRate;
	TArray<float> Out;
	Out.SetNumUninitialized(Count);
	const int32 Last = Samples.Num() - 1;
	for (int32 I = 0; I < Count; ++I)
	{
		const double Pos = I * Step;
		const int32 A = FMath::Min(Last, FMath::FloorToInt32(Pos));
		const int32 B = FMath::Min(Last, A + 1);
		const double Frac = Pos - A;
		Out[I] = static_cast<float>(Samples[A] * (1.0 - Frac) + Samples[B] * Frac);
	}
	return Out;
}

FVoxTakeResult FVoxTake::Finish(FVoxTakeInput Input)
{
	FVoxTakeResult Result;
	TArray<float>& Raw = Input.Samples;
	const int32 InRate = Input.SampleRate;
	if (Raw.Num() == 0 || InRate <= 0)
	{
		Result.Error = TEXT("Nessun suono: controlla il microfono.");
		return Result;
	}
	// Il pre-roll fino a 0,35 s prima della battuta non entra nella take: lì ci sono il clic del tasto e i respiri.
	const int32 Quiet = static_cast<int32>(FMath::Clamp<int64>(RoundUpHalf((Input.PreRoll - QuietBefore + Input.Latency) * InRate), 0, Raw.Num()));
	FMemory::Memzero(Raw.GetData(), Quiet * sizeof(float));
	int32 Start = 0;
	int32 End = 0;
	if (!TrimSilence(Raw, InRate, Input.Gate, Start, End))
	{
		Result.Error = TEXT("Nessun suono: controlla il microfono.");
		return Result;
	}
	Result.TrimStart = static_cast<double>(Start) / InRate;
	TArray<float> Pcm = ToRate(TConstArrayView<float>(Raw).Slice(Start, End - Start), InRate, Rate);
	// I due tagli scendono a zero in 8 ms: la take non comincia e non finisce con uno scalino.
	const int32 Edge = static_cast<int32>(RoundUpHalf(0.008 * Rate));
	FadeEdge(Pcm, 0, Edge, true);
	FadeEdge(Pcm, FMath::Max(0, Pcm.Num() - Edge), Edge, false);
	// Leggera normalizzazione: il picco verso -1 dBFS, senza alzare più di 3 volte. L'attacco si misura su questa, come
	// in VoxShow 2D; il guadagno finale si rifà sotto, su quello che resta della take.
	float Peak = 0.f;
	for (const float Sample : Pcm)
	{
		Peak = FMath::Max(Peak, FMath::Abs(Sample));
	}
	const float Gain = Peak > 0.f ? FMath::Min(3.f, 0.89f / Peak) : 1.f;
	for (float& Sample : Pcm)
	{
		Sample *= Gain;
	}
	Result.RawPeak = Peak;
	Result.Gain = Gain;

	const double On = AnalyzeTake(Pcm).VoiceStart(MaxBack);
	Result.Onset = On;
	const FVoxTakeReference& Ref = Input.Reference;
	if (Ref.bValid)
	{
		// L'attacco della take va dove attacca l'originale (stesso rilevatore; la take torna indietro al massimo di
		// 0,8 s e mai oltre una pausa). Oltre 0,75 s di ritardo si corregge solo in parte: è un errore vero.
		const double At = Result.TrimStart + On - Input.PreRoll - Input.Latency;
		const double RefOn = FMath::Abs(At - Ref.Core) < FMath::Abs(At - Ref.Attack) ? Ref.Core : Ref.Attack;
		const double Lag = At - RefOn;
		const double Fix = FMath::Clamp(Lag, -MaxFix, MaxFix);
		// > 0: silenzio davanti; < 0: si taglia l'inizio, mai la voce.
		const double Shift = RefOn + (Lag - Fix) - On;
		int32 Move = static_cast<int32>(FMath::Min<int64>(RoundUpHalf(FMath::Abs(Shift) * Rate), MaxSeconds * 2 * Rate));
		if (Shift < 0.0)
		{
			Move = FMath::Min<int32>(Move, RoundUpHalf(On * Rate));
		}
		if (Move > 0)
		{
			if (Shift > 0.0)
			{
				Pcm.InsertZeroed(0, Move);
			}
			else
			{
				Pcm.RemoveAt(0, Move, EAllowShrinking::No);
				FadeEdge(Pcm, 0, static_cast<int32>(RoundUpHalf(0.004 * Rate)), true);
			}
		}
		// Mai oltre la fine dell'originale più un respiro: niente voce che sborda nella battuta dopo.
		const int32 MaxLen = static_cast<int32>(RoundUpHalf((Ref.Duration + FVoxScene::PlayTail) * Rate));
		if (Pcm.Num() > MaxLen)
		{
			Pcm.SetNum(MaxLen);
			const int32 Fade = FMath::Min<int32>(Pcm.Num(), static_cast<int32>(RoundUpHalf(0.06 * Rate)));
			for (int32 K = 0; K < Fade; ++K)
			{
				Pcm[Pcm.Num() - Fade + K] *= 1.f - static_cast<float>(K + 1) / Fade;
			}
		}
		Result.bAligned = true;
		Result.Lag = Lag;
		Result.Fix = Fix;
		Result.ReferenceOnset = RefOn;
	}
	// Il guadagno si conta sulla take che resta: un colpo forte nella coda tagliata non deve abbassare la voce. Il picco
	// grezzo (RawPeak, tutta la registrazione con la voce) resta per gli avvisi.
	float KeptPeak = 0.f;
	for (const float Sample : Pcm)
	{
		KeptPeak = FMath::Max(KeptPeak, FMath::Abs(Sample));
	}
	const float KeptRaw = KeptPeak / Gain;
	const float FinalGain = KeptRaw > 0.f ? FMath::Min(3.f, 0.89f / KeptRaw) : Gain;
	if (FinalGain != Gain)
	{
		const float Ratio = FinalGain / Gain;
		for (float& Sample : Pcm)
		{
			Sample *= Ratio;
		}
	}
	Result.Gain = FinalGain;
	if (Ref.bValid)
	{
		Result.Onset = Pcm.Num() > 0 ? AnalyzeTake(Pcm).VoiceStart(MaxBack) : 0.0;
	}
	if (Peak > 0.98f)
	{
		Result.Advice = TEXT("Troppo forte: abbassa il guadagno.");
	}
	else if (Peak < 0.07f)
	{
		Result.Advice = TEXT("Troppo basso: alza il guadagno.");
	}
	Result.Duration = static_cast<double>(Pcm.Num()) / Rate;
	Result.Pcm = MoveTemp(Pcm);
	Result.bOk = Result.Pcm.Num() > 0;
	if (!Result.bOk)
	{
		Result.Error = TEXT("Nessun suono: controlla il microfono.");
	}
	return Result;
}

bool FVoxTake::SaveWav(TConstArrayView<float> Pcm, const FString& File)
{
	return FFileHelper::SaveArrayToFile(EncodeWav(Pcm), *File);
}

TArray<uint8> FVoxTake::EncodeWav(TConstArrayView<float> Pcm)
{
	TArray<uint8> Out;
	const uint32 DataBytes = Pcm.Num() * sizeof(int16);
	Out.Reserve(44 + DataBytes);
	Out.Append(reinterpret_cast<const uint8*>("RIFF"), 4);
	PutU32(Out, 36 + DataBytes);
	Out.Append(reinterpret_cast<const uint8*>("WAVEfmt "), 8);
	PutU32(Out, 16);
	PutU16(Out, 1);
	PutU16(Out, 1);
	PutU32(Out, Rate);
	PutU32(Out, Rate * sizeof(int16));
	PutU16(Out, sizeof(int16));
	PutU16(Out, 16);
	Out.Append(reinterpret_cast<const uint8*>("data"), 4);
	PutU32(Out, DataBytes);
	for (const float Sample : Pcm)
	{
		const float S = FMath::Clamp(Sample, -1.f, 1.f);
		PutU16(Out, static_cast<uint16>(static_cast<int16>(S < 0.f ? S * 32768.f : S * 32767.f)));
	}
	return Out;
}

bool FVoxTake::CheckWav(TConstArrayView<uint8> Bytes, FString& OutWhy)
{
	auto U32 = [&Bytes](int64 At) -> uint32
	{
		return static_cast<uint32>(Bytes[At]) | static_cast<uint32>(Bytes[At + 1]) << 8 | static_cast<uint32>(Bytes[At + 2]) << 16
			| static_cast<uint32>(Bytes[At + 3]) << 24;
	};
	auto U16 = [&Bytes](int64 At) -> uint16
	{
		return static_cast<uint16>(Bytes[At] | Bytes[At + 1] << 8);
	};
	auto Is = [&Bytes](int64 At, const char* Tag)
	{
		return FMemory::Memcmp(Bytes.GetData() + At, Tag, 4) == 0;
	};
	const int64 Size = Bytes.Num();
	if (Size < 12 || !Is(0, "RIFF") || !Is(8, "WAVE"))
	{
		OutWhy = TEXT("non è un WAV");
		return false;
	}
	if (static_cast<int64>(U32(4)) + 8 != Size)
	{
		OutWhy = static_cast<int64>(U32(4)) + 8 > Size ? TEXT("troncato") : TEXT("misura sbagliata");
		return false;
	}
	int32 Channels = 0;
	int32 SampleRate = 0;
	int32 BlockAlign = 0;
	bool bFormat = false;
	for (int64 At = 12; At + 8 <= Size;)
	{
		const int64 ChunkSize = U32(At + 4);
		const int64 Body = At + 8;
		if (Body + ChunkSize > Size)
		{
			OutWhy = TEXT("troncato");
			return false;
		}
		if (Is(At, "fmt "))
		{
			if (ChunkSize < 16)
			{
				OutWhy = TEXT("formato illeggibile");
				return false;
			}
			const int32 Format = U16(Body);
			Channels = U16(Body + 2);
			SampleRate = static_cast<int32>(U32(Body + 4));
			const uint32 ByteRate = U32(Body + 8);
			BlockAlign = U16(Body + 12);
			const int32 Bits = U16(Body + 14);
			if (Format != 1 || Bits != 16 || Channels < 1 || Channels > 2 || SampleRate < 8000 || SampleRate > 192000
				|| BlockAlign != Channels * 2 || ByteRate != static_cast<uint32>(SampleRate * BlockAlign))
			{
				OutWhy = TEXT("non è PCM a 16 bit mono o stereo");
				return false;
			}
			bFormat = true;
		}
		else if (Is(At, "data"))
		{
			if (!bFormat)
			{
				OutWhy = TEXT("i campioni arrivano prima del formato");
				return false;
			}
			if (ChunkSize % BlockAlign != 0)
			{
				OutWhy = TEXT("troncato a metà di un campione");
				return false;
			}
			if (ChunkSize / BlockAlign < SampleRate / 100)
			{
				OutWhy = ChunkSize == 0 ? TEXT("vuoto") : TEXT("meno di 10 ms di suono");
				return false;
			}
			OutWhy.Reset();
			return true;
		}
		At = Body + ChunkSize + (ChunkSize & 1);
	}
	OutWhy = bFormat ? TEXT("senza campioni") : TEXT("senza formato");
	return false;
}
