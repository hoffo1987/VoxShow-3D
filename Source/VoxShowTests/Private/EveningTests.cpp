#include "Game/VoxEvening.h"
#include "Misc/AutomationTest.h"
#include "Packs/VoxPacks.h"

// Le regole della serata (compito 015), senza rete: i casi della sala di VoxShow 2D (claim, startDubbing, done) e
// quelli nuovi del doppiaggio tutti insieme (timer, chi esce, le take in ritardo).

namespace VoxEveningTests
{
	FVoxDubPack MakePack()
	{
		FVoxDubPack Pack;
		Pack.Key = TEXT("voxshow:prova");
		Pack.Title = TEXT("Prova");
		const TCHAR* Who[] = { TEXT("Uno"), TEXT("Due"), TEXT("Uno"), TEXT("Tre") };
		for (int32 Index = 0; Index < 4; ++Index)
		{
			FVoxPackClip& Clip = Pack.Clips.AddDefaulted_GetRef();
			Clip.Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			Clip.Timestamps = { 1.0 + 2.0 * Index };
			Clip.Characters = { Who[Index] };
		}
		Pack.Clips[3].Characters.Add(TEXT("Uno"));
		for (const TCHAR* Name : { TEXT("Uno"), TEXT("Due"), TEXT("Tre") })
		{
			FVoxPackCharacter& Character = Pack.Characters.AddDefaulted_GetRef();
			Character.Name = Name;
		}
		return Pack;
	}

	struct FEvening : FVoxEvening
	{
		TArray<FString> Lines;
		FEvening()
		{
			Log = [this](const FString& Text) { Lines.Add(Text); };
		}
		bool Said(const FString& Part) const
		{
			return Lines.ContainsByPredicate([&Part](const FString& Line) { return Line.Contains(Part); });
		}
	};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningSceneTest, "VoxShow.Serata.Scena",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningSceneTest::RunTest(const FString& Parameters)
{
	using namespace VoxEveningTests;
	const FVoxDubPack Pack = MakePack();
	const FVoxEveningScene Scene = FVoxEveningScene::FromPack(Pack);
	TestEqual(TEXT("quattro battute"), Scene.Clips.Num(), 4);
	TestEqual(TEXT("tre personaggi"), Scene.Characters.Num(), 3);
	TestEqual(TEXT("impronta di 32 cifre"), Scene.Print.Len(), 32);

	// Un altro PC: cartella e titolo diversi, stessa scena.
	FVoxDubPack Other = Pack;
	Other.Key = TEXT("originale:Altra cartella");
	Other.Title = TEXT("Prova (copia)");
	TestEqual(TEXT("stessa scena su un altro PC"), FVoxEveningScene::FromPack(Other).Print, Scene.Print);

	// Un tempo diverso di un millesimo, o un personaggio diverso: un'altra scena.
	FVoxDubPack Moved = Pack;
	Moved.Clips[2].Timestamps[0] += 0.001;
	TestTrue(TEXT("un tempo diverso"), FVoxEveningScene::FromPack(Moved).Print != Scene.Print);
	FVoxDubPack Renamed = Pack;
	Renamed.Clips[1].Characters = { TEXT("Quattro") };
	TestTrue(TEXT("un personaggio diverso"), FVoxEveningScene::FromPack(Renamed).Print != Scene.Print);

	// Un pack senza battute non è una scena.
	TestFalse(TEXT("senza battute"), FVoxEveningScene::FromPack(FVoxDubPack()).IsSet());
	// Una percentuale appartiene al trasferimento della scena su quella connessione.
	FEvening E;
	E.Join(TEXT("h"), TEXT("Host"), true, 0.0);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);
	E.SelectScene(TEXT("h"), Scene);
	E.SetHasScene(TEXT("g"), FString(), 35);
	TestEqual(TEXT("la scena arriva"), E.View().FindPlayer(TEXT("g"))->SceneLoad, 35);
	E.Leave(TEXT("g"), 1.0);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 2.0);
	TestEqual(TEXT("il rientro attende la nuova misura"), E.View().FindPlayer(TEXT("g"))->SceneLoad, -1);
	E.SetHasScene(TEXT("g"), FString(), 60);
	E.SelectScene(TEXT("h"), FVoxEveningScene::FromPack(Moved));
	TestEqual(TEXT("la seconda scena non eredita la percentuale"), E.View().FindPlayer(TEXT("g"))->SceneLoad, -1);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningCastTest, "VoxShow.Serata.Cast",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningCastTest::RunTest(const FString& Parameters)
{
	using namespace VoxEveningTests;
	FEvening E;
	const FVoxEveningScene Scene = FVoxEveningScene::FromPack(MakePack());
	E.Join(TEXT("h"), TEXT("Host"), true, 0.0);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);

	TestEqual(TEXT("prima della scena"), E.Claim(TEXT("g"), TEXT("Uno"), FString(), false), FString(TEXT("I personaggi si scelgono in attesa.")));
	TestEqual(TEXT("l'ospite non sceglie la scena"), E.SelectScene(TEXT("g"), Scene), FString(TEXT("La scena la sceglie l'host.")));
	TestEqual(TEXT("l'host sì"), E.SelectScene(TEXT("h"), Scene), FString());

	TestEqual(TEXT("l'ospite prende Uno"), E.Claim(TEXT("g"), TEXT("Uno"), FString(), false), FString());
	TestEqual(TEXT("l'host prende Due"), E.Claim(TEXT("h"), TEXT("Due"), FString(), false), FString());
	TestEqual(TEXT("Due è già preso"), E.Claim(TEXT("g"), TEXT("Due"), FString(), false), FString(TEXT("Due l'ha già preso Host.")));
	TestEqual(TEXT("lasciare uno non suo non fa niente"), E.Claim(TEXT("g"), TEXT("Due"), FString(), true), FString());
	TestEqual(TEXT("Due resta all'host"), E.View().ClaimOf(TEXT("Due")), FString(TEXT("h")));
	TestEqual(TEXT("l'ospite non dà personaggi"), E.Claim(TEXT("g"), TEXT("Tre"), TEXT("h"), false), FString(TEXT("Solo l'host dà i personaggi agli altri.")));
	TestEqual(TEXT("personaggio che non c'è"), E.Claim(TEXT("g"), TEXT("Nessuno"), FString(), false), FString(TEXT("Nella scena non c'è «Nessuno».")));
	TestEqual(TEXT("l'host dà Tre all'ospite"), E.Claim(TEXT("h"), TEXT("Tre"), TEXT("g"), false), FString());
	TestEqual(TEXT("Tre all'ospite"), E.View().ClaimOf(TEXT("Tre")), FString(TEXT("g")));
	TestEqual(TEXT("l'host lo toglie"), E.Claim(TEXT("h"), TEXT("Tre"), FString(), true), FString());
	TestEqual(TEXT("Tre libero"), E.View().ClaimOf(TEXT("Tre")), FString());
	TestEqual(TEXT("l'ospite lascia Uno"), E.Claim(TEXT("g"), TEXT("Uno"), FString(), true), FString());
	TestEqual(TEXT("e lo riprende"), E.Claim(TEXT("g"), TEXT("Uno"), FString(), false), FString());

	// Chi è uscito non tiene il posto: un altro può prendere il suo personaggio.
	E.Join(TEXT("x"), TEXT("Terzo"), false, 0.0);
	TestEqual(TEXT("Terzo prende Tre"), E.Claim(TEXT("x"), TEXT("Tre"), FString(), false), FString());
	E.Leave(TEXT("x"), 1.0);
	TestEqual(TEXT("l'ospite prende Tre di chi è uscito"), E.Claim(TEXT("g"), TEXT("Tre"), FString(), false), FString());
	TestEqual(TEXT("l'host non dà a chi è uscito"), E.Claim(TEXT("h"), TEXT("Due"), TEXT("x"), false), FString(TEXT("Quel giocatore non è nella serata.")));

	// Una scena nuova azzera il cast.
	E.SelectScene(TEXT("h"), Scene);
	TestEqual(TEXT("scena nuova, cast vuoto"), E.View().Claims.Num(), 0);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningRoundTest, "VoxShow.Serata.Giro",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningRoundTest::RunTest(const FString& Parameters)
{
	using namespace VoxEveningTests;
	FEvening E;
	const FVoxEveningScene Scene = FVoxEveningScene::FromPack(MakePack());
	E.Join(TEXT("h"), TEXT("Host"), true, 0.0);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);
	E.SelectScene(TEXT("h"), Scene);

	// Il via: senza cast, senza la scena su tutti i PC, con un timer sbagliato.
	E.SetHasScene(TEXT("h"), Scene.Print);
	TestEqual(TEXT("l'ospite non ha la scena"), E.Start(TEXT("h"), 0, 10.0), FString(TEXT("Non hanno ancora la scena: Ospite.")));
	E.SetHasScene(TEXT("g"), TEXT("un'altra"));
	TestEqual(TEXT("ne ha un'altra"), E.Start(TEXT("h"), 0, 10.0), FString(TEXT("Non hanno ancora la scena: Ospite.")));
	E.SetHasScene(TEXT("g"), Scene.Print);
	TestEqual(TEXT("senza cast"), E.Start(TEXT("h"), 0, 10.0), FString(TEXT("Nessuno ha preso un personaggio: sceglietene almeno uno.")));
	E.Claim(TEXT("g"), TEXT("Uno"), FString(), false);
	E.Claim(TEXT("h"), TEXT("Due"), FString(), false);
	TestEqual(TEXT("l'ospite non dà il via"), E.Start(TEXT("g"), 0, 10.0), FString(TEXT("Il via lo dà l'host.")));
	TestEqual(TEXT("timer troppo lungo"), E.Start(TEXT("h"), 500, 10.0), FString(TEXT("Il timer va da 0 (nessuno) a 120 minuti.")));
	TestEqual(TEXT("via"), E.Start(TEXT("h"), 0, 10.0), FString());

	// Ogni battuta a chi ha il primo dei suoi personaggi: la 04 è di Tre (nessuno) e Uno, quindi dell'ospite.
	const FVoxEveningView& V = E.View();
	TestTrue(TEXT("doppiaggio"), V.Phase == EVoxEveningPhase::Doppiaggio);
	TestEqual(TEXT("01 all'ospite"), V.OwnerOf(TEXT("01_Uno")), FString(TEXT("g")));
	TestEqual(TEXT("02 all'host"), V.OwnerOf(TEXT("02_Due")), FString(TEXT("h")));
	TestEqual(TEXT("04 all'ospite, dal secondo personaggio"), V.OwnerOf(TEXT("04_Tre")), FString(TEXT("g")));
	TestEqual(TEXT("tre battute all'ospite"), V.FindPlayer(TEXT("g"))->Lines, 3);
	TestEqual(TEXT("una all'host"), V.FindPlayer(TEXT("h"))->Lines, 1);
	TestEqual(TEXT("cast chiuso"), E.Claim(TEXT("g"), TEXT("Tre"), FString(), false), FString(TEXT("I personaggi si scelgono in attesa.")));
	TestEqual(TEXT("scena chiusa"), E.SelectScene(TEXT("h"), Scene), FString(TEXT("La scena si sceglie in attesa.")));

	// Le take: solo le proprie, e solo mentre si doppia.
	TestEqual(TEXT("battuta dell'host"), E.TakeRefusal(TEXT("g"), TEXT("02_Due")), FString(TEXT("questa battuta non è tua")));
	TestEqual(TEXT("battuta che non c'è"), E.TakeRefusal(TEXT("g"), TEXT("99")), FString(TEXT("questa battuta non è tua")));
	TestEqual(TEXT("la sua"), E.TakeRefusal(TEXT("g"), TEXT("01_Uno")), FString());
	E.TakeArrived(TEXT("g"), TEXT("01_Uno"), TEXT("aaa"), 11.0);
	E.TakeArrived(TEXT("g"), TEXT("02_Due"), TEXT("non-sua"), 11.0);
	TestEqual(TEXT("una take dell'ospite"), V.FindPlayer(TEXT("g"))->Takes, 1);
	E.TakeArrived(TEXT("g"), TEXT("01_Uno"), TEXT("bbb"), 12.0);
	TestEqual(TEXT("rifatta: sempre una"), V.FindPlayer(TEXT("g"))->Takes, 1);

	// Chi entra adesso guarda.
	E.Join(TEXT("t"), TEXT("Tardi"), false, 12.0);
	TestEqual(TEXT("chi entra tardi non ha battute"), V.FindPlayer(TEXT("t"))->Lines, 0);
	TestTrue(TEXT("e lo dice"), E.Said(TEXT("guarda fino alla scena dopo")));

	// L'host finisce, l'ospite no: si aspetta.
	E.TakeArrived(TEXT("h"), TEXT("02_Due"), TEXT("ccc"), 13.0);
	TestEqual(TEXT("l'host ha finito"), E.Done(TEXT("h"), true, 13.0), FString());
	E.Update(14.0);
	TestTrue(TEXT("si aspetta l'ospite"), V.Phase == EVoxEveningPhase::Doppiaggio);
	// L'ospite esce e rientra: ritrova le sue battute.
	E.Leave(TEXT("g"), 15.0);
	E.Update(15.0 + FVoxEvening::AwaySeconds - 1.0);
	TestTrue(TEXT("chi esce si aspetta"), V.Phase == EVoxEveningPhase::Doppiaggio);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 70.0);
	TestEqual(TEXT("rientrato con le sue battute"), V.FindPlayer(TEXT("g"))->Lines, 3);
	E.Update(200.0);
	TestTrue(TEXT("rientrato: si aspetta ancora"), V.Phase == EVoxEveningPhase::Doppiaggio);
	E.TakeArrived(TEXT("g"), TEXT("04_Tre"), TEXT("ddd"), 201.0);
	TestEqual(TEXT("l'ospite ha finito"), E.Done(TEXT("g"), true, 202.0), FString());

	// Tutti hanno finito: il rullo, con le take dove ci sono e l'originale altrove.
	TestTrue(TEXT("rullo"), V.Phase == EVoxEveningPhase::Rullo);
	TestEqual(TEXT("tutte le battute nel rullo"), V.Reel.Num(), 4);
	TestEqual(TEXT("01: la take rifatta"), V.Reel[0].B, FString(TEXT("bbb")));
	TestEqual(TEXT("02: la take dell'host"), V.Reel[1].B, FString(TEXT("ccc")));
	TestEqual(TEXT("03: originale"), V.Reel[2].B, FString());
	TestEqual(TEXT("04: la take dell'ospite"), V.Reel[3].B, FString(TEXT("ddd")));
	TestEqual(TEXT("a rullo pronto le take si rifiutano"), E.TakeRefusal(TEXT("g"), TEXT("03_Uno")), FString(TEXT("il doppiaggio è terminato")));

	// In attesa: il cast resta, le battute no.
	TestEqual(TEXT("l'ospite non torna in attesa"), E.BackToWaiting(TEXT("g")), FString(TEXT("In attesa si torna quando lo dice l'host.")));
	TestEqual(TEXT("l'host sì"), E.BackToWaiting(TEXT("h")), FString());
	TestTrue(TEXT("attesa"), V.Phase == EVoxEveningPhase::Attesa);
	TestEqual(TEXT("cast tenuto"), V.ClaimOf(TEXT("Uno")), FString(TEXT("g")));
	TestEqual(TEXT("niente battute"), V.Assign.Num(), 0);
	TestEqual(TEXT("in attesa le take si rifiutano"), E.TakeRefusal(TEXT("g"), TEXT("01_Uno")), FString(TEXT("il doppiaggio non è cominciato")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningEndTest, "VoxShow.Serata.Fine",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningEndTest::RunTest(const FString& Parameters)
{
	using namespace VoxEveningTests;
	const FVoxEveningScene Scene = FVoxEveningScene::FromPack(MakePack());
	auto Ready = [&Scene](FEvening& E, int32 Minutes)
	{
		E.Join(TEXT("h"), TEXT("Host"), true, 0.0);
		E.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);
		E.SelectScene(TEXT("h"), Scene);
		E.SetHasScene(TEXT("h"), Scene.Print);
		E.SetHasScene(TEXT("g"), Scene.Print);
		E.Claim(TEXT("g"), TEXT("Uno"), FString(), false);
		E.Claim(TEXT("h"), TEXT("Due"), FString(), false);
		return E.Start(TEXT("h"), Minutes, 100.0);
	};

	// Il timer scade: montaggio. Chi non ha finito manda ancora le sue take; poi dice di aver finito.
	{
		FEvening E;
		TestEqual(TEXT("via con il timer"), Ready(E, 2), FString());
		TestEqual(TEXT("fine del timer"), E.View().Timer.EndSeconds, 100.0 + 120.0);
		TestEqual(TEXT("due minuti anche con orologio in ritardo"), E.View().Timer.SecondsLeft(99.1), 120);
		E.Update(219.0);
		TestTrue(TEXT("prima della fine"), E.View().Phase == EVoxEveningPhase::Doppiaggio);
		E.Update(220.0);
		TestTrue(TEXT("montaggio"), E.View().Phase == EVoxEveningPhase::Montaggio);
		TestTrue(TEXT("tempo scaduto"), E.Said(TEXT("tempo scaduto")));
		TestEqual(TEXT("una take in ritardo si tiene"), E.TakeRefusal(TEXT("g"), TEXT("01_Uno")), FString());
		E.TakeArrived(TEXT("g"), TEXT("01_Uno"), TEXT("eee"), 225.0);
		TestEqual(TEXT("in montaggio non si torna a doppiare"), E.Done(TEXT("g"), false, 226.0), FString(TEXT("Il doppiaggio è terminato.")));
		E.Done(TEXT("g"), true, 226.0);
		TestEqual(TEXT("chi ha finito non manda più"), E.TakeRefusal(TEXT("g"), TEXT("03_Uno")), FString(TEXT("il doppiaggio è terminato")));
		E.Done(TEXT("h"), true, 227.0);
		TestTrue(TEXT("rullo"), E.View().Phase == EVoxEveningPhase::Rullo);
		TestEqual(TEXT("con la take in ritardo"), E.View().Reel[0].B, FString(TEXT("eee")));
	}
	// Chi non dice mai di aver finito: dopo LateTakesSeconds si va avanti.
	{
		FEvening E;
		Ready(E, 1);
		E.Update(160.0);
		TestTrue(TEXT("montaggio"), E.View().Phase == EVoxEveningPhase::Montaggio);
		E.Update(160.0 + FVoxEvening::LateTakesSeconds - 1.0);
		TestTrue(TEXT("si aspetta ancora"), E.View().Phase == EVoxEveningPhase::Montaggio);
		E.Update(160.0 + FVoxEvening::LateTakesSeconds);
		TestTrue(TEXT("non si aspetta più"), E.View().Phase == EVoxEveningPhase::Rullo);
		TestTrue(TEXT("e dice chi"), E.Said(TEXT("non aspetto più Host, Ospite")));
	}
	// Chi esce e non torna: dopo AwaySeconds le sue battute restano originali.
	{
		FEvening E;
		Ready(E, 0);
		E.Done(TEXT("h"), true, 101.0);
		E.Leave(TEXT("g"), 110.0);
		E.Update(110.0 + FVoxEvening::AwaySeconds - 0.5);
		TestTrue(TEXT("si aspetta chi è uscito"), E.View().Phase == EVoxEveningPhase::Doppiaggio);
		E.Update(110.0 + FVoxEvening::AwaySeconds);
		TestTrue(TEXT("poi il rullo"), E.View().Phase == EVoxEveningPhase::Rullo);
		TestEqual(TEXT("le sue battute originali"), E.View().Reel[0].B, FString());
	}
	// L'host chiude: montaggio; chiude ancora: rullo.
	{
		FEvening E;
		Ready(E, 0);
		TestEqual(TEXT("l'ospite non chiude"), E.EndDubbing(TEXT("g"), 101.0), FString(TEXT("Il doppiaggio lo chiude l'host.")));
		E.EndDubbing(TEXT("h"), 101.0);
		TestTrue(TEXT("montaggio"), E.View().Phase == EVoxEveningPhase::Montaggio);
		E.EndDubbing(TEXT("h"), 102.0);
		TestTrue(TEXT("rullo"), E.View().Phase == EVoxEveningPhase::Rullo);
		TestEqual(TEXT("e poi niente da chiudere"), E.EndDubbing(TEXT("h"), 103.0), FString(TEXT("Il doppiaggio non è in corso.")));
	}
	// Chi ha finito può tornare a doppiare finché il doppiaggio è aperto.
	{
		FEvening E;
		Ready(E, 0);
		E.Done(TEXT("g"), true, 101.0);
		E.Done(TEXT("g"), false, 102.0);
		E.Done(TEXT("h"), true, 103.0);
		TestTrue(TEXT("l'ospite è tornato a doppiare"), E.View().Phase == EVoxEveningPhase::Doppiaggio);
		TestEqual(TEXT("in attesa non si finisce"), FEvening().Done(TEXT("h"), true, 0.0), FString(TEXT("L'host non ti conosce ancora.")));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningShowTest, "VoxShow.Serata.Proiezione",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningShowTest::RunTest(const FString& Parameters)
{
	// Il rullo e il cinema (compito 021): il rullo ha un'impronta, ogni PC dice quanto è pronto, l'host lo monta e la
	// proiezione parte quando tutti i presenti sono pronti (o dopo un minuto: i ritardatari entrano in corsa).
	using namespace VoxEveningTests;
	const FVoxEveningScene Scene = FVoxEveningScene::FromPack(MakePack());
	double Clock = 1000.0;
	FEvening E;
	E.ShowClock = [&Clock]() { return Clock; };
	const FVoxEveningView& V = E.View();
	E.Join(TEXT("h"), TEXT("Host"), true, 0.0);
	E.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);
	E.SelectScene(TEXT("h"), Scene);
	E.SetHasScene(TEXT("h"), Scene.Print);
	E.SetHasScene(TEXT("g"), Scene.Print);
	E.Claim(TEXT("g"), TEXT("Uno"), FString(), false);
	E.Claim(TEXT("h"), TEXT("Due"), FString(), false);
	TestEqual(TEXT("prima del rullo non si monta"), E.MountReel(TEXT("h"), 5.0), FString(TEXT("Il rullo non è ancora pronto.")));
	E.Start(TEXT("h"), 0, 10.0);
	TestTrue(TEXT("in doppiaggio niente rullo"), V.ReelPrint.IsEmpty());
	E.TakeArrived(TEXT("g"), TEXT("01_Uno"), TEXT("aaa"), 11.0);
	E.TakeArrived(TEXT("h"), TEXT("02_Due"), TEXT("bbb"), 11.0);
	E.Done(TEXT("h"), true, 12.0);
	E.Done(TEXT("g"), true, 12.0);
	TestTrue(TEXT("rullo"), V.Phase == EVoxEveningPhase::Rullo);
	const FString Print = V.ReelPrint;
	TestEqual(TEXT("il rullo ha un'impronta"), Print.Len(), 24);
	TestEqual(TEXT("nessuno ha ancora detto niente"), V.FindPlayer(TEXT("g"))->ReelLoad, -1);

	// Quanto è pronto ogni PC: solo per questo rullo.
	E.SetReelLoad(TEXT("g"), TEXT("un altro rullo"), 100);
	TestEqual(TEXT("un altro rullo non conta"), V.FindPlayer(TEXT("g"))->ReelLoad, -1);
	E.SetReelLoad(TEXT("g"), Print, 40);
	TestEqual(TEXT("ospite al 40%"), V.FindPlayer(TEXT("g"))->ReelLoad, 40);
	E.SetReelLoad(TEXT("h"), Print, 100);

	// Montare: solo l'host, una volta.
	TestEqual(TEXT("l'ospite non monta"), E.MountReel(TEXT("g"), 20.0), FString(TEXT("Il rullo lo monta l'host.")));
	TestFalse(TEXT("prima si passa dal banco"), E.MountReel(TEXT("h"), 20.0).IsEmpty());
	TestFalse(TEXT("il rullo rimane al banco se ci prova l'ospite"), E.PickUpReel(TEXT("g")).IsEmpty() || V.bReelHeld);
	TestTrue(TEXT("l'host prende il rullo"), E.PickUpReel(TEXT("h")).IsEmpty() && V.bReelHeld);
	TestFalse(TEXT("il banco non consegna un secondo rullo"), E.PickUpReel(TEXT("h")).IsEmpty());
	TestTrue(TEXT("nessun via finché è in mano"), V.Phase == EVoxEveningPhase::Rullo && !V.bShowWaiting && V.ShowStart == 0.);
	TestEqual(TEXT("l'host monta"), E.MountReel(TEXT("h"), 20.0), FString());
	TestFalse(TEXT("la mano è libera"), V.bReelHeld);
	TestTrue(TEXT("proiezione"), V.Phase == EVoxEveningPhase::Proiezione);
	TestTrue(TEXT("si aspetta l'ospite"), V.bShowWaiting);
	TestEqual(TEXT("non parte ancora"), V.ShowStart, 0.0);
	TestEqual(TEXT("già montato"), E.MountReel(TEXT("h"), 21.0), FString(TEXT("Il rullo è già sul proiettore.")));
	// Revisione di Astra (#25): rivedere mentre si aspetta non fa partire prima.
	TestEqual(TEXT("fermare non annulla il caricamento"), E.StopShow(TEXT("h")), FString(TEXT("La proiezione parte quando tutti hanno il rullo.")));
	TestEqual(TEXT("rivedere non anticipa la prima partenza"), E.ReplayShow(TEXT("h")), FString(TEXT("La proiezione parte quando tutti hanno il rullo.")));
	TestTrue(TEXT("si aspetta sempre l'ospite"), V.bShowWaiting);
	TestEqual(TEXT("e non parte"), V.ShowStart, 0.0);
	TestEqual(TEXT("in proiezione le take si rifiutano"), E.TakeRefusal(TEXT("g"), TEXT("01_Uno")), FString(TEXT("il doppiaggio è terminato")));
	E.Update(30.0);
	TestTrue(TEXT("si aspetta ancora"), V.bShowWaiting);

	// L'ospite è pronto: parte dopo i tre bip, sull'orologio dell'host.
	E.SetReelLoad(TEXT("g"), Print, 100);
	E.Update(31.0);
	TestFalse(TEXT("non si aspetta più"), V.bShowWaiting);
	TestEqual(TEXT("parte tra 3,5 s"), V.ShowStart, Clock + FVoxEvening::ShowLead);
	TestTrue(TEXT("e lo dice"), E.Said(TEXT("tutti sono pronti")));
	const int32 FirstPlay = V.ShowPlay;

	// Rivedere: da capo, con un numero nuovo; fermare.
	Clock = 1100.0;
	TestEqual(TEXT("l'ospite non rivede"), E.ReplayShow(TEXT("g")), FString(TEXT("Si rivede quando lo dice l'host.")));
	TestEqual(TEXT("l'host rivede"), E.ReplayShow(TEXT("h")), FString());
	TestEqual(TEXT("di nuovo da capo"), V.ShowStart, 1100.0 + FVoxEvening::ShowLead);
	TestEqual(TEXT("un giro nuovo"), V.ShowPlay, FirstPlay + 1);
	TestEqual(TEXT("l'ospite non ferma"), E.StopShow(TEXT("g")), FString(TEXT("La proiezione la ferma l'host.")));
	TestEqual(TEXT("l'host ferma"), E.StopShow(TEXT("h")), FString());
	TestEqual(TEXT("fermo"), V.ShowStart, 0.0);
	TestEqual(TEXT("fermare cambia il giro"), V.ShowPlay, FirstPlay + 2);
	TestTrue(TEXT("resta sul proiettore"), V.Phase == EVoxEveningPhase::Proiezione);
	TestEqual(TEXT("fermo due volte non fa niente"), E.StopShow(TEXT("h")), FString());
	TestEqual(TEXT("stesso giro"), V.ShowPlay, FirstPlay + 2);
	TestEqual(TEXT("e si rivede"), E.ReplayShow(TEXT("h")), FString());

	// In attesa: niente rullo, niente proiezione, e quanto era pronto si dimentica.
	E.BackToWaiting(TEXT("h"));
	TestTrue(TEXT("attesa"), V.Phase == EVoxEveningPhase::Attesa);
	TestTrue(TEXT("niente rullo"), V.ReelPrint.IsEmpty());
	TestEqual(TEXT("niente proiezione"), V.ShowStart, 0.0);
	TestEqual(TEXT("pronto dimenticato"), V.FindPlayer(TEXT("g"))->ReelLoad, -1);
	TestEqual(TEXT("fuori dal proiettore non si ferma"), E.StopShow(TEXT("h")), FString(TEXT("Il rullo non è sul proiettore.")));

	// Un altro giro con un ospite che non si prepara: dopo un minuto si parte senza di lui; e chi è uscito non si aspetta.
	{
		FEvening L;
		L.ShowClock = [&Clock]() { return Clock; };
		L.Join(TEXT("h"), TEXT("Host"), true, 0.0);
		L.Join(TEXT("g"), TEXT("Ospite"), false, 0.0);
		L.Join(TEXT("x"), TEXT("Terzo"), false, 0.0);
		L.SelectScene(TEXT("h"), Scene);
		for (const TCHAR* Key : { TEXT("h"), TEXT("g"), TEXT("x") })
		{
			L.SetHasScene(Key, Scene.Print);
		}
		L.Claim(TEXT("h"), TEXT("Due"), FString(), false);
		L.Start(TEXT("h"), 0, 10.0);
		L.Done(TEXT("h"), true, 11.0);
		TestTrue(TEXT("rullo con la sola take dell'host"), L.View().Phase == EVoxEveningPhase::Rullo);
		const FString Other = L.View().ReelPrint;
		TestTrue(TEXT("un rullo con take diverse ha un'altra impronta"), Other != Print);
		L.SetReelLoad(TEXT("h"), Other, 100);
		L.SetReelLoad(TEXT("x"), Other, 100);
		L.PickUpReel(TEXT("h"));
		L.MountReel(TEXT("h"), 100.0);
		L.Leave(TEXT("x"), 101.0);
		L.Update(100.0 + FVoxEvening::ShowWaitSeconds - 1.0);
		TestTrue(TEXT("si aspetta l'ospite per un minuto"), L.View().bShowWaiting);
		Clock = 2000.0;
		L.Update(100.0 + FVoxEvening::ShowWaitSeconds);
		TestFalse(TEXT("poi si parte"), L.View().bShowWaiting);
		TestEqual(TEXT("sull'orologio dell'host"), L.View().ShowStart, 2000.0 + FVoxEvening::ShowLead);
		TestTrue(TEXT("e si dice chi entra in corsa"), L.Said(TEXT("non aspetto più Ospite, entra in corsa")));
		TestFalse(TEXT("chi è uscito non si nomina"), L.Said(TEXT("Terzo, entra")) || L.Said(TEXT("Ospite, Terzo")));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEveningDoneIntentTest, "VoxShow.Serata.HoFinito",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEveningDoneIntentTest::RunTest(const FString& Parameters)
{
	// «Ho finito» sul PC di chi doppia, come lo usa UVoxEveningClient a ogni giro del suo tick (revisione di Astra, #18).
	{
		// Parte quando le take sono all'host, si rimanda ogni due secondi, la conferma la consuma.
		FVoxDoneIntent Done;
		Done.Request(TEXT("A"), 1);
		TestFalse(TEXT("take ancora in viaggio: aspetta"), Done.Poll(TEXT("A"), 1, false, true, 10.0));
		TestTrue(TEXT("take arrivate: parte"), Done.Poll(TEXT("A"), 1, false, false, 10.5));
		TestFalse(TEXT("non due volte in due secondi"), Done.Poll(TEXT("A"), 1, false, false, 11.0));
		TestTrue(TEXT("dopo due secondi, se l'host non l'ha preso, di nuovo"), Done.Poll(TEXT("A"), 1, false, false, 12.6));
		TestFalse(TEXT("l'host conferma"), Done.Poll(TEXT("A"), 1, true, false, 13.0));
		TestFalse(TEXT("consumato"), Done.IsWanted());
		// «Vox.Finito no» dopo la conferma: l'host riapre; il client non deve dire di nuovo «ho finito».
		TestFalse(TEXT("riaperto: non riparte da solo, nemmeno dopo tanto"), Done.Poll(TEXT("A"), 1, false, false, 30.0));
	}
	{
		// «Vox.Finito no» mentre «ho finito» aspetta ancora le take: non parte più.
		FVoxDoneIntent Done;
		Done.Request(TEXT("A"), 1);
		TestFalse(TEXT("in coda"), Done.Poll(TEXT("A"), 1, false, true, 10.0));
		Done.Cancel();
		TestFalse(TEXT("annullato: le take arrivano e non parte"), Done.Poll(TEXT("A"), 1, false, false, 15.0));
	}
	{
		// Due serate di fila con un doppiatore solo: il giro 1 della seconda non si chiude da solo.
		FVoxDoneIntent Done;
		Done.Request(TEXT("A"), 1);
		TestTrue(TEXT("serata A, giro 1: parte"), Done.Poll(TEXT("A"), 1, false, false, 10.0));
		TestFalse(TEXT("confermato"), Done.Poll(TEXT("A"), 1, true, false, 11.0));
		TestFalse(TEXT("serata B, giro 1: niente"), Done.Poll(TEXT("B"), 1, false, false, 100.0));
		// Anche se in A non era stato confermato: in B non vale.
		FVoxDoneIntent Stale;
		Stale.Request(TEXT("A"), 1);
		TestFalse(TEXT("di un'altra serata: buttato"), Stale.Poll(TEXT("B"), 1, false, false, 100.0));
		TestFalse(TEXT("e non torna"), Stale.Poll(TEXT("A"), 1, false, false, 101.0));
		// E nemmeno in un altro giro della stessa serata.
		FVoxDoneIntent Round;
		Round.Request(TEXT("A"), 1);
		TestFalse(TEXT("giro 2: buttato"), Round.Poll(TEXT("A"), 2, false, false, 10.0));
	}
	{
		// Chiederlo di nuovo mentre aspetta non rimanda prima del tempo.
		FVoxDoneIntent Done;
		Done.Request(TEXT("A"), 1);
		TestTrue(TEXT("parte"), Done.Poll(TEXT("A"), 1, false, false, 10.0));
		Done.Request(TEXT("A"), 1);
		TestFalse(TEXT("la stessa richiesta non azzera l'attesa"), Done.Poll(TEXT("A"), 1, false, false, 10.5));
	}
	return true;
}
