#include "Hash/Blake3.h"
#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Net/VoxLine.h"
#include "Net/VoxPieces.h"

// Compito 014: i pezzi per i file grandi della scena (una copia sola per tutti gli ospiti, anche mappata dal disco) e
// la velocità che si adatta alla linea (FVoxLineRate), provata su una linea finta che fa coda.

namespace VoxLineTests
{
	TArray<uint8> MakeBytes(int32 Count, uint32 Seed)
	{
		TArray<uint8> Out;
		Out.SetNumUninitialized(Count);
		for (int32 I = 0; I < Count; ++I)
		{
			Seed = Seed * 1103515245u + 12345u;
			Out[I] = static_cast<uint8>(Seed >> 16);
		}
		return Out;
	}

	FString HashOf(TConstArrayView<uint8> Bytes)
	{
		return LexToString(FBlake3::HashBuffer(Bytes.GetData(), Bytes.Num())).Left(40);
	}

	/** Un ospite finto che riceve file di ogni misura. */
	struct FGuest
	{
		FVoxPieceInbox Inbox;
		TArray<TArray<uint8>> Got;

		FGuest()
		{
			Inbox.MinBytes = 1;
			Inbox.MaxBytes = 1024ll * 1024 * 1024;
			Inbox.Accept = [this](const FString&, const FString&, TArray<uint8>&& Bytes, const FString&)
			{
				FVoxPieceAccepted Result;
				Result.bOk = true;
				Result.Hash = HashOf(Bytes);
				Result.Size = Bytes.Num();
				Got.Add(MoveTemp(Bytes));
				return Result;
			};
		}
	};

	/** Manda tutto con le risposte subito, a pezzi da MaxBytes; Ptrs raccoglie dove stavano i byte di ogni pezzo. */
	void Run(FVoxPieceSender& Sender, FGuest& Guest, double& Now, int32 MaxBytes, TSet<const uint8*>* Ptrs = nullptr)
	{
		for (int32 Step = 0; Step < 1000000 && Sender.IsSending(); ++Step)
		{
			FVoxPieceSender::FOut Piece;
			while (Sender.Next(Now, MaxBytes, Piece))
			{
				const TConstArrayView<uint8> Data = Sender.Slice(Piece);
				if (Ptrs && Data.Num() > 0)
				{
					Ptrs->Add(Data.GetData());
				}
				FVoxPieceIn In;
				In.Player = TEXT("host");
				In.Upload = Sender.GetUpload();
				In.Name = Sender.GetName();
				In.Size = Sender.GetSize();
				In.Offset = Piece.Offset;
				In.Data = Data;
				Sender.OnReply(Piece.Seq, Guest.Inbox.Receive(In, Now), Now);
			}
			Now += 0.01;
		}
	}

	/**
	 * Una linea con una strozzatura: Capacity byte al secondo, Base secondi di ritardo, e una coda che cresce quando si
	 * manda più di quanto passa (il modem di casa, o la connessione di Steam a 256 KB/s).
	 */
	struct FBottleneck
	{
		double Capacity = 0.0;
		double Base = 0.0;
		double Queue = 0.0;
		double Last = 0.0;

		/** Manda Bytes all'istante T: quanto ci mette la conferma. */
		double Send(double T, double Bytes)
		{
			Queue = FMath::Max(0.0, Queue - Capacity * (T - Last));
			Last = T;
			Queue += Bytes;
			return Base + Queue / Capacity;
		}
	};

	struct FRun
	{
		/** Byte al secondo arrivati negli ultimi Tail secondi. */
		double Throughput = 0.0;
		/** La coda (ritardo in più) media e massima negli ultimi Tail secondi. */
		double MeanQueue = 0.0;
		double MaxQueue = 0.0;
		double FinalRate = 0.0;
		/** Quando la velocità ha passato per la prima volta il 90% del tetto (-1 mai). */
		double ReachedMax = -1.0;
		int32 Downs = 0;
	};

	/**
	 * Chi manda ha sempre dati: ogni 10 ms legge le conferme arrivate e manda quello che il secchio permette, a pezzi
	 * come FVoxLine.
	 */
	FRun Simulate(double Capacity, double Base, double Seconds, double Tail, double Max)
	{
		FVoxLineRate Rate;
		Rate.SetMax(Max);
		FBottleneck Line{ Capacity, Base };
		struct FReply { double At; double Delay; };
		TArray<FReply> Replies;
		double Budget = 0.0;
		double Sent = 0.0;
		double QueueSum = 0.0;
		int32 QueueCount = 0;
		FRun Out;
		const double Dt = 0.01;
		for (double T = 0.0; T < Seconds; T += Dt)
		{
			for (int32 Index = 0; Index < Replies.Num();)
			{
				if (Replies[Index].At <= T)
				{
					Rate.OnDelay(Replies[Index].Delay, Replies[Index].At);
					Replies.RemoveAtSwap(Index);
					continue;
				}
				++Index;
			}
			Budget = FMath::Min(Budget + Rate.Get() * Dt, FVoxLine::BudgetFor(Rate.Get()));
			Rate.MarkLimited();
			const double Piece = FVoxLine::PieceFor(Rate.Get());
			while (Budget >= Piece)
			{
				const double Bytes = Piece;
				Budget -= Bytes;
				const double Delay = Line.Send(T, Bytes);
				Replies.Add({ T + Delay, Delay });
				if (T >= Seconds - Tail)
				{
					Sent += Bytes;
					const double Queue = Delay - Base;
					QueueSum += Queue;
					++QueueCount;
					Out.MaxQueue = FMath::Max(Out.MaxQueue, Queue);
				}
			}
			if (Out.ReachedMax < 0.0 && Rate.Get() >= Max * 0.9)
			{
				Out.ReachedMax = T;
			}
		}
		Out.Throughput = Sent / Tail;
		Out.MeanQueue = QueueCount > 0 ? QueueSum / QueueCount : 0.0;
		Out.FinalRate = Rate.Get();
		Out.Downs = Rate.GetDowns();
		return Out;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPieceBigFilesTest, "VoxShow.Rete.Pezzi.FileGrandi",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPieceBigFilesTest::RunTest(const FString& Parameters)
{
	using namespace VoxLineTests;
	{
		// Un video da 40 MB a due ospiti: le due copie arrivano identiche e i byte mandati stanno in un posto solo.
		const TArray<uint8> Video = MakeBytes(40 * 1024 * 1024 + 123, 11);
		const FString Hash = HashOf(Video);
		const FVoxPieceBytesRef Shared = FVoxPieceBytes::Own(Video);
		FGuest A;
		FGuest B;
		double Now = 0.0;
		FVoxPieceSender ToA(TEXT("video-a"), TEXT("dub_video.mp4"), Shared, Now);
		FVoxPieceSender ToB(TEXT("video-b"), TEXT("dub_video.mp4"), Shared, Now);
		ToA.SetLink(true, Now);
		ToB.SetLink(true, Now);
		TSet<const uint8*> Ptrs;
		Run(ToA, A, Now, 16 * 1024, &Ptrs);
		Run(ToB, B, Now, 16 * 1024, &Ptrs);
		TestTrue(TEXT("40 MB: arrivato al primo"), ToA.GetState() == EVoxSendState::Done && ToA.GetHash() == Hash);
		TestTrue(TEXT("40 MB: arrivato al secondo"), ToB.GetState() == EVoxSendState::Done && ToB.GetHash() == Hash);
		TestTrue(TEXT("40 MB: identico"), A.Got.Num() == 1 && B.Got.Num() == 1 && A.Got[0] == Video && B.Got[0] == Video);
		const uint8* Start = Shared->View().GetData();
		bool bInside = true;
		for (const uint8* Ptr : Ptrs)
		{
			bInside &= Ptr >= Start && Ptr < Start + Shared->View().Num();
		}
		TestTrue(TEXT("40 MB: i pezzi dei due invii vengono dalla stessa copia"), bInside && Ptrs.Num() == (Video.Num() + 16383) / 16384);
	}
	{
		// Un file su disco, mappato: arriva identico. Uno vuoto o che non c'è non si apre.
		const FString Dir = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData"), TEXT("Pezzi"));
		const FString File = FPaths::Combine(Dir, FGuid::NewGuid().ToString() + TEXT(".bin"));
		const FString Empty = FPaths::Combine(Dir, FGuid::NewGuid().ToString() + TEXT(".bin"));
		const TArray<uint8> Bytes = MakeBytes(5 * 1024 * 1024 + 7, 5);
		TestTrue(TEXT("mappato: file scritto"), FFileHelper::SaveArrayToFile(Bytes, *File) && FFileHelper::SaveStringToFile(FString(), *Empty));
		{
			const TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> Mapped = FVoxPieceBytes::Open(File);
			TestTrue(TEXT("mappato: aperto"), Mapped.IsValid() && Mapped->View().Num() == Bytes.Num());
			if (Mapped.IsValid())
			{
				FGuest Guest;
				double Now = 0.0;
				FVoxPieceSender Sender(TEXT("file-1"), TEXT("clip.ogg"), Mapped.ToSharedRef(), Now);
				Sender.SetLink(true, Now);
				Run(Sender, Guest, Now, 16 * 1024);
				TestTrue(TEXT("mappato: arrivato identico"), Sender.GetState() == EVoxSendState::Done && Guest.Got.Num() == 1 && Guest.Got[0] == Bytes);
			}
			TestFalse(TEXT("vuoto: non si apre"), FVoxPieceBytes::Open(Empty).IsValid());
			TestFalse(TEXT("che non c'è: non si apre"), FVoxPieceBytes::Open(File + TEXT(".no")).IsValid());
		}
		// Chiuso il file mappato, si cancella.
		TestTrue(TEXT("mappato: chiuso, si cancella"), IFileManager::Get().Delete(*File) && IFileManager::Get().Delete(*Empty));
	}
	{
		// I limiti: un inbox da take rifiuta 40 MB e un file di 10 byte; quello della scena li prende.
		FVoxPieceInbox Takes;
		Takes.Accept = [](const FString&, const FString&, TArray<uint8>&&, const FString&) { FVoxPieceAccepted R; R.bOk = true; return R; };
		const TArray<uint8> Tiny = MakeBytes(10, 1);
		FVoxPieceIn In;
		In.Player = TEXT("host");
		In.Upload = TEXT("tiny-1");
		In.Name = TEXT("clip.txt");
		In.Size = Tiny.Num();
		In.Data = Tiny;
		TestTrue(TEXT("take: 10 byte rifiutati"), Takes.Receive(In, 0.0).bRefused);
		In.Upload = TEXT("big-1");
		In.Size = 40 * 1024 * 1024;
		In.Data = TConstArrayView<uint8>(Tiny.GetData(), 10);
		TestTrue(TEXT("take: 40 MB rifiutati"), Takes.Receive(In, 0.0).bRefused);
		FGuest Scene;
		In.Upload = TEXT("tiny-2");
		In.Size = Tiny.Num();
		const FVoxPieceReply Reply = Scene.Inbox.Receive(In, 0.0);
		TestTrue(TEXT("scena: 10 byte presi"), Reply.bDone && Scene.Got.Num() == 1 && Scene.Got[0] == Tiny);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxLineRateTest, "VoxShow.Rete.Linea",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxLineRateTest::RunTest(const FString& Parameters)
{
	using namespace VoxLineTests;
	const double Max = 512.0 * 1024.0;
	{
		// Linea larga (2 MB/s, 40 ms): si arriva al tetto in pochi secondi, senza coda.
		const FRun Run = Simulate(2.0 * 1024 * 1024, 0.04, 30.0, 10.0, Max);
		AddInfo(FString::Printf(TEXT("larga: tetto dopo %.1f s, %.0f KB/s, coda media %.0f ms"), Run.ReachedMax, Run.Throughput / 1024, Run.MeanQueue * 1000));
		TestTrue(TEXT("larga: al tetto entro 5 s"), Run.ReachedMax >= 0.0 && Run.ReachedMax < 5.0);
		TestTrue(TEXT("larga: resta al tetto"), Run.FinalRate >= Max * 0.9 && Run.Throughput >= Max * 0.85);
		TestTrue(TEXT("larga: niente coda"), Run.MaxQueue < 0.02);
	}
	for (const double Capacity : { 256.0 * 1024, 100.0 * 1024, 40.0 * 1024 })
	{
		// Una strozzatura sotto il tetto (Steam a 256 KB/s, un ADSL): si usa quasi tutta, con poca coda.
		for (const double Base : { 0.02, 0.12, 0.25 })
		{
			const FRun Run = Simulate(Capacity, Base, 90.0, 60.0, Max);
			const FString Name = FString::Printf(TEXT("%.0f KB/s, %.0f ms"), Capacity / 1024, Base * 1000);
			AddInfo(FString::Printf(TEXT("%s: %.0f KB/s (%.0f%%), coda media %.0f ms, massima %.0f ms, %d rallentamenti"), *Name,
				Run.Throughput / 1024, 100.0 * Run.Throughput / Capacity, Run.MeanQueue * 1000, Run.MaxQueue * 1000, Run.Downs));
			TestTrue(FString::Printf(TEXT("%s: usa almeno il 75%% della linea"), *Name), Run.Throughput >= Capacity * 0.75);
			TestTrue(FString::Printf(TEXT("%s: coda media sotto 80 ms"), *Name), Run.MeanQueue < 0.08);
			TestTrue(FString::Printf(TEXT("%s: coda mai sopra 300 ms"), *Name), Run.MaxQueue < 0.3);
		}
	}
	{
		// Chi manda non ha fretta (mai frenato dalla velocità): la velocità non sale da sola.
		FVoxLineRate Rate;
		for (double T = 0.0; T < 10.0; T += 0.01)
		{
			Rate.OnDelay(0.03, T);
		}
		TestEqual(TEXT("senza fretta: resta all'inizio"), Rate.Get(), Rate.GetTune().Start);
	}
	{
		// Il tetto si abbassa (la connessione del motore è più lenta): la velocità scende subito.
		FVoxLineRate Rate;
		Rate.SetMax(20.0 * 1024);
		TestEqual(TEXT("tetto: scende subito"), Rate.Get(), 20.0 * 1024);
		Rate.SetMax(1.0);
		TestEqual(TEXT("tetto: mai sotto il minimo"), Rate.Get(), Rate.GetTune().Min);
	}
	return true;
}
