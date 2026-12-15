#include "Misc/AutomationTest.h"
#include "Voice/VoxAcoustics.h"

// Le regole della voce nella casa (compito 004): dove si sente, quanto, da dove, e dove non passa niente.

namespace
{
	// Una casa piccola: un corridoio lungo X, due stanze a sinistra con la porta, una a destra con un'apertura.
	//
	//          stanza_c (apertura)
	//   ----------[    ]------------------------
	//   corridoio
	//   -----[ porta_a ]-----[ porta_b ]--------
	//        stanza_a        stanza_b
	FVoxAcoustics MakeHouse()
	{
		FVoxAcoustics House;
		House.AddSpace({ TEXT("corridoio"), FBox(FVector(0, -180, 0), FVector(1000, 180, 320)), TEXT("corridoio") });
		House.AddSpace({ TEXT("stanza_a"), FBox(FVector(100, -800, 0), FVector(500, -200, 320)), TEXT("studio") });
		House.AddSpace({ TEXT("stanza_b"), FBox(FVector(520, -800, 0), FVector(920, -200, 320)), TEXT("studio") });
		House.AddSpace({ TEXT("stanza_c"), FBox(FVector(300, 200, 0), FVector(700, 800, 320)), TEXT("foyer") });

		FVoxPortal A;
		A.Id = TEXT("stanza_a");
		A.SpaceA = TEXT("corridoio");
		A.SpaceB = TEXT("stanza_a");
		A.Center = FVector(300, -190, 110);
		A.Normal = FVector(0, -1, 0);
		House.AddPortal(A);

		FVoxPortal B = A;
		B.Id = TEXT("stanza_b");
		B.SpaceB = TEXT("stanza_b");
		B.Center = FVector(720, -190, 110);
		House.AddPortal(B);

		FVoxPortal C;
		C.Id = TEXT("stanza_c");
		C.SpaceA = TEXT("corridoio");
		C.SpaceB = TEXT("stanza_c");
		C.Center = FVector(500, 190, 130);
		C.Normal = FVector(0, 1, 0);
		C.bHasDoor = false;
		House.AddPortal(C);
		return House;
	}

	FVoxEar Ear(double X, double Y, bool bOnAir = false)
	{
		FVoxEar Result;
		Result.Position = FVector(X, Y, 160);
		Result.bOnAir = bOnAir;
		return Result;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxAcousticsSpacesTest, "VoxShow.Voce.Regole.Luoghi",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxAcousticsSpacesTest::RunTest(const FString& Parameters)
{
	FVoxAcoustics House = MakeHouse();
	TestEqual(TEXT("in mezzo al corridoio"), House.SpaceAt(FVector(400, 0, 160)), FName(TEXT("corridoio")));
	TestEqual(TEXT("dentro la stanza A"), House.SpaceAt(FVector(300, -500, 160)), FName(TEXT("stanza_a")));
	const FName Threshold = House.SpaceAt(FVector(300, -192, 160));
	TestTrue(TEXT("sulla soglia della porta si è in uno dei due luoghi"),
		Threshold == FName(TEXT("corridoio")) || Threshold == FName(TEXT("stanza_a")));
	TestEqual(TEXT("lontano da tutto non si è da nessuna parte"), House.SpaceAt(FVector(5000, 5000, 160)), FName());
	TestTrue(TEXT("la porta si trova"), House.SetDoorState(TEXT("stanza_a"), EVoxDoorState::Closed));
	TestFalse(TEXT("una porta che non c'è no"), House.SetDoorState(TEXT("stanza_z"), EVoxDoorState::Closed));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxAcousticsSameRoomTest, "VoxShow.Voce.Regole.StessaStanza",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxAcousticsSameRoomTest::RunTest(const FString& Parameters)
{
	const FVoxAcoustics House = MakeHouse();
	const FVoxHearing Near = House.Hear(Ear(300, -500), Ear(300, -400));
	TestFalse(TEXT("nella stessa stanza la voce passa"), Near.bBlocked);
	TestEqual(TEXT("a un metro è piena"), Near.Gain, 1.f);
	TestEqual(TEXT("e arriva dalla bocca"), Near.Apparent, FVector(300, -400, 160));
	TestEqual(TEXT("senza tagli"), Near.LowpassHz, 20000.f);
	TestTrue(TEXT("il motivo si legge"), Near.Describe() == TEXT("stessa stanza"));

	const FVoxHearing Far = House.Hear(Ear(10, 0), Ear(990, 0));
	TestTrue(TEXT("a dieci metri si sente meno"), Far.Gain < 0.3f && Far.Gain > 0.05f);
	TestTrue(TEXT("più lontano, meno"), House.DistanceGain(1500.f) < House.DistanceGain(800.f));
	TestEqual(TEXT("oltre la distanza massima non si sente"), House.DistanceGain(3000.f), 0.f);
	TestFalse(TEXT("ma non è bloccata: è solo lontana"), House.Hear(Ear(0, 0), Ear(0, 0)).bBlocked);

	const FVoxHearing OnAir = House.Hear(Ear(300, -500, true), Ear(300, -400));
	TestTrue(TEXT("chi è ON AIR non sente nessuno, nemmeno nella sua stanza"), OnAir.bBlocked);
	TestTrue(TEXT("e si sa perché"), OnAir.Reason == EVoxHearingReason::OnAir);
	TestFalse(TEXT("gli altri invece sentono chi è ON AIR"), House.Hear(Ear(300, -400), Ear(300, -500, true)).bBlocked);

	FVoxAcoustics Empty;
	const FVoxHearing Outside = Empty.Hear(Ear(0, 0), Ear(100, 0));
	TestFalse(TEXT("in una mappa senza stanze la voce va diretta"), Outside.bBlocked);
	TestTrue(TEXT("e si dice"), Outside.Reason == EVoxHearingReason::Unknown);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxAcousticsDoorsTest, "VoxShow.Voce.Regole.Porte",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxAcousticsDoorsTest::RunTest(const FString& Parameters)
{
	FVoxAcoustics House = MakeHouse();
	const FVoxEar InA = Ear(300, -500);
	const FVoxEar InCorridor = Ear(300, 0);

	const FVoxHearing Open = House.Hear(InA, InCorridor);
	TestFalse(TEXT("da una porta aperta la voce passa"), Open.bBlocked);
	TestEqual(TEXT("una porta"), Open.Doors, 1);
	TestEqual(TEXT("e arriva dalla porta"), Open.Apparent, FVector(300, -190, 110));
	TestEqual(TEXT("attutita"), Open.LowpassHz, House.Tuning.DoorLowpassHz);
	TestTrue(TEXT("e più bassa che alla stessa distanza nella stessa stanza"),
		Open.Gain < House.DistanceGain(Open.PathLength) * 0.5f);
	TestTrue(TEXT("il motivo si legge"), Open.Describe() == TEXT("da una porta aperta"));

	for (const EVoxDoorState State : { EVoxDoorState::Closed, EVoxDoorState::Locked })
	{
		House.SetDoorState(TEXT("stanza_a"), State);
		const FVoxHearing Shut = House.Hear(InA, InCorridor);
		TestTrue(TEXT("da una porta chiusa, o chiusa a chiave, non passa niente"), Shut.bBlocked);
		TestEqual(TEXT("niente vuol dire volume zero"), Shut.Gain, 0.f);
		TestTrue(TEXT("e si sa perché"), Shut.Reason == EVoxHearingReason::DoorClosed);
		TestTrue(TEXT("anche nell'altro verso"), House.Hear(InCorridor, InA).bBlocked);
	}

	// Da una stanza all'altra: due porte.
	House.SetDoorState(TEXT("stanza_a"), EVoxDoorState::Open);
	const FVoxHearing TwoDoors = House.Hear(InA, Ear(720, -500));
	TestFalse(TEXT("da stanza a stanza, con le due porte aperte, passa"), TwoDoors.bBlocked);
	TestEqual(TEXT("due passaggi"), TwoDoors.Portals, 2);
	TestEqual(TEXT("due porte"), TwoDoors.Doors, 2);
	TestTrue(TEXT("più ovattata di una porta sola"), TwoDoors.LowpassHz < Open.LowpassHz);
	TestEqual(TEXT("arriva dalla porta di chi ascolta"), TwoDoors.Apparent, FVector(300, -190, 110));
	House.SetDoorState(TEXT("stanza_b"), EVoxDoorState::Closed);
	TestTrue(TEXT("se una delle due è chiusa, niente"), House.Hear(InA, Ear(720, -500)).bBlocked);

	// Un'apertura senza anta attutisce meno di una porta.
	const FVoxHearing Opening = House.Hear(Ear(500, 500), InCorridor);
	TestFalse(TEXT("dall'apertura passa"), Opening.bBlocked);
	TestEqual(TEXT("un passaggio, nessuna porta"), Opening.Doors, 0);
	TestEqual(TEXT("taglio leggero"), Opening.LowpassHz, House.Tuning.OpeningLowpassHz);
	TestTrue(TEXT("il motivo si legge"), Opening.Describe() == TEXT("da un passaggio aperto"));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxAcousticsKnockTest, "VoxShow.Voce.Regole.Bussare",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxAcousticsKnockTest::RunTest(const FString& Parameters)
{
	FVoxAcoustics House = MakeHouse();
	House.SetDoorState(TEXT("stanza_a"), EVoxDoorState::Closed);
	const FVoxHearing Inside = House.HearKnock(Ear(300, -500), TEXT("stanza_a"));
	TestFalse(TEXT("a porta chiusa il bussare si sente da dentro"), Inside.bBlocked);
	TestTrue(TEXT("forte"), Inside.Gain > 0.3f);
	TestFalse(TEXT("e da fuori"), House.HearKnock(Ear(300, 0), TEXT("stanza_a")).bBlocked);
	const FVoxHearing Neighbour = House.HearKnock(Ear(720, -500), TEXT("stanza_a"));
	TestFalse(TEXT("il vicino con la porta aperta lo sente dal corridoio"), Neighbour.bBlocked);
	TestEqual(TEXT("attraverso la sua porta"), Neighbour.Doors, 1);

	House.SetDoorState(TEXT("stanza_a"), EVoxDoorState::Locked);
	TestTrue(TEXT("una porta chiusa a chiave non si può bussare"), House.HearKnock(Ear(300, -500), TEXT("stanza_a")).bBlocked);
	TestTrue(TEXT("un'apertura non ha niente da bussare"), House.HearKnock(Ear(500, 500), TEXT("stanza_c")).bBlocked);
	return true;
}
