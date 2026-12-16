#include "VoxStudioPreview.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "VoxShow.h"

// Prova nella stessa sala e con gli stessi tasti del giocatore. Tempi di simulazione
// per la fisica, anche quando il salvataggio dei fotogrammi rallenta la macchina.
void UVoxStudioPreview::CheckProps()
{
	auto Key = [&](const FKey& Button, bool Down)
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, Down ? IE_Pressed : IE_Released, Down ? 1.f : 0.f));
	};
	auto Tap = [&](const FKey& Button) { Key(Button, true); Key(Button, false); };
	auto Next = [&]() { ++Phase; CheckSeconds = 0.f; };
	auto Place = [&](double X, double Y, FVector Target)
	{
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(Origin + FVector(X,Y,90), false, nullptr, ETeleportType::TeleportPhysics);
		PC->SetControlRotation((Target-FVector(X,Y,162)).Rotation());
	};
	auto Foto = [&](const TCHAR* Name)
	{
		const bool Light = FParse::Param(FCommandLine::Get(), TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(Light ? TEXT("Foto/SalaLeggera") : TEXT("Foto/Sala")));
		PendingPhoto = Folder / Name;
		FScreenshotRequest::RequestScreenshot(PendingPhoto,true,false);
	};
	auto Fail = [&](const TCHAR* Why)
	{
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: fase %d, mira %s, centro %s, mano %d"), Phase,
			*GetNameSafe(Aim().GetActor()), TestItem.IsValid() ? *(TestItem->Center()-Origin).ToString() : TEXT("-"), Hands.IsHolding());
		FinishCheck(false,Why);
	};
	if (bFilmProps && ((Phase >= 68 && Phase <= 72) || (Phase >= 74 && Phase <= 78)))
	{
		const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			TEXT("Foto/Oggetti") / FString::Printf(TEXT("presa-%03d.png"), PropFrame++));
		if (PropFrame == 1) { IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true); }
		FScreenshotRequest::RequestScreenshot(Path,true,false);
	}
	const bool Paper = Phase >= 73;
	switch (Phase)
	{
	case 67:
	case 73:
	{
		if (Room.Items.Num() != 19) { Fail(TEXT("numero di oggetti")); return; }
		TestItem.Reset();
		for (const auto& Ref : Room.Items)
		{
			if (!Ref.IsValid() || !Ref->Body->IsSimulatingPhysics() || Ref->Center().Z < Origin.Z)
			{ Fail(TEXT("oggetto non simulato o sotto il pavimento")); return; }
			if (Ref->Body->GetStaticMesh()->GetFName() == (Paper ? TEXT("SM_Rivista") : TEXT("SM_Cuscino"))
				&& Ref->Home.GetLocation().Y > Origin.Y) { TestItem = Ref; }
		}
		if (!TestItem.IsValid()) { Fail(TEXT("manca oggetto nella zona divano")); return; }
		PriorHits = TestItem->Hits;
		bShowControls = true;
		Place(Paper ? 190. : 294., Paper ? 72. : 207., TestItem->Center()-Origin);
		Next();
		break;
	}
	case 68:
	case 74:
		if (CheckSeconds < .72f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sull'oggetto")); return; }
		if (!bFilmProps) { Foto(Paper ? TEXT("32-rivista.png") : TEXT("30-cuscino.png")); }
		Tap(EKeys::F);
		Next();
		break;
	case 69:
	case 75:
	{
		const float T = FMath::SmoothStep(.33f,1.51f,CheckSeconds);
		const FRotator Initial = (TestItem->Home.GetLocation()+FVector(0,0,Paper ? .6 : 19)
			-Origin-(Paper ? FVector(190,72,162) : FVector(294,207,162))).Rotation();
		PC->SetControlRotation(FRotator(FMath::Lerp(Initial.Pitch,-9.,T),
			FMath::Lerp(Initial.Yaw, Paper ? 78. : 184.,T),0));
		if (CheckSeconds < 1.94f) { return; }
		if (Hands.Held != TestItem || FVector::Dist(TestItem->Center(), Lens->GetComponentLocation()) > 112.
			|| TestItem->Center().Z < Origin.Z + 105.) { Fail(TEXT("presa e sollevamento")); return; }
		if (!bFilmProps) { Foto(Paper ? TEXT("33-lettura.png") : TEXT("31-presa.png")); }
		Key(EKeys::LeftMouseButton,true);
		Next();
		break;
	}
	case 70:
	case 76:
		if (CheckSeconds < (Paper ? .36f : .76f)) { return; }
		if (Hands.Charge <= .15f) { Fail(TEXT("carica del lancio")); return; }
		Key(EKeys::LeftMouseButton,false);
		Next();
		break;
	case 71:
	case 77:
		if (CheckSeconds < .17f) { return; }
		if (Hands.IsHolding() || FVector::Distance(TestItem->Center(), Lens->GetComponentLocation()) < 112.)
		{ Fail(TEXT("rilascio e volo")); return; }
		Next();
		break;
	case 72:
	case 78:
	{
		const FVector Point = TestItem->Center()-Origin;
		auto Look = (TestItem->Center()-Lens->GetComponentLocation()).Rotation();
		PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Look,GetWorld()->GetDeltaSeconds(),6.));
		if (CheckSeconds < 2.15f) { return; }
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: %s %.3f kg, %d urti, fine %s, velocità %.1f cm/s"),
			*TestItem->Label,TestItem->Body->GetMass(),TestItem->Hits-PriorHits,*Point.ToString(),
			TestItem->Body->GetPhysicsLinearVelocity().Size());
		if (TestItem->Hits <= PriorHits || Point.Z < -.5 || Point.Z > 92. || Point.ContainsNaN()
			|| TestItem->Body->GetPhysicsLinearVelocity().Size() > 70.)
		{ Fail(TEXT("urto o assestamento")); return; }
		Next();
		break;
	}
	case 79:
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 80:
		if (CheckSeconds < .4f) { return; }
		for (const auto& Ref : Room.Items)
		{
			if (!Ref.IsValid() || !Ref->GetActorLocation().Equals(Ref->Home.GetLocation(),2.))
			{ Fail(TEXT("riordino della stanza")); return; }
		}
		// In questa direzione la piantana si sovrappone alla tenda.
		Place(385,180,{347,298,140});
		Next();
		break;
	case 81:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 82:
		if (CheckSeconds < .5f) { return; }
		if (Room.bLampOn) { Fail(TEXT("piantana")); return; }
		Foto(TEXT("34-piantana.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 83:
		if (CheckSeconds < .25f) { return; }
		if (!Room.bLampOn) { Fail(TEXT("riaccensione piantana")); return; }
		Place(85,-45,{135,-45,118});
		Next();
		break;
	case 84:
		if (CheckSeconds < .35f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 85:
		if (CheckSeconds < .4f) { return; }
		if (!Room.bSecondPage) { Fail(TEXT("seconda scena sul leggio")); return; }
		Foto(TEXT("35-copione.png"));
		Next();
		break;
	case 86:
		Place(-130,-342,{-132,-445,83});
		Next();
		break;
	case 87:
		if (CheckSeconds < .42f) { return; }
		Tap(EKeys::MouseScrollDown);
		Tap(EKeys::F);
		Next();
		break;
	case 88:
		if (CheckSeconds < .56f) { return; }
		if (Room.Master != 2 || !bSpeaking) { Fail(TEXT("volume o ascolto al banco")); return; }
		Foto(TEXT("36-ascolto.png"));
		Next();
		break;
	case 89:
		Place(130,-350,{137,-454,91});
		Next();
		break;
	case 90:
		if (CheckSeconds < .45f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 91:
		if (CheckSeconds < .35f) { return; }
		if (!Room.bRadioFilter) { Fail(TEXT("filtro radio")); return; }
		SetPlayback(false);
		Place(175,237,{208,312,51});
		Next();
		break;
	case 92:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 93:
		if (CheckSeconds < .65f) { return; }
		if (!bSeated) { Fail(TEXT("seduta sul divano")); return; }
		Foto(TEXT("37-divano.png"));
		Next();
		break;
	case 94:
		PC->SetControlRotation((TestItem->Center()-Lens->GetComponentLocation()).Rotation());
		Next();
		break;
	case 95:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 96:
		if (CheckSeconds < .35f) { return; }
		if (Hands.Held != TestItem || !bSeated) { Fail(TEXT("presa della rivista da seduti")); return; }
		Tap(EKeys::MouseScrollDown);
		Key(EKeys::Z,true);
		Next();
		break;
	case 97:
		if (CheckSeconds < .35f) { return; }
		if (!Hands.IsHolding() || Hands.Reach != 55.f || Hands.Twist > -16.f)
		{ Fail(TEXT("distanza e rotazione da seduti")); return; }
		Key(EKeys::Z,false);
		Tap(EKeys::RightMouseButton);
		Next();
		break;
	case 98:
		if (CheckSeconds < .18f) { return; }
		if (Hands.IsHolding() || !bSeated) { Fail(TEXT("rilascio da seduti")); return; }
		Tap(EKeys::SpaceBar);
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 99:
		if (CheckSeconds < .45f) { return; }
		if (bSeated || Hands.IsHolding() || !bFirstPerson) { Fail(TEXT("ritorno in piedi")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Piattino")) { TestItem = Ref; }
		}
		Place(180,93,TestItem->Home.TransformPosition(FVector(0,-5,1.7))-Origin);
		Next();
		break;
	case 100:
		if (CheckSeconds < .55f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sul bordo del piattino")); return; }
		Foto(TEXT("38-piattino.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 101:
		if (CheckSeconds < .56f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().Z < Origin.Z+78.) { Fail(TEXT("sollevamento piattino")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Matter == EVoxMatter::Biscuit && (Ref->Center().Z < Origin.Z-1.
				|| Ref->GetActorLocation().Equals(Ref->Home.GetLocation(),.05)))
			{ Fail(TEXT("biscotto sospeso o sotto il pavimento")); return; }
		}
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 102:
		if (CheckSeconds < .24f) { return; }
		if (Hands.IsHolding()) { Fail(TEXT("riordino con un oggetto in mano")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Cuffie")) { TestItem = Ref; }
		}
		Place(134,-354,TestItem->Home.TransformPosition(FVector(7.45,5.82,5.32))-Origin);
		Next();
		break;
	case 103:
		if (CheckSeconds < .55f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("padiglione delle cuffie")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 104:
		if (CheckSeconds < .6f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().Z < Origin.Z+122.) { Fail(TEXT("presa delle cuffie")); return; }
		Foto(TEXT("39-cuffie.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 105:
		if (CheckSeconds < .36f) { return; }
		if (Hands.IsHolding()) { Fail(TEXT("rilascio delle cuffie")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Matter == EVoxMatter::Metal && Ref->Center().X > Origin.X && Ref->Center().Z < Origin.Z+110.)
			{ TestItem = Ref; break; }
		}
		Place(260,-371,TestItem->Center()-Origin);
		Next();
		break;
	case 106:
		if (CheckSeconds < .4f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sulla bobina")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 107:
		if (CheckSeconds < .94f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().X > Origin.X+345.)
		{ Fail(TEXT("estrazione della bobina dal ripiano")); return; }
		Foto(TEXT("40-bobina.png"));
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 108:
		if (CheckSeconds < .25f) { return; }
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: %d corpi, %d fotogrammi"), Room.Items.Num(),PropFrame);
		FinishCheck(true,TEXT("sala, oggetti, lanci, riordino, luce, copione, banco, rack, seduta, piattino, cuffie e bobina"));
		break;
	}
}
