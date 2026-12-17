#include "Game/VoxEvening.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Scene/VoxComputerPage.h"
#include "UI/VoxUiTokens.h"

// Il computer della stanza (compito 026), senza mondo: che cosa mostra lo schermo e quali pulsanti offre, per l'host e
// per un ospite, in ogni fase, nella propria stanza, in una libera e in una altrui. E i token di Astra.

namespace VoxComputerTests
{
	const TCHAR* const Host = TEXT("host-key");
	const TCHAR* const Guest = TEXT("ospite-key");

	FVoxEveningView MakeView()
	{
		FVoxEveningView View;
		FVoxEveningPlayer& H = View.Players.AddDefaulted_GetRef();
		H.Key = Host;
		H.Name = TEXT("Anna");
		H.bHost = true;
		H.Room = TEXT("stanza_1");
		FVoxEveningPlayer& G = View.Players.AddDefaulted_GetRef();
		G.Key = Guest;
		G.Name = TEXT("Bruno");
		G.Room = TEXT("stanza_2");
		return View;
	}

	void SetScene(FVoxEveningView& View)
	{
		View.Scene.Key = TEXT("voxshow:prova");
		View.Scene.Title = TEXT("Prova");
		View.Scene.Print = TEXT("0123456789abcdef0123456789abcdef");
		const TCHAR* Who[] = { TEXT("Uno"), TEXT("Due"), TEXT("Uno"), TEXT("Tre") };
		for (int32 Index = 0; Index < 4; ++Index)
		{
			FVoxEveningClip& Clip = View.Scene.Clips.AddDefaulted_GetRef();
			Clip.Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			Clip.Characters = { Who[Index] };
			Clip.At = 1.0 + 2.0 * Index;
		}
		for (const TCHAR* Name : { TEXT("Uno"), TEXT("Due"), TEXT("Tre") })
		{
			FVoxEveningCharacter& Character = View.Scene.Characters.AddDefaulted_GetRef();
			Character.Name = Name;
			Character.Lines = FString(Name) == TEXT("Uno") ? 2 : 1;
		}
	}

	FVoxComputerInput Input(const FVoxEveningView& View, const FString& Me, const FString& Room)
	{
		FVoxComputerInput In;
		In.View = &View;
		In.Me = Me;
		In.Room = Room;
		In.Packs.Add({ TEXT("voxshow:prova"), TEXT("Prova"), 4, 3 });
		In.Packs.Add({ TEXT("voxshow:altra"), TEXT("Altra"), 10, 2 });
		In.ScenePackKey = View.Scene.IsSet() ? View.Scene.Key : FString();
		return In;
	}

	/** Le regole di ogni pagina: al massimo un pulsante ambra, e ogni pulsante con il suo Id. */
	void CheckShape(FAutomationTestBase& Test, const FString& What, const FVoxComputerPage& Page)
	{
		Test.TestTrue(What + TEXT(": al massimo un pulsante ambra"), Page.CountPrimary() <= 1);
		TSet<FString> Ids;
		for (const FVoxComputerButton* Button : Page.AllButtons())
		{
			Test.TestFalse(What + TEXT(": ogni pulsante ha un Id"), Button->Id.IsEmpty());
			Test.TestFalse(What + TEXT(": Id ripetuto ") + Button->Id, Ids.Contains(Button->Id));
			Ids.Add(Button->Id);
		}
	}

	bool Has(const FVoxComputerPage& Page, const FString& Id)
	{
		return Page.FindButton(Id) != nullptr;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxComputerPageWaitingTest, "VoxShow.Computer.Pagina.Attesa",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxComputerPageWaitingTest::RunTest(const FString& Parameters)
{
	using namespace VoxComputerTests;
	FVoxEveningView View = MakeView();

	// Senza scena: l'host vede i pack, il via è spento e dice perché.
	FVoxComputerPage Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("host senza scena"), Page);
	TestEqual(TEXT("si chiama come la stanza"), Page.Heading, FString(TEXT("Stanza 1")));
	TestTrue(TEXT("l'host usa il suo computer"), Page.bUsable);
	TestTrue(TEXT("i pack del suo PC"), Has(Page, TEXT("scena:voxshow:prova")) && Has(Page, TEXT("scena:voxshow:altra")));
	TestTrue(TEXT("il via c'è ed è ambra"), Has(Page, TEXT("via")) && Page.FindButton(TEXT("via"))->bPrimary);
	TestFalse(TEXT("ma spento"), Page.FindButton(TEXT("via"))->bEnabled);
	TestEqual(TEXT("perché"), Page.Note, FString(TEXT("Manca la scena.")));
	TestEqual(TEXT("sei scelte per il timer"), Page.Options.Num(), 6);

	// L'ospite aspetta.
	Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	CheckShape(*this, TEXT("ospite senza scena"), Page);
	TestEqual(TEXT("l'ospite aspetta la scena"), Page.Lead, FString(TEXT("L'host sta scegliendo la scena.")));
	TestEqual(TEXT("l'ospite non ha pulsanti"), Page.AllButtons().Num(), 0);

	// Scena scelta, l'ospite la sta prendendo.
	FVoxComputerInput In;
	SetScene(View);
	View.Players[0].bHasScene = true;
	View.Players[1].SceneLoad = 45;
	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("host con la scena"), Page);
	TestTrue(TEXT("la scena scelta è accesa"), Page.FindButton(TEXT("scena:voxshow:prova"))->bOn);
	In = Input(View, Host, TEXT("stanza_1"));
	In.Packs.Insert({ TEXT("voxshow:prima"), TEXT("Prima"), 3, 1 }, 0);
	TestEqual(TEXT("e sta in cima all'elenco"), VoxComputer::MakePage(In).Left.Rows[0].Name, FString(TEXT("Prova")));
	TestTrue(TEXT("dice chi non ha la scena"), Page.Note.Contains(TEXT("Bruno (45%)")));
	TestFalse(TEXT("il via aspetta"), Page.FindButton(TEXT("via"))->bEnabled);
	TestEqual(TEXT("tre personaggi"), Page.Right.Rows.Num(), 3);
	TestTrue(TEXT("l'host apre un personaggio"), Has(Page, TEXT("personaggio:Uno")));
	TestFalse(TEXT("senza aprirlo non lo dà"), Has(Page, FString::Printf(TEXT("dai:Uno:%s"), Guest)));

	// Tutti hanno la scena, nessuno ha un personaggio.
	View.Players[1].bHasScene = true;
	View.Players[1].SceneLoad = -1;
	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	TestEqual(TEXT("senza personaggi"), Page.Note, FString(TEXT("Nessuno ha un personaggio.")));

	// L'ospite prende Uno.
	FVoxComputerPage GuestPage = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	CheckShape(*this, TEXT("ospite con la scena"), GuestPage);
	TestTrue(TEXT("l'ospite può prendere Uno"), Has(GuestPage, TEXT("prendo:Uno")));
	TestFalse(TEXT("l'ospite non sceglie la scena"), Has(GuestPage, TEXT("scena:voxshow:prova")));
	TestFalse(TEXT("l'ospite non dà il via"), Has(GuestPage, TEXT("via")));
	View.Claims.Add({ TEXT("Uno"), Guest });
	GuestPage = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	TestTrue(TEXT("e poi lasciarlo"), Has(GuestPage, TEXT("lascio:Uno")) && !Has(GuestPage, TEXT("prendo:Uno")));

	// L'host apre Due e lo dà a sé.
	In = Input(View, Host, TEXT("stanza_1"));
	In.Selected = TEXT("Due");
	Page = VoxComputer::MakePage(In);
	CheckShape(*this, TEXT("host con Due aperto"), Page);
	TestTrue(TEXT("lo può dare a sé, all'ospite o a nessuno"), Has(Page, FString::Printf(TEXT("dai:Due:%s"), Host))
		&& Has(Page, FString::Printf(TEXT("dai:Due:%s"), Guest)) && Has(Page, TEXT("dai:Due:")));
	TestEqual(TEXT("a sé si dice «A me»"), Page.FindButton(FString::Printf(TEXT("dai:Due:%s"), Host))->Label, FString(TEXT("A me")));
	TestTrue(TEXT("Uno è dell'ospite"), Page.Right.Rows[0].State == TEXT("Bruno"));
	View.Claims.Add({ TEXT("Due"), Host });
	GuestPage = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	TestFalse(TEXT("l'ospite non prende quello dell'host"), Has(GuestPage, TEXT("prendo:Due")) || Has(GuestPage, TEXT("lascio:Due")));

	// Pronti: il via si accende con i minuti scelti.
	In = Input(View, Host, TEXT("stanza_1"));
	In.Minutes = 5;
	Page = VoxComputer::MakePage(In);
	const FVoxComputerButton* Go = Page.FindButton(TEXT("via"));
	TestTrue(TEXT("il via si accende"), Go && Go->bEnabled);
	TestEqual(TEXT("con i minuti scelti"), Go ? Go->N : -1, 5);
	TestTrue(TEXT("5 minuti accesi"), Page.FindButton(TEXT("timer:5"))->bOn);
	TestEqual(TEXT("quante battute si doppiano"), Page.Note, FString(TEXT("Si doppiano 3 battute su 4.")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxComputerPageRoomsTest, "VoxShow.Computer.Pagina.Stanze",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxComputerPageRoomsTest::RunTest(const FString& Parameters)
{
	using namespace VoxComputerTests;
	FVoxEveningView View = MakeView();
	SetScene(View);

	// Il computer di un altro: si guarda, non si usa.
	FVoxComputerPage Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_1")));
	CheckShape(*this, TEXT("stanza dell'host vista dall'ospite"), Page);
	TestFalse(TEXT("non si usa"), Page.bUsable);
	TestEqual(TEXT("dice di chi è"), Page.Lead, FString(TEXT("È la stanza di Anna.")));
	TestEqual(TEXT("nessun pulsante"), Page.AllButtons().Num(), 0);

	// Una stanza libera si prende.
	Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_3")));
	CheckShape(*this, TEXT("stanza libera"), Page);
	TestTrue(TEXT("si usa"), Page.bUsable);
	TestTrue(TEXT("si prende, in ambra"), Has(Page, TEXT("stanza")) && Page.FindButton(TEXT("stanza"))->bPrimary);
	TestEqual(TEXT("per la stanza 3"), Page.FindButton(TEXT("stanza"))->A, FString(TEXT("stanza_3")));
	TestTrue(TEXT("e dice quale si lascia"), Page.Note.Contains(TEXT("stanza 2")));

	// Chi la serata non conosce ancora, e senza serata.
	Page = VoxComputer::MakePage(Input(View, TEXT("nuovo"), TEXT("stanza_3")));
	TestFalse(TEXT("chi l'host non conosce non lo usa"), Page.bUsable);
	FVoxComputerInput None;
	None.Room = TEXT("stanza_4");
	Page = VoxComputer::MakePage(None);
	TestFalse(TEXT("senza serata non si usa"), Page.bUsable);
	TestEqual(TEXT("e dice come aprirla"), Page.Lead, FString(TEXT("Nessuna serata: aprila dal menu (Esc).")));
	TestEqual(TEXT("il nome della stanza"), VoxComputer::RoomName(TEXT("stanza_12")), FString(TEXT("Stanza 12")));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxComputerPagePhasesTest, "VoxShow.Computer.Pagina.Fasi",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxComputerPagePhasesTest::RunTest(const FString& Parameters)
{
	using namespace VoxComputerTests;
	FVoxEveningView View = MakeView();
	SetScene(View);
	View.Claims = { { TEXT("Uno"), Guest }, { TEXT("Due"), Host } };
	View.Phase = EVoxEveningPhase::Doppiaggio;
	View.TimerEnd = 1234.5;
	View.Players[0].Lines = 1;
	View.Players[1].Lines = 2;
	View.Players[1].Takes = 1;

	FVoxComputerPage Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	CheckShape(*this, TEXT("doppiaggio, ospite"), Page);
	TestEqual(TEXT("il timer"), Page.TimerEnd, 1234.5);
	TestTrue(TEXT("«ho finito» in ambra"), Has(Page, TEXT("finito")) && Page.FindButton(TEXT("finito"))->bPrimary);
	TestFalse(TEXT("l'ospite non chiude"), Has(Page, TEXT("chiudi")));
	TestEqual(TEXT("i suoi personaggi"), Page.Left.Rows.Num(), 1);
	TestEqual(TEXT("a che punto sono tutti"), Page.Right.Rows.Num(), 2);
	TestTrue(TEXT("le sue take"), Page.Right.Rows[1].Detail.Contains(TEXT("1 take su 2 battute")));

	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("doppiaggio, host"), Page);
	TestTrue(TEXT("l'host chiude il doppiaggio"), Has(Page, TEXT("chiudi")) && Page.FindButton(TEXT("chiudi"))->Label == TEXT("Chiudi il doppiaggio"));

	View.Players[1].bDone = true;
	Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	TestTrue(TEXT("chi ha finito può tornare a doppiare"), Has(Page, TEXT("nonfinito")) && !Has(Page, TEXT("finito")));

	View.Phase = EVoxEveningPhase::Montaggio;
	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("montaggio, host"), Page);
	TestEqual(TEXT("nel montaggio non si aspetta più"), Page.FindButton(TEXT("chiudi"))->Label, FString(TEXT("Non aspettare più")));
	TestEqual(TEXT("nel montaggio niente timer"), Page.TimerEnd, 0.0);

	View.Phase = EVoxEveningPhase::Rullo;
	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("rullo, host"), Page);
	TestTrue(TEXT("l'host proietta, in ambra"), Has(Page, TEXT("proietta")) && Page.FindButton(TEXT("proietta"))->bPrimary);
	TestTrue(TEXT("o torna in attesa"), Has(Page, TEXT("inattesa")));
	Page = VoxComputer::MakePage(Input(View, Guest, TEXT("stanza_2")));
	TestEqual(TEXT("l'ospite aspetta il cinema"), Page.AllButtons().Num(), 0);

	View.Phase = EVoxEveningPhase::Proiezione;
	View.bShowWaiting = true;
	Page = VoxComputer::MakePage(Input(View, Host, TEXT("stanza_1")));
	CheckShape(*this, TEXT("proiezione, host"), Page);
	TestTrue(TEXT("ferma e un altro giro"), Has(Page, TEXT("ferma")) && Has(Page, TEXT("inattesa")));
	TestFalse(TEXT("si rivede solo dopo la prima partenza"), Page.FindButton(TEXT("rivedi"))->bEnabled);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxComputerTokensTest, "VoxShow.Computer.Token",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxComputerTokensTest::RunTest(const FString& Parameters)
{
	FString Json;
	if (!TestTrue(TEXT("c'è Data/ui-token.json"), FFileHelper::LoadFileToString(Json, *FVoxUiTokens::FilePath())))
	{
		return false;
	}
	FVoxUiTokens Read;
	const FString Error = FVoxUiTokens::Parse(Json, Read);
	TestEqual(TEXT("il file si legge tutto"), Error, FString());
	TestEqual(TEXT("la copia nel gioco è uguale al file (se Astra cambia i token, aggiorna FVoxUiTokens::Defaults)"),
		FVoxUiTokens::Defaults().Describe(), Read.Describe());
	FVoxUiTokens Broken;
	TestFalse(TEXT("un file senza colori non va"), FVoxUiTokens::Parse(TEXT("{\"version\":1}"), Broken).IsEmpty());
	return true;
}
