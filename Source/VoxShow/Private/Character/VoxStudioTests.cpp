#if WITH_DEV_AUTOMATION_TESTS

#include "VoxBoom.h"
#include "VoxLectern.h"
#include "VoxStudioLighting.h"
#include "VoxStudioPlants.h"
#include "VoxRoomDresser.h"
#include "VoxFoliage.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"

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

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxLightPanelTest, "VoxShow.Studio.PannelloLuci",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxLightPanelTest::RunTest(const FString& Parameters)
{
	FVoxLightSetting Dial;
	TestEqual(TEXT("Tramonto in apertura"),Dial.Mode,2);
	TestEqual(TEXT("50 per cento in apertura"),Dial.Level,5);
	for (int32 I=0; I<30; ++I)
	{
		auto Scene = FVoxLightSetting::Unpack(static_cast<uint8>(I));
		TestEqual(TEXT("codifica reversibile"),int32(Scene.Pack()),I);
		const int32 Level = Scene.Level;
		for (int32 J=0; J<3; ++J) { Scene.Adjust(0); }
		TestEqual(TEXT("tre atmosfere senza cambiare intensità"),int32(Scene.Pack()),I);
		TestEqual(TEXT("regolazione verso l'alto"),Scene.Adjust(1),Level<10);
		TestEqual(TEXT("limite superiore"),Scene.Level,FMath::Min(10,Level+1));
		Scene.Level = Level;
		TestEqual(TEXT("regolazione verso il basso"),Scene.Adjust(-1),Level>1);
		TestEqual(TEXT("limite inferiore"),Scene.Level,FMath::Max(1,Level-1));
	}
	TestFalse(TEXT("rifiuta salti non validi"),Dial.Adjust(7));
	TestEqual(TEXT("dato non valido"),FVoxLightSetting::Unpack(255).Pack(),Dial.Pack());
	// Il cursore bianco e i colori saturi agli estremi della ruota non
	// possono sconfinare nel byte che indica preset e intensità.
	for (int32 Hue = 0; Hue < 360; ++Hue)
	{
		for (int32 S : {0, 7, 45, 99, 100})
		{
			const FLinearColor Tint = FLinearColor(float(Hue),S*.01f,1.f).HSVToLinearRGB();
			const uint32 RGB = FVoxLightSetting::EncodeTint(Tint);
			const FVoxLightSetting Input{Hue%3,5,RGB};
			auto Copy = FVoxLightSetting::Unpack(Input.Pack());
			if (!FVoxLightSetting::ValidTint(RGB) || Copy.Pack()!=Input.Pack() || !Copy.Tint().Equals(Tint,.004f)
				|| !Copy.Adjust(1) || Copy.Level!=6 || Copy.RGB!=RGB || !Copy.Adjust(0)
				|| Copy.RGB || Copy.Mode!=Input.Mode || Copy.Level!=6)
			{
				AddError(FString::Printf(TEXT("Colore incoerente a %d gradi e saturazione %d"),Hue,S));
				return false;
			}
		}
	}
	TestFalse(TEXT("nero respinto"),FVoxLightSetting::ValidTint(0));
	TestFalse(TEXT("valore fuori da RGB"),FVoxLightSetting::ValidTint(0xffffffffu));
	TestFalse(TEXT("luminosità fuori dal dimmer"),FVoxLightSetting::ValidTint(0x631123u));
	TestEqual(TEXT("bianco"),FVoxLightSetting::EncodeTint(FLinearColor::White),0xffffffu);
	FVoxLightSetting User;
	TestTrue(TEXT("solo intensità"),User.Edit(0,8));
	TestEqual(TEXT("resta il preset"),User.RGB,0u);
	TestTrue(TEXT("solo tinta"),User.Edit(0x1299ffu,0));
	TestEqual(TEXT("resta il livello"),User.Level,8);
	TestTrue(TEXT("conferma contemporanea"),User.Edit(0xff5297u,2));
	const uint32 Saved = User.Pack();
	TestFalse(TEXT("livello fuori scala"),User.Edit(0xffffffu,11));
	TestFalse(TEXT("colore errato"),User.Edit(0x093001u,4));
	TestEqual(TEXT("nessuna modifica parziale"),User.Pack(),Saved);
	FVoxStudioLighting Panel;
	Panel.Sources.AddDefaulted();
	Panel.Select(User,true);
	Panel.Preview(0x90ff52u,9);
	TestEqual(TEXT("anteprima privata"),Panel.Setting.Pack(),Saved);
	Panel.Select({1,3});
	Panel.Preview();
	Panel.Tick(.5f);
	TestEqual(TEXT("annullamento dopo una modifica in rete"),Panel.Setting.Pack(),12u);
	Panel.Center = FVector(-435,72.5,145);
	const FVector Eye = Panel.Center + FVector(100,0,17);
	TestTrue(TEXT("vicino al numero"),Panel.AimedAt(Eye,(Panel.Center-Eye).GetSafeNormal()));
	TestFalse(TEXT("oltre la portata"),Panel.AimedAt(Eye+FVector(175,0,0),-FVector::XAxisVector));
	TestFalse(TEXT("dietro il muro"),Panel.AimedAt(Panel.Center-FVector(30,0,0),FVector::XAxisVector));
	TestFalse(TEXT("sulla targa adiacente"),Panel.AimedAt(Eye,FVector(-100,-70,0).GetSafeNormal()));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxStudioPlantsTest, "VoxShow.Studio.Piante",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxStudioPlantsTest::RunTest(const FString& Parameters)
{
	TSet<FString> Rooms;
	TMap<FName,TSet<double>> Sizes;
	for (const auto& Layout : VoxStudioPlants::Layout)
	{
		TSet<FName> Unique;
		FString Sequence;
		for (const auto& Pose : Layout)
		{
			const FName Model(Pose.Species.Model);
			Unique.Add(Model);
			Sizes.FindOrAdd(Model).Add(Pose.Scale);
			Sequence += Pose.Species.Model;
			const FVector Front = FRotator(0,Pose.Yaw,0).RotateVector(-FVector::YAxisVector);
			TestTrue(TEXT("chioma orientata verso la sala"),FVector::DotProduct(Front,Pose.Local)<0.);
			TestTrue(TEXT("vaso sul parquet"),FMath::IsNearlyEqual(Pose.Local.Z,.3) && Pose.Scale > .7);
		}
		Rooms.Add(Sequence);
		TestEqual(TEXT("specie diverse nello studio"),Unique.Num(),5);
		// Spalla della vetrata a 226 cm. Il corpo rigido del vaso misura 31 x 31.
		TestTrue(TEXT("un metro libero verso la regia"),Layout[0].Local.X - 226. - 22.*Layout[0].Scale >= 100.);
		TestTrue(TEXT("spazio attorno alla lampada"),FVector::Dist2D(Layout[3].Local,FVector(347,298,0)) > 80.);
		// Il quinto vaso lascia libera la fascia della porta e l'accesso al banco.
		const auto& Extra = Layout[4];
		TestTrue(TEXT("ingresso e seduta liberi"), Extra.Local.Y > 0.
			? Extra.Local.X + 22.*Extra.Scale < -155.
			: Extra.Local.X - 22.*Extra.Scale > 226. && Extra.Local.Y < -390.);
	}
	TestEqual(TEXT("composizioni diverse"),Rooms.Num(),8);
	TestEqual(TEXT("specie utilizzate"),Sizes.Num(),5);

	// Una copia ancora priva di asset può provare la tabella. Un'importazione
	// parziale invece lascerebbe uno studio vuoto anche nella partita.
	FVoxRoomDresser Set;
	for (const auto& Pair : Sizes)
	{
		const FName Model = Pair.Key;
		TestEqual(*Model.ToString(),Pair.Value.Num(),8);
		const FString Package = TEXT("/Game/VoxShow/Modelli/Stanze/") + Model.ToString();
		if (!FPackageName::DoesPackageExist(Package)) { continue; }
		auto* Mesh = LoadObject<UStaticMesh>(nullptr,*(Package + TEXT(".") + Model.ToString()));
		if (!TestNotNull(TEXT("modello della pianta"),Mesh)) { return false; }
		Set.Models.Add(Model,Mesh);
	}
	if (Set.Models.IsEmpty()) { AddInfo(TEXT("Montaggio rinviato, modelli da generare")); return true; }
	if (!TestEqual(TEXT("modelli importati"),Set.Models.Num(),5)) { return false; }

	// Usiamo lo stesso montaggio della partita in un mondo transitorio, senza BeginPlay.
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaPiante"));
	if (!TestNotNull(TEXT("mondo di prova"), World)) { return false; }
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	ON_SCOPE_EXIT
	{
		GEngine->DestroyWorldContext(World);
		World->DestroyWorld(false);
	};
	FVoxFoliage Foliage;
	TSet<UMaterialInstanceDynamic*> Crowns;
	for (int32 I=0; I<8; ++I)
	{
		Set.bMirror = I>=4;
		const double Side = Set.bMirror ? -1. : 1.;
		const FVector Origin(500.+900.*(I%4),-1050.*Side,0.);
		Set.Stage = World->SpawnActor<AActor>();
		if (!TestNotNull(TEXT("supporto dello studio"),Set.Stage)) { return false; }
		auto* Root = NewObject<USceneComponent>(Set.Stage);
		Set.Stage->SetRootComponent(Root);
		Root->SetWorldLocation(Origin);
		Root->RegisterComponent();
		for (const auto& Pose : VoxStudioPlants::Layout[I])
		{
			auto* Pot = VoxStudioPlants::Mount(Set,Pose);
			if (!TestNotNull(Pose.Species.Model,Pot)) { return false; }
			const FTransform Expected(FRotator(0,Set.bMirror ? 180.-Pose.Yaw : Pose.Yaw,0),
				Origin + Pose.Local*FVector(1.,Side,1.), FVector(Pose.Scale));
			TestTrue(TEXT("posa nelle due ali"),Pot->GetComponentTransform().Equals(Expected,.001));
			TestEqual(TEXT("collisione con il giocatore"),Pot->GetCollisionResponseToChannel(ECC_Pawn),ECR_Block);
			if (I==0) { TestTrue(Pose.Species.Model,Foliage.Add(*Pot)); }
			const int32 Slot = Pot->GetMaterialIndex(Pose.Species.Crown);
			auto* Crown = Cast<UMaterialInstanceDynamic>(Pot->GetMaterial(Slot));
			if (!TestNotNull(TEXT("chioma"),Crown)) { return false; }
			Crowns.Add(Crown);
			FLinearColor Tint;
			TestTrue(TEXT("tinta sulla chioma"),Crown->GetVectorParameterValue(FMaterialParameterInfo(TEXT("Tint")),Tint)
				&& Tint.Equals(Pose.Tint()));
			TestEqual(TEXT("due atlanti"),Pot->GetNumMaterials(),2);
			TestTrue(TEXT("vaso e terra originali"),Pot->GetMaterial(1-Slot)==Pot->GetStaticMesh()->GetMaterial(1-Slot));
		}
	}
	TestEqual(TEXT("chiome indipendenti"),Crowns.Num(),40);
	AddInfo(FString::Printf(TEXT("Montate %d chiome nei due corridoi"),Crowns.Num()));
	return true;
}

#endif
