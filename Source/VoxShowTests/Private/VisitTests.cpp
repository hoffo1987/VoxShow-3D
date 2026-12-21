#include "Game/VoxEvening.h"
#include "Game/VoxPlayerState.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxVisitTest, "VoxShow.Doppiaggio.Visite",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxVisitTest::RunTest(const FString& Parameters)
{
	FVoxEveningView View;
	View.Round = 4;
	View.Phase = EVoxEveningPhase::Doppiaggio;
	FVoxEveningPlayer& Player = View.Players.AddDefaulted_GetRef();
	Player.Key = TEXT("a");
	Player.Room = TEXT("stanza_2");
	const FName Here(*Player.Room);
	const FName Elsewhere(TEXT("stanza_3"));
	FVoxEveningClip& Line = View.Scene.Clips.AddDefaulted_GetRef();
	Line.Id = TEXT("03_Uno");
	Line.At = 10.0;
	View.Assign.Add(FVoxEveningPair{ Line.Id, Player.Key });

	FVoxVisitCue Cue;
	TestFalse(TEXT("stanza altrui"), Cue.Start(View, Player.Key, Elsewhere, 4, Line.Id, 100., 3., 100.1));
	TestFalse(TEXT("giro vecchio"), Cue.Start(View, Player.Key, Here, 3, Line.Id, 100., 3., 100.1));
	TestFalse(TEXT("battuta inesistente"), Cue.Start(View, Player.Key, Here, 4, TEXT("x"), 100., 3., 100.1));
	View.Assign[0].B = TEXT("b");
	TestFalse(TEXT("battuta altrui"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 100., 3., 100.1));
	View.Assign[0].B = Player.Key;
	TestFalse(TEXT("troppo indietro"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 97., 3., 100.1));
	TestFalse(TEXT("troppo avanti"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 102., 3., 100.1));
	TestFalse(TEXT("più lunga di una take"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 100., 61., 100.1));
	TestTrue(TEXT("take consentita"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 100., 3., 100.1));
	TestFalse(TEXT("un solo annuncio per take"), Cue.Start(View, Player.Key, Here, 4, Line.Id, 100.2, 3., 100.3));
	double Zero = 0.0;
	constexpr double Delay = FVoxVisitCue::LiveDelay;
	TestTrue(TEXT("prepara già il quadro"), Cue.Sample(View, Player.Key, Here, false, 100.1, Delay, Zero));
	TestTrue(TEXT("parte dal secondo 9 dopo 400 ms"), FMath::IsNearlyEqual(100.4 - Zero, 9.0));
	TestTrue(TEXT("entro a metà"), Cue.Sample(View, Player.Key, Here, false, 101.9, Delay, Zero));
	TestTrue(TEXT("senza ricominciare"), FMath::IsNearlyEqual(101.9 - Zero, 10.5));
	TestTrue(TEXT("ritardo misurato"), Cue.Sample(View, Player.Key, Here, false, 101.9, 0.15, Zero));
	TestTrue(TEXT("con la sua voce"), FMath::IsNearlyEqual(101.9 - Zero, 10.75));
	TestFalse(TEXT("fuori dalla stanza"), Cue.Sample(View, Player.Key, Elsewhere, false, 101., Delay, Zero));
	TestFalse(TEXT("sto registrando"), Cue.Sample(View, Player.Key, Here, true, 101., Delay, Zero));
	TestTrue(TEXT("finisce la coda"), Cue.Sample(View, Player.Key, Here, false, 103.39, Delay, Zero));
	TestFalse(TEXT("si spegne anche senza stop"), Cue.Sample(View, Player.Key, Here, false, 103.41, Delay, Zero));
	Cue.Ends = 101.0;
	TestTrue(TEXT("stop anticipato con coda"), Cue.Sample(View, Player.Key, Here, false, 101.35, Delay, Zero));
	TestFalse(TEXT("stop anticipato"), Cue.Sample(View, Player.Key, Here, false, 101.45, Delay, Zero));
	Player.bHere = false;
	TestFalse(TEXT("chi registra esce dalla serata"), Cue.Sample(View, Player.Key, Here, false, 101., Delay, Zero));
	Player.bHere = true;
	Line.At = 0.3;
	TestTrue(TEXT("prima battuta vicina allo zero"), Cue.Sample(View, Player.Key, Here, false, 100.4, Delay, Zero));
	TestTrue(TEXT("il video non va sotto zero"), FMath::IsNearlyEqual(Zero, 100.4));
	++View.Round;
	TestFalse(TEXT("giro nuovo"), Cue.Sample(View, Player.Key, Here, false, 101., Delay, Zero));
	return true;
}
