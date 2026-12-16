#include "VoxDemoRoom.h"

#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "VoxShow.h"

namespace
{
	// L'origine comune è al centro della sala sul pavimento. Le misure sono in cm.
	struct FVoxRoomDresser
	{
		AActor* Stage = nullptr;
		TMap<FName, UStaticMesh*> Models;
		UMaterialInterface* Surface = nullptr;
		UMaterialInterface* Wool = nullptr;
		UMaterialInterface* Timber = nullptr;
		UMaterialInterface* Glass = nullptr;
		UMaterialInterface* Film = nullptr;

		bool Prepare(UWorld* World, const FVector& Origin)
		{
			for (const TCHAR* Name : { TEXT("SM_Schermo"), TEXT("SM_OnAir"), TEXT("SM_Scrivania"), TEXT("SM_Computer"),
				TEXT("SM_Sedia"), TEXT("SM_Leggio"), TEXT("SM_Microfono"), TEXT("SM_Divano"), TEXT("SM_Lettura"), TEXT("SM_Tavolino"),
				TEXT("SM_Faro"), TEXT("SM_Listelli"), TEXT("SM_Diffrazione"), TEXT("SM_Nuvola"), TEXT("SM_Tenda"),
				TEXT("SM_Cuffie"), TEXT("SM_Archivio"), TEXT("SM_Rack"), TEXT("SM_Banco"), TEXT("SM_Diffusore"),
				TEXT("SM_Pianta"), TEXT("SM_Tappeto"),
				TEXT("SM_Pannello"), TEXT("Cylinder"), TEXT("Cube") })
			{
				const TCHAR* Folder = FCString::Strncmp(Name, TEXT("SM_"), 3) == 0
					? TEXT("/Game/VoxShow/Modelli/Stanze") : TEXT("/Engine/BasicShapes");
				const FString Path = FString::Printf(TEXT("%s/%s.%s"), Folder, Name, Name);
				UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *Path);
				if (!Mesh)
				{
					UE_LOG(LogVoxShow, Error, TEXT("demo: manca %s"), *Path);
					return false;
				}
				Models.Add(FName(Name), Mesh);
			}
			int32 StudioMeshes = 0;
			int32 NaniteReady = 0;
			for (const auto& Model : Models)
			{
				if (Model.Key.ToString().StartsWith(TEXT("SM_")))
				{
					++StudioMeshes;
					NaniteReady += Model.Value->HasValidNaniteData() ? 1 : 0;
				}
			}
			UE_LOG(LogVoxShow, Display, TEXT("studio: Nanite=%d/%d SM6=%d"), NaniteReady, StudioMeshes,
				World->GetFeatureLevel() >= ERHIFeatureLevel::SM6 ? 1 : 0);
			Surface = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxSuperficie.M_VoxSuperficie"));
			Wool = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxPanno.M_VoxPanno"));
			Timber = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxLegno.M_VoxLegno"));
			Glass = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxVetro.M_VoxVetro"));
			Film = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFotogramma.M_VoxFotogramma"));
			if (!Surface || !Wool || !Timber || !Glass || !Film)
			{
				return false;
			}
			FActorSpawnParameters Params;
			Params.ObjectFlags |= RF_Transient;
			Stage = World->SpawnActor<AActor>(Origin, FRotator::ZeroRotator, Params);
			if (!Stage)
			{
				return false;
			}
			USceneComponent* Root = NewObject<USceneComponent>(Stage, NAME_None, RF_Transient);
			Stage->SetRootComponent(Root);
			Root->SetWorldLocation(Origin);
			Root->RegisterComponent();
			return true;
		}

		UMaterialInstanceDynamic* Finish(FLinearColor Color, float Glow = 0.f, float Roughness = .82f) const
		{
			auto* Mat = UMaterialInstanceDynamic::Create(Surface, Stage);
			Mat->SetVectorParameterValue(TEXT("Tint"), Color);
			Mat->SetScalarParameterValue(TEXT("Glow"), Glow);
			Mat->SetScalarParameterValue(TEXT("Roughness"), Roughness);
			return Mat;
		}

		UMaterialInstanceDynamic* Grain(UMaterialInterface* Base, FLinearColor Color, float U, float V) const
		{
			auto* Mat = UMaterialInstanceDynamic::Create(Base, Stage);
			Mat->SetVectorParameterValue(TEXT("Tint"), Color);
			Mat->SetVectorParameterValue(TEXT("RepeatUV"), FLinearColor(U, V, 0.f));
			Mat->SetScalarParameterValue(TEXT("Roughness"), Base == Wool ? .92f : .56f);
			return Mat;
		}

		UStaticMeshComponent* Prop(FName Name, FVector Position, float Yaw = 0, bool bSolid = false,
			FVector Scale = FVector::OneVector, UMaterialInterface* Mat = nullptr) const
		{
			auto* Part = NewObject<UStaticMeshComponent>(Stage, NAME_None, RF_Transient);
			Part->SetupAttachment(Stage->GetRootComponent());
			Part->SetStaticMesh(Models.FindChecked(Name));
			Part->SetRelativeTransform(FTransform(FRotator(0, Yaw, 0), Position, Scale));
			Part->SetCanEverAffectNavigation(false);
			Part->SetGenerateOverlapEvents(false);
			Part->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
			Part->SetCollisionResponseToAllChannels(ECR_Ignore);
			// La sonda della camera si ferma prima dei mobili solidi anche guardando verso l'alto.
			if (bSolid)
			{
				Part->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
				Part->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
				Part->CanCharacterStepUpOn = ECB_No;
			}
			if (Mat)
			{
				Part->SetMaterial(0, Mat);
				Part->SetCastShadow(bSolid);
			}
			Part->RegisterComponent();
			return Part;
		}

		UStaticMeshComponent* Block(FVector Position, FVector Size, UMaterialInterface* Mat, bool bSolid = false) const
		{
			return Prop(TEXT("Cube"), Position, 0, bSolid, Size / 100., Mat);
		}

		void Round(FVector Position, double Diameter, double Height, UMaterialInterface* Mat, bool bSolid = false) const
		{
			Prop(TEXT("Cylinder"), Position, 0, bSolid, FVector(Diameter, Diameter, Height) / 100., Mat);
		}

		UPointLightComponent* Light(FVector Position, FLinearColor Color, float Lumens, float Radius) const
		{
			auto* Bulb = NewObject<UPointLightComponent>(Stage, NAME_None, RF_Transient);
			Bulb->SetupAttachment(Stage->GetRootComponent());
			Bulb->SetRelativeLocation(Position);
			Bulb->SetIntensityUnits(ELightUnits::Lumens);
			Bulb->SetLightColor(Color);
			Bulb->SetIntensity(Lumens);
			Bulb->SetAttenuationRadius(Radius);
			Bulb->SetSourceRadius(FMath::Min(28.f, Radius * .1f));
			Bulb->SetCastShadows(false);
			Bulb->RegisterComponent();
			return Bulb;
		}

		// Ampie sorgenti diffuse, per simulare il rimbalzo della luce sul pavimento e sulle pareti.
		URectLightComponent* Softbox(FVector Position, FVector Target, FLinearColor Color, float Lumens, float Radius,
			float Width, float Height, bool bShadow = false) const
		{
			auto* Panel = NewObject<URectLightComponent>(Stage, NAME_None, RF_Transient);
			Panel->SetupAttachment(Stage->GetRootComponent());
			Panel->SetRelativeLocationAndRotation(Position, (Target - Position).Rotation());
			Panel->SetIntensityUnits(ELightUnits::Lumens);
			Panel->SetIntensity(Lumens);
			Panel->SetLightColor(Color);
			Panel->SetAttenuationRadius(Radius);
			Panel->SetSourceWidth(Width);
			Panel->SetSourceHeight(Height);
			Panel->SetCastShadows(bShadow);
			Panel->RegisterComponent();
			return Panel;
		}

		UTextRenderComponent* Label(const TCHAR* Message, FVector Position, float Yaw, float Size, float MaxWidth) const
		{
			auto* Text = NewObject<UTextRenderComponent>(Stage, NAME_None, RF_Transient);
			Text->SetupAttachment(Stage->GetRootComponent());
			Text->SetRelativeLocationAndRotation(Position, FRotator(0, Yaw, 0));
			Text->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Text->SetCastShadow(false);
			Text->SetHorizontalAlignment(EHTA_Center);
			Text->SetVerticalAlignment(EVRTA_TextCenter);
			Text->SetText(FText::FromString(Message));
			Text->SetWorldSize(Size);
			const double Width = Text->GetTextLocalSize().Y;
			if (Width > MaxWidth)
			{
				Text->SetWorldSize(Size * MaxWidth / Width);
			}
			Text->RegisterComponent();
			return Text;
		}
	};

	void SetVoxDemoSlot(UStaticMeshComponent* Mesh, FName Slot, UMaterialInterface* Material)
	{
		const int32 Index = Mesh->GetMaterialIndex(Slot);
		if (Index != INDEX_NONE)
		{
			Mesh->SetMaterial(Index, Material);
		}
	}
}

bool FVoxDemoRoom::Create(UWorld* World, const FBox& Bounds)
{
	if (!World || !Bounds.IsValid || !Bounds.GetSize().Equals(FVector(880, 900, 320), 1.) || Wall.IsValid())
	{
		return false;
	}
	FVector Origin = Bounds.GetCenter() + FVector(0, 60, 0);
	Origin.Z = Bounds.Min.Z;
	FVoxRoomDresser Set;
	if (!Set.Prepare(World, Origin))
	{
		return false;
	}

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
	auto* Panels = Set.Grain(Set.Wool, FLinearColor::White, 21.f, 13.f);
	auto* Led = Set.Finish(FLinearColor::White, 2.1f);
	Wall = Panels;
	Accent = Led;
	auto* Ink = Set.Finish({.022f, .032f, .042f});
	auto* Felt = Set.Grain(Set.Wool, {.044f, .078f, .091f}, 1, 1);
	auto* Walnut = Set.Grain(Set.Timber, {.174f, .069f, .038f}, 1.8f, .68f);
	auto* Oak = Set.Grain(Set.Timber, {.36f, .164f, .074f}, 1.f, 1.f);
	auto* Piping = Set.Finish({.62f, .303f, .095f}, 0, .44f);
	auto* Linen = Set.Finish(Cream, .32f);


	// Regia al di là del vetro, asse del microfono a 60 cm dal centro della nuova pianta.
	auto* Rust = Set.Grain(Set.Wool, {.398f, .098f, .041f}, 1, 1);
	auto* Gold = Set.Grain(Set.Wool, {.64f,.30f,.067f}, 1, 1);
	auto* Ivory = Set.Grain(Set.Wool, Cream, 1, 1);
	auto* Velvet = Set.Grain(Set.Wool, {.052f,.047f,.101f}, .72f, .72f);
	auto* Wood = Set.Grain(Set.Timber, {.248f,.091f,.046f}, 1.24f, 1.4f);
	auto* Opal = Set.Finish({1.f,.594f,.29f}, 3.2f);
	auto* Neon = Set.Finish({.032f,.53f,.68f}, 2.45f);
	auto* Brass = Set.Finish({.46f,.214f,.068f}, 0, .35f);
	Brass->SetScalarParameterValue(TEXT("Metallic"), .64f);
	auto Furnish = [&](FName Model, FVector At, float Yaw=0.f, bool bSolid=false, FVector Scale=FVector::OneVector)
	{
		auto* Part = Set.Prop(Model, At, Yaw, bSolid, Scale);
		SetVoxDemoSlot(Part, TEXT("MI_Legno"), Wood);
		SetVoxDemoSlot(Part, TEXT("MI_Ottone"), Brass);
		SetVoxDemoSlot(Part, TEXT("MI_LED"), Led);
		SetVoxDemoSlot(Part, TEXT("MI_Opale"), Opal);
		return Part;
	};
	auto Plant = [&](FVector At, float Yaw, double Scale)
	{
		auto* Pot = Furnish(TEXT("SM_Pianta"), At, Yaw, true, FVector(Scale));
		SetVoxDemoSlot(Pot, TEXT("MI_Petrolio"), Set.Finish({.042f,.194f,.077f}, 0, .55f));
		SetVoxDemoSlot(Pot, TEXT("MI_Parete"), Set.Finish({.019f,.102f,.06f}, 0, .48f));
		SetVoxDemoSlot(Pot, TEXT("MI_Ocra"), Set.Finish({.158f,.314f,.074f}, 0, .56f));
	};
	Set.Block({0, -60, .10}, {878, 898, .18}, Ink);
	for (int32 Row = 0; Row < 39; ++Row)
	{
		auto* Plank = Set.Grain(Set.Timber, FLinearColor(.161f,.073f,.041f)*(.77f+.052f*((Row*7)%6)),
			1.8f + .08f * (Row%4), .23f + .03f * (Row%3));
		for (double Edge = -438. - (Row*73)%199; Edge < 438.; Edge += 199.)
		{
			const double Start = FMath::Max(-438., Edge);
			const double End = FMath::Min(438., Edge + 199.);
			Set.Block({(Start+End)/2., -497. + Row*23., .23}, {End-Start-.11, 22.88, .11}, Plank);
		}
	}
	Set.Block({0, -60, 318}, {878, 898, 3}, Ink);
	for (double Side : {-1., 1.})
	{
		Set.Block({439*Side, -60, 160}, {2, 900, 320}, Panels);
		Set.Block({434*Side, -60, 7}, {8, 900, 14}, Walnut);
		Set.Block({432*Side, -60, 302}, {14, 900, 16}, Walnut);
		Set.Block({424*Side, -60, 307}, {2, 900, 2}, Led);
		Set.Block({0, -60+445*Side, 302}, {852, 8, 16}, Walnut);
		Set.Block({0, -60+440*Side, 307}, {848, 2, 2}, Led);
		Set.Block({251*Side, 389, 160}, {374, 2, 320}, Panels);
		Set.Block({251*Side, 385, 7}, {374, 7, 14}, Walnut);
		Set.Block({60*Side, 385, 115}, {10, 7, 230}, Wood);
		Set.Block({55.5*Side, 381, 115}, {1, 1, 230}, Brass);
	}
	Set.Block({0, 389, 275}, {128, 2, 90}, Panels);
	Set.Block({0, 385, 226}, {130, 7, 10}, Wood);
	Set.Block({0, -509, 160}, {876, 2, 320}, Panels);
	Set.Block({0, -506, 7}, {876, 4, 14}, Walnut);

	// Il telaio del telo arretra tra due torri in noce. I diffusori a pozzetti
	// e le tende spezzano la superficie delle pareti laterali.
	for (double Side : {-1., 1.})
	{
		for (int32 I=0; I<2; ++I)
		{
			Furnish(TEXT("SM_Listelli"), {434, Side*(228+92*I), 15}, 90);
			Furnish(TEXT("SM_Listelli"), {-434, Side*(135+92*I), 15}, -90);
			Furnish(TEXT("SM_Listelli"), {Side*(121+92*I), 384, 15}, 180);
		}
		Set.Block({425, Side*181, 154}, {3, 1.6, 259}, Opal);
		Furnish(TEXT("SM_Diffrazione"), {428, Side*260, 115}, 90, true);
		Furnish(TEXT("SM_Diffrazione"), {-428, Side*166, 115}, -90, true);
		auto* Curtain = Furnish(TEXT("SM_Tenda"), {Side*369, 368, .3}, 180, true);
		SetVoxDemoSlot(Curtain, TEXT("MI_Parete"), Velvet);
		Furnish(TEXT("SM_Listelli"), {Side*385, -504, 16});
		Furnish(TEXT("SM_Diffrazione"), {Side*326, -497, 122}, 0, true);
		for (int32 I = 0; I < 3; ++I)
		{
			auto* Panel = Furnish(TEXT("SM_Pannello"), {Side*(144+I*66), 373, 97}, 180, false, {1,1,1.53});
			SetVoxDemoSlot(Panel, TEXT("MI_Parete"), Felt);
		}
		for (int32 I = 0; I < 2; ++I)
		{
			Furnish(TEXT("SM_Pannello"), {Side*(143+I*66), -504, 114}, 0, false, {1,1,1.44});
		}
	}
	Furnish(TEXT("SM_Archivio"), {402,-396,.3},90,true);
	Furnish(TEXT("SM_Archivio"), {-403,-393,.3},-90,true);
	Plant({337,-246,.3},61,1.14);
	Plant({-338,289,.3},-27,1.);
	Plant({-293,-450,.3},4,.82);

	// Isole sospese sopra il tappeto e in regia.
	for (double X : {-232., 0., 232.})
	{
		for (double Y : {-374., -86., 56., 198.})
		{
			auto* Cloud = Furnish(TEXT("SM_Nuvola"), {X,Y,316});
			SetVoxDemoSlot(Cloud, TEXT("MI_Petrolio"), Felt);
		}
	}
	for (double Y : {-191., 298.})
	{
		Set.Block({0,Y,314}, {834,5,5}, Ink);
		for (double X : {-371., -174., 13., 175., 371.})
		{
			Furnish(TEXT("SM_Faro"), {X,Y,312});
		}
	}
	// Il fotogramma è disegnato per il copione sul leggio, sulla stessa UV 16:9 del video.
	Screen = Origin + FVector(421, 0, 161);
	auto* Cloth = UMaterialInstanceDynamic::Create(Set.Film, Set.Stage);
	Projection = Cloth;
	SetVoxDemoSlot(Furnish(TEXT("SM_Schermo"), {427,0,62},90,false,FVector(1.42)), TEXT("MI_Schermo"), Cloth);
	Graphics.Add(Set.Softbox({410,0,168}, {100,0,122}, {1.f,.49f,.31f}, 158, 550, 316, 161));
	auto* Red = Set.Finish(FLinearColor::Black);
	Tally = Red;
	SetVoxDemoSlot(Furnish(TEXT("SM_OnAir"), {433,0,266},90,false,FVector(1.47)), TEXT("MI_InOnda"), Red);
	SetVoxDemoSlot(Furnish(TEXT("SM_OnAir"), {0,380,242},180), TEXT("MI_InOnda"), Red);
	TallyLight = Set.Light({403,0,270}, {1.f,.027f,.009f}, 148, 157);

	// Regia aperta alle estremità. Il vetro non proietta ombre opache.
	auto* Pane = UMaterialInstanceDynamic::Create(Set.Glass, Set.Stage);
	Pane->SetVectorParameterValue(TEXT("Tint"), FLinearColor(.087f,.158f,.204f));
	Pane->SetScalarParameterValue(TEXT("Roughness"), .115f);
	Set.Block({0,-230,49}, {448,17,98}, Set.Grain(Set.Wool,{.031f,.049f,.059f},19,4),true);
	Set.Block({0,-230,99}, {452,26,4}, Walnut,true);
	Set.Block({0,-230,287}, {448,17,66}, Walnut,true);
	Set.Block({0,-230,177}, {424,1.4,153}, Pane,true)->SetCastShadow(false);
	for (double Side : {-1.,1.})
	{
		Set.Block({Side*218,-230,160}, {13,22,320}, Walnut,true);
		Set.Block({Side*218,-218,160}, {2,2,271}, Led);
		Set.Block({Side*208,-230,178}, {7,13,157}, Ink);
		Set.Block({Side*110,-220,47}, {213,2.4,82}, Wood);
	}
	for (double Z : {103.,251.})
	{
		Set.Block({0,-230,Z}, {420,13,6}, Ink);
		Set.Block({0,-222,Z}, {420,2,.7}, Brass);
	}
	Set.Block({0,-218,260}, {415,1,1.8}, Led);
	Set.Block({0,-242,260}, {415,1,1.8}, Led);
	Set.Label(TEXT("R E G I A     /     0 1"), {0,-220,282}, 90, 12, 125);
	Set.Label(TEXT("S A L A     /     0 1"), {0,-241,282}, -90, 12, 125);
	constexpr int32 Peaks[] = {4,6,11,6,8,15,23,18,8,14,28,19,13,25,34,20,9,12,21,14,7,10,16,8,4,6,3};
	Desk = Origin + FVector(10, -439, 105);
	SetVoxDemoSlot(Furnish(TEXT("SM_Scrivania"), {10, -450, 0}, 0, true), TEXT("MI_LED"), Led);
	auto* Monitor = Furnish(TEXT("SM_Computer"), {10, -459, 75});
	SetVoxDemoSlot(Monitor, TEXT("MI_Schermo"), Set.Finish({.011f, .026f, .042f}, .38f));
	// Interfaccia diegetica. Il computer mostra la tinta effettivamente applicata.
	Set.Label(TEXT("STUDIO   01"), {-8.5, -455.5, 118}, 90, 2.45f, 15);
	Set.Label(TEXT("ATMOSFERA"), {27, -455.5, 118}, 90, 2.05f, 17);
	Set.Block({10, -455.5, 115.1}, {51, .08, .11}, Linen);
	MonitorTheme = Set.Label(TEXT("Tramonto"), {10, -455.5, 108.1}, 90, 6.1f, 35);
	for (int32 I = 0; I < UE_ARRAY_COUNT(Peaks); ++I)
	{
		Set.Block({10+(I-13)*1.78, -455.5, 99.3}, {1., .08, .12*Peaks[I]}, Led);
	}
	Set.Label(TEXT("F     Cambia luce"), {10, -455.5, 93.8}, 90, 2.4f, 23);
	Furnish(TEXT("SM_Sedia"), {-38, -364, .3}, 155, true);

	auto* Graphite = Set.Finish({.009f,.011f,.013f}, 0, .64f);
	auto* Paper = Set.Finish({.54f, .445f, .332f});
	auto* Copper = Set.Finish({.195f,.061f,.029f}, 0, .52f);
	for (double Side : {-1.,1.})
	{
		Furnish(TEXT("SM_Diffusore"), {10.+51*Side,-465,75}, static_cast<float>(Side*9));
	}
	for (auto* Gear : {Furnish(TEXT("SM_Banco"), {-132,-448,.3},-4,true),
		Furnish(TEXT("SM_Rack"), {137,-454,.3},12,true)})
	{
		SetVoxDemoSlot(Gear, TEXT("MI_LED"), Neon);
	}
	Furnish(TEXT("SM_Cuffie"),{134.5,-442.25,119.96},18);
	// Taccuino a righe con segnalibro e matita appoggiata sulla costa.
	Set.Block({-40, -436, 75.79}, {21, 28, 1.5}, Felt);
	Set.Block({-40, -436, 76.72}, {20, 27, .47}, Paper);
	Set.Block({-35, -422.05, 76.36}, {1.52, 4.1, .08}, Copper);
	for (int32 I = 0; I < 12; ++I)
	{
		Set.Block({-39, -444.5 + I*1.72, 76.97}, {15, .043, .024}, Walnut);
	}
	auto Pen = [&](double Y, double Length, double Radius, UMaterialInterface* Mat)
	{
		auto* Part = Set.Prop(TEXT("Cylinder"), {-48, Y, 77.37}, 0, false, FVector(Radius*2, Radius*2, Length)/100., Mat);
		Part->SetRelativeRotation(FRotator(0, 0, 90));
	};
	Pen(-436, 15, .4, Ink);
	Pen(-428.4, .45, .43, Piping);
	Pen(-443.72, .62, .35, Piping);
	Pen(-444.2, .5, .15, Graphite);

	// Il salotto rimane fuori dalla linea di vista microfono-schermo.
	auto* Couch = Furnish(TEXT("SM_Divano"), {208,317,.3}, 178, true);
	SetVoxDemoSlot(Couch, TEXT("MI_Ocra"), Rust);
	SetVoxDemoSlot(Couch, TEXT("MI_Avorio"), Ivory);
	Furnish(TEXT("SM_Tavolino"),{220,167,.3},-8,true);
	Furnish(TEXT("SM_Lettura"),{347,298,.3},0,true);
	Set.Light({347,298,140}, Warm, 175, 318);
	Set.Softbox({345,298,119}, {289,281,0}, Warm, 94, 250, 43, 42);
	Plant({375,212,.3},-64,.89);
	Furnish(TEXT("SM_Tenda"),{-423,320,0},-90,true);
	Furnish(TEXT("SM_Tenda"),{-423,-265,0},-90,true);

	Mic = Origin + FVector(108, 1, 154);
	auto* Rug = Furnish(TEXT("SM_Tappeto"), {87,0,.3});
	SetVoxDemoSlot(Rug, TEXT("MI_Petrolio"), Felt);
	SetVoxDemoSlot(Rug, TEXT("MI_Parete"), Rust);
	SetVoxDemoSlot(Rug, TEXT("MI_Ocra"), Gold);
	SetVoxDemoSlot(Rug, TEXT("MI_Avorio"), Ivory);
	Set.Prop(TEXT("SM_Leggio"), {135, -45, .9}, 90, true);
	// Il testo dista un millimetro dai due fogli, inclinati di 42°.
	auto Script = [&](double X, double Y, const TCHAR* Line, float Size, bool bMark = false)
	{
		const double V = Y - 3.2;
		const FVector Pos(135. + V*.743145 - 5.73*.669131, -45. + X, 113.9 + V*.669131 + 5.73*.743145);
		auto* Text = Set.Label(Line, Pos, 180, Size, 17.8f);
		Text->SetRelativeRotation(FRotator(48, 180, 0));
		Text->SetTextRenderColor(bMark ? FColor(39, 7, 3) : FColor(3, 3, 4));
	};
	Script(-11, 9.2, TEXT("VOXSHOW    /    01"), 1.15f, true);
	Script(-11, 5.3, TEXT("Il traghetto"), 2.35f);
	Script(-11, 1.8, TEXT("EST.  PORTO    -    SERA"), 1.15f);
	Script(-11, -3.1, TEXT("Un fischio nella nebbia."), 1.24f);
	Script(-11, -5.3, TEXT("La luce si allontana."), 1.24f);
	Script(-11, -10.6, TEXT("1   /   2"), 1.f, true);
	Script(11, 9.2, TEXT("SCENA    01"), 1.15f, true);
	Script(11, 5.7, TEXT("MARTA"), 1.24f, true);
	Script(11, 3.5, TEXT("Ci sei ancora?"), 1.9f);
	Script(11, -.8, TEXT("LEO"), 1.24f, true);
	Script(11, -3, TEXT("Guarda il molo."), 1.71f);
	Script(11, -5.3, TEXT("Sono qui."), 1.71f);
	Script(11, -10.6, TEXT("2   /   2"), 1.f, true);
	auto* Boom = Set.Prop(TEXT("SM_Microfono"), {108, 30, 68.5}, 90);
	// Vernice a polvere, abbastanza opaca da leggere il filtro senza riflessi bianchi su ogni filo.
	auto* Charcoal = Set.Finish({.011f,.013f,.016f}, 0, .74f);
	Charcoal->SetScalarParameterValue(TEXT("Specular"), .085f);
	SetVoxDemoSlot(Boom, TEXT("MI_Metallo"), Charcoal);
	auto* Nickel = Set.Finish({.18f,.161f,.135f}, 0, .48f);
	Nickel->SetScalarParameterValue(TEXT("Metallic"), .64f);
	SetVoxDemoSlot(Boom, TEXT("MI_Alluminio"), Nickel);
	SetVoxDemoSlot(Boom, TEXT("MI_Ottone"), Set.Finish({.236f, .107f, .038f}, 0, .58f));
	Set.Round({110.5, 81, 2.2}, 42, 2.6, Ink, true);
	Set.Round({110.5, 81, 3.35}, 38, .4, Piping);
	Set.Round({110.5, 81, 3.9}, 37, .85, Charcoal);
	Set.Round({110.5, 81, 6}, 11, 3.6, Ink);
	Set.Round({110.5, 81, 8}, 10, .45, Piping);
	Set.Round({110.5, 81, 37.5}, 6, 68.4, Charcoal, true);
	Set.Round({110.5, 81, 66}, 7, 2, Piping);
	Set.Round({110.5, 81, 69.25}, 8.5, 4.5, Ink);
	Set.Round({110.5, 81, 71}, 19, 1.5, Ink);
	Set.Round({110.5, 81, 73.7}, 46, 4, Walnut, true);
	Set.Round({110.5, 81, 74.4}, 46.08, .27, Piping);
	Set.Round({110.5, 81, 75.7}, 43, .06, Piping);
	Set.Round({110.5, 81, 75.74}, 42.6, .06, Walnut);

	// La postazione riceve luce calda dall'alto e un controluce più freddo dal vetro.
	Set.Softbox({-99,-159,278}, {96,0,96}, {1.f,.756f,.54f}, 375, 640, 136, 88, true);
	Set.Softbox({164,287,282}, {153,92,55}, Warm, 243, 466, 91, 74, true);
	Set.Softbox({12,-294,272}, {4,-460,72}, {1.f,.706f,.52f}, 272, 467, 172, 80, true);
	Set.Softbox({-132,-415,190}, {-131,-427,35}, Warm, 66, 227, 71, 61);
	Set.Softbox({0,-217,172}, {35,45,115}, {.37f,.619f,1.f}, 96, 453, 318, 113);
	Set.Softbox({-350,152,196}, {-71,52,101}, {.75f,.8f,1.f}, 94, 542, 186, 168);
	Set.Softbox({0,0,12}, {0,0,210}, {1.f,.72f,.51f}, 29, 492, 412, 310);
	for (double Side : {-1.,1.})
	{
		for (double X : {-371.,371.})
		{
			Set.Softbox({X,Side*194,281}, {X*1.17,Side*238,104}, Warm, 113, 324, 58, 42);
		}
		Set.Softbox({308*Side,-340,197}, {408*Side,-402,115}, Warm, 70, 265, 105, 107);
		Washes.Add(Set.Light({370*Side,0,255}, FLinearColor::White, 148, 352));
		Washes.Add(Set.Light({295*Side,333,241}, FLinearColor::White, 102, 274));
		Washes.Add(Set.Light({222*Side,-452,226}, FLinearColor::White, 106, 292));
		Washes.Add(Set.Light({172*Side,-181,272}, FLinearColor::White, 101, 275));
	}
	// Nicchia illuminata sul fondo, leggibile anche guardando il doppiatore dal microfono.
	Set.Block({-433., 0, 166}, {3, 112, 150}, Walnut);
	Set.Block({-431., 0, 166}, {2, 102, 140}, Felt);
	Set.Block({-429., 0, 119}, {1, 76, .9}, Led);
	Set.Label(TEXT("01"), {-429., 0, 172}, 0, 69, 89);
	Set.Label(TEXT("S A L A    P R O V E"), {-429., 0, 134}, 0, 9.5f, 85);
	Set.Softbox({-339, 60, 238}, {-430, 0, 150}, Warm, 72, 280, 100, 58);


	// Due stampe geometriche e una cornice sottile sulla parete della regia.
	auto* Clay = Set.Finish({.48f, .075f, .042f});
	auto* Teal = Set.Finish({.018f, .12f, .14f});
	auto Disc = [&](FVector At, double Radius, UMaterialInterface* Mat)
	{
		auto* Shape = Set.Prop(TEXT("Cylinder"), At, 0, false, FVector(Radius/50., Radius/50., .002), Mat);
		Shape->SetRelativeRotation(FRotator(0, 0, 90));
	};
	for (double Side : {-1., 1.})
	{
		const double X = 10. + Side*40.;
		Set.Block({X, -506, 190}, {66, 3, 83}, Ink);
		Set.Block({X, -504, 190}, {62, 1.2, 79}, Set.Finish(Cream));
		Set.Block({X, -503, 190}, {51, .9, 68}, Side < 0 ? Teal : Clay);
		Disc({X + Side * 8, -502, 201}, 13., Side < 0 ? Clay : Oak);
		Set.Label(Side < 0 ? TEXT("V O X S H O W") : TEXT("I L   T R A G H E T T O"), {X, -501.7, 219}, 90, 3.5f, 43);
		Set.Block({X, -501.7, 216}, {43, .1, .2}, Linen);
		for (int32 I = 0; I < 5; ++I)
		{
			const double Height = 10. + 16.*FMath::Square(FMath::Cos(.5 * I + Side));
			Set.Block({X + (I-2)*9., -501, 156 + Height/2}, {7., .35, Height}, I % 2 ? Walnut : Linen);
		}
	}
	SetLighting(0);
	SetScreen(true);
	SetOnAir(false);
	return true;
}

void FVoxDemoRoom::SetLighting(int32 Mode)
{
	// Lavanda, Laguna, Tramonto. La luce di lettura resta calda in tutti e tre gli ambienti.
	static const FLinearColor LedColors[] = {{.446f, .292f, 1.f}, {.04f, .88f, .68f}, {1.f, .21f, .08f}};
	static const FLinearColor WallColors[] = {{.043f, .084f, .112f}, {.026f, .101f, .095f}, {.114f, .048f, .049f}};
	const int32 Preset = FMath::Clamp(Mode, 0, 2);
	if (auto* Title = MonitorTheme.Get())
	{
		const TCHAR* Names[] = { TEXT("Lavanda"), TEXT("Laguna"), TEXT("Tramonto") };
		Title->SetText(FText::FromString(Names[Preset]));
	}
	if (auto* Mat = Wall.Get())
	{
		Mat->SetVectorParameterValue(TEXT("Tint"), WallColors[Preset]);
	}
	if (auto* Mat = Accent.Get())
	{
		Mat->SetVectorParameterValue(TEXT("Tint"), LedColors[Preset]);
	}
	for (const auto& Ref : Washes)
	{
		if (auto* Light = Ref.Get())
		{
			Light->SetLightColor(LedColors[Preset]);
		}
	}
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
	if (auto* Mat = Tally.Get())
	{
		Mat->SetVectorParameterValue(TEXT("Tint"), bOn ? FLinearColor(1.f, .022f, .006f) : FLinearColor(.014f, .006f, .006f));
		Mat->SetScalarParameterValue(TEXT("Glow"), bOn ? 3.f : 0.f);
	}
	if (auto* Light = TallyLight.Get())
	{
		Light->SetVisibility(bOn);
	}
}
