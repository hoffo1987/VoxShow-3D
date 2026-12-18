#include "VoxHouseLighting.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/RectLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/PointLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "RenderUtils.h"
#include "Scalability.h"
#include "SignificanceManager.h"
#include "TimerManager.h"
#include "World/VoxRoom.h"
#include "VoxShow.h"

namespace
{
	const FName BodyTag(TEXT("VoxBodyShadows"));

	bool IsHouse(const UWorld& World)
	{
		FString Map = World.GetMapName();
		if (!World.StreamingLevelsPrefix.IsEmpty()) { Map.RemoveFromStart(World.StreamingLevelsPrefix); }
		return Map == TEXT("L_Casa") || Map == TEXT("L_Bivio");
	}

	// I parametri delle prove restano locali al processo. Unreal usa i valori
	// salvati dall'utente quando riscrive GameUserSettings anche in viaggio.
	void ApplyPreset(bool bLight)
	{
		const TCHAR* Args=FCommandLine::Get();
		const int32 Level = bLight || FParse::Param(Args,TEXT("VoxHigh")) ? 2 :
			FParse::Param(Args,TEXT("VoxMedium")) ? 1 : FParse::Param(Args,TEXT("VoxEpic")) ? 3 : -1;
		if (Level<0 || Scalability::IsTemporaryQualityLevelActive()) { return; }
		Scalability::FQualityLevels Quality;
		Quality.SetFromSingleQualityLevel(Level);
		Quality.ResolutionQuality=bLight ? 80.f : 100.f;
		Scalability::ToggleTemporaryQualityLevels(true,Quality);
		Scalability::SetQualityLevels(Quality,true);
	}

	void LightProfile()
	{
		auto Set = [](const TCHAR* Key, float Value)
		{
			if (auto* CVar = IConsoleManager::Get().FindConsoleVariable(Key))
			{
				CVar->Set(Value, ECVF_SetByGameOverride);
			}
			else { UE_LOG(LogVoxShow, Warning, TEXT("luce: opzione assente %s"), Key); }
		};
		Set(TEXT("r.Nanite"),0);
		Set(TEXT("r.Shadow.Virtual.Enable"),0);
		Set(TEXT("r.Lumen.DiffuseIndirect.Allow"),0);
		Set(TEXT("r.Lumen.Reflections.Allow"),0);
		Set(TEXT("r.ScreenPercentage"),80);
		Set(TEXT("r.BloomQuality"),2);
		Set(TEXT("r.LightMaxDrawDistanceScale"),.6f);
		Set(TEXT("r.Shadow.MaxResolution"),1024);
		Set(TEXT("r.Shadow.RadiusThreshold"),.04f);
		Set(TEXT("r.TSR.History.ScreenPercentage"),100);
		Set(TEXT("r.TSR.History.UpdateQuality"),2);
		Set(TEXT("r.SSR.HalfResSceneColor"),1);
	}

	struct FFixture
	{
		APointLight& Anchor;
		FVector Floor;
		bool bLight;
		int32& Count;

		void Panel(FVector From, FVector To, FLinearColor Color, float Flux, float Radius,
			float Width, float Height, bool bKey, float Distance) const
		{
			auto* Source = NewObject<URectLightComponent>(&Anchor, NAME_None, RF_Transient);
			Source->SetMobility(EComponentMobility::Movable);
			Source->SetupAttachment(Anchor.GetRootComponent());
			Source->SetWorldLocationAndRotation(Floor+From,(To-From).Rotation());
			Source->SetIntensityUnits(ELightUnits::Lumens);
			Source->SetLightColor(Color);
			Source->SetIntensity(Flux);
			Source->SetAttenuationRadius(Radius);
			Source->SetSourceWidth(Width);
			Source->SetSourceHeight(Height);
			Source->SetCastShadows(bKey);
			const bool bDirect = bKey && To.Z<From.Z;
			Source->SetSpecularScale(bDirect ? .68f : .055f);
			Source->SetIndirectLightingIntensity(bDirect ? 1.16f : 0.f);
			if (bDirect)
			{
				Source->SetShadowBias(.39f);
				Source->ContactShadowLengthInWS = true;
				Source->ContactShadowLength = 3.5f;
			}
			else if (bKey)
			{
				// Le pareti schermano anche il ritorno. Basta una mappa più
				// piccola per ombre così diffuse e lontane dai dettagli.
				Source->ShadowResolutionScale = .46f;
			}
			if (Distance > 0)
			{
				Source->SetMaxDrawDistance(Distance);
				Source->SetMaxDistanceFadeRange(Distance*.24f);
			}
			Source->ComponentTags.Add(TEXT("VoxHouseLight"));
			Source->RegisterComponent();
			++Count;
		}

		// Le mezze sfere delle sorgenti principali puntano verso il pavimento.
		// Il ritorno illumina le pareti sopra la quota dei volti e il soffitto.
		bool Install(FName Kind, bool bDressed, float Lumens, const FBox& Space) const
		{
			const FLinearColor Warm(1.f,.714f,.49f), Ivory(1.f,.838f,.69f);
			const float Bounce = bLight ? 1.29f : 1.f;
			if (Kind == TEXT("corridor"))
			{
				// I dischi del corridoio sono visibili per tutta la sua lunghezza.
				Panel({0,0,295},{0,0,0},Warm,Lumens*.33f,520,68,68,true,0);
				if (bLight)
				{
					// Tre ritorni contigui da 1,79 m non attraversano i muri.
					// Evitano di ridisegnare le ombre degli arredi dietro le finestre.
					const double Radius=FMath::Min(179.,Space.GetExtent().Y-1.);
					for (double Offset : {-200.,0.,200.})
					{
						const double X=FMath::Clamp(Floor.X+Offset,Space.Min.X+Radius,Space.Max.X-Radius)-Floor.X;
						Panel({X,0,235},{X,0,319},Warm,27,float(Radius),154,183,false,0);
					}
					if (bDressed)
					{
						// Senza luce indiretta le lamelle ai lati del disco restano nere.
						// Il raggio finisce prima del muro. A distanza basta il ritorno centrale.
						for (double Side : {-1.,1.})
						{
							Panel({0,Side*76,257},{0,Side*132,315},Warm,9,103,103,55,false,1860);
						}
					}
				}
				else
				{
					Panel({0,0,200},{0,0,319},Warm,82,462,161,316,true,0);
				}
			}
			else if (Kind == TEXT("dubbing"))
			{
				// Evita che il pannello acustico centrale faccia ombra a tutta la stanza.
				Panel({0,0,267},{0,0,0},Ivory,Lumens*.445f,648,156,132,true,2080);
				Panel({0,0,182},{0,0,319},Ivory,163*Bounce,612,318,370,true,2010);
			}
			else if (Kind == TEXT("foyer") || Kind == TEXT("lounge"))
			{
				const bool bFoyer = Kind == TEXT("foyer");
				if (bDressed)
				{
					for (double Side : {-1.,1.})
					{
						const FVector At = bFoyer ? FVector(149*Side,84,290) : FVector(-73,239*Side,272);
						Panel(At,At-FVector(0,0,240),Warm,Lumens*(bFoyer ? .234f : .273f),578,
							105,105,true,2700);
					}
				}
				else
				{
					// La pianta condivisa ha un solo punto centrale. Una sola
					// ombra dinamica a terra per ognuno dei personaggi in moto.
					Panel({0,0,292},{0,0,0},Warm,Lumens*.332f,673,133,129,true,2700);
				}
				Panel({0,0,199},{0,0,319},Ivory,(bFoyer ? 158.f : 194.f)*Bounce,
					bFoyer ? 624 : 685,369,402,true,2750);
				if (!bDressed)
				{
					// Riempimento neutro da due lati, contenuto entro le pareti.
					for (double Side : {-1.,1.})
					{
						Panel({0,0,166},{Side*240,0,143},Ivory,Lumens*.029f,
							bFoyer ? 343 : 433,283,162,false,2280);
					}
				}
			}
			else if (Kind == TEXT("projector"))
			{
				Panel({0,0,285},{0,0,0},Ivory,Lumens*.47f,480,151,82,true,2060);
				Panel({0,0,195},{0,0,315},Warm,74*Bounce,552,282,209,true,2060);
			}
			else { return false; }
			return true;
		}
	};
}

bool UVoxHouseLighting::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && World->IsGameWorld() && FApp::CanEverRender() && Super::ShouldCreateSubsystem(Outer);
}

void UVoxHouseLighting::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (!IsHouse(World) || World.GetNetMode()==NM_DedicatedServer) { return; }
	const bool bGame = World.WorldType==EWorldType::Game;
	const bool bDemo = WITH_EDITOR && bGame && FParse::Param(FCommandLine::Get(),TEXT("VoxDemo"));
	const bool bLight = bGame && FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	if (bGame) { ApplyPreset(bLight); }
	if (bLight) { LightProfile(); }
	auto* GI = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.GlobalIlluminationQuality"));
	const bool bSoftware = bLight || (GI && GI->GetInt()<2) || FParse::Param(FCommandLine::Get(),TEXT("VoxSoftware"));
	if (bGame && bSoftware)
	{
		for (const TCHAR* Name : {TEXT("r.MegaLights.Allowed"), TEXT("r.RayTracing.Enable")})
		{
			if (auto* CVar = IConsoleManager::Get().FindConsoleVariable(Name))
			{
				if (CVar->GetInt()!=0) { CVar->Set(0, ECVF_SetByGameOverride); }
			}
		}
	}
	auto Value = [](const TCHAR* Name) -> FString
	{
		auto* CVar = IConsoleManager::Get().FindConsoleVariable(Name);
		return CVar ? CVar->GetString() : TEXT("n.d.");
	};
	UE_LOG(LogVoxShow,Display,TEXT("luce: GI=%s riflessi=%s ombre=%s bias=%s raccolta=%s hitPermesso=%s megaPermesso=%s rtAbilitato=%d substrate=%s"),
		*Value(TEXT("sg.GlobalIlluminationQuality")), *Value(TEXT("sg.ReflectionQuality")),
		*Value(TEXT("sg.ShadowQuality")), *Value(TEXT("r.Shadow.Virtual.ResolutionLodBiasLocal")),
		*Value(TEXT("r.Lumen.FinalGatherMethod")), *Value(TEXT("r.Lumen.HardwareRayTracing.HitLighting.Allowed")),
		*Value(TEXT("r.MegaLights.Allowed")), int32(IsRayTracingEnabled()), *Value(TEXT("r.Substrate")));
	if (bDemo && FParse::Param(FCommandLine::Get(),TEXT("VoxCasaPrima"))) { return; }
	TArray<AVoxRoom*> Spaces;
	for (TActorIterator<AVoxRoom> It(&World); It; ++It)
	{
		if (It->ActorHasTag(TEXT("VoxGenerato"))) { Spaces.Add(*It); }
	}
	const bool bWings = Spaces.ContainsByPredicate([](const AVoxRoom* Room) { return Room->RoomId == TEXT("corridoio_sx"); });
	const bool bDressed = bDemo || bWings;
	int32 Count=0, Replaced=0;
	for (TActorIterator<APointLight> It(&World); It; ++It)
	{
		if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
		FVector P=It->GetActorLocation();
		for (const auto* Room : Spaces)
		{
			const FBox Space=Room->GetSpaceBounds();
			if (!Space.IsInside(P)) { continue; }
			// Ogni studio arredato ha già le sue sorgenti sotto il dimmer.
			// Una coppia di luci di servizio resterebbe accesa anche al minimo.
			if (bDressed && (Room->Kind==TEXT("dubbing") || Room->Kind==TEXT("projector") ||
				(bWings && Room->RoomId==TEXT("ristoro")))) { break; }
			P.Z=Space.Min.Z;
			UPointLightComponent* Bulb=It->PointLightComponent;
			const FFixture Fixture{**It,P,bLight,Count};
			if (Fixture.Install(Room->Kind,bDressed,Bulb->Intensity,Space))
			{
				Bulb->SetVisibility(false);
				++Replaced;
			}
			break;
		}
	}
	UE_LOG(LogVoxShow,Display,TEXT("luce: casa, %d sorgenti sostituite, %d pannelli, demo=%d leggero=%d"),
		Replaced,Count,bDemo,bLight);
}

void UVoxHouseLighting::RegisterBody(USkeletalMeshComponent& Body)
{
	if (!IsHouse(*GetWorld()) || !Body.GetSkeletalMeshAsset() || !Body.CastShadow) { return; }
	auto* Manager = USignificanceManager::Get(GetWorld());
	if (!Manager || Manager->GetManagedObject(&Body)) { return; }
	using FInfo = USignificanceManager::FManagedObjectInfo;
	Manager->RegisterObject(&Body,BodyTag,[](FInfo* Info,const FTransform& Eye)
	{
		const auto* Mesh = CastChecked<USkeletalMeshComponent>(Info->GetObject());
		return -float(FVector::DistSquared(Eye.GetLocation(),Mesh->GetComponentLocation()));
	},USignificanceManager::EPostSignificanceType::Sequential,
	[](FInfo* Info,float Old,float Score,bool bRemoved)
	{
		// In fondo al corridoio evitiamo di ridisegnare le pagine d'ombra
		// delle 182 mila facce di ogni corpo. Isteresi per chi cammina sulla soglia.
		auto* Mesh = CastChecked<USkeletalMeshComponent>(Info->GetObject());
		const bool bCast = bRemoved || -Score < FMath::Square(Mesh->CastShadow ? 2200.f : 1800.f);
		if (IsValid(Mesh) && bCast != bool(Mesh->CastShadow)) { Mesh->SetCastShadow(bCast); }
	});
	if (Manager->GetManagedObjects(BodyTag).Num() > 1 && !ShadowTimer.IsValid())
	{
		GetWorld()->GetTimerManager().SetTimer(ShadowTimer,this,&UVoxHouseLighting::UpdateShadows,.25f,true);
	}
}

void UVoxHouseLighting::UnregisterBody(USkeletalMeshComponent& Body)
{
	auto* Manager = USignificanceManager::Get(GetWorld());
	const auto* Info = Manager ? Manager->GetManagedObject(&Body) : nullptr;
	if (!Info || Info->GetTag()!=BodyTag) { return; }
	Manager->UnregisterObject(&Body);
	const auto& Remaining = Manager->GetManagedObjects(BodyTag);
	if (Remaining.Num() <= 1)
	{
		GetWorld()->GetTimerManager().ClearTimer(ShadowTimer);
		if (!Remaining.IsEmpty())
		{
			CastChecked<USkeletalMeshComponent>(Remaining[0]->GetObject())->SetCastShadow(true);
		}
	}
}

void UVoxHouseLighting::UpdateShadows()
{
	auto* Manager = USignificanceManager::Get(GetWorld());
	if (!Manager) { return; }
	TArray<FTransform,TInlineAllocator<2>> Views;
	for (auto It=GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		const auto* PC=It->Get();
		if (PC && PC->IsLocalController() && PC->PlayerCameraManager)
		{
			Views.Emplace(PC->PlayerCameraManager->GetCameraLocation());
		}
	}
	if (!Views.IsEmpty()) { Manager->Update(Views); }
}

void UVoxHouseLighting::Deinitialize()
{
	GetWorld()->GetTimerManager().ClearTimer(ShadowTimer);
	if (auto* Manager=USignificanceManager::Get(GetWorld())) { Manager->UnregisterAll(BodyTag); }
	Super::Deinitialize();
}

void UVoxHouseLighting::SetCamera(UCameraComponent& Lens) const
{
	if (!IsHouse(*GetWorld())) { return; }
	auto& PP=Lens.PostProcessSettings;
	PP.bOverride_MotionBlurAmount = true;
	PP.MotionBlurAmount = 0.f;
	PP.bOverride_FilmGrainIntensity = true;
	PP.FilmGrainIntensity = 0.f;
	PP.bOverride_SceneFringeIntensity = true;
	PP.SceneFringeIntensity = 0.f;
	PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureBias = -1.46f;
	PP.bOverride_AutoExposureSpeedUp = true;
	// La vetrata scura e il foglio bianco sono nello stesso ambiente.
	// Limita l'adattamento fra le due inquadrature a circa un quarto di stop.
	PP.bOverride_AutoExposureMinBrightness = true;
	PP.AutoExposureMinBrightness = .88f;
	PP.bOverride_AutoExposureMaxBrightness = true;
	PP.AutoExposureMaxBrightness = 1.04f;
	PP.AutoExposureSpeedUp = 1.6f;
	PP.bOverride_AutoExposureSpeedDown = true;
	PP.AutoExposureSpeedDown = 1.3f;
	PP.bOverride_LocalExposureShadowContrastScale = true;
	PP.LocalExposureShadowContrastScale = .84f;
	PP.bOverride_LocalExposureHighlightContrastScale = true;
	PP.LocalExposureHighlightContrastScale = .76f;
	PP.bOverride_VignetteIntensity = true;
	PP.VignetteIntensity = .2f;
	PP.bOverride_BloomIntensity = true;
	PP.BloomIntensity = .27f;
	PP.bOverride_LumenSceneLightingQuality = true;
	PP.LumenSceneLightingQuality = 1.4f;
	PP.bOverride_LumenSceneDetail = true;
	PP.LumenSceneDetail = 1.35f;
	PP.bOverride_LumenFinalGatherQuality = true;
	PP.LumenFinalGatherQuality = 1.f;
	PP.bOverride_LumenReflectionQuality = true;
	PP.LumenReflectionQuality = 1.f;
}
