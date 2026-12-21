#include "VoxDemoRoom.h"
#include "VoxStudioProp.h"
#include "VoxStudioPlants.h"

#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "ProceduralMeshComponent.h"
#include "VoxShow.h"
#include "World/VoxStudioWindow.h"
#include "World/VoxRoom.h"

#include "VoxRoomDresser.h"

namespace
{

	void SetVoxDemoSlot(UStaticMeshComponent* Mesh, FName Slot, UMaterialInterface* Material)
	{
		const int32 Index = Mesh->GetMaterialIndex(Slot);
		if (Index != INDEX_NONE)
		{
			Mesh->SetMaterial(Index, Material);
		}
	}
}

UStaticMeshComponent* VoxStudioPlants::Mount(const FVoxRoomDresser& Set, const FPlacement& Pose)
{
	auto* Pot = Set.Prop(Pose.Species.Model, Pose.Local, Pose.Yaw, true, FVector(Pose.Scale));
	const int32 Slot = Pot->GetMaterialIndex(Pose.Species.Crown);
	auto* Leaves = Slot == INDEX_NONE ? nullptr : Pot->CreateDynamicMaterialInstance(Slot);
	if (!Leaves)
	{
		UE_LOG(LogVoxShow, Error, TEXT("studio: manca %s su %s"), Pose.Species.Crown, Pose.Species.Model);
		return nullptr;
	}
	Leaves->SetVectorParameterValue(TEXT("Tint"), Pose.Tint());
	return Pot;
}

bool FVoxDemoRoom::Create(UWorld* World, const FBox& Bounds, bool bPreview)
{
	return BuildStudio(World, Bounds, bPreview, 0);
}

bool FVoxDemoRoom::BuildStudio(UWorld* World, const FBox& Bounds, bool bPreview, int32 Index)
{
	if (!World || !Bounds.IsValid || !Bounds.GetSize().Equals(FVector(880, 900, 320), 1.) || Index < 0 || Index >= 8 || LightingRigs[Index].Walls.IsValid())
	{
		return false;
	}
	const bool bPrimary = Index == 0;
	auto& Rig = LightingRigs[Index];
	TArray<ULightComponent*> Washes;
	const bool bMirror = Index >= 4;
	const FString Number = FString::Printf(TEXT("%02d"), Index + 1);
	const FName RoomId(*FString::Printf(TEXT("stanza_%d"), Index + 1));
	FVector Origin = Bounds.GetCenter() + FVector(0, bMirror ? -60 : 60, 0);
	Origin.Z = Bounds.Min.Z;
	FVoxRoomDresser Set;
	Set.bPreview = bPreview;
	Set.bMirror = bMirror;
	const FString NumberModel = TEXT("SM_NumeroStudio") + Number;
	if (!Set.Prepare(World, Origin, *NumberModel))
	{
		return false;
	}
	Set.StudioBounds = Bounds;

	// Spegni la luce puntiforme di servizio nella sola copia di gioco.
	for (TActorIterator<APointLight> It(World); It; ++It)
	{
		if (Bounds.IsInside(It->GetActorLocation()))
		{
			It->PointLightComponent->SetVisibility(false);
		}
	}
	const FLinearColor Warm(1.f, .53f, .246f);
	const FLinearColor Cream(.88f, .73f, .51f);
	// Facing ruota di 180° nell'altra ala. Compensa solo sulle pareti
	// asimmetriche per lasciare la finestra dal lato del divano.
	const FVector LiningScale(bMirror ? -1. : 1., 1., 1.);
	auto* Lining = Set.Prop(TEXT("SM_ParetiStudio"), FVector::ZeroVector, 0, false, LiningScale);
	auto DynamicSlot = [](UStaticMeshComponent* Part, FName Slot) -> UMaterialInstanceDynamic*
	{
		const int32 Element = Part->GetMaterialIndex(Slot);
		if (Element == INDEX_NONE)
		{
			UE_LOG(LogVoxShow, Error, TEXT("studio: manca %s su %s"), *Slot.ToString(), *Part->GetName());
			return nullptr;
		}
		return Part->CreateDynamicMaterialInstance(Element);
	};
	Rig.Walls = DynamicSlot(Lining, TEXT("MI_TramaPareti"));
	if (!Rig.Walls.IsValid()) { return false; }
	auto* Led = Set.Finish(FLinearColor::White, 1.65f);
	Rig.Accents.Add(Led);
	auto* Felt = Set.Grain(Set.Wool, {.044f, .078f, .091f}, 1, 1);
	auto* Walnut = Set.Grain(Set.Timber, {.174f, .069f, .038f}, 1.8f, .68f);


	// Regia al di là del vetro, asse del microfono a 60 cm dal centro della nuova pianta.
	auto* Rust = Set.Grain(Set.Wool, {.398f, .098f, .041f}, 1, 1);
	auto* Gold = Set.Grain(Set.Wool, {.64f,.30f,.067f}, 1, 1);
	auto* Ivory = Set.Grain(Set.Wool, Cream, 1, 1);

	auto* Wood = Set.Grain(Set.Timber, {.248f,.091f,.046f}, 1.24f, 1.4f);
	auto* Opal = Set.Finish({1.f,.594f,.29f}, 3.2f);
	auto* Neon = Set.Finish({.032f,.53f,.68f}, 2.45f);
	auto* Brass = Set.Grain(Set.Satin, {.53f,.245f,.069f}, 2.4f, 2.4f);
	Brass->SetScalarParameterValue(TEXT("Roughness"), .39f);
	auto* DarkOak = Set.Grain(Set.Timber, {.146f,.059f,.029f}, 1.15f, 1.31f);
	Brass->SetScalarParameterValue(TEXT("Metallic"), .64f);
	auto Furnish = [&](FName Model, FVector At, float Yaw=0.f, bool bSolid=false, FVector Scale=FVector::OneVector)
	{
		auto* Part = Set.Prop(Model, At, Yaw, bSolid, Scale);
		SetVoxDemoSlot(Part, TEXT("MI_Legno"), Wood);
		SetVoxDemoSlot(Part, TEXT("MI_Noce"), DarkOak);
		const bool bPanel = Model == TEXT("SM_Pannello");
		const bool bSlat = Model == TEXT("SM_Listelli");
		if (bPanel || bSlat || Model == TEXT("SM_Banco") || Model == TEXT("SM_Rack")
			|| Model == TEXT("SM_Scrivania") || Model == TEXT("SM_Tavolino"))
		{
			// Le UV sono in metri. Compensa in verticale i pannelli allungati.
			// Sposta la vena di ogni asse per evitare che i nodi si ripetano in fila.
			const float Shift = FMath::Frac(float(At.X*.0193 + At.Y*.0071));
			auto* Oil = Set.Grain(Set.Timber, bSlat ? FLinearColor(.232f,.094f,.043f) :
				FLinearColor(.268f,.109f,.051f), .91f*Scale.Z, 1.17f);
			Oil->SetVectorParameterValue(TEXT("OffsetUV"),FLinearColor(Shift,.47f*Shift,0,0));
			Oil->SetScalarParameterValue(TEXT("Roughness"), bPanel || bSlat ? .59f : .415f);
			SetVoxDemoSlot(Part, TEXT("MI_Legno"), Oil);
			if (bPanel)
			{
				SetVoxDemoSlot(Part, TEXT("MI_Parete"), Set.Grain(Set.Wool,
					At.Y < 0 ? FLinearColor(.062f,.124f,.154f) : FLinearColor(.044f,.078f,.091f),
					.91f, .91f*Scale.Z));
			}
			if (bSlat) { SetVoxDemoSlot(Part, TEXT("MI_Tela"), Felt); }
		}
		SetVoxDemoSlot(Part, TEXT("MI_Ottone"), Brass);
		SetVoxDemoSlot(Part, TEXT("MI_LED"), Led);
		SetVoxDemoSlot(Part, TEXT("MI_Opale"), Opal);
		return Part;
	};
	// Superfici che fermano gli oggetti senza allargare la collisione del giocatore.
	auto Solid = [](UStaticMeshComponent* Part)
	{
		Part->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Part->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
		return Part;
	};
	auto Bind = [&](UStaticMeshComponent* Part, EVoxControl Control)
	{
		Controls.Add(Solid(Part), Control);
		return Part;
	};
	bool bReady = true;
	// La visita e l'host hanno i corpi Chaos. Gli ospiti costruiscono la stessa
	// collezione nello stesso ordine e usano i corpi solo per la mira.
	const bool bSimulate = bPreview ? bPrimary : World->GetNetMode() != NM_Client;
	auto MakeItem = [&](UStaticMesh* Mesh, const TCHAR* Name, EVoxMatter Matter, float Kg, const FTransform& Pose) -> AVoxStudioProp*
	{
		auto* Item = World->SpawnActor<AVoxStudioProp>();
		if (!Item || !Item->Prepare(Mesh,Name,Matter,Kg,Pose,bSimulate))
		{
			if (Item) { Item->Destroy(); }
			bReady = false;
			return nullptr;
		}
		Item->Slot = Items.Add(Item);
		return Item;
	};
	auto Loose = [&](FName Model, const TCHAR* Name, EVoxMatter Matter, float Kg,
		FVector Base, float Yaw, UStaticMeshComponent* Support = nullptr) -> AVoxStudioProp*
	{
		// Il riferimento è il piano di appoggio. Nessun vincolo col mobile una volta creato.
		// Tazza e libro sono già figli del tavolo ruotato. Le periferiche si
		// orientano con il computer per tenere il mouse a destra della tastiera.
		if (bMirror && !Support)
		{
			if (Model == TEXT("SM_Mouse") || Model == TEXT("SM_Tastiera") ||
				Model == TEXT("SM_Rivista") || Model == TEXT("SM_Occhiali")) { Base.X = 20.-Base.X; }
			Base = Set.Place(Base);
			Yaw = Set.Facing(Yaw);
		}
		FTransform Pose(FRotator(0, Yaw, 0), Base);
		Pose *= Support ? Support->GetComponentTransform() : Set.Stage->GetActorTransform();
		auto* Item = MakeItem(Set.Models.FindChecked(Model),Name,Matter,Kg,Pose);
		if (!Item) { return nullptr; }
		auto* Skin = Item->Body.Get();
		Item->bHeadphones = Model == TEXT("SM_Cuffie");
		if (!Item->bHeadphones) { SetVoxDemoSlot(Skin,TEXT("MI_Ottone"),Brass); }
		else
		{
			Skin->SetBoundsScale(1.08f);
			Skin->SetWorldPositionOffsetDisableDistance(1200);
			Skin->SetEvaluateWorldPositionOffset(false);
		}
		if (Matter == EVoxMatter::Fabric)
		{
			SetVoxDemoSlot(Skin,TEXT("MI_Avorio"),Set.Grain(Set.CoverCloth,Cream,1,1));
			SetVoxDemoSlot(Skin,TEXT("MI_Ocra"),Set.Grain(Set.CoverCloth,{.64f,.30f,.067f},1,1));
			SetVoxDemoSlot(Skin,TEXT("MI_Petrolio"),Set.Grain(Set.CoverCloth,{.028f,.114f,.121f},1,1));
			if (((bPreview && bPrimary) || (!bPreview && FApp::CanEverRender())) && !Item->FitCover()) { bReady = false; return nullptr; }
		}
		return Item;
	};
	auto Plant = [&](const VoxStudioPlants::FPlacement& Pose)
	{
		auto* Pot = VoxStudioPlants::Mount(Set, Pose);
		if (!Pot || (bPreview && bPrimary && !Foliage.Add(*Pot))) { bReady = false; }
	};
	// La pianta gestisce i muri e il pavimento per il giocatore. I due
	// UCX aggiuntivi fermano gli oggetti liberi alle quote delle finiture.
	Solid(Set.Prop(TEXT("SM_ParquetStudio"), FVector::ZeroVector));
	auto* Roof = Solid(Furnish(TEXT("SM_SoffittoStudio"), FVector::ZeroVector));
	auto* Cove = DynamicSlot(Roof, TEXT("MI_GolaStudio"));
	if (!Cove) { return false; }
	Rig.Accents.Add(Cove);

	// Il telaio del telo arretra tra due torri in noce. I diffusori a pozzetti
	// e il rivestimento in noce spezzano la superficie delle pareti laterali.
	for (double Side : {-1., 1.})
	{
		for (int32 I=0; I<2; ++I)
		{
			Furnish(TEXT("SM_Listelli"), {434, Side*(228+92*I), 15}, 90);
			Furnish(TEXT("SM_Listelli"), {-434, Side*(135+92*I), 15}, -90);
		}
		Set.Block({425, Side*181, 154}, {3, 1.6, 259}, Opal);
		Furnish(TEXT("SM_Diffrazione"), {428, Side*260, 115}, 90, true);
		Furnish(TEXT("SM_Diffrazione"), {-428, Side*166, 115}, -90, true);
		Furnish(TEXT("SM_Listelli"), {Side*385, -504, 16});
		Furnish(TEXT("SM_Diffrazione"), {Side*326, -497, 122}, 0, true);
		for (int32 I = 0; I < 2; ++I)
		{
			Furnish(TEXT("SM_Pannello"), {Side*(143+I*66), -504, 114}, 0, false, {1,1,1.44});
		}
	}
	for (double Side : {-1.,1.})
	{
		auto* Shelf = Furnish(TEXT("SM_Archivio"), Side > 0 ? FVector(402,-396,.3) : FVector(-403,-393,.3),
			Side*90., true);
		for (FVector Roll : {FVector(25,8.5,81.6), FVector(-39,8.5,118.6), FVector(-20,8.5,155.6)})
		{
			Loose(TEXT("SM_Bobina"), TEXT("la bobina"), EVoxMatter::Metal, .63f, Roll, 0, Shelf);
		}
	}
	// La chioma lascia libero il passaggio accanto alla spalla della vetrata.
	for (const auto& Pose : VoxStudioPlants::Layout[Index])
	{
		Plant(Pose);
	}

	// Isole sospese sopra il tappeto e in regia.
	for (double X : {-232., 0., 232.})
	{
		for (double Y : {-374., -86., 56., 198.})
		{
			auto* Cloud = Solid(Furnish(TEXT("SM_Nuvola"), {X,Y,316}));
			SetVoxDemoSlot(Cloud, TEXT("MI_Petrolio"), Felt);
		}
	}
	for (double Y : {-191., 298.})
	{
		for (double X : {-371., -174., 13., 175., 371.})
		{
			Furnish(TEXT("SM_Faro"), {X,Y,312}, Y < 0 ? 180.f : 0.f);
		}
	}
	// Il fotogramma è disegnato per il copione sul leggio, sulla stessa UV 16:9 del video.
	Screen = Origin + FVector(421, 0, 161);
	auto* Cloth = UMaterialInstanceDynamic::Create(Set.Film, Set.Stage);
	Projection = Cloth;
	SetVoxDemoSlot(Bind(Furnish(TEXT("SM_Schermo"), {427,0,62},90,false,FVector(1.42)), EVoxControl::Screen), TEXT("MI_Schermo"), Cloth);
	Graphics.Add(Set.Softbox({260,0,168}, {100,0,122}, {1.f,.49f,.31f}, 158, 180, 236, 133));
	auto* Red = Set.Finish(FLinearColor::Black);
	Set.StudioLights[Index] = Red;
	StudioLights[Index] = Red;
	auto* Receiver = Set.Finish(FLinearColor::Black);
	LoungeLight = Receiver;
	SetVoxDemoSlot(Furnish(TEXT("SM_OnAir"), {433,0,266},90,false,FVector(1.47)), TEXT("MI_InOnda"), Red);
	SetVoxDemoSlot(Furnish(TEXT("SM_OnAir"), {0,380,242},180), TEXT("MI_InOnda"), Red);
	TallyLights[Index] = Set.Light({403,0,270}, {1.f,.027f,.009f}, 148, 157);

	// Un solo vetro fra le due battute, con la propria collisione e i passaggi liberi ai lati.
	auto* Partition = Furnish(TEXT("SM_Vetrata"), {0,-230,0}, 0, true);
	SetVoxDemoSlot(Partition, TEXT("MI_Opale"), Led);
	Set.Prop(TEXT("SM_LastraRegia"), {0,-230,0}, 0, true)->SetCastShadow(false);
	Set.Label(*FString::Printf(TEXT("R E G I A     /     %s"),*Number), {0,-218.14,284.24}, 90, 12, 125);
	Set.Label(*FString::Printf(TEXT("S A L A     /     %s"),*Number), {0,-241.86,284.24}, -90, 12, 125);
	Desk = Origin + Set.Place(FVector(10, -439, 105));
	SetVoxDemoSlot(Furnish(TEXT("SM_Scrivania"), {10, -450, 0}, 0, true), TEXT("MI_LED"), Led);
	auto* Monitor = Furnish(TEXT("SM_Computer"), {10, -459, 75});
	SetVoxDemoSlot(Monitor, TEXT("MI_Schermo"), Set.ScreenUI);
	// Solo nella visita F controlla l'atmosfera. In partita il vetro è tutto del 026.
	if (bPreview && bPrimary)
	{
		Bind(Monitor, EVoxControl::Lights);
		Set.Label(TEXT("STUDIO   01"), {-8.5, -455.5, 118}, 90, 2.45f, 15);
		Set.Label(TEXT("ATMOSFERA"), {27, -455.5, 118}, 90, 2.05f, 17);
		Rig.Monitor = Set.Label(TEXT("Tramonto"), {10, -455.5, 109.2}, 90, 5.85f, 35);
		Set.Block({10, -455.5, 104.1}, {15, .075, .19}, Led);
		Set.Label(TEXT("F     Cambia luce"), {10, -455.5, 93.8}, 90, 2.4f, 23);
	}
	Bind(Furnish(TEXT("SM_Sedia"), {1, -353, .3}, 172, true), EVoxControl::Chair);
	for (double Side : {-1.,1.})
	{
		Bind(Furnish(TEXT("SM_Diffusore"), {10.+51*Side,-465,75}, static_cast<float>(Side*9)), EVoxControl::Monitors);
	}
	auto* Console = Bind(Furnish(TEXT("SM_Banco"), {-132,-448,.3},-4,true), EVoxControl::Console);
	auto* Rack = Bind(Furnish(TEXT("SM_Rack"), {137,-454,.3},12,true), EVoxControl::Rack);
	SetVoxDemoSlot(Console, TEXT("MI_LED"), Neon);
	auto* Radio = Set.Finish({.032f,.53f,.68f}, 2.45f);
	RackLed = Radio;
	SetVoxDemoSlot(Rack, TEXT("MI_LED"), Radio);
	// La coppia stereo percorre i 188,5 mm di guida sul piano inclinato del banco.
	for (double Side : {-1.,1.})
	{
		auto* Cap = Furnish(TEXT("SM_Cursore"), FVector::ZeroVector);
		Cap->AttachToComponent(Console, FAttachmentTransformRules::KeepRelativeTransform);
		Cap->SetRelativeRotation(FRotator(0,0,10));
		Sliders.Add(Cap);
	}
	// Un indicatore di uscita per la prova di ascolto sul bordo del banco.
	auto* Peak = Set.Finish({1.f,.045f,.007f},2.4f);
	for (int32 I=0; I<16; ++I)
	{
		const double X = (I-7.5)*3.;
		auto* Segment = Set.Block({-129.43+X,-411.25-X*.0699,74.9},{2.48,.5,1.14},I<12 ? Neon : I<15 ? Opal : Peak);
		Segment->SetRelativeRotation(FRotator(0,Set.Facing(-4),0));
		Meters.Add(Segment);
	}
	UpdatePanel(0.f, 0.f);
	auto* Headphones = Loose(TEXT("SM_Cuffie"), TEXT("le cuffie"), EVoxMatter::Plastic, .32f, {136,-449,120.4},18);
	Loose(TEXT("SM_Mouse"), TEXT("il mouse"), EVoxMatter::Plastic, .093f, {34.5,-440,75.4},0);
	Loose(TEXT("SM_Tastiera"), TEXT("la tastiera"), EVoxMatter::Plastic, .72f, {6,-440,75.1},0);
	Loose(TEXT("SM_Rivista"), TEXT("la rivista"), EVoxMatter::Paper, .148f, {-38,-435,75.08}, -6);
	Loose(TEXT("SM_Occhiali"), TEXT("gli occhiali"), EVoxMatter::Plastic, .043f, {-38,-430,76.4}, 12);

	// Il salotto rimane fuori dalla linea di vista microfono-schermo.
	auto* Couch = Furnish(TEXT("SM_Divano"), {211,317,.3}, 180, true);
	SetVoxDemoSlot(Couch, TEXT("MI_Ocra"), Rust);
	SetVoxDemoSlot(Couch, TEXT("MI_Risvolto"), Gold);
	SetVoxDemoSlot(Couch, TEXT("MI_Avorio"), Ivory);
	Bind(Couch,EVoxControl::Sofa);
	for (int32 I=0; I<2; ++I)
	{
		auto* Pad = Furnish(TEXT("SM_Seduta"),FVector::ZeroVector);
		Pad->AttachToComponent(Couch, FAttachmentTransformRules::KeepRelativeTransform);
		Pad->SetRelativeRotation(FRotator::ZeroRotator);
		Pad->SetRelativeLocation(FVector(I ? 36. : -36.,10.5,26.));
		// Un corpo cinematico conserva i contatti durante l'urto. Un UCX riscalato
		// a ogni passo perdeva il sostegno perfino con il CCD attivo sul libro.
		auto* Top = Bind(Set.Prop(TEXT("SM_Seduta"),FVector::ZeroVector,0,true),EVoxControl::Sofa);
		Top->SetVisibility(false);
		Top->SetCastShadow(false);
		Top->AttachToComponent(Couch, FAttachmentTransformRules::KeepRelativeTransform);
		Top->SetRelativeRotation(FRotator::ZeroRotator);
		Top->SetRelativeLocation(Pad->GetRelativeLocation());
		Top->ComponentTags.Add(I ? TEXT("VoxSeatR") : TEXT("VoxSeatL"));
		Supports[I] = Top;
		SetVoxDemoSlot(Pad,TEXT("MI_Ocra"),Rust);
		SetVoxDemoSlot(Pad,TEXT("MI_Risvolto"),Gold);
		Pads[I] = Pad;
	}
	Loose(TEXT("SM_Cuscino"), TEXT("il cuscino"), EVoxMatter::Fabric, .47f, {-45,14,44.5},-9,Couch);
	Loose(TEXT("SM_Guanciale"), TEXT("il guanciale"), EVoxMatter::Fabric, .39f, {43,18,44.2},-20,Couch);
	auto* Table = Furnish(TEXT("SM_Tavolino"),{213,188,.3},-3,true);
	Loose(TEXT("SM_Rivista"), TEXT("la rivista"), EVoxMatter::Paper, .148f, {-16,-1,42.12},171,Table);
	Loose(TEXT("SM_Libro"), TEXT("il libro"), EVoxMatter::Paper, .51f, {12,3,42.12},189,Table);
	Loose(TEXT("SM_Tazza"), TEXT("la tazza"), EVoxMatter::Ceramic, .27f, {33,-6,42.12},-26,Table);
	Loose(TEXT("SM_Piattino"), TEXT("il piattino"), EVoxMatter::Ceramic, .19f, {-38,0,42.12},0,Table);
	Loose(TEXT("SM_Frollino"), TEXT("il biscotto"), EVoxMatter::Biscuit, .023f, {-41,-.5,43.93},-35,Table);
	Loose(TEXT("SM_Frollino"), TEXT("il biscotto"), EVoxMatter::Biscuit, .023f, {-35,.5,43.93},45,Table);
	if (!bReady || !Headphones) { return false; }
	auto* Lamp = Furnish(TEXT("SM_Lettura"),{347,298,.3},0,true);
	Bind(Lamp, EVoxControl::Lamp);
	// La luce attraversa le pieghe e la fodera secondo la mappa del tessuto.
	// Conservare il materiale importato anche al primo spegnimento.
	const int32 ShadeSlot = Lamp ? Lamp->GetMaterialIndex(TEXT("MI_Paralume")) : INDEX_NONE;
	if (ShadeSlot != INDEX_NONE)
	{
		Rig.Shade = Lamp->CreateDynamicMaterialInstance(ShadeSlot);
		if (!Rig.Shade.IsValid()) { return false; }
	}
	else
	{
		// Compatibilità con la piantana già importata prima del nuovo atlante.
		auto* Linen = Set.Finish({1.f,.675f,.39f}, 2.45f, .93f);
		Rig.Shade = Linen;
		SetVoxDemoSlot(Lamp, TEXT("MI_Opale"), Linen);
	}
	auto* Filament = Set.Light({347,298,140}, {1.f,.475f,.188f}, 137, 318);
	Filament->SetSourceRadius(11.f);
	Reading.Add(Filament);
	Reading.Add(Set.Softbox({345,298,119}, {289,281,0}, Warm, 106, 250, 52, 48));
	// Sul lato opposto alla finestra rimane il trattamento acustico.
	for (int32 I = 0; I < 2; ++I)
	{
		Furnish(TEXT("SM_Listelli"), {-121.-92.*I, 384, 15}, 180);
	}
	for (int32 I = 0; I < 3; ++I)
	{
		Furnish(TEXT("SM_Pannello"), {-144.-66.*I, 373, 97}, 180, false, {1,1,1.53});
	}
	TArray<ULightComponent*> Ambient;
	Ambient.Add(Set.Softbox({210,315,271}, {210,386,156}, Warm, 58, 278, 222, 52));

	if (bPrimary)
	{
		// Tessuto della tenda nella sala, indipendente dalle finiture della casa.
		auto* Shade = Set.Grain(Set.Wool, {.029f,.105f,.124f}, 1.15f, 1.f);
		auto* Selvedge = Set.Grain(Set.Wool, {.016f,.058f,.077f}, 1.15f, 1.f);
		auto* Thread = Set.Grain(Set.Wool, {.43f,.238f,.089f}, 1, 1);
		for (TActorIterator<AVoxStudioWindow> It(World); It; ++It)
		{
			if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
			if (It->FrameModel != Set.Models.FindChecked(TEXT("SM_Finestra"))
				|| It->FoldModel != Set.Models.FindChecked(TEXT("SM_Piega"))) { return false; }
			Windows.Add(*It);
			TInlineComponentArray<UStaticMeshComponent*> Parts(*It);
			for (auto* Part : Parts)
			{
				SetVoxDemoSlot(Part, TEXT("MI_Noce"), DarkOak);
				SetVoxDemoSlot(Part, TEXT("MI_Ottone"), Brass);
				SetVoxDemoSlot(Part, TEXT("MI_Petrolio"), Shade);
				SetVoxDemoSlot(Part, TEXT("MI_Parete"), Selvedge);
				SetVoxDemoSlot(Part, TEXT("MI_Ocra"), Thread);
			}
		}
		if (Windows.IsEmpty())
		{
			UE_LOG(LogVoxShow, Error, TEXT("sala: mancano le finestre, rigenerare la mappa"));
			return false;
		}
	}
	// Le superfici continue di tutta la casa provengono da genera_mappa.py.
	// Al di là della vetrata, le finiture del tratto di corridoio di fronte allo studio.
	bool bSingleHall = false;
	for (TActorIterator<AVoxRoom> It(World); It; ++It)
	{
		if (It->RoomId == TEXT("corridoio")) { bSingleHall = true; break; }
	}
	if (bPrimary && bSingleHall)
	{
		for (double Y : {411.,769.})
		{
			Set.Block({200,Y,296}, {1280,2,12}, Walnut);
			Set.Block({200,Y,289}, {1280,2,1.2}, Opal);
			Set.Block({451,Y,8}, {774,2,16}, Walnut);
			Set.Block({-250,Y,8}, {370,2,16}, Walnut);
		}
		Furnish(TEXT("SM_Listelli"), {424,766,17}, 180);
		Furnish(TEXT("SM_Listelli"), {-215,766,17}, 180);
		Plant({VoxStudioPlants::Bird, {411,723,.3},-38,1.06});
		Plant({VoxStudioPlants::Bird, {-192,727,.3},53,1.08});
	}

	auto* Rug = Solid(Furnish(TEXT("SM_Tappeto"), {87,0,.3}));
	SetVoxDemoSlot(Rug, TEXT("MI_Petrolio"), Felt);
	SetVoxDemoSlot(Rug, TEXT("MI_Parete"), Rust);
	SetVoxDemoSlot(Rug, TEXT("MI_Ocra"), Gold);
	SetVoxDemoSlot(Rug, TEXT("MI_Avorio"), Ivory);
	const FVector Foot(135,-45,.9);
	Bind(Set.Prop(TEXT("SM_BaseLeggio"),Foot,90,true),EVoxControl::Lectern);
	auto* Column = Bind(Set.Prop(TEXT("SM_SteloLeggio"),Foot,90,true),EVoxControl::Lectern);
	auto* Board = Bind(Set.Prop(TEXT("SM_Leggio"),Foot,90,true),EVoxControl::Script);
	auto* Sheets = Bind(Set.Prop(TEXT("SM_Fogli"),Foot,90),EVoxControl::Script);
	if (!Lectern.Assemble(*Column,*Board,*Sheets)) { return false; }
	if (bPreview)
	{
		auto Script = [&](double X, double Y, const TCHAR* First, const TCHAR* Second, float Size, bool bMark = false)
		{
			Lectern.Scenes[0].Add(FText::FromString(First));
			Lectern.Scenes[1].Add(FText::FromString(Second));
			auto* Front = Set.Label(TEXT(""),Foot,180,Size,17.8f);
			auto* Backup = Set.Label(TEXT(""),Foot,180,Size,17.8f);
			const FColor Color = bMark ? FColor(39,7,3) : FColor(3,3,4);
			Front->SetTextRenderColor(Color);
			Backup->SetTextRenderColor(Color);
			Lectern.AddLine(X,Y-3.2,*Front,*Backup);
		};
		const FString StudioTitle = FString::Printf(TEXT("VOXSHOW    /    %s"), *Number);
		Script(-11, 9.2, *StudioTitle, *StudioTitle, 1.15f, true);
		Script(-11, 5.3, TEXT("Il traghetto"), TEXT("Il ritorno"), 2.35f);
		Script(-11, 1.8, TEXT("EST.  PORTO    -    SERA"), TEXT("INT.  CABINA  -  NOTTE"), 1.15f);
		Script(-11, -3.1, TEXT("Un fischio nella nebbia."), TEXT("La sirena tace."), 1.24f);
		Script(-11, -5.3, TEXT("La luce si allontana."), TEXT("Si accende il faro."), 1.24f);
		Script(-11, -10.6, TEXT("1   /   2"), TEXT("1   /   2"), 1.f, true);
		Script(11, 9.2, TEXT("SCENA    01"), TEXT("SCENA    02"), 1.15f, true);
		Script(11, 5.7, TEXT("MARTA"), TEXT("LEO"), 1.24f, true);
		Script(11, 3.5, TEXT("Ci sei ancora?"), TEXT("Vedi la luce?"), 1.9f);
		Script(11, -.8, TEXT("LEO"), TEXT("MARTA"), 1.24f, true);
		Script(11, -3, TEXT("Guarda il molo."), TEXT("Sì. Ti vedo."), 1.71f);
		Script(11, -5.3, TEXT("Sono qui."), TEXT("Bentornato."), 1.71f);
		Script(11, -10.6, TEXT("2   /   2"), TEXT("2   /   2"), 1.f, true);
		if (!Lectern.SetLines(Lectern.Scenes[0])) { return false; }
	}
	else
	{
		Book.Stands.Add(RoomId, Lectern);
	}
	// Solo la meccanica del braccio ha bisogno di invertire il verso dei
	// giunti. Il perno della testata e il cavo seguono lo stesso asse.
	auto ArmPart = [&](FName Model)
	{
		return Set.Prop(Model, {108,30,68.5}, 90, false, FVector(bMirror ? -1. : 1., 1., 1.));
	};
	auto* Boom = ArmPart(TEXT("SM_Microfono"));
	// Vernice a polvere, abbastanza opaca da leggere il filtro senza riflessi bianchi su ogni filo.
	auto* Charcoal = Set.Grain(Set.Satin, {.018f,.021f,.026f}, 3.1f, 3.1f);
	Charcoal->SetScalarParameterValue(TEXT("Roughness"), .61f);
	Charcoal->SetScalarParameterValue(TEXT("Specular"), .085f);
	Bind(Boom,EVoxControl::Mic);
	SetVoxDemoSlot(Boom, TEXT("MI_Metallo"), Charcoal);
	auto* Nickel = Set.Grain(Set.Satin, {.19f,.184f,.17f}, 5.f, 3.f);
	Nickel->SetScalarParameterValue(TEXT("Metallic"), .54f);
	Nickel->SetScalarParameterValue(TEXT("Roughness"), .49f);
	SetVoxDemoSlot(Boom, TEXT("MI_Alluminio"), Nickel);
	auto* Bronze = Set.Grain(Set.Satin, {.44f,.212f,.066f}, 4.f, 4.f);
	Bronze->SetScalarParameterValue(TEXT("Metallic"), .68f);
	Bronze->SetScalarParameterValue(TEXT("Roughness"), .38f);
	SetVoxDemoSlot(Boom, TEXT("MI_Ottone"), Bronze);
	auto* Membrane = Set.Grain(Set.Satin, {.77f,.41f,.105f}, 4.f, 4.f);
	Membrane->SetScalarParameterValue(TEXT("Metallic"), .29f);
	SetVoxDemoSlot(Boom, TEXT("MI_Ocra"), Membrane);
	auto* Rubber = Set.Finish({.024f,.027f,.032f}, 0, .81f);
	Rubber->SetScalarParameterValue(TEXT("Specular"), .16f);
	SetVoxDemoSlot(Boom, TEXT("MI_Tela"), Rubber);
	SetVoxDemoSlot(Boom, TEXT("MI_Petrolio"), Set.Grain(Set.Satin, {.016f,.085f,.093f}, 3.f, 3.f));
	if (!AddVoxPopScreen(Boom)) { return false; }

	// Stessa origine di montaggio per le quattro mesh. L'antipop è figlio della
	// testata e mantiene la distanza dalla capsula per tutta la corsa.
	auto Link = [&](FName Model)
	{
		auto* Part = ArmPart(Model);
		SetVoxDemoSlot(Part, TEXT("MI_Metallo"), Charcoal);
		SetVoxDemoSlot(Part, TEXT("MI_Alluminio"), Nickel);
		SetVoxDemoSlot(Part, TEXT("MI_Ottone"), Bronze);
		SetVoxDemoSlot(Part, TEXT("MI_Tela"), Rubber);
		return Part;
	};
	auto* Clamp = Solid(Link(TEXT("SM_Morsetto")));
	auto* Rocker = Bind(Link(TEXT("SM_Bilanciere")),EVoxControl::Arm);
	auto* Forearm = Bind(Link(TEXT("SM_Avambraccio")),EVoxControl::Arm);
	Arm.Assemble(*Clamp,*Rocker,*Forearm,*Boom,*Rubber);
	if (!bPreview)
	{
		// Due pezzi di nastro sulla lana indicano dove stare per vedere il telo
		// libero dall'antipop. La T segue il microfono della singola postazione.
		const FVector Mark = Set.Place(FVoxBoom::ReaderMark(*Boom, Origin.Z + 1.01) - Origin);
		Set.Block(Mark + FVector(7,0,0), {3,27,.16}, Ivory);
		Set.Block(Mark - FVector(2,0,0), {15,3,.16}, Ivory);
	}

	// Il piatto tornito parte a quota tappeto e incontra il morsetto a 75,7 cm.
	auto* Stand = Furnish(TEXT("SM_Asta"), {110.5,81,.8}, 0, true);
	Bind(Stand,EVoxControl::Mic);
	SetVoxDemoSlot(Stand, TEXT("MI_InOnda"), Red);
	SetVoxDemoSlot(Stand, TEXT("MI_Metallo"), Charcoal);
	Cable.Assemble(*Headphones,*Rack,*Stand,*Rubber,*Nickel,*Bronze);

	// Il calore viene dalla piantana e dal leggio. Una sorgente larga e bassa
	// schiarisce le ombre del microfono senza illuminare a giorno il parquet.
	Ambient.Add(Set.Softbox({-68,-92,282}, {-68,-92,0}, {1.f,.68f,.445f}, 254, 624, 216, 151, true));
	Ambient.Add(Set.Softbox({164,260,282}, {164,260,0}, Warm, 158, 466, 154, 99, true));
	Set.Light({0,-178,282}, Warm, 34, 170);
	Ambient.Add(Set.Softbox({12,-294,272}, {4,-460,72}, {1.f,.685f,.446f}, 242, 467, 198, 104, true));
	Set.Softbox({-132,-415,190}, {-131,-427,35}, Warm, 67, 227, 88, 65);
	Set.Softbox({0,-210,172}, {0,45,115}, {.52f,.685f,1.f}, 62, 453, 304, 108);
	// La zona di lettura conserva il 78% di questa sorgente anche al minimo.
	auto* Reader = Set.Softbox({87,-22,203}, {134,-39,117}, {1.f,.811f,.611f}, 20, 181, 64, 34);
	Reader->SetSpecularScale(.14f);
	// La superficie chiara dello schermo si riflette sulla capsula. L'ampia sorgente
	// laterale separa il telaio dal fondo senza rivolgere un faretto verso il lettore.
	auto* ScreenEdge = Set.Softbox({222,38,201}, {117,-24,133}, {.60f,.76f,1.f}, 57, 218, 84, 117);
	ScreenEdge->SetSpecularScale(.62f);
	Graphics.Add(ScreenEdge);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	// Senza Lumen rinforziamo le stesse sorgenti, evitando due softbox aggiuntive.
	Set.Softbox({-116,42,196}, {81,32,115}, {.83f,.83f,1.f}, bLight ? 122.f : 79.f, 324, 186, 168);
	Set.Softbox({-88,-241,228}, {12,-398,128}, {.77f,.83f,1.f}, bLight ? 133.f : 54.f, 269, 146, 115)->SetSpecularScale(.09f);
	// Il ritorno caldo del parquet raggiunge le isole acustiche e il bordo
	// della vetrata. Non deve generare un secondo riflesso sul microfono.
	auto* Bounce = Set.Softbox({0,0,154}, {0,0,310}, {1.f,.701f,.43f}, bLight ? 102.f : 78.f, 396, 412, 310);
	Bounce->SetSpecularScale(.035f);
	Ambient.Add(Bounce);
	for (double Side : {-1.,1.})
	{
		for (double X : {-258.,258.})
		{
			Ambient.Add(Set.Softbox({X,Side*194,246}, {X*1.49,Side*238,154}, Warm, 98, 182, 91, 73));
		}
		Ambient.Add(Set.Softbox({308*Side,-340,197}, {408*Side,-402,115}, Warm, 68, 265, 124, 132));
		Washes.Add(Set.Light({370*Side,0,255}, FLinearColor::White, 148, 352));
		Washes.Add(Set.Light({295*Side,333,241}, FLinearColor::White, 102, 274));
		Washes.Add(Set.Light({222*Side,-452,226}, FLinearColor::White, 106, 292));
		Washes.Add(Set.Light({172*Side,-181,272}, FLinearColor::White, 101, 275));
	}
	// Il fronte del numero guarda sempre +X. I caratteri non vanno ribaltati.
	const float NumberYaw = bMirror ? 180.f : 0.f;
	const FVector NicheAt(-438, 0, 166);
	auto* Niche = Solid(Set.Prop(TEXT("SM_NicchiaStudio"), NicheAt, NumberYaw));
	auto* Digits = Set.Prop(FName(*NumberModel), NicheAt, NumberYaw);
	auto* Strip = DynamicSlot(Niche, TEXT("MI_LuceNicchia"));
	if (!Strip || Digits->GetMaterialIndex(TEXT("MI_LuceNicchia")) == INDEX_NONE) { return false; }
	SetVoxDemoSlot(Digits, TEXT("MI_LuceNicchia"), Strip);
	Rig.Accents.Add(Strip);
	Set.Softbox({-324, 58, 211}, {-434, 25, 151}, Warm, 88, 244, 115, 77);
	// Rimbalzo largo sul tessuto di fondo. Il legno resta leggibile anche
	// quando la piantana è spenta e la luce perimetrale è al minimo.
	Set.Softbox({-289,-37,148}, {-434,-15,132}, {1.f,.66f,.43f}, 48, 253, 210, 170)->SetSpecularScale(.045f);

	// Il dittico riporta le immagini del copione sulla parete della regia.
	auto* Frames = Bind(Furnish(TEXT("SM_Stampe"), {10,-506,190}), EVoxControl::Wall);
	SetVoxDemoSlot(Frames, TEXT("MI_Schermo"), Set.Print);
	Set.Label(TEXT("01   /   LA VOCE"), {bMirror ? 50. : -30.,-504.17,152.3}, 90, 1.88f, 32)->SetTextRenderColor(FColor(26,24,21));
	Set.Label(TEXT("02   /   IL TRAGHETTO"), {bMirror ? -30. : 50.,-504.17,152.3}, 90, 1.88f, 39)->SetTextRenderColor(FColor(26,24,21));
	Rig.Install(Set,TallyLights[Index].Get(),Reader,Filament,Washes,Ambient);
	SetScreen(true);
	SetOnAir(false);
	Set.StudioBounds.Init();
	if (!bReady) { return false; }
	if (!bPrimary || (bPreview && FParse::Param(FCommandLine::Get(),TEXT("VoxCasaPrima")))) { return true; }

	// Un solo allestimento per tutti. L'ordine numerico è anche quello delle
	// pose replicate. La visita mantiene i 19 oggetti della sua prova fisica.
	TMap<FName,FBox> Studios;
	for (TActorIterator<AVoxRoom> It(World); It; ++It) { Studios.Add(It->RoomId, It->GetSpaceBounds()); }
	for (int32 I=1; I<8; ++I)
	{
		const FName Id(*FString::Printf(TEXT("stanza_%d"),I+1));
		const FBox* Space = Studios.Find(Id);
		FVoxDemoRoom Room;
		if (!Space || !Room.BuildStudio(World,*Space,bPreview,I) || Room.Items.Num()!=19)
		{
			UE_LOG(LogVoxShow,Error,TEXT("studio: allestimento %s incompleto, verificare la pianta da 880 x 900 cm"),*Id.ToString());
			return false;
		}
		LightingRigs[I] = MoveTemp(Room.LightingRigs[I]);
		StudioLights[I] = Room.StudioLights[I];
		Set.StudioLights[I] = StudioLights[I].Get();
		TallyLights[I] = Room.TallyLights[I];
		if (!bPreview)
		{
			Book.Stands.Append(MoveTemp(Room.Book.Stands));
			for (const auto& Item : Room.Items) { Item->Slot = Items.Add(Item); }
		}
	}
	UE_LOG(LogVoxShow,Display,TEXT("studio: otto regie complete, 19 oggetti per studio, ala destra specchiata"));
	Set.AddLoose = [&](UStaticMeshComponent* Display, const TCHAR* Label, EVoxMatter Matter, float Kg) -> AVoxStudioProp*
	{
		if (!Display) { return nullptr; }
		auto* Item = MakeItem(Display->GetStaticMesh(), Label, Matter, Kg, Display->GetComponentTransform());
		if (!Item) { return nullptr; }
		for (int32 I=0; I<Display->GetNumMaterials(); ++I) { Item->Body->SetMaterial(I, Display->GetMaterial(I)); }
		return Item;
	};
	if (!DressVoxHouse(Set,World,Receiver)) { return false; }
	for (int32 I=0; I<2; ++I) { Entrance[I] = Set.Entrance[I]; }
	return true;
}

bool FVoxDemoRoom::NearEntrance(const FVector& Position) const
{
	if (!Entrance[0].IsValid() || !Entrance[1].IsValid()) { return false; }
	const FVector Center = (Entrance[0]->GetComponentLocation()+Entrance[1]->GetComponentLocation())*.5;
	const FVector Local = Position-Center;
	// Si apre verso la bussola. Tenere libere le ante finché il giocatore
	// non è tornato dalla parte interna, fuori dal raggio delle maniglie.
	const double Reach = EntranceTravel>0.f ? 189. : 165.;
	return Local.X < 0. || (Local.X<Reach && FMath::Abs(Local.Y)<149.);
}

void FVoxDemoRoom::MoveEntrance(bool bOpen, float Delta)
{
	if (!Entrance[0].IsValid() || !Entrance[1].IsValid()) { return; }
	const float To = bOpen ? 1.f : 0.f;
	if (EntranceTravel==To) { return; }
	EntranceTravel=FMath::FInterpConstantTo(EntranceTravel,To,Delta,bOpen ? 1.68f : 1.06f);
	const float Angle=90.f*FMath::SmoothStep(0.f,1.f,EntranceTravel);
	for (int32 I=0; I<2; ++I)
	{
		Entrance[I]->SetRelativeRotation(FRotator(0,-90.f+(I ? Angle : -Angle),0));
	}
}

void FVoxDemoRoom::SetLighting(int32 Mode)
{
	SetStudioLight(0,{Mode,LightingRigs[0].Setting.Level});
}

void FVoxDemoRoom::SetStudioLight(int32 Index, FVoxLightSetting Next)
{
	if (Index < 0 || Index >= 8 || Next.Mode < 0 || Next.Mode >= 3 || Next.Level < 1 || Next.Level > 10) { return; }
	LightingRigs[Index].Select(Next);
}

void FVoxDemoRoom::TickLighting(float Delta)
{
	for (auto& Rig : LightingRigs) { Rig.Tick(Delta); }
}

FVoxLightSetting FVoxDemoRoom::GetStudioLight(int32 Index) const
{
	return Index>=0 && Index<8 ? LightingRigs[Index].Setting : FVoxLightSetting{};
}

int32 FVoxDemoRoom::FindLightPanel(const FVector& Eye, const FVector& Direction) const
{
	for (int32 I=0; I<8; ++I)
	{
		if (LightingRigs[I].AimedAt(Eye,Direction)) { return I; }
	}
	return INDEX_NONE;
}

bool FVoxDemoRoom::IsNearLightPanel(int32 Index, const FVector& Eye) const
{
	return Index>=0 && Index<8 && LightingRigs[Index].Near(Eye);
}

void FVoxDemoRoom::SetScreen(bool bOn)
{
	if (auto* Mat = Projection.Get())
	{
		Mat->SetVectorParameterValue(TEXT("Tint"), bOn ? FLinearColor(1.34f,1.34f,1.34f) : FLinearColor::Black);
	}
	for (const auto& Ref : Graphics)
	{
		if (auto* Part = Ref.Get())
		{
			Part->SetVisibility(bOn);
		}
	}
}

void FVoxDemoRoom::SetOnAir(bool bOn)
{
	SetLiveStudios(bOn ? 1 : 0);
}

void FVoxDemoRoom::SetLiveStudios(uint8 Mask)
{
	auto Illuminate = [](UMaterialInstanceDynamic* Mat, bool bOn)
	{
		if (!Mat) { return; }
		Mat->SetVectorParameterValue(TEXT("Tint"), bOn ? FLinearColor(1.f, .022f, .006f) : FLinearColor(.014f, .006f, .006f));
		Mat->SetScalarParameterValue(TEXT("Glow"), bOn ? 3.f : 0.f);
	};
	for (int32 I=0; I<8; ++I)
	{
		const bool bOn = (Mask & (1 << I)) != 0;
		Illuminate(StudioLights[I].Get(), bOn);
		if (auto* Light = TallyLights[I].Get()) { Light->SetVisibility(bOn); }
	}
	Illuminate(LoungeLight.Get(), Mask != 0);
}

EVoxControl FVoxDemoRoom::ControlAt(UPrimitiveComponent* Part) const
{
	return Part ? Controls.FindRef(Part) : EVoxControl::None;
}

void FVoxDemoRoom::SetPaint(int32 Paint)
{
	LightingRigs[0].Paint(Paint);
}

void FVoxDemoRoom::ToggleLamp()
{
	bLampOn = !bLampOn;
	for (const auto& Ref : Reading)
	{
		if (Ref.IsValid()) { Ref->SetVisibility(bLampOn); }
	}
	LightingRigs[0].bLampOn = bLampOn;
	LightingRigs[0].UpdateShade();
}

void FVoxDemoRoom::TurnPage()
{
	if (Lectern.BeginTurn(Lectern.Scenes[bSecondPage ? 0 : 1])) { bSecondPage = !bSecondPage; }
}

void FVoxDemoRoom::SetMaster(int32 Step)
{
	Master = FMath::Clamp(Step, 0, 4);
}

void FVoxDemoRoom::SetFilter(bool bRadio)
{
	bRadioFilter = bRadio;
	if (RackLed.IsValid())
	{
		RackLed->SetVectorParameterValue(TEXT("Tint"), bRadio ? FLinearColor(1.f,.25f,.025f) : FLinearColor(.032f,.53f,.68f));
	}
}

void FVoxDemoRoom::UpdatePanel(float Delta, float Signal)
{
	TickLighting(Delta);
	Lectern.Step(Delta);
	StepSeat(Delta);
	Cable.Step(Delta);
	Foliage.Step(Delta, Items);
	if (Delta == 0.f || MixPosition != Master*.25f)
	{
		MixPosition = FMath::FInterpConstantTo(MixPosition,Master*.25f,Delta,3.f);
		const double Y = 27.725-18.85*MixPosition;
		for (int32 I=0; I<Sliders.Num(); ++I)
		{
			if (Sliders[I].IsValid())
			{
				Sliders[I]->SetRelativeLocation(FVector(37.7+I*9.96,.984808*Y,83.16-.173648*Y));
			}
		}
	}
	const float Peak = FMath::Min(1.f,Signal*Master*.33f);
	Meter = FMath::Max(Peak, Meter-Delta*2.15f);
	const int32 Level = FMath::RoundToInt(Meter*Meters.Num());
	if (Level == LastLevel) { return; }
	for (int32 I=0; I<Meters.Num(); ++I)
	{
		if (Meters[I].IsValid()) { Meters[I]->SetVisibility(I<Level); }
	}
	LastLevel = Level;
}

double FVoxDemoRoom::SeatHeight() const
{
	if (!Pads[0].IsValid() || !Pads[1].IsValid()) { return -1.; }
	return 9.*(Pads[0]->GetRelativeScale3D().Z+Pads[1]->GetRelativeScale3D().Z);
}

double FVoxDemoRoom::SeatTop(int32 Side) const
{
	return Supports[Side].IsValid() ? Supports[Side]->GetComponentLocation().Z+18. : -1.;
}

void FVoxDemoRoom::UpdatePad(int32 Side)
{
	if (auto* Pad = Pads[Side].Get())
	{
		Pad->SetRelativeScale3D(FVector(1.,1.,1.-Sink[Side]/18.));
		if (auto* Top = Supports[Side].Get())
		{
			Top->SetRelativeLocation(Pad->GetRelativeLocation()-FVector(0,0,Sink[Side]));
		}
	}
}

void FVoxDemoRoom::StepSeat(float Delta)
{
	FVector2D Contact = FVector2D::ZeroVector;
	for (const auto& Ref : Items)
	{
		if (auto* Item = Ref.Get())
		{
			Contact += Item->SeatImpulse;
			Item->SeatImpulse = FVector2D::ZeroVector;
		}
	}
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Delta*120.f),1,24);
	const double Dt = FMath::Min(Delta,.2f)/Steps;
	for (int32 I=0; I<2; ++I)
	{
		// Il lettore siede a cavallo dei due posti. Il carico è appena asimmetrico.
		const double Goal = bLoaded ? (I ? 3.75 : 3.05) : 0.;
		const double Kick = FMath::Min(42.,.18*Contact[I]);
		SeatImpact = FMath::Max(SeatImpact,Kick);
		if (Rate[I] == 0. && (Goal != Sink[I] || Kick > 0.))
		{
			// Il sostegno può scendere prima che un corpo a riposo venga risvegliato da Chaos.
			if (auto* Pad = Pads[I].Get())
			{
				const FBox Top = Pad->Bounds.GetBox().ExpandBy(2.);
				for (const auto& Ref : Items)
				{
					if (Ref.IsValid() && Top.Intersect(Ref->Body->Bounds.GetBox())) { Ref->Body->WakeAllRigidBodies(); }
				}
			}
		}
		Rate[I] += Kick;
		if (Goal == Sink[I] && Rate[I] == 0.) { continue; }
		const double Omega = Goal > Sink[I] ? 13. : 8.5;
		for (int32 J=0; J<Steps; ++J)
		{
			Rate[I] += ((Goal-Sink[I])*Omega*Omega-1.82*Omega*Rate[I])*Dt;
			Sink[I] = FMath::Clamp(Sink[I]+Rate[I]*Dt,0.,5.);
		}
		if (FMath::Abs(Sink[I]-Goal)<.005 && FMath::Abs(Rate[I])<.05)
		{
			Sink[I] = Goal;
			Rate[I] = 0.;
		}
		UpdatePad(I);
	}
}

void FVoxDemoRoom::ResetItems()
{
	SeatImpact = 0.;
	Rate = FVector2D::ZeroVector;
	Sink = bLoaded ? FVector2D(3.05,3.75) : FVector2D::ZeroVector;
	for (int32 I=0; I<2; ++I)
	{
		UpdatePad(I);
	}
	Cable.Reset();
	Arm.Reset();
	Lectern.Reset();
	Lectern.SetLines(Lectern.Scenes[0]);
	bSecondPage = false;
	Foliage.Restore();
	for (const auto& Ref : Items)
	{
		if (Ref.IsValid()) { Ref->SeatImpulse = FVector2D::ZeroVector; Ref->PutBack(); }
	}
}
