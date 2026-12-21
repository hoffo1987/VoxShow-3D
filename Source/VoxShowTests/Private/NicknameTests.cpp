#include "Game/VoxEvening.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxNicknameTest, "VoxShow.Serata.NomePubblico",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxNicknameTest::RunTest(const FString& Parameters)
{
	FVoxEvening Evening;
	const FString Host = TEXT("idk-0011223344556677");
	const FString Guest = TEXT("idk-8899aabbccddeeff");
	Evening.Join(Host, TEXT("  "), true, 0.);
	Evening.Join(Guest, FString(), false, 1.);
	const FVoxEveningView& View = Evening.View();
	TestEqual(TEXT("Senza nome non si mostra l'ID del PC"), View.NameOf(Host), FString(TEXT("Giocatore")));
	TestEqual(TEXT("Seconda voce in LAN"), View.NameOf(Guest), FString(TEXT("Giocatore 2")));
	TestTrue(TEXT("L'ospite prende la stanza"), Evening.TakeRoom(Guest, TEXT("stanza_2")).IsEmpty());
	const int32 Before = View.Rev;
	Evening.Rename(Guest, TEXT("  Èlia\tBlu  "));
	TestEqual(TEXT("Una sola riga senza spazi esterni"), View.NameOf(Guest), FString(TEXT("Èlia Blu")));
	TestEqual(TEXT("La modifica arriva nella vista replicata"), View.Rev, Before + 1);
	Evening.Rename(Guest, TEXT("Èlia Blu"));
	Evening.Rename(TEXT("assente"), TEXT("Ospite"));
	TestEqual(TEXT("Nessuna replica inutile"), View.Rev, Before + 1);
	const auto* Owner = View.RoomOwner(TEXT("stanza_2"));
	TestTrue(TEXT("La stanza e la chiave restano all'ospite"), Owner && Owner->Key == Guest && !Owner->bHost);

	Evening.Rename(Host, TEXT("Sole"));
	Evening.Rename(Guest, TEXT("sole"));
	TestEqual(TEXT("Omonimi senza distinzione di maiuscole"), View.NameOf(Guest), FString(TEXT("sole 2")));
	Evening.Leave(Guest, 2.);
	Evening.Join(TEXT("terzo"), TEXT("Sole"), false, 3.);
	TestEqual(TEXT("Nome riservato durante l'assenza"), View.NameOf(TEXT("terzo")), FString(TEXT("Sole 3")));
	Evening.Join(Guest, TEXT("sole"), false, 4.);
	TestEqual(TEXT("Chi rientra ritrova il nome"), View.NameOf(Guest), FString(TEXT("sole 2")));
	TestEqual(TEXT("Stesso limite di VoxShow 2D"), FVoxEvening::CleanNickname(TEXT("  abcdefghijklmnopqrstuvwxyz  ")),
		FString(TEXT("abcdefghijklmnopqrstuvwx")));
	return true;
}
