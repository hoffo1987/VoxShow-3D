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

		bool Prepare(UWorld* World, const FVector& Origin)
		{
			for (const TCHAR* Name : { TEXT("SM_Schermo"), TEXT("SM_OnAir"), TEXT("SM_Scrivania"), TEXT("SM_Computer"),
				TEXT("SM_Sedia"), TEXT("SM_Leggio"), TEXT("SM_Microfono"), TEXT("SM_Divano"), TEXT("SM_Lampada"),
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
			Surface = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxSuperficie.M_VoxSuperficie"));
			Wool = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxPanno.M_VoxPanno"));
			Timber = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxLegno.M_VoxLegno"));
			if (!Surface || !Wool || !Timber)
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
		void Softbox(FVector Position, FVector Target, FLinearColor Color, float Lumens, float Radius,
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
	if (!World || !Bounds.IsValid || Wall.IsValid())
	{
		return false;
	}
	FVector Origin = Bounds.GetCenter();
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
	const FLinearColor Warm(1.f, .60f, .32f);
	const FLinearColor Cream(.88f, .73f, .51f);
	auto* Panels = Set.Grain(Set.Wool, FLinearColor::White, 21.f, 13.f);
	auto* Led = Set.Finish(FLinearColor::White, 1.65f);
	Wall = Panels;
	Accent = Led;
	auto* Ink = Set.Finish({.022f, .032f, .042f});
	auto* Felt = Set.Grain(Set.Wool, {.044f, .078f, .091f}, 1, 1);
	auto* Walnut = Set.Grain(Set.Timber, {.174f, .069f, .038f}, 1.8f, .68f);
	auto* Oak = Set.Grain(Set.Timber, {.36f, .164f, .074f}, 1.f, 1.f);
	auto* Piping = Set.Finish({.62f, .303f, .095f}, 0, .44f);
	auto* Linen = Set.Finish(Cream, .32f);

	// Rifodera le quattro pareti senza alterare la casa. Sulla parete nord lascia libero il vano da 110.
	Set.Block({0, 0, .10}, {878, 598, .18}, Ink);
	// Parquet a giunti sfalsati. Ogni doga presenta una sezione diversa della venatura.
	for (int32 Row = 0; Row < 26; ++Row)
	{
		auto* Plank = Set.Grain(Set.Timber, FLinearColor(.104f, .052f, .033f) * (.78f + .06f * ((Row*7)%5)),
			1.8f + .08f * (Row%4), .23f + .03f * (Row%3));
		for (double Edge = -438. - (Row*73)%199; Edge < 438.; Edge += 199.)
		{
			const double Start = FMath::Max(-438., Edge);
			const double End = FMath::Min(438., Edge + 199.);
			Set.Block({(Start+End)/2., -287.5 + Row*23., .23}, {End-Start-.11, 22.88, .11}, Plank);
		}
	}
	Set.Block({0, 0, 319}, {878, 598, 1}, Ink);
	for (double Side : {-1, 1})
	{
		Set.Block({439 * Side, 0, 160}, {2, 600, 320}, Panels);
		Set.Block({436 * Side, 0, 6}, {4, 600, 12}, Walnut);
		Set.Block({435 * Side, 0, 304}, {6, 600, 10}, Walnut);
		Set.Block({431 * Side, 0, 308}, {2, 600, 2}, Led);
		Set.Block({0, 296 * Side, 304}, {862, 6, 10}, Walnut);
		Set.Block({0, 292 * Side, 308}, {862, 2, 2}, Led);
		Set.Block({251 * Side, 299, 160}, {374, 2, 320}, Panels);
		Set.Block({251 * Side, 296, 6}, {374, 4, 12}, Walnut);
	}
	Set.Block({0, 299, 276}, {128, 2, 88}, Panels);
	Set.Block({0, -299, 160}, {876, 2, 320}, Panels);
	Set.Block({0, -296, 6}, {876, 4, 12}, Walnut);

	// Pannelli in gruppi e listelli di noce dietro al telo. Gli SM guardano +Y.
	auto Panel = [&](FVector At, float Yaw)
	{
		auto* Part = Set.Prop(TEXT("SM_Pannello"), At, Yaw);
		SetVoxDemoSlot(Part, TEXT("MI_LED"), Led);
		SetVoxDemoSlot(Part, TEXT("MI_Parete"), Felt);
	};
	for (double Side : {-1, 1})
	{
		for (int32 I = 0; I < 3; ++I)
		{
			Panel({Side * (154 + I * 68), -295, 101}, 0);
			Panel({Side * (154 + I * 68), 295, 101}, 180);
		}
		for (int32 I = 0; I < 2; ++I)
		{
			Panel({435, Side * (186 + I * 68), 96}, 90);
			Panel({-435, Side * (97 + I * 68), 96}, -90);
		}
		for (int32 I = 0; I < 5; ++I)
		{
			Set.Block({436, Side * (126 + I * 6), 155}, {3, 3.9, 284}, I % 2 ? Walnut : Oak);
		}
		auto* Lamp = Set.Prop(TEXT("SM_Lampada"), {213 * Side, 0, 307.75});
		SetVoxDemoSlot(Lamp, TEXT("MI_LED"), Led);
		Washes.Add(Set.Light({370 * Side, 0, 255}, FLinearColor::White, 137, 330));
		Washes.Add(Set.Light({0, 227 * Side, 253}, FLinearColor::White, 110, 320));
		Set.Softbox({222 * Side, 0, 281}, {168 * Side, 0, 36}, Warm, 84, 475, 95, 78);
	}

	// La grafica segue l'accensione del telo. Nessuna sorgente video o audio nella prova.
	Screen = Origin + FVector(431, 0, 165);
	auto* Cloth = Set.Finish(FLinearColor::Black);
	Projection = Cloth;
	SetVoxDemoSlot(Set.Prop(TEXT("SM_Schermo"), {433.7, 0, 95}, 90), TEXT("MI_Schermo"), Cloth);
	Graphics.Add(Set.Label(TEXT("VoxShow"), {429, 0, 183}, 180, 33, 166));
	Graphics.Add(Set.Label(TEXT("S T U D I O   0 1"), {429, 0, 210}, 180, 10, 106));
	Graphics.Add(Set.Light({384, 0, 172}, {.25f, .54f, 1.f}, 42, 235));
	constexpr int32 Peaks[] = {4, 6, 11, 6, 8, 15, 23, 18, 8, 14, 28, 19, 13, 25, 34, 20, 9, 12, 21, 14, 7, 10, 16, 8, 4, 6, 3};
	for (int32 I = 0; I < UE_ARRAY_COUNT(Peaks); ++I)
	{
		Graphics.Add(Set.Block({429.5, (I - 13) * 6., 130}, {.4, 3, double(Peaks[I])}, I % 4 ? Led : Linen));
	}

	auto* Red = Set.Finish(FLinearColor::Black);
	Tally = Red;
	SetVoxDemoSlot(Set.Prop(TEXT("SM_OnAir"), {433, 0, 246}, 90, false, FVector(1.45)), TEXT("MI_InOnda"), Red);
	SetVoxDemoSlot(Set.Prop(TEXT("SM_OnAir"), {0, 294, 240}, 180), TEXT("MI_InOnda"), Red);
	TallyLight = Set.Light({406, 0, 257}, {1.f, .03f, .01f}, 175, 145);

	// Regia e angolo d'ascolto. La sedia è scostata per lasciare visibile la tastiera.
	Desk = Origin + FVector(10, -238, 105);
	SetVoxDemoSlot(Set.Prop(TEXT("SM_Scrivania"), {10, -245, 0}, 0, true), TEXT("MI_LED"), Led);
	auto* Monitor = Set.Prop(TEXT("SM_Computer"), {10, -254, 75});
	SetVoxDemoSlot(Monitor, TEXT("MI_Schermo"), Set.Finish({.011f, .026f, .042f}, .38f));
	// Interfaccia diegetica. Il computer mostra la tinta effettivamente applicata.
	Set.Label(TEXT("STUDIO   01"), {-8.5, -250.5, 118}, 90, 2.45f, 15);
	Set.Label(TEXT("ATMOSFERA"), {27, -250.5, 118}, 90, 2.05f, 17);
	Set.Block({10, -250.5, 115.1}, {51, .08, .11}, Linen);
	MonitorTheme = Set.Label(TEXT("Tramonto"), {10, -250.5, 108.1}, 90, 6.1f, 35);
	for (int32 I = 0; I < UE_ARRAY_COUNT(Peaks); ++I)
	{
		Set.Block({10+(I-13)*1.78, -250.5, 99.3}, {1., .08, .12*Peaks[I]}, Led);
	}
	Set.Label(TEXT("F     Cambia luce"), {10, -250.5, 93.8}, 90, 2.4f, 23);
	Set.Prop(TEXT("SM_Sedia"), {-12, -167, 0}, 155, true);
	// Due diffusori da banco. Ogni cono è arretrato rispetto al bordo che lo circonda.
	auto* Graphite = Set.Finish({.009f,.011f,.013f}, 0, .64f);
	auto* Paper = Set.Finish({.54f, .445f, .332f});
	auto* Copper = Set.Finish({.195f,.061f,.029f}, 0, .52f);
	for (double Side : {-1., 1.})
	{
		const double X = 10. + Side*49.;
		Set.Block({X, -262, 75.8}, {17, 18, 1.56}, Graphite);
		Set.Block({X, -262, 91.6}, {18, 18, 30}, Walnut, true);
		Set.Block({X, -252.9, 91.6}, {16.9, .8, 29.5}, Ink);
		auto Disc = [&](double Z, double Y, double Diameter, double Depth, UMaterialInterface* Mat)
		{
			auto* Cone = Set.Prop(TEXT("Cylinder"), {X, Y, Z}, 0, false, FVector(Diameter, Diameter, Depth)/100., Mat);
			Cone->SetRelativeRotation(FRotator(0, 0, 90));
		};
		Disc(87, -252.2, 14.3, .7, Graphite);
		Disc(87, -251.8, 12.5, .28, Copper);
		Disc(87, -251.62, 11.6, .18, Felt);
		Disc(87, -251.39, 5.2, .5, Graphite);
		Disc(100, -252.2, 6.7, .8, Graphite);
		Disc(100, -251.79, 3.9, .15, Piping);
		Disc(100, -251.6, 3.3, .36, Ink);
		Set.Block({X+6.6, -252.4, 78.9}, {.83, .3, .35}, Led);
	}
	// Taccuino a righe con segnalibro e matita appoggiata sulla costa.
	Set.Block({-40, -231, 75.79}, {21, 28, 1.5}, Felt);
	Set.Block({-40, -231, 76.72}, {20, 27, .47}, Paper);
	Set.Block({-35, -217.05, 76.36}, {1.52, 4.1, .08}, Copper);
	for (int32 I = 0; I < 12; ++I)
	{
		Set.Block({-39, -239.5 + I*1.72, 76.97}, {15, .043, .024}, Walnut);
	}
	auto Pen = [&](double Y, double Length, double Radius, UMaterialInterface* Mat)
	{
		auto* Part = Set.Prop(TEXT("Cylinder"), {-48, Y, 77.37}, 0, false, FVector(Radius*2, Radius*2, Length)/100., Mat);
		Part->SetRelativeRotation(FRotator(0, 0, 90));
	};
	Pen(-231, 15, .4, Ink);
	Pen(-223.4, .45, .43, Piping);
	Pen(-238.72, .62, .35, Piping);
	Pen(-239.2, .5, .15, Graphite);
	Set.Softbox({-32, -185, 204}, {10, -252, 92}, Warm, 49, 255, 89, 49);
	Set.Prop(TEXT("SM_Divano"), {226, 242, 0}, 180, true);
	// Una luce indiretta dietro la seduta stacca il profilo dei cuscini dalla parete.
	Washes.Add(Set.Light({220, 277, 100}, FLinearColor::White, 44, 176));
	Set.Round({365, 244, 2}, 33, 4, Ink, true);
	Set.Round({365, 244, 79}, 3, 150, Piping);
	Set.Round({365, 244, 156}, 43, 35, Linen);
	Set.Light({365, 244, 142}, Warm, 134, 285);

	// Il braccio del microfono è fissato al bordo del tavolino, a lato del tappeto.
	Mic = Origin + FVector(108, 1, 154);
	Set.Block({124, 0, .4}, {226, 210, .25}, Piping);
	auto* Rug = Set.Grain(Set.Wool, {.038f,.082f,.087f}, 6, 6);
	Set.Block({124, 0, .59}, {222, 206, .24}, Rug);
	for (double Side : {-1., 1.})
	{
		Set.Block({124, Side*98., .735}, {211., .52, .035}, Piping);
		Set.Block({124+Side*105.5, 0., .735}, {.52, 196.5, .035}, Piping);
	}
	Set.Prop(TEXT("SM_Leggio"), {135, -45, .7}, 90, true);
	// Il testo dista un millimetro dai due fogli, inclinati di 42°.
	auto Script = [&](double X, double Y, const TCHAR* Line, float Size, bool bMark = false)
	{
		const double V = Y - 3.2;
		const FVector Pos(135. + V*.743145 - 5.73*.669131, -45. + X, 113.7 + V*.669131 + 5.73*.743145);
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
	Set.Round({110.5, 81, 2}, 42, 2.6, Ink, true);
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
	// La luce principale arriva di tre quarti. Un solo rettangolo proietta ombre.
	Set.Softbox({-98, -138, 269}, {72, 0, 88}, {1.f, .77f, .56f}, 330, 670, 182, 104, true);
	Set.Softbox({-368, 35, 155}, {-30, 0, 137}, {.71f, .80f, 1.f}, 82, 595, 240, 160);
	Set.Softbox({318, 95, 202}, {50, -10, 114}, Cream, 123, 590, 190, 108);
	Set.Softbox({0, 0, 12}, {0, 0, 210}, {1.f, .74f, .56f}, 26, 520, 435, 335);
	Set.Softbox({10, 248, 180}, {0, 0, 120}, {.6f, .73f, 1.f}, 92, 495, 240, 113);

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
		Set.Block({X, -296, 190}, {66, 3, 83}, Ink);
		Set.Block({X, -294, 190}, {62, 1.2, 79}, Set.Finish(Cream));
		Set.Block({X, -293, 190}, {51, .9, 68}, Side < 0 ? Teal : Clay);
		Disc({X + Side * 8, -292, 203}, 13., Side < 0 ? Clay : Oak);
		for (int32 I = 0; I < 5; ++I)
		{
			const double Height = 10. + 16.*FMath::Square(FMath::Cos(.5 * I + Side));
			Set.Block({X + (I-2)*9., -291, 156 + Height/2}, {7., .35, Height}, I % 2 ? Walnut : Linen);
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
		Mat->SetVectorParameterValue(TEXT("Tint"), bOn ? FLinearColor(.025f, .075f, .12f) : FLinearColor(.018f, .021f, .024f));
		Mat->SetScalarParameterValue(TEXT("Glow"), bOn ? .72f : 0.f);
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
