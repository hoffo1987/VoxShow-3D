#pragma once
#include "CoreMinimal.h"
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
#include "Misc/CommandLine.h"
#include "ProceduralMeshComponent.h"
#include "Scene/VoxFixture.h"
#include "VoxShow.h"

enum class EVoxMatter : uint8;
class AVoxStudioProp;

// L'origine comune è al centro della sala sul pavimento. Le misure sono in cm.
struct FVoxRoomDresser
{
	AActor* Stage = nullptr;
	bool bPreview = true;
	// Coordinate dell'allestimento 01. Nell'ala destra si ribalta la pianta,
	// mantenendo diritti i quadranti, le lettere e gli oggetti impugnabili.
	bool bMirror = false;
	FVector Place(FVector P) const { return bMirror ? FVector(P.X,-P.Y,P.Z) : P; }
	float Facing(float Yaw) const { return bMirror ? 180.f - Yaw : Yaw; }
	// La partita raccoglie gli oggetti liberi nell'ordine di allestimento, dopo quelli dello studio 01.
	TFunction<AVoxStudioProp*(UStaticMeshComponent*, const TCHAR*, EVoxMatter, float)> AddLoose;
	bool MakeLoose(UStaticMeshComponent* Display, const TCHAR* Label, EVoxMatter Matter, float Kg) const;
	UMaterialInstanceDynamic* StudioLights[8] = {};
	bool Accepts(UStaticMesh* Mesh) const { return Mesh && (!bPreview || Mesh->HasValidNaniteData()); }
	bool bCinemaLighting = false;
	TWeakObjectPtr<UStaticMeshComponent> Entrance[2];
	TMap<FName, UStaticMesh*> Models;
	UMaterialInterface* Surface = nullptr;
	UMaterialInterface* Wool = nullptr;
	UMaterialInterface* CoverCloth = nullptr;
	UMaterialInterface* Timber = nullptr;
	UMaterialInterface* PanelFabric = nullptr;
	UMaterialInterface* Glass = nullptr;
	UMaterialInterface* Film = nullptr;
	UMaterialInterface* ScreenUI = nullptr;
	UMaterialInterface* Print = nullptr;
	UMaterialInterface* Satin = nullptr;
	UMaterialInterface* CinemaCarpet = nullptr;
	UMaterialInterface* CinemaFibre = nullptr;
	UMaterialInterface* CinemaWood = nullptr;
	UMaterialInterface* CinemaPaint = nullptr;
	UMaterialInterface* BoothPaint = nullptr;
	UMaterialInterface* BoothCloth = nullptr;
	UMaterialInterface* BoothMetal = nullptr;
	UMaterialInterface* BoothVinyl = nullptr;
	UMaterialInterface* BoothWood = nullptr;
	UMaterialInterface* BoothFibre = nullptr;
	UMaterialInterface* BoothLinoleum = nullptr;

	bool Prepare(UWorld* World, const FVector& Origin, const TCHAR* StudioNumber)
	{
		for (const TCHAR* Name : { TEXT("SM_Schermo"), TEXT("SM_OnAir"), TEXT("SM_Scrivania"), TEXT("SM_Computer"),
			TEXT("SM_Sedia"), TEXT("SM_Leggio"), TEXT("SM_Microfono"), TEXT("SM_Divano"), TEXT("SM_Seduta"), TEXT("SM_Lettura"), TEXT("SM_Tavolino"),
			TEXT("SM_BaseLeggio"), TEXT("SM_SteloLeggio"), TEXT("SM_Fogli"),
			TEXT("SM_Morsetto"), TEXT("SM_Bilanciere"), TEXT("SM_Avambraccio"),
			TEXT("SM_Faro"), TEXT("SM_Listelli"), TEXT("SM_Diffrazione"), TEXT("SM_Nuvola"), TEXT("SM_Finestra"),
			TEXT("SM_ParquetStudio"), TEXT("SM_ParetiStudio"), TEXT("SM_SoffittoStudio"), TEXT("SM_NicchiaStudio"),
			TEXT("SM_PannelloLuce"), TEXT("SM_ManopolaLuce"),
			TEXT("SM_Vetrata"), TEXT("SM_LastraRegia"), StudioNumber,
			TEXT("SM_Cuffie"), TEXT("SM_Archivio"), TEXT("SM_Rack"), TEXT("SM_Banco"), TEXT("SM_Diffusore"),
			TEXT("SM_Pianta"), TEXT("SM_PiantaFicus"), TEXT("SM_PiantaPalma"), TEXT("SM_PiantaMonstera"),
			TEXT("SM_PiantaSansevieria"), TEXT("SM_Cuscino"), TEXT("SM_Guanciale"), TEXT("SM_Cursore"),
			TEXT("SM_Rivista"), TEXT("SM_Libro"), TEXT("SM_Tazza"), TEXT("SM_Occhiali"), TEXT("SM_Piattino"),
			TEXT("SM_Bobina"), TEXT("SM_Tastiera"), TEXT("SM_Mouse"), TEXT("SM_Frollino"), TEXT("SM_Tappeto"), TEXT("SM_Piega"),
			TEXT("SM_PannelloSala"), TEXT("SM_AppliqueSala"), TEXT("SM_Fauteuil"), TEXT("SM_Popcorn"), TEXT("SM_Corsia"), TEXT("SM_FilaSala"), TEXT("SM_FronteFila"),
			TEXT("SM_TendaSala"), TEXT("SM_Rosone"), TEXT("SM_PortaleSala"), TEXT("SM_CieloSala"),
			TEXT("SM_PortaSala"), TEXT("SM_LanternaSala"), TEXT("SM_MascheraSala"), TEXT("SM_DiffusoreSala"), TEXT("SM_Ribalta"),
			TEXT("SM_Poltrona"), TEXT("SM_Proiettore"), TEXT("SM_Rullo"),
			TEXT("SM_ScalaCabina"), TEXT("SM_VanoScala"), TEXT("SM_BancoCabina"), TEXT("SM_PareteBanco"),
			TEXT("SM_SoffittoCabina"), TEXT("SM_ArchivioCabina"), TEXT("SM_ConsolleCabina"),
			TEXT("SM_ParquetCabina"), TEXT("SM_BoiserieCabina"), TEXT("SM_FoderaCabina"), TEXT("SM_PassatoiaSala"),
			TEXT("SM_Stampe"), TEXT("SM_Asta"), TEXT("SM_Pannello"), TEXT("Cylinder"), TEXT("Cube"), TEXT("Plane") })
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
			// Il vetro traslucido usa la mesh intera, fuori dal percorso delle superfici opache.
			if (Model.Key != TEXT("SM_LastraRegia") && Model.Key.ToString().StartsWith(TEXT("SM_")))
			{
				++StudioMeshes;
				NaniteReady += Model.Value->HasValidNaniteData() ? 1 : 0;
			}
		}
		UE_LOG(LogVoxShow, Display, TEXT("studio: Nanite=%d/%d SM6=%d"), NaniteReady, StudioMeshes,
			World->GetFeatureLevel() >= ERHIFeatureLevel::SM6 ? 1 : 0);
		Surface = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxSuperficie.M_VoxSuperficie"));
		Wool = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxPanno.M_VoxPanno"));
		CoverCloth = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFodera.M_VoxFodera"));
		Timber = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxLegno.M_VoxLegno"));
		Glass = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxVetro.M_VoxVetro"));
		Film = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFotogramma.M_VoxFotogramma"));
		ScreenUI = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxRegia.M_VoxRegia"));
		Print = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxStampa.M_VoxStampa"));
		Satin = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxSatinato.M_VoxSatinato"));
		PanelFabric = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFono.M_VoxFono"));
		CinemaCarpet = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxMoquetteCinema.M_VoxMoquetteCinema"));
		CinemaFibre = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFonoCinema.M_VoxFonoCinema"));
		CinemaWood = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxNoceCinema.M_VoxNoceCinema"));
		CinemaPaint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxSmaltoCinema.M_VoxSmaltoCinema"));
		BoothPaint = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxLaccaCabina.M_VoxLaccaCabina"));
		BoothCloth = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxPannoCabina.M_VoxPannoCabina"));
		BoothMetal = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxBinarioCabina.M_VoxBinarioCabina"));
		BoothVinyl = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxVinileCabina.M_VoxVinileCabina"));
		BoothWood = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFrassinoCabina.M_VoxFrassinoCabina"));
		BoothFibre = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxFibraCabina.M_VoxFibraCabina"));
		BoothLinoleum = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxLinoleumCabina.M_VoxLinoleumCabina"));
		if (!CinemaCarpet || !CinemaFibre || !CinemaWood || !CinemaPaint ||
			!BoothPaint || !BoothCloth || !BoothMetal || !BoothVinyl || !BoothWood || !BoothFibre || !BoothLinoleum)
		{
			UE_LOG(LogVoxShow, Error, TEXT("demo: mancano i rivestimenti del cinema, rigenerare le finiture"));
			return false;
		}
		if (!PanelFabric || !Surface || !Wool || !CoverCloth || !Timber || !Glass || !Film || !ScreenUI || !Print || !Satin)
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

	UMaterialInstanceDynamic* Finish(FLinearColor Color, float Glow = 0.f, float Roughness = .82f, FName Name = NAME_None) const
	{
		auto* Mat = UMaterialInstanceDynamic::Create(Surface, Stage, Name);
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
		Mat->SetScalarParameterValue(TEXT("Roughness"), (Base == Wool || Base == CoverCloth) ? .92f : .56f);
		return Mat;
	}

	UStaticMeshComponent* Prop(FName Name, FVector Position, float Yaw = 0, bool bSolid = false,
		FVector Scale = FVector::OneVector, UMaterialInterface* Mat = nullptr) const
	{
		auto* Part = UVoxFixture::Create(Stage, Name);
		Part->SetupAttachment(Stage->GetRootComponent());
		Part->SetStaticMesh(Models.FindChecked(Name));
		Part->SetRelativeTransform(FTransform(FRotator(0, Facing(Yaw), 0), Place(Position), Scale));
		Part->SetCanEverAffectNavigation(false);
		Part->SetGenerateOverlapEvents(false);
		Part->SetCollisionEnabled(bSolid ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		Part->SetCollisionResponseToAllChannels(ECR_Ignore);
		// La sonda della camera si ferma prima dei mobili solidi anche guardando verso l'alto.
		if (bSolid)
		{
			Part->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
			Part->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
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


	// Le luci di riempimento senza ombre non devono illuminare lo studio accanto.
	// I muri sono quelli di AVoxRoom in spazio mondo, la posizione è locale al palco.
	FBox StudioBounds = FBox(ForceInit);
	bool bHouseAccents = false;
	void Accent(ULocalLightComponent* Source) const
	{
		if (!StudioBounds.IsValid && !bHouseAccents) { return; }
		Source->SetMaxDrawDistance(2150.f);
		Source->SetMaxDistanceFadeRange(610.f);
		// In tutti gli studi conserviamo il rimbalzo della luce e il controllo
		// locale di piantana e ON AIR. Il cinema gestisce solo gli spazi comuni.
		if (!bHouseAccents) { return; }
		Source->SetIndirectLightingIntensity(0.f);
		Source->ComponentTags.Add(TEXT("VoxHouseAccent"));
	}
	float FillRadius(FVector Position, float Requested) const
	{
		if (!StudioBounds.IsValid) { return Requested; }
		const FVector P = Stage->GetActorTransform().TransformPosition(Place(Position));
		const FVector ToMin = P - StudioBounds.Min;
		const FVector ToMax = StudioBounds.Max - P;
		const double Limit = FMath::Min(FMath::Min(ToMin.X,ToMin.Y),FMath::Min(ToMax.X,ToMax.Y));
		return FMath::Clamp(Requested,1.f,FMath::Max(1.f,float(Limit)));
	}

	UPointLightComponent* Light(FVector Position, FLinearColor Color, float Lumens, float Radius) const
	{
		Radius = FillRadius(Position,Radius);
		auto* Bulb = NewObject<UPointLightComponent>(Stage, NAME_None, RF_Transient);
		Bulb->SetupAttachment(Stage->GetRootComponent());
		Bulb->SetRelativeLocation(Place(Position));
		Bulb->SetIntensityUnits(ELightUnits::Lumens);
		Bulb->SetLightColor(Color);
		Bulb->SetIntensity(Lumens);
		Bulb->SetAttenuationRadius(Radius);
		Bulb->SetSourceRadius(FMath::Min(28.f, Radius * .1f));
		// Il rimbalzo dei LED non deve disegnare una sorgente circolare sulla vetrata.
		Bulb->SetSpecularScale(.045f);
		Bulb->SetCastShadows(false);
		Accent(Bulb);
		if (bCinemaLighting) { Bulb->ComponentTags.Add(TEXT("CinemaLight")); }
		Bulb->RegisterComponent();
		return Bulb;
	}

	// Ampie sorgenti diffuse, per simulare il rimbalzo della luce sul pavimento e sulle pareti.
	URectLightComponent* Softbox(FVector Position, FVector Target, FLinearColor Color, float Lumens, float Radius,
		float Width, float Height, bool bShadow = false) const
	{
		auto* Panel = NewObject<URectLightComponent>(Stage, NAME_None, RF_Transient);
		Panel->SetupAttachment(Stage->GetRootComponent());
		Panel->SetRelativeLocationAndRotation(Place(Position), Place(Target - Position).Rotation());
		Panel->SetIntensityUnits(ELightUnits::Lumens);
		Panel->SetIntensity(Lumens);
		Panel->SetLightColor(Color);
		Panel->SetAttenuationRadius(bShadow ? Radius : FillRadius(Position,Radius));
		Panel->SetSourceWidth(Width);
		Panel->SetSourceHeight(Height);
		Panel->SetSpecularScale(bShadow ? .88f : .19f);
		Panel->SetCastShadows(bShadow);
		Accent(Panel);
		// Ombra corta in centimetri mondo, adatta alle pinze e ai bordi del tessuto.
		// Il contributo indiretto di Lumen proviene soprattutto dalle luci principali.
		if (bShadow)
		{
			Panel->ContactShadowLengthInWS = true;
			Panel->ContactShadowLength = 3.8f;
			Panel->SetShadowBias(.35f);
			Panel->SetIndirectLightingIntensity(1.24f);
		}
		if (bCinemaLighting) { Panel->ComponentTags.Add(TEXT("CinemaLight")); }
		Panel->RegisterComponent();
		return Panel;
	}

	UTextRenderComponent* Label(const TCHAR* Message, FVector Position, float Yaw, float Size, float MaxWidth) const
	{
		auto* Text = NewObject<UTextRenderComponent>(Stage, NAME_None, RF_Transient);
		Text->SetupAttachment(Stage->GetRootComponent());
		Text->SetRelativeLocationAndRotation(Place(Position), FRotator(0, bMirror ? -Yaw : Yaw, 0));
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

// Il telaio è opaco e resta in Nanite. Il telo, visibile dai due lati,
// segue la testata senza una seconda collisione sullo stesso piano.
inline bool AddVoxPopScreen(UStaticMeshComponent* Boom)
{
	auto* Fabric = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/VoxShow/Materiali/M_VoxAntipop.M_VoxAntipop"),
		nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Fabric)
	{
		UE_LOG(LogVoxShow, Warning, TEXT("sala: manca M_VoxAntipop, resta il telaio senza tessuto"));
		return true;
	}
	auto* Mesh = NewObject<UProceduralMeshComponent>(Boom->GetOwner(), NAME_None, RF_Transient);
	Mesh->SetupAttachment(Boom);
	Mesh->SetRelativeLocation(FVector(-29.1, 7.5, 86));
	Mesh->SetCanEverAffectNavigation(false);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	Mesh->SetMaterial(0, Fabric);
	constexpr int32 Sides = 96;
	TArray<FVector> Vertices {FVector::ZeroVector};
	TArray<FVector2D> UV {FVector2D(.5,.5)};
	TArray<int32> Indices;
	for (int32 I = 0; I < Sides; ++I)
	{
		const double A = I * 2. * UE_DOUBLE_PI / Sides;
		const double U = FMath::Cos(A), V = FMath::Sin(A);
		Vertices.Emplace(6.24*U, 0., 6.24*V);
		UV.Emplace(.5+.5*U, .5-.5*V);
		Indices.Append({0, I+1, 1+(I+1)%Sides});
	}
	TArray<FVector> Normals;
	Normals.Init(FVector(0,1,0), Vertices.Num());
	Mesh->CreateMeshSection(0, Vertices, Indices, Normals, UV, {}, {}, false);
	Mesh->RegisterComponent();
	return true;
}

bool DressVoxCinema(FVoxRoomDresser& Set, UWorld* World, const FVector& Booth);
void DressVoxBooth(FVoxRoomDresser& Set,const FVector& Booth);
bool DressVoxHouse(FVoxRoomDresser& Set, UWorld* World, UMaterialInterface* Tally);
bool DressVoxWings(FVoxRoomDresser& Set, UWorld* World, const TMap<FName,FBox>& Places);
bool DressVoxFoyer(FVoxRoomDresser& Set, FVector O, double Entry, double Portal, UMaterialInterface* Stone);
bool DressVoxLounge(FVoxRoomDresser& Set, FVector O, UMaterialInterface* Tally);
bool DressVoxGalleries(FVoxRoomDresser& Set, FVector O, const TMap<FName,FBox>& Places);
