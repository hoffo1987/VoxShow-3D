#if WITH_DEV_AUTOMATION_TESTS

#include "VoxBoom.h"
#include "VoxLectern.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Engine.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/Material.h"
#include "Misc/AutomationTest.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxStudioMechanicsTest, "VoxShow.Studio.LeggioEBraccio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxStudioMechanicsTest::RunTest(const FString& Parameters)
{
	// Bastano componenti senza modelli. Il cavo è generato dallo stesso braccio della prova.
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaLeggio"));
	if (!TestNotNull(TEXT("mondo di prova"), World)) { return false; }
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	ON_SCOPE_EXIT
	{
		GEngine->DestroyWorldContext(World);
		World->DestroyWorld(false);
	};
	auto* Owner = World->SpawnActor<AActor>();
	if (!TestNotNull(TEXT("supporto degli arredi"), Owner)) { return false; }
	auto Part = [&]()
	{
		auto* Mesh = NewObject<UStaticMeshComponent>(Owner);
		Mesh->SetMobility(EComponentMobility::Movable);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->RegisterComponent();
		return Mesh;
	};
	FVoxLectern Lectern;
	if (!TestTrue(TEXT("montaggio del leggio"), Lectern.Assemble(*Part(), *Part(), *Part()))) { return false; }
	for (int32 I = 0; I < 2; ++I)
	{
		auto* Front = NewObject<UTextRenderComponent>(Owner);
		auto* Back = NewObject<UTextRenderComponent>(Owner);
		Front->SetMobility(EComponentMobility::Movable);
		Back->SetMobility(EComponentMobility::Movable);
		Front->SetWorldSize(1.5f);
		Front->RegisterComponent();
		Back->RegisterComponent();
		Lectern.AddLine(0., -3. * I, *Front, *Back);
	}
	const TArray<FText> First{FText::FromString(TEXT("Vieni?")), FText::FromString(TEXT("Arrivo."))};
	const TArray<FText> Second{FText::FromString(TEXT("Un momento."))};
	const TArray<FText> Third{FText::FromString(TEXT("Eccomi!"))};
	TestTrue(TEXT("stampa diretta"), Lectern.SetLines(First) && Lectern.IsPrinted(First));
	TestTrue(TEXT("avvio del giro"), Lectern.BeginTurn(Second));
	Lectern.Step(.46);
	TestTrue(TEXT("prima della metà resta la prima pagina"), Lectern.IsPrinted(First));
	TestFalse(TEXT("doppio comando ignorato"), Lectern.BeginTurn(Third));
	Lectern.Step(.04);
	TestTrue(TEXT("cambia la stampa e cancella la riga in eccesso"), Lectern.IsPrinted(Second));
	Lectern.Step(.5);
	TestTrue(TEXT("si può passare a una terza pagina"), Lectern.BeginTurn(Third));
	Lectern.Step(1.);
	TestTrue(TEXT("un solo passo può attraversare la metà e la fine"), !Lectern.IsTurning() && Lectern.IsPrinted(Third));
	Lectern.BeginTurn(First);
	Lectern.Step(.3);
	Lectern.Reset();
	TestTrue(TEXT("ripristino durante il giro"), !Lectern.IsTurning() && Lectern.SetLines(Second) && Lectern.IsPrinted(Second));

	FVoxBoom Boom;
	auto* Rocker = Part();
	Boom.Assemble(*Part(), *Rocker, *Part(), *Part(), *UMaterial::GetDefaultMaterial(MD_Surface));
	const FVector Base(30.9,-2.5,46.);
	const FVector Home(14.9,-2.5,85.);
	FHitResult Hit;
	Hit.Component = Rocker;
	Hit.ImpactPoint = Home;
	Boom.Take(Hit);
	for (int32 Along : {-1, 1})
	{
		for (int32 Up : {-1, 1})
		{
			for (int32 Frame = 0; Frame < 20; ++Frame)
			{
				Boom.Adjust(FVector(0.,-100.,70.), FVector::YAxisVector, Up, Along, .1);
				const FVector Wrist = Boom.VoiceTarget() + FVector(5.,0.,-14.);
				const double Distance = FVector::Dist(Base,Wrist);
				const double A = FMath::Sqrt(1777.), B = FMath::Sqrt(1690.);
				if (!(Distance > FMath::Abs(A-B) && Distance < A+B &&
					FMath::IsNearlyEqual(FVector::Dist(Base,Boom.Elbow()), A, .01) &&
					FMath::IsNearlyEqual(FVector::Dist(Boom.Elbow(),Wrist), B, .01) &&
					FMath::IsNearlyEqual(Boom.CableLength(), 133.33, .01)))
				{
					AddError(FString::Printf(TEXT("bielle o lunghezza del cavo alla posa %s"), *Boom.Setting().ToString()));
					return false;
				}
			}
			TestTrue(TEXT("raggiunge il fermo"), Boom.Setting().Equals(FVector2D(54.+8.*Along,26.+10.*Up),.01));
		}
	}
	Boom.Reset();
	TestTrue(TEXT("la cerniera torna a riposo"), !Boom.IsAdjusting() && Boom.Elbow().Equals(Home,.01));
	return true;
}

#endif
