#include "Async/Async.h"
#include "Misc/AutomationTest.h"
#include "Sound/SoundEffectPreset.h"
#include "Sound/SoundEffectSource.h"
#include "Voice/VoxSpeechLevel.h"
#include <atomic>
#include <limits>

// Il livello della voce per la bocca degli altri giocatori (compito 032): la misura a blocchi di 10 ms prima del
// volume, il passaggio dal mixer al gioco, le sillabe, l'effetto nella catena della voce.

namespace
{
	constexpr int32 Rate = 48000;
	constexpr int32 Buffer = 1024;

	/** Un buffer del mixer: il guadagno va in linea retta da Start a End (Audio::ArrayFade). */
	struct FPiece
	{
		float Start = 1.f;
		float End = 1.f;
	};

	float GainAt(const FPiece& Piece, int32 Index, int32 Num)
	{
		return FMath::IsNearlyEqual(Piece.Start, Piece.End) ? Piece.Start
			: static_cast<float>(Index) * ((Piece.End - Piece.Start) / static_cast<float>(Num)) + Piece.Start;
	}

	TArray<float> Sine(int32 Frames, int32 Channels, float Amplitude, float Hz)
	{
		TArray<float> Out;
		for (int32 Frame = 0; Frame < Frames; ++Frame)
		{
			for (int32 Channel = 0; Channel < Channels; ++Channel)
			{
				// Ogni canale un po' diverso: il blocco li conta tutti.
				Out.Add(Amplitude * (1.f - 0.3f * Channel) * FMath::Sin(2.f * PI * Hz * Frame / Rate + Channel));
			}
		}
		return Out;
	}

	/**
	 * Passa Signal al misuratore come farebbe il mixer: a buffer di Buffer fotogrammi, ognuno col suo guadagno già
	 * applicato. Dà i blocchi misurati e, in Expected, quelli giusti: il valore efficace dei campioni originali che si
	 * sentono (guadagno almeno MinGain).
	 */
	TArray<float> Run(const TArray<float>& Signal, int32 Channels, const TArray<FPiece>& Pieces, TArray<float>& Expected)
	{
		FVoxSpeechMeter Meter;
		Meter.Init(Rate, Channels);
		TArray<float> Got;
		TArray<float> Gains;
		const int32 Step = Buffer * Channels;
		for (int32 First = 0, Piece = 0; First < Signal.Num(); First += Step, ++Piece)
		{
			const int32 Num = FMath::Min(Step, Signal.Num() - First);
			const FPiece Gain = Pieces[FMath::Min(Piece, Pieces.Num() - 1)];
			TArray<float> Mixed;
			for (int32 Index = 0; Index < Num; ++Index)
			{
				const float G = GainAt(Gain, Index, Num);
				Gains.Add(G);
				Mixed.Add(Signal[First + Index] * G);
			}
			Meter.Process(Mixed, Gain.Start, Gain.End, [&Got](float Level) { Got.Add(Level); });
		}
		const int32 Block = Meter.GetBlockSamples();
		for (int32 First = 0; First + Block <= Signal.Num(); First += Block)
		{
			double Sum = 0.0;
			int32 Count = 0;
			for (int32 Index = First; Index < First + Block; ++Index)
			{
				if (Gains[Index] >= FVoxSpeechMeter::MinGain)
				{
					Sum += FMath::Square(static_cast<double>(Signal[Index]));
					++Count;
				}
			}
			if (Count > 0)
			{
				Expected.Add(static_cast<float>(FMath::Sqrt(Sum / Count)));
			}
		}
		return Got;
	}

	bool SameLevels(FAutomationTestBase& Test, const FString& What, const TArray<float>& Got, const TArray<float>& Expected)
	{
		if (!Test.TestEqual(What + TEXT(": quanti blocchi"), Got.Num(), Expected.Num()))
		{
			return false;
		}
		float Worst = 0.f;
		for (int32 Index = 0; Index < Got.Num(); ++Index)
		{
			Worst = FMath::Max(Worst, FMath::Abs(Got[Index] - Expected[Index]) / FMath::Max(Expected[Index], 1e-6f));
		}
		return Test.TestTrue(FString::Printf(TEXT("%s: scarto massimo %.2g (al massimo 1e-4)"), *What, Worst), Worst <= 1e-4f);
	}

	double Db(float Level)
	{
		return 20.0 * FMath::LogX(10.0, FMath::Max(static_cast<double>(Level), 1e-9));
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSpeechMeterTest, "VoxShow.Voce.Livello.Misura",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSpeechMeterTest::RunTest(const FString& Parameters)
{
	// Blocchi come FVoxMouthTrack: 10 ms, tutti i canali.
	FVoxSpeechMeter Meter;
	Meter.Init(Rate, 1);
	TestEqual(TEXT("un blocco mono a 48 kHz"), Meter.GetBlockSamples(), 480);
	Meter.Init(24000, 2);
	TestEqual(TEXT("un blocco stereo a 24 kHz"), Meter.GetBlockSamples(), 480);

	// Volume fermo, che cambia da un buffer all'altro, e in rampa dentro i buffer, fino a -34 dB: si legge sempre il
	// segnale di prima. I blocchi da 480 vanno a cavallo dei buffer da 1024.
	const TArray<FPiece> Moving = { {1.f, 1.f}, {1.f, .5f}, {.5f, .5f}, {.5f, .02f}, {.02f, .02f}, {.02f, .3f}, {.3f, 1.f} };
	{
		TArray<float> Expected;
		const TArray<float> Got = Run(Sine(Rate / 2, 1, .5f, 440.f), 1, Moving, Expected);
		SameLevels(*this, TEXT("mono, volume che cambia"), Got, Expected);
		TestTrue(TEXT("il valore efficace di un seno a 0,5 è circa 0,354"), Got.Num() > 0 && FMath::IsNearlyEqual(Got[0], .5f / UE_SQRT_2, .01f));
	}
	{
		TArray<float> Expected;
		const TArray<float> Got = Run(Sine(Rate / 2, 2, .5f, 300.f), 2, Moving, Expected);
		SameLevels(*this, TEXT("stereo, volume che cambia"), Got, Expected);
	}

	// Volume a zero: i blocchi tutti muti non danno niente, quelli a metà si misurano su quello che si sente.
	{
		const TArray<FPiece> Gap = { {1.f, 1.f}, {0.f, 0.f}, {0.f, 0.f}, {1.f, 1.f} };
		TArray<float> Expected;
		const TArray<float> Got = Run(Sine(4 * Buffer, 1, .25f, 200.f), 1, Gap, Expected);
		TestEqual(TEXT("8 blocchi, 3 tutti muti"), Expected.Num(), 5);
		SameLevels(*this, TEXT("con il volume a zero"), Got, Expected);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSpeechCellTest, "VoxShow.Voce.Livello.Passaggio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSpeechCellTest::RunTest(const FString& Parameters)
{
	constexpr double Fresh = FVoxSpeechCell::FreshSeconds;

	// Di tutti i giorni: il gioco legge a ogni fotogramma, i blocchi arrivano a 10 ms l'uno dall'altro.
	{
		FVoxSpeechCell Cell;
		float Level = -1.f;
		double Time = -1.0;
		TestFalse(TEXT("all'inizio non c'è niente"), Cell.Take(0.0, Level, Time));
		Cell.Push(.1f, 1.00);
		Cell.Push(.4f, 1.01);
		Cell.Push(.2f, 1.02);
		TestTrue(TEXT("tre blocchi: si legge"), Cell.Take(1.03, Level, Time));
		TestEqual(TEXT("il più forte dei tre"), Level, .4f);
		TestEqual(TEXT("e quando è stato misurato il più recente"), Time, 1.02);
		TestFalse(TEXT("letto una volta, non c'è altro"), Cell.Take(1.04, Level, Time));
		Cell.Push(.05f, 1.05);
		TestTrue(TEXT("un blocco nuovo"), Cell.Take(1.06, Level, Time));
		TestEqual(TEXT("il più forte riparte da zero dopo la lettura"), Level, .05f);
		Cell.Push(0.f, 1.07);
		TestTrue(TEXT("anche il silenzio è un blocco"), Cell.Take(1.08, Level, Time) && Level == 0.f);
		Cell.Push(-1.f, 1.09);
		Cell.Push(std::numeric_limits<float>::quiet_NaN(), 1.09);
		TestTrue(TEXT("valori senza senso valgono zero"), Cell.Take(1.10, Level, Time) && Level == 0.f);
	}

	// La revisione di Astra della #31: il gioco resta fermo per un po' (si blocca, nessuno ascolta, spettatore).
	{
		FVoxSpeechCell Cell;
		float Level = -1.f;
		double Time = -1.0;
		// Un blocco solo e poi più niente: la voce è finita. Letto 200 ms dopo, non deve riaprire la bocca.
		Cell.Push(.8f, 2.0);
		TestFalse(TEXT("letto 200 ms dopo la misura, un blocco è scaduto"), Cell.Take(2.2, Level, Time));
		TestFalse(TEXT("e non torna buono alla lettura dopo"), Cell.Take(2.21, Level, Time));
		// Appena prima del decimo di secondo vale ancora, appena dopo no.
		Cell.Push(.3f, 3.0);
		TestTrue(TEXT("letto 99 ms dopo la misura, vale ancora"), Cell.Take(3.0 + Fresh - .001, Level, Time) && Level == .3f);
		Cell.Push(.3f, 4.0);
		TestFalse(TEXT("letto 101 ms dopo, no"), Cell.Take(4.0 + Fresh + .001, Level, Time));
	}
	{
		// Un picco, poi la voce va avanti più piano mentre il gioco è fermo per 200 ms: alla ripresa conta solo
		// l'ultimo decimo di secondo, e il picco di prima non copre la voce di adesso.
		FVoxSpeechCell Cell;
		float Level = -1.f;
		double Time = -1.0;
		Cell.Push(.9f, 5.0);
		auto Fading = [](int32 Index) { return static_cast<float>(.2 - .005 * Index); };
		for (int32 Index = 1; Index <= 20; ++Index)
		{
			Cell.Push(Fading(Index), 5.0 + .01 * Index);
		}
		// Letto a 5,205: valgono i blocchi da 5,11 in poi, e il più forte di questi è il primo.
		TestTrue(TEXT("dopo 200 ms fermo il gioco legge la voce di adesso"), Cell.Take(5.205, Level, Time));
		TestEqual(TEXT("il picco di prima della pausa è scaduto"), Level, Fading(11));
		TestEqual(TEXT("il momento è quello dell'ultimo blocco"), Time, 5.2, 1e-9);
	}
	{
		// Un picco, 150 ms senza blocchi, poi un blocco debole: il picco non lo copre.
		FVoxSpeechCell Cell;
		float Level = -1.f;
		double Time = -1.0;
		Cell.Push(.9f, 6.0);
		Cell.Push(.05f, 6.15);
		TestTrue(TEXT("dopo un buco nella voce si legge il blocco nuovo"), Cell.Take(6.16, Level, Time));
		TestEqual(TEXT("non il picco di prima del buco"), Level, .05f);
	}
	{
		// Un secondo intero senza leggere (100 blocchi, più di quelli tenuti): i più vecchi si riscrivono e si legge
		// il più forte dell'ultimo decimo di secondo.
		FVoxSpeechCell Cell;
		float Level = -1.f;
		double Time = -1.0;
		for (int32 Index = 0; Index < 100; ++Index)
		{
			Cell.Push(Index == 10 ? 1.f : (Index == 95 ? .7f : .2f), 7.0 + .01 * Index);
		}
		TestTrue(TEXT("dopo un secondo senza leggere"), Cell.Take(7.995, Level, Time));
		TestEqual(TEXT("il più forte dell'ultimo decimo di secondo, non quello di prima"), Level, .7f);
		TestFalse(TEXT("e poi non c'è altro"), Cell.Take(8.0, Level, Time));
	}

	// Il mixer scrive da due thread (due sorgenti della stessa voce, fatte in parallelo) mentre il gioco legge: solo
	// valori scritti dal mixer, e il blocco forte alla fine di ogni gruppo lo vede almeno una lettura.
	constexpr int32 Batches = 2000;
	constexpr int32 PerBatch = 50;
	constexpr int32 Mixers = 2;
	FVoxSpeechCell Shared;
	std::atomic<int32> Done{0};
	TArray<TFuture<void>> Threads;
	for (int32 Writer = 0; Writer < Mixers; ++Writer)
	{
		Threads.Add(Async(EAsyncExecution::Thread, [&Shared, &Done]()
		{
			for (int32 Batch = 0; Batch < Batches; ++Batch)
			{
				for (int32 Index = 0; Index < PerBatch; ++Index)
				{
					// In ogni gruppo un solo blocco a 1, l'ultimo; gli altri sotto 0,5. Tutti appena misurati.
					Shared.Push(Index == PerBatch - 1 ? 1.f : .5f * Index / PerBatch, 0.0);
				}
			}
			++Done;
		}));
	}
	int32 Ones = 0;
	int32 Reads = 0;
	float Highest = 0.f;
	bool bClean = true;
	for (;;)
	{
		const bool bFinished = Done.load() == Mixers;
		float Read = 0.f;
		double Measured = 0.0;
		while (Shared.Take(0.0, Read, Measured))
		{
			++Reads;
			Ones += Read == 1.f ? 1 : 0;
			Highest = FMath::Max(Highest, Read);
			bClean &= Measured == 0.0 && (Read == 1.f || (Read >= 0.f && Read < .5f));
		}
		if (bFinished)
		{
			break;
		}
		FPlatformProcess::Yield();
	}
	for (TFuture<void>& Thread : Threads)
	{
		Thread.Wait();
	}
	TestTrue(FString::Printf(TEXT("letture fatte durante la scrittura (%d)"), Reads), Reads > 0);
	TestTrue(TEXT("solo valori scritti dal mixer"), bClean && Highest == 1.f);
	TestTrue(FString::Printf(TEXT("i blocchi forti si vedono (%d letture con 1, al massimo %d)"), Ones, Mixers * Batches),
		Ones > 0 && Ones <= Mixers * Batches);
	float Rest = 0.f;
	double RestTime = 0.0;
	TestFalse(TEXT("finito di scrivere, non resta niente"), Shared.Take(0.0, Rest, RestTime));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSpeechSyllablesTest, "VoxShow.Voce.Livello.Sillabe",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSpeechSyllablesTest::RunTest(const FString& Parameters)
{
	// Una voce a 4 sillabe al secondo: 150 ms di sillaba (una campana), 100 ms tra una e l'altra al 5%. Il livello
	// deve chiudersi tra le sillabe, non restare aperto come l'inviluppo del microfono di chi parla (1,1 s per
	// chiudersi). Lo stesso a volume pieno e a -34 dB.
	constexpr double Period = .25;
	constexpr double Syllable = .15;
	constexpr double Floor = .05;
	TArray<float> Signal;
	double Phase = 0.0;
	for (int32 Index = 0; Index < Rate * 2; ++Index)
	{
		const double T = static_cast<double>(Index) / Rate;
		const double InPeriod = FMath::Fmod(T, Period);
		const double Bell = InPeriod < Syllable ? FMath::Square(FMath::Sin(PI * InPeriod / Syllable)) : 0.0;
		Phase = FMath::Fmod(Phase + 140.0 / Rate, 1.0);
		Signal.Add(static_cast<float>(.3 * FMath::Max(Bell, Floor) * (2.0 * Phase - 1.0)));
	}
	for (const float Gain : { 1.f, .02f })
	{
		TArray<float> Expected;
		const TArray<float> Got = Run(Signal, 1, { {Gain, Gain} }, Expected);
		SameLevels(*this, FString::Printf(TEXT("sillabe a volume %.2f"), Gain), Got, Expected);
		const int32 PerPeriod = FMath::RoundToInt(Period / FVoxSpeechMeter::BlockSeconds);
		double WorstDrop = 1000.0;
		for (int32 First = 0; First + PerPeriod <= Got.Num(); First += PerPeriod)
		{
			float Peak = 0.f;
			float Gap = 0.f;
			for (int32 Index = 0; Index < PerPeriod; ++Index)
			{
				const double BlockStart = Index * FVoxSpeechMeter::BlockSeconds;
				if (BlockStart < Syllable)
				{
					Peak = FMath::Max(Peak, Got[First + Index]);
				}
				else if (BlockStart >= Syllable + .03)
				{
					Gap = FMath::Max(Gap, Got[First + Index]);
				}
			}
			WorstDrop = FMath::Min(WorstDrop, Db(Peak) - Db(Gap));
		}
		TestTrue(FString::Printf(TEXT("a volume %.2f, 30 ms dopo la sillaba il livello è sceso di almeno %.1f dB (serve almeno 15)"), Gain, WorstDrop),
			WorstDrop >= 15.0);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSpeechEffectTest, "VoxShow.Voce.Livello.Effetto",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSpeechEffectTest::RunTest(const FString& Parameters)
{
	// La strada vera: la catena dal preset, l'effetto creato dal preset come fa il mixer, i buffer con il volume del
	// mixer (CurrentVolume) che la rampa porta da un buffer all'altro.
	TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe> Cell = MakeShared<FVoxSpeechCell, ESPMode::ThreadSafe>();
	USoundEffectSourcePresetChain* Chain = UVoxSpeechLevelPreset::MakeChain(GetTransientPackage(), Cell);
	if (!TestTrue(TEXT("una catena con un misuratore"), Chain && Chain->Chain.Num() == 1 && Chain->Chain[0].Preset != nullptr))
	{
		return false;
	}
	UVoxSpeechLevelPreset* Meter = Cast<UVoxSpeechLevelPreset>(Chain->Chain[0].Preset);
	TestTrue(TEXT("il preset scrive nella cella giusta"), Meter && Meter->GetSettings().Cell == Cell);
	TestFalse(TEXT("il misuratore non è saltato"), Chain->Chain[0].bBypass);

	FSoundEffectSourceInitData Init;
	Init.SampleRate = Rate;
	Init.NumSourceChannels = 1;
	TSharedPtr<FSoundEffectSource, ESPMode::ThreadSafe> Effect = USoundEffectPreset::CreateInstance<FSoundEffectSourceInitData, FSoundEffectSource>(Init, *Meter);
	Effect->SetEnabled(true);
	Effect->Update();

	// 300 Hz: tre giri esatti in un blocco da 10 ms, quindi ogni blocco vale proprio 0,4/√2.
	const TArray<float> Signal = Sine(8 * Buffer, 1, .4f, 300.f);
	const TArray<float> Volumes = { .8f, .8f, .1f, .1f, .5f, .5f, .5f, .5f };
	TArray<float> Gains;
	float Previous = Volumes[0];
	bool bPassThrough = true;
	float Read = 0.f;
	double Measured = 0.0;
	TArray<float> Reads;
	for (int32 Piece = 0; Piece < Volumes.Num(); ++Piece)
	{
		TArray<float> In;
		const FPiece Gain{ Previous, Volumes[Piece] };
		for (int32 Index = 0; Index < Buffer; ++Index)
		{
			In.Add(Signal[Piece * Buffer + Index] * GainAt(Gain, Index, Buffer));
		}
		TArray<float> Out;
		Out.SetNumZeroed(Buffer);
		FSoundEffectSourceInputData Data;
		Data.CurrentVolume = Volumes[Piece];
		Data.InputSourceEffectBufferPtr = In.GetData();
		Data.NumSamples = Buffer;
		Effect->ProcessAudio(Data, Out.GetData());
		bPassThrough &= Out == In;
		Previous = Volumes[Piece];
		// L'effetto segna i blocchi con l'orologio di adesso: letti subito, valgono.
		if (Cell->Take(FPlatformTime::Seconds(), Read, Measured))
		{
			Reads.Add(Read);
		}
	}
	TestTrue(TEXT("il suono passa com'è"), bPassThrough);
	TestEqual(TEXT("una lettura per buffer (due blocchi da 10 ms in ogni buffer da 21 ms)"), Reads.Num(), Volumes.Num());
	float Worst = 0.f;
	for (const float Level : Reads)
	{
		Worst = FMath::Max(Worst, FMath::Abs(Level - .4f / UE_SQRT_2));
	}
	TestTrue(FString::Printf(TEXT("ogni lettura è il seno prima del volume, 0,283 (scarto massimo %.5f)"), Worst), Worst <= 1e-3f);
	USoundEffectPreset::UnregisterInstance(Effect);
	return true;
}
