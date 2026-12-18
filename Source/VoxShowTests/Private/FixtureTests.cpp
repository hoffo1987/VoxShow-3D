#include "Misc/AutomationTest.h"
#include "Scene/VoxFixture.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxFixtureTest, "VoxShow.Casa.Agganci",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxFixtureTest::RunTest(const FString& Parameters)
{
	for (FName Model : {FName(TEXT("SM_Computer")), FName(TEXT("SM_RadioVisione")), FName(TEXT("SM_TV"))})
	{
		auto* Monitor = UVoxFixture::Create(GetTransientPackage(), Model);
		TestTrue(TEXT("centro del vetro"), Monitor->DoesSocketExist(TEXT("Schermo")));
		TestFalse(TEXT("nessuna presa sul vetro"), Monitor->DoesSocketExist(TEXT("Presa")));
		TestTrue(TEXT("il vetro guarda verso +Y"), Monitor->GetSocketTransform(TEXT("Schermo"),
			RTS_Component).GetUnitAxis(EAxis::X).Equals(FVector::YAxisVector));
	}
	auto* Projector = UVoxFixture::Create(GetTransientPackage(), TEXT("SM_Proiettore"));
	Projector->SetWorldRotation(FRotator(0,-90,0));
	auto* Reel = UVoxFixture::Create(GetTransientPackage(), TEXT("SM_Rullo"));
	Reel->SetWorldLocation({-2,-43,165});
	const FTransform Pin = Projector->GetSocketTransform(TEXT("Rullo"));
	TestTrue(TEXT("mozzo e perno coincidono"), Pin.Equals(Reel->GetSocketTransform(TEXT("Presa"))));
	TestTrue(TEXT("asse superiore della cabina"), Pin.GetLocation().Equals(FVector(-2,-43,188)));
	return true;
}
