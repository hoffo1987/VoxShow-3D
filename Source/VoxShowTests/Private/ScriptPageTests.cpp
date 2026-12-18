#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"
#include "Packs/VoxPacks.h"
#include "Scene/VoxScriptPage.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxScriptPageTest, "VoxShow.Doppiaggio.Copione",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxScriptPageTest::RunTest(const FString& Parameters)
{
	FVoxDubPack Pack;
	Pack.Title = TEXT("La partenza");
	for (const TCHAR* Id : {TEXT("A"), TEXT("B"), TEXT("C")})
	{
		auto& Clip = Pack.Clips.AddDefaulted_GetRef();
		Clip.Id = Id;
		Clip.Characters = {TEXT("Leo"), TEXT("Ada")};
		Clip.Timestamps.Add(64.5);
	}
	Pack.Clips[0].Caption = TEXT("  [ Ada ] È già qui?  ");
	Pack.Clips[1].Caption = TEXT("Battuta di un altro");
	Pack.Clips[2].Caption = TEXT("Sì.\nAndiamo!");
	FVoxDubDesk Desk;
	auto Read = [&]() { return FVoxScriptPage::Read(Desk, Pack, TEXT("Marta")); };
	TestTrue(TEXT("nessuna assegnazione"), Read().Clip.IsEmpty());
	Desk.SetLines({TEXT("A"), TEXT("C")});
	const auto First = Read();
	TestEqual(TEXT("nome sul foglio"), First.Current.Name, FString(TEXT("Ada")));
	TestEqual(TEXT("testo senza nome"), First.Current.Words, FString(TEXT("È già qui?")));
	TestEqual(TEXT("tempo a 25 fotogrammi"), First.Current.Time, FString(TEXT("00:01:04:12")));
	TestEqual(TEXT("prossima battuta propria"), First.Next.Words, Pack.Clips[2].Caption);
	TestEqual(TEXT("più voci"), First.Next.Name, FString(TEXT("Leo + Ada")));
	Desk.StartRecording();
	Desk.Recorded(TEXT("A"), TEXT(""));
	TestTrue(TEXT("ancora da spedire"), Read().State == EVoxDubTake::Pending);
	Desk.Sending(TEXT("A"), TEXT("abc"));
	Desk.SetSent(TEXT("A"), TEXT("abc"));
	TestTrue(TEXT("buona solo dopo conferma"), Read().State == EVoxDubTake::Sent);
	Desk.Next();
	TestTrue(TEXT("fine copione"), Read().Number == 2 && Read().Next.Words.IsEmpty());
	Desk.Prev();
	TestEqual(TEXT("ritorno alla prima pagina"), Read().Clip, First.Clip);
	Pack.Clips[0].Caption = TEXT("[Ada]");
	TestEqual(TEXT("solo nome"), Read().Current.Words, FString(TEXT("Nessuna didascalia")));
	Desk.SetLines({TEXT("manca")});
	TestTrue(TEXT("nessuna frase del giro precedente"), Read().Clip.IsEmpty());
	for (const TCHAR* File : {TEXT("CourierPrime-Regular.ttf"),TEXT("CourierPrime-Bold.ttf"),TEXT("OFL-CourierPrime.txt")})
	{
		TestTrue(File, FPaths::FileExists(FPaths::Combine(FPaths::ProjectContentDir(), TEXT("VoxShow/Interfaccia/Fonts"),File)));
	}
	return true;
}
