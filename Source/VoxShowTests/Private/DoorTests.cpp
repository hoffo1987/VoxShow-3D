#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/DefaultPawn.h"
#include "Misc/AutomationTest.h"
#include "World/VoxDoor.h"

// Bussare (compito 004, revisione di Astra): chi è fuori bussa, solo chi è dentro apre, e il colpo vale per la porta
// com'era quando si è bussato.

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxDoorKnockTest, "VoxShow.Voce.Regole.RispondereAlColpo",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxDoorKnockTest::RunTest(const FString& Parameters)
{
	// Un mondo da solo, senza rete: qui l'host è questo PC e la porta decide come in partita.
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaBussare"));
	FWorldContext& Context = GEngine->CreateNewWorldContext(EWorldType::Game);
	Context.SetCurrentWorld(World);

	// La porta guarda lungo X: dietro il corridoio, davanti la stanza.
	AVoxDoor* Door = World->SpawnActor<AVoxDoor>(FVector::ZeroVector, FRotator::ZeroRotator);
	// Un APawn nudo non ha un componente radice e starebbe sempre nell'origine: serve un corpo vero.
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	APawn* Visitor = World->SpawnActor<ADefaultPawn>(FVector(-120.f, 0.f, 90.f), FRotator::ZeroRotator, Params);
	APawn* Inside = World->SpawnActor<ADefaultPawn>(FVector(250.f, 0.f, 90.f), FRotator::ZeroRotator, Params);
	if (!TestNotNull(TEXT("la porta"), Door) || !TestNotNull(TEXT("chi bussa"), Visitor) || !TestNotNull(TEXT("chi è dentro"), Inside))
	{
		GEngine->DestroyWorldContext(World);
		World->DestroyWorld(false);
		return false;
	}
	const FName Corridor(TEXT("corridoio"));
	const FName Room(TEXT("stanza_prova"));
	Door->DoorId = Room;
	Door->SpaceA = Corridor;
	Door->SpaceB = Room;
	Door->SetState(EVoxDoorState::Closed);

	TestTrue(TEXT("chi è fuori bussa"), Door->Use(Visitor, false, true) == EVoxDoorResult::Knocked);
	// Il caso della revisione: chi ha bussato si allontana da tutte le porte e preme E dal corridoio.
	Visitor->SetActorLocation(FVector(-150.f, 600.f, 90.f));
	TestFalse(TEXT("dal corridoio non si risponde"), Door->AnswerKnock(Corridor, Visitor->GetActorLocation()));
	TestFalse(TEXT("nemmeno dicendo di essere nella stanza"), Door->AnswerKnock(Room, Visitor->GetActorLocation()));
	TestTrue(TEXT("e la porta resta chiusa"), Door->GetState() == EVoxDoorState::Closed);
	TestTrue(TEXT("chi è dentro apre"), Door->AnswerKnock(Room, Inside->GetActorLocation()));
	TestTrue(TEXT("e la porta è aperta"), Door->GetState() == EVoxDoorState::Open);
	TestFalse(TEXT("un colpo apre una volta sola"), Door->AnswerKnock(Room, Inside->GetActorLocation()));

	// Il colpo vale per la porta com'era: se intanto chi è dentro chiude a chiave e riapre, non si risponde più.
	Door->SetState(EVoxDoorState::Closed);
	Visitor->SetActorLocation(FVector(-120.f, 0.f, 90.f));
	TestTrue(TEXT("si bussa di nuovo"), Door->Use(Visitor, false, true) == EVoxDoorResult::Knocked);
	TestTrue(TEXT("chi è dentro chiude a chiave"), Door->Use(Inside, true, false) == EVoxDoorResult::Locked);
	TestTrue(TEXT("e toglie la chiave"), Door->Use(Inside, true, false) == EVoxDoorResult::Unlocked);
	TestFalse(TEXT("il colpo di prima non vale più"), Door->AnswerKnock(Room, Inside->GetActorLocation()));
	TestTrue(TEXT("la porta resta chiusa"), Door->GetState() == EVoxDoorState::Closed);

	// Una stanza chiusa a chiave non si bussa.
	Door->SetState(EVoxDoorState::Locked);
	TestTrue(TEXT("a chiave non si bussa"), Door->Use(Visitor, false, true) == EVoxDoorResult::IsLocked);
	TestFalse(TEXT("e non c'è niente a cui rispondere"), Door->AnswerKnock(Room, Inside->GetActorLocation()));

	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}
