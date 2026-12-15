#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"
#include "VoxShow.h"

// Il progetto è montato come dicono CONTRATTI.md: moduli caricati, cartelle dei dati al loro posto.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxProjectLayoutTest, "VoxShow.Progetto.Struttura",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxProjectLayoutTest::RunTest(const FString& Parameters)
{
	TestTrue(TEXT("il modulo VoxShow è caricato"), FModuleManager::Get().IsModuleLoaded(TEXT("VoxShow")));

	const FString Pianta = FPaths::Combine(FPaths::ProjectDir(), TEXT("Data"), TEXT("pianta.json"));
	TestTrue(TEXT("Data/pianta.json esiste"), FPaths::FileExists(Pianta));

	const FString Generatore = FPaths::Combine(FPaths::ProjectDir(), TEXT("Tools"), TEXT("genera_mappa.py"));
	TestTrue(TEXT("Tools/genera_mappa.py esiste"), FPaths::FileExists(Generatore));
	return true;
}
