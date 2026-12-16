#include "Hash/Blake3.h"
#include "Misc/AutomationTest.h"
#include "Net/VoxPieces.h"

// Le regole dei pezzi (compito 012), senza rete: i casi di test/net-check.mjs di VoxShow 2D per takePiece e
// sendTakePieces, adattati a una via sola e già affidabile.

namespace VoxPieceTests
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

	/** Un host finto: tiene quello che arriva, e può rifiutare o sbagliare a comando. */
	struct FHost
	{
		FVoxPieceInbox Inbox;
		TArray<TArray<uint8>> Accepted;
		TArray<FString> Hows;
		FString RefuseWith;
		int32 FailAccepts = 0;
		bool bAcceptRefuses = false;

		FHost()
		{
			Inbox.Refusal = [this](const FString&, const FString&) { return RefuseWith; };
			Inbox.Accept = [this](const FString&, const FString&, TArray<uint8>&& Bytes, const FString& How)
			{
				FVoxPieceAccepted Result;
				if (bAcceptRefuses)
				{
					Result.bRefused = true;
					Result.Error = TEXT("WAV non valido");
					return Result;
				}
				if (FailAccepts > 0)
				{
					--FailAccepts;
					Result.Error = TEXT("disco pieno");
					return Result;
				}
				Result.bOk = true;
				Result.Hash = HashOf(Bytes);
				Result.Size = Bytes.Num();
				Hows.Add(How);
				Accepted.Add(MoveTemp(Bytes));
				return Result;
			};
		}

		FVoxPieceReply Take(const FVoxPieceSender& Sender, const FVoxPieceSender::FOut& Piece, double Now, const FString& Player = TEXT("giocatore"))
		{
			FVoxPieceIn In;
			In.Player = Player;
			In.Upload = Sender.GetUpload();
			In.Name = Sender.GetName();
			In.Size = Sender.GetSize();
			In.Offset = Piece.Offset;
			In.Data = Sender.Slice(Piece);
			return Inbox.Receive(In, Now);
		}
	};

	/** Manda tutto, con le risposte subito; Steps passi da 10 ms al massimo. */
	void Run(FVoxPieceSender& Sender, FHost& Host, double& Now, int32 MaxBytes, int32 Steps = 100000)
	{
		for (int32 Step = 0; Step < Steps && Sender.IsSending(); ++Step)
		{
			FVoxPieceSender::FOut Piece;
			while (Sender.Next(Now, MaxBytes, Piece))
			{
				Sender.OnReply(Piece.Seq, Host.Take(Sender, Piece, Now), Now);
			}
			Now += 0.01;
		}
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPieceSendTest, "VoxShow.Rete.Pezzi.Invio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPieceSendTest::RunTest(const FString& Parameters)
{
	using namespace VoxPieceTests;
	const TArray<uint8> Take = MakeBytes(300 * 1024 + 44, 7);
	const FString TakeHash = HashOf(Take);

	{
		// Una take normale, a pezzi da 4 KB: arriva identica, ogni byte una volta sola.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-1"), TEXT("01_battuta"), Take, Now);
		Sender.SetLink(true, Now);
		Run(Sender, Host, Now, 4096);
		TestTrue(TEXT("normale: arrivata"), Sender.GetState() == EVoxSendState::Done);
		TestEqual(TEXT("normale: impronta"), Sender.GetHash(), TakeHash);
		TestEqual(TEXT("normale: un file solo"), Host.Accepted.Num(), 1);
		TestTrue(TEXT("normale: identica"), Host.Accepted.Num() == 1 && Host.Accepted[0] == Take);
		TestEqual(TEXT("normale: byte mandati"), Sender.GetBytesSent(), static_cast<int64>(Take.Num()));
		TestEqual(TEXT("normale: nessuna domanda"), Sender.GetAsks(), 0);
		TestTrue(TEXT("normale: il registro dice a pezzi"), Host.Hows.Num() == 1 && Host.Hows[0].StartsWith(TEXT("a pezzi: 76")));
	}
	{
		// Un file piccolo va in un pezzo solo.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-2"), TEXT("02"), MakeBytes(3000, 3), Now);
		Sender.SetLink(true, Now);
		Run(Sender, Host, Now, 16 * 1024);
		TestTrue(TEXT("piccolo: arrivato"), Sender.GetState() == EVoxSendState::Done);
		TestTrue(TEXT("piccolo: un pezzo solo"), Host.Hows.Num() == 1 && Host.Hows[0] == TEXT("in un pezzo solo"));
	}
	{
		// La linea cade con quattro pezzi in viaggio, persi. Al rientro si chiede a che punto si è e si riprende da
		// lì: si rimandano solo i pezzi persi.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-3"), TEXT("03"), Take, Now, FVoxPieceSenderTune{ 16 * 1024 });
		Sender.SetLink(true, Now);
		FVoxPieceSender::FOut Piece;
		while (Sender.GetHave() < 120 * 1024 && Sender.Next(Now, 4096, Piece))
		{
			Sender.OnReply(Piece.Seq, Host.Take(Sender, Piece, Now), Now);
		}
		int32 Lost = 0;
		while (Sender.Next(Now, 4096, Piece))
		{
			++Lost;
		}
		Sender.SetLink(false, Now);
		Now += 3.0;
		TestFalse(TEXT("caduta: senza linea non parte niente"), Sender.Next(Now, 4096, Piece));
		Sender.SetLink(true, Now);
		TestTrue(TEXT("caduta: al rientro la domanda"), Sender.Next(Now, 4096, Piece) && Piece.Bytes == 0);
		const FVoxPieceReply Where = Host.Take(Sender, Piece, Now);
		TestEqual(TEXT("caduta: l'host dice quanti byte ha"), Where.Have, static_cast<int64>(120 * 1024));
		Sender.OnReply(Piece.Seq, Where, Now);
		Run(Sender, Host, Now, 4096);
		TestTrue(TEXT("caduta: arrivata"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestEqual(TEXT("caduta: quattro pezzi persi"), Lost, 4);
		TestEqual(TEXT("caduta: rimandati solo quelli"), Sender.GetBytesSent(), static_cast<int64>(Take.Num() + Lost * 4096));
		TestEqual(TEXT("caduta: errori"), Sender.GetFails(), 0);
	}
	{
		// La linea cade dopo che l'host ha avuto i pezzi ma prima delle conferme: la domanda dice che ce li ha, e non
		// si rimandano.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-4"), TEXT("04"), Take, Now);
		Sender.SetLink(true, Now);
		FVoxPieceSender::FOut Piece;
		for (int32 I = 0; I < 10 && Sender.Next(Now, 4096, Piece); ++I)
		{
			Host.Take(Sender, Piece, Now);
		}
		Sender.SetLink(false, Now);
		Sender.SetLink(true, Now + 1.0);
		Run(Sender, Host, Now, 4096);
		TestTrue(TEXT("conferme perse: arrivata"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestEqual(TEXT("conferme perse: niente rimandato"), Sender.GetBytesSent(), static_cast<int64>(Take.Num()));
	}
	{
		// Le conferme non arrivano (linea piantata): dopo il loro tempo si chiede a che punto si è; le conferme
		// vecchie che arrivano dopo non fanno danni.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-5"), TEXT("05"), Take, Now);
		Sender.SetLink(true, Now);
		TArray<TPair<int32, FVoxPieceReply>> Late;
		FVoxPieceSender::FOut Piece;
		while (Sender.Next(Now, 4096, Piece))
		{
			Late.Add(TPair<int32, FVoxPieceReply>(Piece.Seq, Host.Take(Sender, Piece, Now)));
		}
		Now += 10.0;
		Sender.Update(Now);
		TestEqual(TEXT("piantata: un errore"), Sender.GetFails(), 1);
		for (const TPair<int32, FVoxPieceReply>& Reply : Late)
		{
			Sender.OnReply(Reply.Key, Reply.Value, Now);
		}
		Now += 3.0;
		Run(Sender, Host, Now, 4096);
		TestTrue(TEXT("piantata: arrivata"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestTrue(TEXT("piantata: una domanda"), Sender.GetAsks() == 1);
		TestEqual(TEXT("piantata: niente rimandato"), Sender.GetBytesSent(), static_cast<int64>(Take.Num()));
	}
	{
		// Un rifiuto dell'host ferma subito, al primo pezzo.
		FHost Host;
		Host.RefuseWith = TEXT("questa battuta non è tua");
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-6"), TEXT("06"), Take, Now);
		Sender.SetLink(true, Now);
		Run(Sender, Host, Now, 4096, 10);
		TestTrue(TEXT("rifiuto: fermo"), Sender.GetState() == EVoxSendState::Refused);
		TestEqual(TEXT("rifiuto: il motivo"), Sender.GetError(), FString(TEXT("questa battuta non è tua")));
		TestTrue(TEXT("rifiuto: subito"), Sender.GetFinished() < 0.001);
		TestEqual(TEXT("rifiuto: nessun invio aperto"), Host.Inbox.NumOpen(TEXT("giocatore")), 0);
	}
	{
		// Il file arriva ma non è valido: rifiuto, non si riprova.
		FHost Host;
		Host.bAcceptRefuses = true;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-7"), TEXT("07"), Take, Now);
		Sender.SetLink(true, Now);
		Run(Sender, Host, Now, 64 * 1024);
		TestTrue(TEXT("non valido: rifiutato"), Sender.GetState() == EVoxSendState::Refused && Sender.GetError() == TEXT("WAV non valido"));
	}
	{
		// L'host non riesce a tenerlo una volta (disco): si riprova da solo, da capo, e alla seconda va.
		FHost Host;
		Host.FailAccepts = 1;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-8"), TEXT("08"), Take, Now);
		Sender.SetLink(true, Now);
		Run(Sender, Host, Now, 16 * 1024);
		TestTrue(TEXT("errore dell'host: arrivata"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestEqual(TEXT("errore dell'host: un errore"), Sender.GetFails(), 1);
		// Una volta tutta, poi l'ultimo pezzo (l'host non ha più l'invio e risponde zero), poi da capo fino a quello:
		// l'ultimo pezzo l'host ce l'ha già, e lì il file è completo.
		TestEqual(TEXT("errore dell'host: mandata due volte"), Sender.GetBytesSent(), static_cast<int64>(Take.Num() * 2));
	}
	{
		// Nessuna risposta mai: dopo 4 minuti l'invio è fallito, e lo dice.
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-9"), TEXT("09"), Take, Now);
		Sender.SetLink(true, Now);
		FVoxPieceSender::FOut Piece;
		for (; Now < 300.0 && Sender.IsSending(); Now += 0.5)
		{
			while (Sender.Next(Now, 4096, Piece))
			{
			}
		}
		TestTrue(TEXT("4 minuti: fallito"), Sender.GetState() == EVoxSendState::Failed);
		TestTrue(TEXT("4 minuti: dopo 240 s"), Sender.GetFinished() > 240.0 && Sender.GetFinished() < 241.0);
		TestTrue(TEXT("4 minuti: il motivo"), Sender.GetError().StartsWith(TEXT("non passa da 4 minuti")));
	}
	{
		// L'host perde l'invio a metà (15 minuti senza notizie, o un host nuovo): la risposta dice zero e chi manda
		// riparte da capo.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-10"), TEXT("10"), Take, Now);
		Sender.SetLink(true, Now);
		FVoxPieceSender::FOut Piece;
		while (Sender.GetHave() < 100 * 1024 && Sender.Next(Now, 4096, Piece))
		{
			Sender.OnReply(Piece.Seq, Host.Take(Sender, Piece, Now), Now);
		}
		FHost Fresh;
		Run(Sender, Fresh, Now, 4096);
		TestTrue(TEXT("host nuovo: arrivata da capo"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestTrue(TEXT("host nuovo: identica"), Fresh.Accepted.Num() == 1 && Fresh.Accepted[0] == Take);
		TestEqual(TEXT("host nuovo: nessun errore"), Sender.GetFails(), 0);
	}
	{
		// Al rientro la risposta alla domanda tarda: intanto non parte nessun byte. Se non arriva mai, dopo il suo tempo
		// si richiede; con la risposta si riparte da dove dice l'host, senza rimandare niente.
		FHost Host;
		double Now = 0.0;
		FVoxPieceSender Sender(TEXT("prova-11"), TEXT("11"), Take, Now);
		Sender.SetLink(true, Now);
		FVoxPieceSender::FOut Piece;
		while (Sender.GetHave() < 60 * 1024 && Sender.Next(Now, 4096, Piece))
		{
			Sender.OnReply(Piece.Seq, Host.Take(Sender, Piece, Now), Now);
		}
		// Cinque pezzi arrivano all'host, le conferme no: la linea cade.
		for (int32 I = 0; I < 5 && Sender.Next(Now, 4096, Piece); ++I)
		{
			Host.Take(Sender, Piece, Now);
		}
		Sender.SetLink(false, Now);
		Now += 1.0;
		Sender.SetLink(true, Now);
		TestTrue(TEXT("risposta in ritardo: la domanda"), Sender.Next(Now, 4096, Piece) && Piece.Bytes == 0);
		bool bData = false;
		for (int32 I = 0; I < 40; ++I)
		{
			Now += 0.1;
			FVoxPieceSender::FOut Early;
			bData |= Sender.Next(Now, 4096, Early);
		}
		TestFalse(TEXT("risposta in ritardo: nessun byte prima della risposta"), bData);
		TestTrue(TEXT("risposta in ritardo: aspetta la risposta"), Sender.IsAsking());
		// La risposta non arriva: dopo 5 s e la pausa dopo l'errore si richiede (e ancora niente byte).
		Now += 2.0;
		FVoxPieceSender::FOut Again;
		bool bAskedAgain = false;
		for (int32 I = 0; I < 40 && !bAskedAgain; ++I)
		{
			Now += 0.1;
			if (Sender.Next(Now, 4096, Again))
			{
				bAskedAgain = Again.Bytes == 0;
				bData |= Again.Bytes > 0;
			}
		}
		TestTrue(TEXT("risposta che non arriva: si richiede"), bAskedAgain && Sender.GetAsks() == 2 && !bData);
		const FVoxPieceReply Where = Host.Take(Sender, Again, Now);
		Sender.OnReply(Again.Seq, Where, Now);
		// La risposta alla prima domanda arriva tardi: non cambia niente.
		Sender.OnReply(Piece.Seq, Where, Now);
		TestTrue(TEXT("risposta in ritardo: riparte da quello che ha l'host"),
			Where.Have == 60 * 1024 + 5 * 4096 && Sender.Next(Now, 4096, Piece) && Piece.Offset == Where.Have);
		Sender.OnReply(Piece.Seq, Host.Take(Sender, Piece, Now), Now);
		Run(Sender, Host, Now, 4096);
		TestTrue(TEXT("risposta in ritardo: arrivata"), Sender.GetState() == EVoxSendState::Done && Sender.GetHash() == TakeHash);
		TestEqual(TEXT("risposta in ritardo: niente rimandato"), Sender.GetBytesSent(), static_cast<int64>(Take.Num()));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPieceInboxTest, "VoxShow.Rete.Pezzi.Host",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPieceInboxTest::RunTest(const FString& Parameters)
{
	using namespace VoxPieceTests;
	const TArray<uint8> Take = MakeBytes(40000, 11);
	auto Piece = [&](const FString& Upload, const FString& Name, int64 Offset, int64 Count, int64 Size = -1)
	{
		FVoxPieceIn In;
		In.Player = TEXT("giocatore");
		In.Upload = Upload;
		In.Name = Name;
		In.Size = Size < 0 ? Take.Num() : Size;
		In.Offset = Offset;
		In.Data = TConstArrayView<uint8>(Take.GetData() + Offset, static_cast<int32>(Count));
		return In;
	};
	{
		// Pezzi in disordine, uno ripetuto, la domanda a metà: il file arriva identico e il registro lo dice.
		FHost Host;
		TestEqual(TEXT("disordine: secondo pezzo"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 20000, 20000), 0.0).Have, static_cast<int64>(0));
		TestEqual(TEXT("disordine: domanda"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 0), 0.1).Have, static_cast<int64>(0));
		TestEqual(TEXT("disordine: primo pezzo"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 10000), 0.2).Have, static_cast<int64>(10000));
		TestEqual(TEXT("ripetuto"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 10000), 0.3).Have, static_cast<int64>(10000));
		const FVoxPieceReply Done = Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 10000, 10000), 0.4);
		TestTrue(TEXT("disordine: finito"), Done.bDone && Done.Have == Take.Num() && Done.Hash == HashOf(Take) && Done.Size == Take.Num());
		TestTrue(TEXT("disordine: identico"), Host.Accepted.Num() == 1 && Host.Accepted[0] == Take);
		TestTrue(TEXT("disordine: pezzi ripetuti nel registro"), Host.Hows.Num() == 1 && Host.Hows[0].Contains(TEXT("con pezzi ripetuti")));
		// A file finito, qualunque pezzo dello stesso invio ha la stessa risposta, e il file non si tiene due volte.
		const FVoxPieceReply Again = Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 10000), 5.0);
		TestTrue(TEXT("finito: stessa risposta"), Again.bDone && Again.Hash == Done.Hash && Host.Accepted.Num() == 1);
	}
	{
		FHost Host;
		TestTrue(TEXT("id non valido"), Host.Inbox.Receive(Piece(TEXT("x!"), TEXT("a"), 0, 100), 0.0).bRefused);
		TestTrue(TEXT("troppo piccolo"), Host.Inbox.Receive(Piece(TEXT("tk-b"), TEXT("a"), 0, 10, 10), 0.0).bRefused);
		TestTrue(TEXT("oltre la fine"), Host.Inbox.Receive(Piece(TEXT("tk-b"), TEXT("a"), 30000, 10000, 35000), 0.0).bRefused);
		FVoxPieceIn Big = Piece(TEXT("tk-b"), TEXT("a"), 0, 0);
		TArray<uint8> Huge = MakeBytes(65 * 1024, 1);
		Big.Size = 1000000;
		Big.Data = Huge;
		TestTrue(TEXT("pezzo troppo grande"), Host.Inbox.Receive(Big, 0.0).bRefused);
		TestTrue(TEXT("senza nome"), Host.Inbox.Receive(Piece(TEXT("tk-b"), TEXT(""), 0, 100), 0.0).bRefused);
		Host.Inbox.Receive(Piece(TEXT("tk-c"), TEXT("a"), 0, 100), 0.0);
		const FVoxPieceReply Other = Host.Inbox.Receive(Piece(TEXT("tk-c"), TEXT("b"), 100, 100), 0.0);
		TestTrue(TEXT("invio di un altro"), Other.bRefused && Other.Error == TEXT("pezzo di un altro invio"));
	}
	{
		// Al massimo 4 invii aperti per giocatore: il quinto manda via il più vecchio. Gli altri giocatori no.
		FHost Host;
		for (int32 I = 0; I < 5; ++I)
		{
			Host.Inbox.Receive(Piece(FString::Printf(TEXT("tk-%d"), I), FString::Printf(TEXT("b%d"), I), 0, 1000), I);
		}
		FVoxPieceIn OtherPlayer = Piece(TEXT("tk-x"), TEXT("bx"), 0, 1000);
		OtherPlayer.Player = TEXT("altro");
		Host.Inbox.Receive(OtherPlayer, 6.0);
		TestEqual(TEXT("quattro aperti"), Host.Inbox.NumOpen(TEXT("giocatore")), 4);
		TestEqual(TEXT("l'altro giocatore"), Host.Inbox.NumOpen(TEXT("altro")), 1);
		TestEqual(TEXT("il secondo c'è ancora"), Host.Inbox.Receive(Piece(TEXT("tk-1"), TEXT("b1"), 0, 0), 7.0).Have, static_cast<int64>(1000));
		TestEqual(TEXT("il più vecchio è andato"), Host.Inbox.Receive(Piece(TEXT("tk-0"), TEXT("b0"), 0, 0), 7.0).Have, static_cast<int64>(0));
		// Dopo 15 minuti senza pezzi un invio si dimentica.
		TestEqual(TEXT("dopo 15 minuti"), Host.Inbox.Receive(Piece(TEXT("tk-2"), TEXT("b2"), 0, 0), 7.0 + 15.0 * 60.0 + 1.0).Have, static_cast<int64>(0));

		// Una serata nuova dimentica tutto.
		Host.Inbox.Clear();
		TestEqual(TEXT("serata nuova"), Host.Inbox.NumOpen(TEXT("altro")), 0);
	}
	{
		// Gli invii finiti non tolgono il posto a quelli aperti: A a metà, B, C e D finiti, poi E. A c'è ancora, con i
		// suoi byte, e B risponde ancora «finito».
		FHost Host;
		Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 10000), 0.0);
		for (const TCHAR* Name : { TEXT("b"), TEXT("c"), TEXT("d") })
		{
			TestTrue(FString::Printf(TEXT("finiti a parte: %s finito"), Name),
				Host.Inbox.Receive(Piece(FString(TEXT("tk-")) + Name, Name, 0, Take.Num()), 1.0).bDone);
		}
		Host.Inbox.Receive(Piece(TEXT("tk-e"), TEXT("e"), 0, 1000), 2.0);
		TestEqual(TEXT("finiti a parte: aperti"), Host.Inbox.NumOpen(TEXT("giocatore")), 2);
		TestEqual(TEXT("finiti a parte: finiti"), Host.Inbox.NumDone(TEXT("giocatore")), 3);
		TestEqual(TEXT("finiti a parte: A ha ancora i suoi byte"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 0), 3.0).Have, static_cast<int64>(10000));
		TestTrue(TEXT("finiti a parte: B risponde ancora finito"), Host.Inbox.Receive(Piece(TEXT("tk-b"), TEXT("b"), 0, 1000), 3.0).bDone);
		// Delle conferme se ne tengono 64: va via la più vecchia.
		for (int32 I = 0; I < 70; ++I)
		{
			Host.Inbox.Receive(Piece(FString::Printf(TEXT("tk-f%d"), I), FString::Printf(TEXT("f%d"), I), 0, Take.Num()), 4.0 + I * 0.01);
		}
		TestEqual(TEXT("conferme: al massimo 64"), Host.Inbox.NumDone(TEXT("giocatore")), FVoxPieceInbox::DonePerPlayer);
		TestEqual(TEXT("conferme: A resta aperto"), Host.Inbox.Receive(Piece(TEXT("tk-a"), TEXT("a"), 0, 0), 5.0).Have, static_cast<int64>(10000));
		TestTrue(TEXT("conferme: l'ultima c'è"), Host.Inbox.Receive(Piece(TEXT("tk-f69"), TEXT("f69"), 0, 1000), 5.0).bDone);
	}
	return true;
}
