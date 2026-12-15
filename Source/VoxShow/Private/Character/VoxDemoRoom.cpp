#include "VoxDemoRoom.h"

#include "Components/PointLightComponent.h"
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
			if (!Surface)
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

	// Una sola ombra morbida. Regoliamo la lampada centrale della copia di gioco.
	for (TActorIterator<APointLight> It(World); It; ++It)
	{
		if (Bounds.IsInside(It->GetActorLocation()))
		{
			It->PointLightComponent->SetSourceRadius(42.f);
			It->PointLightComponent->SetIntensity(470.f);
		}
	}
	const FLinearColor Warm(1.f, .60f, .32f);
	const FLinearColor Cream(.88f, .73f, .51f);
	auto* Panels = Set.Finish(FLinearColor::White);
	auto* Led = Set.Finish(FLinearColor::White, 3.2f);
	Wall = Panels;
	Accent = Led;
	auto* Ink = Set.Finish({.022f, .032f, .042f});
	auto* Felt = Set.Finish({.026f, .051f, .062f});
	auto* Walnut = Set.Finish({.22f, .087f, .043f}, 0, .61f);
	auto* Oak = Set.Finish({.405f, .187f, .076f}, 0, .59f);
	auto* Piping = Set.Finish({.62f, .303f, .095f}, 0, .44f);
	auto* Linen = Set.Finish(Cream, .32f);

	// Rifodera le quattro pareti senza alterare la casa. Sulla parete nord lascia libero il vano da 110.
	Set.Block({0, 0, .13}, {878, 598, .26}, Ink);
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
		Washes.Add(Set.Light({370 * Side, 0, 255}, FLinearColor::White, 375, 370));
		Washes.Add(Set.Light({0, 227 * Side, 253}, FLinearColor::White, 320, 340));
		Set.Light({222 * Side, 0, 279}, Warm, 420, 510);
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
	SetVoxDemoSlot(Monitor, TEXT("MI_Schermo"), Set.Finish({.03f, .10f, .14f}, .65f));
	Set.Label(TEXT("STUDIO 01"), {10, -250, 111}, 90, 8, 47);
	Set.Block({10, -250, 100}, {44, .3, 1}, Led);
	Set.Prop(TEXT("SM_Sedia"), {-12, -167, 0}, 155, true);
	Set.Block({-40, -234, 76}, {21, 29, 2}, Felt);
	Set.Block({-40, -234, 77.3}, {20, 28, .6}, Linen);
	Set.Block({-46, -234, 78}, {.8, 16, .8}, Walnut);
	Set.Light({5, -229, 164}, Warm, 145, 210);
	Set.Prop(TEXT("SM_Divano"), {226, 242, 0}, 180, true);
	Set.Round({365, 244, 2}, 33, 4, Ink, true);
	Set.Round({365, 244, 79}, 3, 150, Piping);
	Set.Round({365, 244, 156}, 43, 35, Linen);
	Set.Light({365, 244, 142}, Warm, 165, 235);

	// Il braccio del microfono è fissato al bordo del tavolino, a lato del tappeto.
	Mic = Origin + FVector(108, 1, 154);
	Set.Block({124, 0, .4}, {226, 210, .25}, Piping);
	Set.Block({124, 0, .59}, {222, 206, .24}, Felt);
	Set.Prop(TEXT("SM_Leggio"), {135, -45, .7}, 90, true);
	Set.Prop(TEXT("SM_Microfono"), {108, 30, 68.5}, 90);
	Set.Round({110.5, 81, 2}, 42, 2.6, Ink, true);
	Set.Round({110.5, 81, 37.5}, 7, 68.4, Ink, true);
	Set.Round({110.5, 81, 66}, 7.5, 2, Piping);
	Set.Block({110.5, 81, 73.7}, {48, 46, 4}, Oak, true);
	Set.Light({76, -60, 222}, Cream, 165, 295);
	// Luce riflessa dalle pareti, per non perdere occhi e tessuto sotto la plafoniera.
	Set.Light({-305, -54, 138}, {.87f, .84f, 1.f}, 215, 475);
	Set.Light({230, -145, 128}, Cream, 135, 410);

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
	static const FLinearColor WallColors[] = {{.061f, .091f, .184f}, {.024f, .117f, .127f}, {.161f, .052f, .061f}};
	const int32 Preset = FMath::Clamp(Mode, 0, 2);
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
