#include "Game/VoxDubDesk.h"
#include "Game/VoxEvening.h"
#include "Misc/AutomationTest.h"

// Il registratore della stanza di doppiaggio (compito 025), senza mondo: le regole del doppiaggio di VoxShow 2D 0.9.6
// (recStart, recStop, goNext, goPrev, dropTake) e lo stato degli invii.

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxDubDeskTest, "VoxShow.Doppiaggio.Registratore",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxDubDeskTest::RunTest(const FString& Parameters)
{
	FVoxDubDesk Desk;
	Desk.SetLines({ TEXT("01_Uno"), TEXT("03_Uno"), TEXT("05_Uno") });
	TestEqual(TEXT("tre battute"), Desk.Num(), 3);
	TestEqual(TEXT("si comincia dalla prima"), Desk.Current()->Clip, FString(TEXT("01_Uno")));
	TestFalse(TEXT("prima della prima non si va"), Desk.Prev());
	TestEqual(TEXT("nessuna take"), FVoxDubDesk::StateText(*Desk.Current()), FString(TEXT("Nessuna take")));

	// R, poi la take.
	TestTrue(TEXT("si registra"), Desk.StartRecording());
	TestTrue(TEXT("con una take che si fa"), Desk.IsBusy());
	TestFalse(TEXT("le frecce aspettano la fine della take"), Desk.Next());
	bool bSend = true;
	TestEqual(TEXT("anche Invio"), Desk.Enter(bSend), EVoxDubEnter::Wait);
	TestFalse(TEXT("e non manda"), bSend);
	TestFalse(TEXT("due registrazioni insieme no"), Desk.StartRecording());
	Desk.Finishing(TEXT("01_Uno"));
	TestEqual(TEXT("si rifinisce"), Desk.Current()->State, EVoxDubTake::Finishing);
	Desk.Recorded(TEXT("01_Uno"), TEXT("Troppo basso: alza il guadagno."));
	TestEqual(TEXT("da inviare"), Desk.Current()->State, EVoxDubTake::Pending);
	TestEqual(TEXT("con l'avviso"), Desk.Current()->Note, FString(TEXT("Troppo basso: alza il guadagno.")));

	// R di nuovo: una take che non si fa lascia quella di prima.
	TestTrue(TEXT("si rifà"), Desk.StartRecording());
	Desk.RecordFailed(TEXT("01_Uno"), TEXT("Take annullata."));
	TestEqual(TEXT("la take di prima resta"), Desk.Current()->State, EVoxDubTake::Pending);
	TestEqual(TEXT("con il perché"), Desk.Current()->Note, FString(TEXT("Take annullata.")));

	// Rifatta davvero, poi Invio: si manda e si va avanti.
	Desk.StartRecording();
	Desk.Recorded(TEXT("01_Uno"), FString());
	TestEqual(TEXT("Invio va alla battuta dopo"), Desk.Enter(bSend), EVoxDubEnter::Next);
	TestTrue(TEXT("e manda la take"), bSend);
	Desk.Sending(TEXT("01_Uno"), TEXT("aaa"));
	TestEqual(TEXT("seconda battuta"), Desk.GetIndex(), 1);
	Desk.SetProgress(TEXT("01_Uno"), 40);
	TestEqual(TEXT("invio al 40%"), FVoxDubDesk::StateText(*Desk.Find(TEXT("01_Uno"))), FString(TEXT("Invio 40%")));
	Desk.SetSent(TEXT("01_Uno"), TEXT("bbb"));
	TestEqual(TEXT("un'altra take arrivata non è questa"), Desk.Find(TEXT("01_Uno"))->State, EVoxDubTake::Sending);
	Desk.SetSent(TEXT("01_Uno"), TEXT("aaa"));
	TestEqual(TEXT("inviata"), Desk.Find(TEXT("01_Uno"))->State, EVoxDubTake::Sent);
	TestEqual(TEXT("una all'host"), Desk.CountSent(), 1);

	// Invio senza take: si va avanti e basta (resta l'originale).
	TestEqual(TEXT("avanti senza take"), Desk.Enter(bSend), EVoxDubEnter::Next);
	TestFalse(TEXT("niente da mandare"), bSend);
	TestTrue(TEXT("all'ultima"), Desk.IsLast());

	// Backspace: scarta solo una take nuova.
	TestFalse(TEXT("niente da scartare"), Desk.Drop());
	Desk.StartRecording();
	Desk.Recorded(TEXT("05_Uno"), FString());
	TestTrue(TEXT("scartata"), Desk.Drop());
	TestEqual(TEXT("di nuovo nessuna take"), Desk.Current()->State, EVoxDubTake::None);

	// Invio all'ultima: «ho finito». Indietro lo ritira.
	TestEqual(TEXT("ho finito"), Desk.Enter(bSend), EVoxDubEnter::Done);
	TestTrue(TEXT("finito"), Desk.IsDone());
	TestTrue(TEXT("indietro"), Desk.Prev());
	TestFalse(TEXT("non più finito"), Desk.IsDone());
	TestEqual(TEXT("Invio di nuovo"), Desk.Enter(bSend), EVoxDubEnter::Next);
	TestEqual(TEXT("ancora finito"), Desk.Enter(bSend), EVoxDubEnter::Done);
	TestTrue(TEXT("registrare di nuovo lo ritira"), Desk.StartRecording() && !Desk.IsDone());
	Desk.RecordFailed(TEXT("05_Uno"), TEXT("Take annullata."));

	// Una take rifatta sopra una già all'host, poi scartata: resta quella all'host.
	TestTrue(TEXT("alla prima"), Desk.Prev() && Desk.Prev());
	Desk.StartRecording();
	Desk.Recorded(TEXT("01_Uno"), FString());
	TestTrue(TEXT("da inviare sopra quella inviata"), Desk.HasUnsent());
	TestTrue(TEXT("scartata"), Desk.Drop());
	TestEqual(TEXT("torna inviata"), Desk.Current()->State, EVoxDubTake::Sent);
	TestEqual(TEXT("con la sua impronta"), Desk.Current()->Hash, FString(TEXT("aaa")));
	TestFalse(TEXT("niente in sospeso"), Desk.HasUnsent());

	// Un invio fallito si rimanda con Invio.
	Desk.Next();
	Desk.StartRecording();
	Desk.Recorded(TEXT("03_Uno"), FString());
	Desk.Sending(TEXT("03_Uno"), TEXT("ccc"));
	Desk.SetSendFailed(TEXT("03_Uno"), TEXT("la linea è caduta"));
	TestEqual(TEXT("fallito"), Desk.Current()->State, EVoxDubTake::Failed);
	TestEqual(TEXT("Invio riprova"), Desk.Enter(bSend), EVoxDubEnter::Next);
	TestTrue(TEXT("e manda"), bSend);

	// Rientrati: l'host ha già una take di una battuta che qui non ne ha.
	FVoxDubDesk Back;
	Back.SetLines({ TEXT("01_Uno"), TEXT("03_Uno") });
	Back.SetKnownAtHost(TEXT("03_Uno"), TEXT("ddd"));
	TestEqual(TEXT("inviata da prima"), Back.Find(TEXT("03_Uno"))->State, EVoxDubTake::Sent);

	// Battute nuove: chi c'era tiene la take, e si resta sulla stessa battuta.
	Back.Next();
	Back.SetLines({ TEXT("02_Due"), TEXT("03_Uno") });
	TestEqual(TEXT("sulla stessa battuta"), Back.Current()->Clip, FString(TEXT("03_Uno")));
	TestEqual(TEXT("con la sua take"), Back.Current()->State, EVoxDubTake::Sent);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxDubRecoveryTest, "VoxShow.Doppiaggio.TakeInSospeso",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxDubRecoveryTest::RunTest(const FString& Parameters)
{
	FVoxDubDesk Desk;
	const FString First = TEXT("01_Uno");
	const FString Last = TEXT("02_Uno");
	bool bSend = false;
	Desk.SetLines({First, Last});
	Desk.StartRecording();
	Desk.Recorded(First, FString());
	Desk.Next();
	Desk.StartRecording();
	Desk.Recorded(Last, FString());
	TestEqual(TEXT("Invio ritrova la battuta saltata"), Desk.Enter(bSend), EVoxDubEnter::Review);
	TestTrue(TEXT("l'ultima take parte comunque"), bSend);
	Desk.Sending(Last, TEXT("due"));
	TestFalse(TEXT("non finisco con una take mai inviata"), Desk.IsDone());
	TestEqual(TEXT("torno alla prima"), Desk.Current()->Clip, First);
	TestEqual(TEXT("la confermo e torno alla seconda"), Desk.Enter(bSend), EVoxDubEnter::Next);
	Desk.Sending(First, TEXT("uno"));
	Desk.SetSent(Last, TEXT("due"));
	TestEqual(TEXT("finisco mentre la prima è in viaggio"), Desk.Enter(bSend), EVoxDubEnter::Done);
	TestTrue(TEXT("l'host deve ancora aspettare"), Desk.HasUnsent());
	Desk.SetSendFailed(First, TEXT("caduta la linea"));
	TestFalse(TEXT("il fallimento ritira il finito"), Desk.IsDone());
	TestEqual(TEXT("torno alla take che ha fallito"), Desk.Current()->Clip, First);
	Desk.Next();
	TestEqual(TEXT("non si perde un fallimento usando le frecce"), Desk.Enter(bSend), EVoxDubEnter::Review);
	TestTrue(TEXT("si può scartare la take fallita"), Desk.Drop());
	TestEqual(TEXT("si torna all'originale"), Desk.Current()->State, EVoxDubTake::None);
	Desk.StartRecording();
	Desk.Recorded(First, FString());
	Desk.Sending(First, TEXT("uno"));
	Desk.StartRecording();
	Desk.Recorded(First, FString());
	Desk.StartRecording();
	Desk.Recorded(First, FString());
	Desk.StartRecording();
	Desk.RecordFailed(First, TEXT("Annullata"));
	TestTrue(TEXT("dopo due rifacimenti e un annullamento si può scartare"), Desk.Drop());
	TestEqual(TEXT("torna la take in viaggio"), Desk.Current()->State, EVoxDubTake::Sending);
	Desk.SetSent(First, TEXT("uno"));
	TestEqual(TEXT("due take confermate"), Desk.CountSent(), 2);
	TestFalse(TEXT("via libera al montaggio"), Desk.HasUnsent());
	Desk.SetLines({First});
	Desk.Enter(bSend);
	TestTrue(TEXT("una sola battuta, sinistra ritira ho finito"), Desk.Prev() && !Desk.IsDone());
	TestEqual(TEXT("resta sulla sola battuta"), Desk.Current()->Clip, First);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningRoomsTest, "VoxShow.Serata.Stanze",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningRoomsTest::RunTest(const FString& Parameters)
{
	FVoxEvening Evening;
	TArray<FString> Said;
	Evening.Log = [&Said](const FString& Text) { Said.Add(Text); };
	Evening.Join(TEXT("h"), TEXT("Host"), true, 0.0);
	Evening.Join(TEXT("o"), TEXT("Ospite"), false, 0.0);
	TestEqual(TEXT("l'ospite prende la stanza 1"), Evening.TakeRoom(TEXT("o"), TEXT("stanza_1")), FString());
	TestEqual(TEXT("ce l'ha"), Evening.View().FindPlayer(TEXT("o"))->Room, FString(TEXT("stanza_1")));
	TestTrue(TEXT("l'host no"), Evening.TakeRoom(TEXT("h"), TEXT("stanza_1")).Contains(TEXT("è di Ospite")));
	TestEqual(TEXT("l'host prende la 2"), Evening.TakeRoom(TEXT("h"), TEXT("stanza_2")), FString());
	TestEqual(TEXT("chi ce l'ha la richiede: va bene"), Evening.TakeRoom(TEXT("o"), TEXT("stanza_1")), FString());
	TestTrue(TEXT("di chi è"), Evening.View().RoomOwner(TEXT("stanza_2")) && Evening.View().RoomOwner(TEXT("stanza_2"))->Key == TEXT("h"));

	// Chi esce la tiene finché un altro non la prende.
	Evening.Leave(TEXT("o"), 1.0);
	TestNull(TEXT("di chi è uscito non è più occupata"), Evening.View().RoomOwner(TEXT("stanza_1")));
	TestEqual(TEXT("ma è ancora sua"), Evening.View().FindPlayer(TEXT("o"))->Room, FString(TEXT("stanza_1")));
	TestEqual(TEXT("l'host la prende"), Evening.TakeRoom(TEXT("h"), TEXT("stanza_1")), FString());
	TestEqual(TEXT("l'ospite l'ha persa"), Evening.View().FindPlayer(TEXT("o"))->Room, FString());
	TestTrue(TEXT("e il registro lo dice"), Said.ContainsByPredicate([](const FString& Line) { return Line.Contains(TEXT("passa a Host")); }));
	TestNull(TEXT("la 2 è libera"), Evening.View().RoomOwner(TEXT("stanza_2")));

	// Al rientro ne prende un'altra; lasciarla la libera.
	Evening.Join(TEXT("o"), TEXT("Ospite"), false, 2.0);
	TestEqual(TEXT("rientrato, prende la 2"), Evening.TakeRoom(TEXT("o"), TEXT("stanza_2")), FString());
	TestEqual(TEXT("la lascia"), Evening.TakeRoom(TEXT("o"), FString()), FString());
	TestNull(TEXT("libera"), Evening.View().RoomOwner(TEXT("stanza_2")));
	TestFalse(TEXT("chi non è nella serata no"), Evening.TakeRoom(TEXT("x"), TEXT("stanza_3")).IsEmpty());
	return true;
}
