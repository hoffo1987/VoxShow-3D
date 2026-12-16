#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"
#include "Packs/VoxAudio.h"
#include "Scene/VoxScene.h"
#include "Take/VoxTake.h"
#include "Take/VoxVoiceOnset.h"

// La take del compito 010: il rilevatore dell'attacco della voce portato da VoxShow 2D (deve dare gli stessi tempi) e
// la rifinitura della registrazione (pre-roll, silenzi, attacco sull'originale, durata, volume, WAV).

namespace
{
	// I segnali di test/onset-check.mjs di VoxShow 2D, campione per campione: lo stesso generatore di numeri a caso
	// (con gli arrotondamenti di JavaScript) e le stesse forme.
	class FOnsetSignals
	{
	public:
		enum class EKind { Voice, Tone, Noise };
		struct FPart
		{
			EKind Kind = EKind::Voice;
			double F0 = 0.0;
			double From = 0.0;
			double To = 0.0;
			double Db = 0.0;
			bool bSyllables = false;
		};

		TArray<float> Make(double Duration, const TArray<FPart>& Parts)
		{
			const int32 Rate = FVoxVoiceAnalysis::Rate;
			TArray<float> X;
			X.SetNumZeroed(static_cast<int32>(RoundJs(Duration * Rate)));
			for (float& Sample : X)
			{
				Sample = static_cast<float>(Random() * Gain(-70.0)); // fondo
			}
			for (const FPart& P : Parts)
			{
				const int32 A = static_cast<int32>(RoundJs(P.From * Rate));
				const int32 B = FMath::Min(X.Num(), static_cast<int32>(RoundJs(P.To * Rate)));
				double Lp = 0.0;
				for (int32 I = A; I < B; ++I)
				{
					const double T = static_cast<double>(I - A) / Rate;
					const double Ramp = FMath::Min3(1.0, T / 0.01, static_cast<double>(B - I) / Rate / 0.01);
					const double Syl = P.bSyllables ? 0.55 + 0.45 * FMath::Sin(2.0 * UE_DOUBLE_PI * 5.0 * T) : 1.0; // ~5 sillabe al secondo
					double V = 0.0;
					if (P.Kind == EKind::Voice)
					{
						V = FMath::Fmod(T * P.F0, 1.0) * 2.0 - 1.0; // vocale: dente di sega intonato
					}
					else if (P.Kind == EKind::Tone)
					{
						V = FMath::Sin(2.0 * UE_DOUBLE_PI * P.F0 * T);
					}
					else
					{
						Lp += 0.35 * (Random() - Lp); // grido o soffio: rumore senza intonazione
						V = Lp * 2.2;
					}
					X[I] = static_cast<float>(X[I] + V * Gain(P.Db) * Ramp * Syl);
				}
			}
			return X;
		}

		static FPart Voice(double F0, double From, double To, double Db) { return { EKind::Voice, F0, From, To, Db, false }; }
		static FPart Tone(double F0, double From, double To, double Db) { return { EKind::Tone, F0, From, To, Db, false }; }
		static FPart Noise(double From, double To, double Db, bool bSyllables = false) { return { EKind::Noise, 0.0, From, To, Db, bSyllables }; }

	private:
		static double RoundJs(double Value) { return FMath::FloorToDouble(Value + 0.5); }
		static double Gain(double Db) { return FMath::Pow(10.0, Db / 20.0); }

		// seed = (seed * 1103515245 + 12345) & 0x7fffffff, in double come JavaScript.
		double Random()
		{
			double Next = static_cast<double>(Seed) * 1103515245.0;
			Next = Next + 12345.0;
			Seed = static_cast<uint32>(static_cast<uint64>(FMath::Fmod(Next, 4294967296.0)) & 0x7fffffff);
			return static_cast<double>(Seed) / 2147483647.0 * 2.0 - 1.0;
		}

		uint32 Seed = 7;
	};

	// Una voce sintetica a qualunque frequenza per la rifinitura: dente di sega a 140 Hz con le sillabe, su un fondo.
	struct FLine
	{
		double From = 0.0;
		double To = 0.0;
		double Db = -6.0;
	};

	TArray<float> Recording(int32 Rate, double Duration, double FloorDb, const TArray<FLine>& Lines, double ClickAt = -1.0)
	{
		TArray<float> X;
		X.SetNumZeroed(FMath::RoundToInt32(Duration * Rate));
		FRandomStream Noise(11);
		const float Floor = FMath::Pow(10.f, static_cast<float>(FloorDb) / 20.f);
		for (float& Sample : X)
		{
			Sample = Noise.FRandRange(-1.f, 1.f) * Floor;
		}
		for (const FLine& Line : Lines)
		{
			const int32 A = FMath::RoundToInt32(Line.From * Rate);
			const int32 B = FMath::Min(X.Num(), FMath::RoundToInt32(Line.To * Rate));
			const double G = FMath::Pow(10.0, Line.Db / 20.0);
			for (int32 I = FMath::Max(0, A); I < B; ++I)
			{
				const double T = static_cast<double>(I - A) / Rate;
				const double Ramp = FMath::Min3(1.0, T / 0.01, static_cast<double>(B - I) / Rate / 0.01);
				const double Syl = 0.55 + 0.45 * FMath::Sin(2.0 * UE_DOUBLE_PI * 4.0 * T);
				X[I] += static_cast<float>((FMath::Fmod(T * 140.0, 1.0) * 2.0 - 1.0) * G * Ramp * Syl);
			}
		}
		if (ClickAt >= 0.0)
		{
			// Il clic del tasto: 5 ms forti.
			const int32 C = FMath::RoundToInt32(ClickAt * Rate);
			for (int32 I = 0; I < Rate / 200 && X.IsValidIndex(C + I); ++I)
			{
				X[C + I] += (I % 2 ? -0.6f : 0.6f);
			}
		}
		return X;
	}

	float PeakOf(TConstArrayView<float> Samples, int32 From, int32 To)
	{
		float Peak = 0.f;
		for (int32 I = FMath::Max(0, From); I < FMath::Min(Samples.Num(), To); ++I)
		{
			Peak = FMath::Max(Peak, FMath::Abs(Samples[I]));
		}
		return Peak;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxVoiceOnsetTest, "VoxShow.Take.Attacco",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxVoiceOnsetTest::RunTest(const FString& Parameters)
{
	using FS = FOnsetSignals;
	FS Signals;
	// Nell'ordine di onset-check.mjs: il generatore continua da un segnale all'altro.
	const TArray<float> Shout = Signals.Make(3.0, { FS::Noise(0.5, 1.0, -3.0, true), FS::Voice(160.0, 1.0, 2.2, -3.0) });
	const TArray<float> Breath = Signals.Make(2.5, { FS::Noise(0.2, 0.55, -14.0), FS::Voice(130.0, 0.7, 1.8, -2.0) });
	const TArray<float> Consonant = Signals.Make(2.5, { FS::Noise(0.93, 1.0, -24.0), FS::Voice(200.0, 1.0, 2.0, -2.0) });
	const TArray<float> Music = Signals.Make(3.0, { FS::Tone(220.0, 0.0, 3.0, -26.0), FS::Voice(150.0, 1.2, 2.5, -2.0) });
	const TArray<float> Pause = Signals.Make(3.0, { FS::Noise(0.4, 0.7, -4.0, true), FS::Voice(170.0, 1.0, 2.2, -2.0) });

	// Quello che dà analysis.js di VoxShow 2D (0.9.6) sugli stessi segnali: voiceStart, voiceOnset, fotogrammi, primo
	// fotogramma forte, picco del volume, fotogrammi intonati, intonazione tipica.
	struct FCase
	{
		const TCHAR* Name;
		const TArray<float>* Signal;
		double MaxBack;
		bool bPhrases;
		double Start;
		double Onset;
		int32 Frames;
		int32 On;
		double MaxEnv;
		int32 Voiced;
		double Median;
	};
	const double All = TNumericLimits<double>::Max();
	const FCase Cases[] = {
		{ TEXT("grido prima della vocale"), &Shout, All, true, 0.486, 0.906, 297, 48, 0.418716, 120, 159.98 },
		{ TEXT("take con respiro staccato"), &Breath, 0.8, false, 0.676, 0.686, 247, 18, 0.471650, 110, 130.07 },
		{ TEXT("consonante prima della vocale"), &Consonant, All, false, 0.916, 0.986, 247, 98, 0.461934, 100, 199.91 },
		{ TEXT("letto di musica sotto la voce"), &Music, All, true, 1.186, 1.186, 297, 118, 0.471491, 130, 149.98 },
		{ TEXT("frase prima di una pausa (originale)"), &Pause, All, true, 0.386, 0.986, 297, 38, 0.474499, 120, 170.20 },
		{ TEXT("frase prima di una pausa (take)"), &Pause, 0.8, false, 0.986, 0.986, 297, 38, 0.474499, 120, 170.20 },
	};
	for (const FCase& Case : Cases)
	{
		const FVoxVoiceAnalysis An = FVoxVoiceAnalysis::Analyze(*Case.Signal);
		int32 Voiced = 0;
		for (const float Hz : An.Pitch)
		{
			Voiced += Hz > 0.f ? 1 : 0;
		}
		const double Start = An.VoiceStart(Case.MaxBack, Case.bPhrases);
		const double Onset = An.VoiceOnset();
		AddInfo(FString::Printf(TEXT("%s: inizio %.3f s (2D %.3f), ancora %.3f s (2D %.3f), %d fotogrammi intonati (2D %d), %.2f Hz (2D %.2f)"),
			Case.Name, Start, Case.Start, Onset, Case.Onset, Voiced, Case.Voiced, An.Median, Case.Median));
		TestTrue(FString::Printf(TEXT("%s: inizio come in 2D"), Case.Name), FMath::Abs(Start - Case.Start) < 0.0005);
		TestTrue(FString::Printf(TEXT("%s: ancora come in 2D"), Case.Name), FMath::Abs(Onset - Case.Onset) < 0.0005);
		TestEqual(FString::Printf(TEXT("%s: fotogrammi"), Case.Name), An.Frames, Case.Frames);
		TestEqual(FString::Printf(TEXT("%s: primo fotogramma forte"), Case.Name), An.On, Case.On);
		TestTrue(FString::Printf(TEXT("%s: picco del volume"), Case.Name), FMath::Abs(An.MaxEnv - Case.MaxEnv) < 2e-6);
		TestEqual(FString::Printf(TEXT("%s: fotogrammi intonati"), Case.Name), Voiced, Case.Voiced);
		TestTrue(FString::Printf(TEXT("%s: intonazione tipica"), Case.Name), FMath::Abs(An.Median - Case.Median) < 0.006);
	}
	// Le attese di onset-check.mjs (con la loro tolleranza), che il 2D passa: le stesse qui.
	TestTrue(TEXT("il vecchio rilevatore arriva tardi sul grido"), FVoxVoiceAnalysis::Analyze(Shout).VoiceOnset() > 0.85);
	TestTrue(TEXT("un silenzio non si rompe"), FVoxVoiceAnalysis::Analyze(TArray<float>()).VoiceStart() >= 0.0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxTakeFinishTest, "VoxShow.Take.Rifinitura",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxTakeFinishTest::RunTest(const FString& Parameters)
{
	const int32 Rate = FVoxTake::Rate;
	// L'originale: 2 s, la voce da 0,30 a 1,60 s.
	const TArray<float> Original = Recording(Rate, 2.0, -70.0, { { 0.30, 1.60, -6.0 } });
	const FVoxTakeReference Ref = FVoxTake::Reference(Original, Rate);
	AddInfo(FString::Printf(TEXT("originale: %.2f s, attacco %.3f s, nucleo %.3f s"), Ref.Duration, Ref.Attack, Ref.Core));
	TestTrue(TEXT("originale letto"), Ref.bValid && FMath::IsNearlyEqual(Ref.Duration, 2.0, 0.001));
	TestTrue(TEXT("attacco dell'originale a 0,30 s"), FMath::Abs(Ref.Attack - 0.30) < 0.02 && FMath::Abs(Ref.Core - 0.30) < 0.02);
	TestTrue(TEXT("si registra pre-roll + originale + 0,5 s"), FMath::IsNearlyEqual(FVoxTake::RecordSeconds(Ref, 1.0), 3.5));
	TestTrue(TEXT("senza originale: 8 s dopo la battuta"), FMath::IsNearlyEqual(FVoxTake::RecordSeconds(FVoxTakeReference(), 1.0), 9.0));
	FVoxTakeReference Long = Ref;
	Long.Duration = 100.0;
	TestTrue(TEXT("mai più di un minuto"), FMath::IsNearlyEqual(FVoxTake::RecordSeconds(Long, 1.0), 60.0));

	// Chi doppia dice la battuta con un ritardo (o un anticipo); la registrazione comincia un secondo prima della battuta,
	// con il clic del tasto dentro.
	auto Take = [&Ref](int32 InRate, double Delay, double Db, bool bWithReference = true)
	{
		FVoxTakeInput Input;
		Input.Samples = Recording(InRate, 3.5, -60.0, { { 1.0 + 0.30 + Delay, 1.0 + 1.60 + Delay, Db } }, 0.15);
		Input.SampleRate = InRate;
		Input.PreRoll = 1.0;
		if (bWithReference)
		{
			Input.Reference = Ref;
		}
		return FVoxTake::Finish(MoveTemp(Input));
	};
	struct FCase
	{
		const TCHAR* Name;
		int32 Rate;
		double Delay;
		double WantFix;
	};
	const FCase Cases[] = {
		{ TEXT("in ritardo di 0,3 s"), Rate, 0.3, 0.3 },
		{ TEXT("in anticipo di 0,2 s"), Rate, -0.2, -0.2 },
		{ TEXT("in ritardo di 1 s"), Rate, 1.0, 0.75 },
		{ TEXT("a tempo, microfono a 44,1 kHz"), 44100, 0.0, 0.0 },
	};
	for (const FCase& Case : Cases)
	{
		const FVoxTakeResult Result = Take(Case.Rate, Case.Delay, -6.0);
		const double Wanted = Result.ReferenceOnset + (Result.Lag - Result.Fix);
		AddInfo(FString::Printf(TEXT("%s: ritardo %+.0f ms, spostata di %+.0f ms, attacco a %.3f s (deve stare a %.3f s), %.2f s, picco %.2f, alzata %.2f"),
			Case.Name, Result.Lag * 1000.0, Result.Fix * 1000.0, Result.Onset, Wanted, Result.Duration, Result.RawPeak, Result.Gain));
		if (!TestTrue(FString::Printf(TEXT("%s: take fatta"), Case.Name), Result.bOk && Result.bAligned))
		{
			continue;
		}
		TestTrue(FString::Printf(TEXT("%s: ritardo misurato"), Case.Name), FMath::Abs(Result.Lag - Case.Delay) < 0.02);
		TestTrue(FString::Printf(TEXT("%s: correzione"), Case.Name), FMath::Abs(Result.Fix - Case.WantFix) < 0.02);
		TestTrue(FString::Printf(TEXT("%s: attacco dove deve stare"), Case.Name), FMath::Abs(Result.Onset - Wanted) < 0.015);
		TestTrue(FString::Printf(TEXT("%s: sull'attacco dell'originale (più quello che non si corregge)"), Case.Name),
			FMath::Abs(Result.Onset - (Ref.Attack + Case.Delay - Case.WantFix)) < 0.025);
		TestTrue(FString::Printf(TEXT("%s: non supera l'originale più 0,25 s"), Case.Name), Result.Duration <= Ref.Duration + FVoxScene::PlayTail + 1e-6);
		TestTrue(FString::Printf(TEXT("%s: il clic del pre-roll non c'è"), Case.Name),
			PeakOf(Result.Pcm, 0, FMath::RoundToInt32((Result.Onset - 0.1) * Rate)) < 0.02f);
		TestTrue(FString::Printf(TEXT("%s: picco verso -1 dBFS"), Case.Name), FMath::Abs(PeakOf(Result.Pcm, 0, Result.Pcm.Num()) - 0.89f) < 0.01f);
		TestTrue(FString::Printf(TEXT("%s: nessun avviso"), Case.Name), Result.Advice.IsEmpty());
	}

	const FVoxTakeResult Quiet = Take(Rate, 0.0, -30.0);
	TestTrue(FString::Printf(TEXT("voce bassa: «%s», alzata %.2f volte"), *Quiet.Advice, Quiet.Gain),
		Quiet.bOk && Quiet.Advice.StartsWith(TEXT("Troppo basso")) && FMath::IsNearlyEqual(Quiet.Gain, 3.f));
	const FVoxTakeResult Loud = Take(Rate, 0.0, 0.0);
	TestTrue(FString::Printf(TEXT("voce che satura: «%s»"), *Loud.Advice), Loud.bOk && Loud.Advice.StartsWith(TEXT("Troppo forte")));
	// Un colpo forte dopo la fine dell'originale più 0,25 s: si taglia via, e non deve abbassare la voce che resta.
	{
		FVoxTakeInput Input;
		Input.Samples = Recording(Rate, 3.5, -60.0, { { 1.30, 2.60, -9.0 } }, 0.15);
		const int32 BangAt = FMath::RoundToInt32(3.30 * Rate);
		for (int32 I = 0; I < Rate / 100; ++I)
		{
			Input.Samples[BangAt + I] += (I % 2 ? -0.95f : 0.95f);
		}
		Input.SampleRate = Rate;
		Input.PreRoll = 1.0;
		Input.Reference = Ref;
		const FVoxTakeResult Bang = FVoxTake::Finish(MoveTemp(Input));
		const float Kept = PeakOf(Bang.Pcm, 0, Bang.Pcm.Num());
		AddInfo(FString::Printf(TEXT("colpo nella coda: picco grezzo %.2f, alzata %.2f, picco della take %.2f, %.2f s"), Bang.RawPeak, Bang.Gain, Kept, Bang.Duration));
		TestTrue(TEXT("colpo nella coda: il picco grezzo lo conta (per gli avvisi)"), Bang.RawPeak > 0.9f);
		TestTrue(TEXT("colpo nella coda: la voce che resta va verso -1 dBFS"), Bang.bOk && FMath::Abs(Kept - 0.89f) < 0.01f);
	}
	const FVoxTakeResult Free = Take(Rate, 0.3, -6.0, false);
	TestTrue(TEXT("senza originale: la take resta dov'è, tagliata 60 ms prima della voce"),
		Free.bOk && !Free.bAligned && FMath::Abs(Free.TrimStart - (1.0 + 0.30 + 0.3 - 0.06)) < 0.015);

	FVoxTakeInput Silence;
	Silence.Samples = Recording(Rate, 3.5, -60.0, {}, 0.15);
	Silence.SampleRate = Rate;
	Silence.Reference = Ref;
	const FVoxTakeResult None = FVoxTake::Finish(MoveTemp(Silence));
	TestTrue(FString::Printf(TEXT("silenzio (con il clic nel pre-roll): nessuna take, «%s»"), *None.Error), !None.bOk && None.Error.Contains(TEXT("microfono")));
	TestFalse(TEXT("registrazione vuota: nessuna take"), FVoxTake::Finish(FVoxTakeInput()).bOk);

	// Il WAV: mono, 16 bit, 48 kHz; la scena lo rilegge (anche senza ffmpeg) con lo stesso suono ai due canali.
	const FVoxTakeResult Good = Take(Rate, 0.3, -6.0);
	const FString Dir = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Automation"), TEXT("Take"));
	const FString Wav = FPaths::Combine(Dir, TEXT("b1.wav"));
	TestTrue(TEXT("WAV scritto"), FVoxTake::SaveWav(Good.Pcm, Wav));
	TestEqual(TEXT("WAV di 44 byte più 2 per campione"), IFileManager::Get().FileSize(*Wav), static_cast<int64>(44 + Good.Pcm.Num() * 2));
	FVoxPcm Read;
	FString Error;
	if (TestTrue(FString::Printf(TEXT("WAV riletto (%s)"), *Error), FVoxAudio::Load(Wav, Read, Error)))
	{
		TestEqual(TEXT("stessa durata"), static_cast<int32>(Read.Frames()), Good.Pcm.Num());
		bool bSame = true;
		for (int32 Frame = 0; Frame < Good.Pcm.Num(); ++Frame)
		{
			const int32 Want = FMath::Clamp(FMath::TruncToInt32(Good.Pcm[Frame] * (Good.Pcm[Frame] < 0.f ? 32768.f : 32767.f)), -32768, 32767);
			bSame &= Read.Samples[Frame * 2] == Want && Read.Samples[Frame * 2 + 1] == Want;
		}
		TestTrue(TEXT("stessi campioni, uguali nei due canali"), bSame);
	}
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxTakeWavCheckTest, "VoxShow.Take.ControlloWav",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxTakeWavCheckTest::RunTest(const FString& Parameters)
{
	// Quello che l'host guarda prima di tenere una take (compito 012): un WAV vero, con i campioni che dice.
	TArray<float> Pcm;
	Pcm.Init(0.1f, FVoxTake::Rate / 2);
	const TArray<uint8> Good = FVoxTake::EncodeWav(Pcm);
	FString Why;
	TestTrue(FString::Printf(TEXT("take vera («%s»)"), *Why), FVoxTake::CheckWav(Good, Why));
	auto SetU32 = [](TArray<uint8>& Bytes, int32 At, uint32 Value)
	{
		for (int32 I = 0; I < 4; ++I)
		{
			Bytes[At + I] = static_cast<uint8>(Value >> (8 * I));
		}
	};
	auto Bad = [this](const TCHAR* Name, const TArray<uint8>& Bytes, const TCHAR* Want)
	{
		FString Reason;
		const bool bOk = FVoxTake::CheckWav(Bytes, Reason);
		TestTrue(FString::Printf(TEXT("%s: rifiutato («%s»)"), Name, *Reason), !bOk && Reason.Contains(Want));
	};
	Bad(TEXT("vuoto (solo l'intestazione)"), FVoxTake::EncodeWav({}), TEXT("vuoto"));
	TArray<uint8> Cut = Good;
	Cut.SetNum(Good.Num() / 2);
	Bad(TEXT("troncato"), Cut, TEXT("troncato"));
	TArray<uint8> CutFixed = Cut;
	SetU32(CutFixed, 4, CutFixed.Num() - 8);
	Bad(TEXT("troncato con la misura del RIFF rifatta"), CutFixed, TEXT("troncato"));
	TArray<uint8> Odd = Good;
	Odd.SetNum(Good.Num() - 1);
	SetU32(Odd, 4, Odd.Num() - 8);
	SetU32(Odd, 40, Odd.Num() - 44);
	Bad(TEXT("mezzo campione"), Odd, TEXT("metà di un campione"));
	TArray<uint8> Float = Good;
	Float[20] = 3;
	Bad(TEXT("non PCM"), Float, TEXT("PCM"));
	TArray<uint8> Signatures;
	Signatures.SetNumZeroed(44);
	FMemory::Memcpy(Signatures.GetData(), "RIFF", 4);
	FMemory::Memcpy(Signatures.GetData() + 8, "WAVE", 4);
	SetU32(Signatures, 4, 36);
	Bad(TEXT("44 byte con le due firme"), Signatures, TEXT("senza formato"));
	TArray<uint8> Text;
	Text.Append(reinterpret_cast<const uint8*>("ciao, non sono un WAV"), 21);
	Bad(TEXT("testo"), Text, TEXT("non è un WAV"));
	TArray<float> Blip;
	Blip.Init(0.1f, 100);
	Bad(TEXT("2 ms"), FVoxTake::EncodeWav(Blip), TEXT("10 ms"));
	return true;
}
