// Vox.Foto: mette un modello di Astra in un luogo della casa e lo fotografa da tre punti fissi (davanti, di tre quarti,
// di lato), per vedere misure, materiali e luce dove starà davvero (compito 007). Le foto vanno in
// Saved/Foto/<nome>/; Tools/foto.ps1 lancia il gioco con questo comando e dice dove sono.

#include "Animation/AnimationAsset.h"
#include "AssetCompilingManager.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Character/VoxMouth.h"
#include "Character/VoxPuppet.h"
#include "World/VoxHouseLighting.h"
#include "VoxAuditorium.h"
#include "VoxStudioPlants.h"
#include "VoxHouse.h"
#include "UI/SVoxLightPicker.h"
#include "VoxViewTimings.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/PointLightComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/PointLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/Paths.h"
#include "ShaderCompiler.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

namespace
{
	// I modelli guardano −Y in Blender e arrivano in Unreal guardando +Y (CONTRATTI.md, «Modelli»): la foto "davanti"
	// sta dalla parte di +Y. Angoli attorno al modello, da davanti verso +X.
	struct FPhotoView
	{
		const TCHAR* Name;
		float Degrees;
	};
	const FPhotoView PhotoViews[] = { { TEXT("1-davanti"), 0.f }, { TEXT("2-tre-quarti"), 40.f }, { TEXT("3-lato"), 90.f } };
	// Obiettivo di base (gradi in orizzontale); si allarga se il luogo è troppo stretto per stare lontani.
	constexpr float PhotoFov = 50.f;
	constexpr float PhotoMaxFov = 100.f;
	// La luce sulla macchina, perché il modello non resti in controluce sotto la lampada del luogo.
	constexpr float PhotoFillLumens = 1500.f;
	// Tempo per fermare l'esposizione automatica e caricare le texture prima di ogni scatto.
	constexpr double PhotoSettle = 1.5;
	constexpr double PhotoFileWait = 10.0;
	// Un materiale nuovo si compila la prima volta che si vede, e intanto Unreal lo mostra grigio: si aspetta,
	// fino a questo tempo.
	constexpr double PhotoShaderWait = 400.0;

	bool ShadersBusy()
	{
		return (GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0)
			|| FAssetCompilingManager::Get().GetNumRemainingAssets() > 0;
	}

	// Vero finché gli shader si compilano (e allora rimanda il conto alla rovescia di chi aspetta).
	bool WaitForShaders(double Now, double Start, double& Since, bool& bTold)
	{
		if (!ShadersBusy() || Now - Start > PhotoShaderWait)
		{
			return false;
		}
		if (!bTold)
		{
			UE_LOG(LogVoxShow, Display, TEXT("foto: aspetto gli shader (%d da compilare)"),
				GShaderCompilingManager ? GShaderCompilingManager->GetNumRemainingJobs() : 0);
			bTold = true;
		}
		Since = Now;
		return true;
	}

	struct FPhotoSession
	{
		TWeakObjectPtr<UWorld> World;
		TWeakObjectPtr<AActor> Model;
		TArray<TWeakObjectPtr<ACameraActor>> Cameras;
		TArray<FString> HouseViews;
		TFunction<bool(APlayerController&,int32,bool)> PrepareShot;
		TFunction<bool(APlayerController&,int32)> SetPicker;
		bool bAdjusted = false;
		TWeakObjectPtr<APointLight> Fill;
		FString Folder;
		FString Name;
		bool bQuit = false;
		int32 View = 0;
		double Start = FPlatformTime::Seconds();
		double Since = 0.0;
		bool bRequested = false;
		bool bGroup = false;
		double GroupSeconds = 3.;
		TArray<double> Intervals;
		TSharedPtr<FVoxViewTimings> Timings;
		double LastFrame = 0.0;
		bool bToldShaders = false;
		FTSTicker::FDelegateHandle Ticker;
	};

	void PhotoFinish(const TSharedRef<FPhotoSession>& Session, const FString& Line)
	{
		if (Session->Timings && GEngine)
		{
			GEngine->RemovePerformanceDataConsumer(Session->Timings);
			Session->Timings.Reset();
		}
		UE_LOG(LogVoxShow, Display, TEXT("foto: %s"), *Line);
		FTSTicker::GetCoreTicker().RemoveTicker(Session->Ticker);
		if (Session->bQuit && Session->World.IsValid())
		{
			UKismetSystemLibrary::QuitGame(Session->World.Get(), nullptr, EQuitPreference::Quit, false);
		}
	}

	bool PhotoStep(const TSharedRef<FPhotoSession>& Session)
	{
		UWorld* World = Session->World.Get();
		APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
		if (!Player)
		{
			PhotoFinish(Session, TEXT("FALLITO, il mondo non c'è più"));
			return false;
		}
		const double Now = FPlatformTime::Seconds();
		if (Session->View >= Session->Cameras.Num())
		{
			PhotoFinish(Session, FString::Printf(TEXT("FATTO, %d foto di %s in %s"), Session->Cameras.Num(), *Session->Name, *Session->Folder));
			return false;
		}
		ACameraActor* Camera = Session->Cameras[Session->View].Get();
		const bool bHouse = !Session->HouseViews.IsEmpty();
		const TCHAR* ViewName = bHouse ? *Session->HouseViews[Session->View] : PhotoViews[Session->View].Name;
		const FString File = FPaths::Combine(Session->Folder, FString(ViewName) + TEXT(".png"));
		if (Session->Since == 0.0)
		{
			if (Session->PrepareShot && !Session->PrepareShot(*Player,Session->View,false))
			{
				PhotoFinish(Session,TEXT("FALLITO, comando luci alla vista ")+FString(ViewName));
				return false;
			}
			Player->SetViewTarget(Camera);
			if (APointLight* Fill = Session->Fill.Get())
			{
				Fill->SetActorLocation(Camera->GetActorLocation());
			}
			Session->bAdjusted = false;
			Session->Since = Now;
			return true;
		}
		if (Session->SetPicker && !Session->bAdjusted && Now-Session->Since >= .45)
		{
			if (!Session->SetPicker(*Player,Session->View))
			{
				PhotoFinish(Session,TEXT("FALLITO, selettore alla vista ")+FString(ViewName));
				return false;
			}
			Session->bAdjusted = true;
		}
		if (!Session->bRequested)
		{
			if (WaitForShaders(Now, Session->Start, Session->Since, Session->bToldShaders) || Now - Session->Since < PhotoSettle)
			{
				return true;
			}
			if (Session->bGroup || bHouse)
			{
				// Tre secondi normalmente. La finestra più lunga serve alle catture di PerfToolset.
				if (!Session->Timings)
				{
					Session->Timings = MakeShared<FVoxViewTimings>(bHouse ? ViewName : TEXT("gruppo"));
					GEngine->AddPerformanceDataConsumer(Session->Timings);
				}
				if (Session->LastFrame > 0.0)
				{
					Session->Intervals.Add((Now - Session->LastFrame) * 1000.0);
				}
				Session->LastFrame = Now;
				// Una prima compilazione può bloccare il frame per più della durata
				// della prova. Una sola coppia di frame non misura il gruppo in moto.
				if (Now - Session->Since < PhotoSettle + Session->GroupSeconds || Session->Intervals.Num()<60)
				{
					return true;
				}
				GEngine->RemovePerformanceDataConsumer(Session->Timings);
				Session->Timings.Reset();
				Session->Intervals.Sort();
				const int32 N = Session->Intervals.Num();
				if (bHouse)
				{
					double Sum = 0.;
					for (const double Ms : Session->Intervals) { Sum += Ms; }
					UE_LOG(LogVoxShow, Display, TEXT("foto: partita %s, %d intervalli, mediana %.2f ms, p95 %.2f ms, media %.1f fps"),
						ViewName, N, (Session->Intervals[(N-1)/2]+Session->Intervals[N/2])*.5,
						Session->Intervals[(95*N-1)/100], 1000.*N/FMath::Max(Sum,.001));
					Session->Intervals.Reset();
					Session->LastFrame = 0.;
				}
				else
				{
					UE_LOG(LogVoxShow, Display, TEXT("foto: gruppo di 7 corpi, %d intervalli, mediana %.2f ms, p95 %.2f ms"),
						N, Session->Intervals[N / 2], Session->Intervals[(N - 1) * 95 / 100]);
				}
			}
			if (Session->PrepareShot && !Session->PrepareShot(*Player,Session->View,true))
			{
				PhotoFinish(Session,TEXT("FALLITO, intensità o atmosfera errata alla vista ")+FString(ViewName));
				return false;
			}
			IFileManager::Get().Delete(*File, false, true, true);
			const bool bShowPicker = Session->SetPicker && Session->View == 1;
			FScreenshotRequest::RequestScreenshot(File, bShowPicker, false);
			Session->bRequested = true;
			Session->Since = Now;
			return true;
		}
		if (IFileManager::Get().FileSize(*File) > 0)
		{
			UE_LOG(LogVoxShow, Display, TEXT("foto: %s"), *File);
			++Session->View;
			Session->Since = 0.0;
			Session->bRequested = false;
		}
		else if (Now - Session->Since > PhotoFileWait)
		{
			PhotoFinish(Session, FString::Printf(TEXT("FALLITO, la foto %s non arriva"), *File));
			return false;
		}
		return true;
	}

#if !UE_BUILD_SHIPPING
	// Coordinate dello studio 01 rispetto al centro del pavimento. Le due ali hanno il telo a est.
	FVector StudioPhotoOffset(int32 Number, FVector Local)
	{
		Local.Y = (Local.Y + 60.) * (Number <= 4 ? 1. : -1.);
		return Local;
	}

	// Verifichiamo le mesh effettivamente montate. Il morsetto e la base del leggio restano fermi
	// anche se il braccio o il piano di lettura cambiano posizione.
	FString CheckPhotoStudios(UWorld& World, const TMap<FName,FVector>& Floors)
	{
		struct FMount
		{
			FName Mesh;
			FVector Local;
			double Yaw;
			bool bFacesEast = false;
		};
		const FMount Mounts[] = {
			{TEXT("SM_Banco"), {-132,-448,.3}, -4.},
			{TEXT("SM_Scrivania"), {10,-450,0}, 0.},
			{TEXT("SM_Sedia"), {1,-353,.3}, 172.},
			{TEXT("SM_Divano"), {211,317,.3}, 180.},
			{TEXT("SM_Tavolino"), {213,188,.3}, -3.},
			{TEXT("SM_Computer"), {10,-459,75}, 0.},
			{TEXT("SM_Rack"), {137,-454,.3}, 12.},
			{TEXT("SM_BaseLeggio"), {135,-45,.9}, 90.},
			{TEXT("SM_Morsetto"), {108,30,68.5}, 90.},
			{TEXT("SM_Schermo"), {427,0,62}, 90.},
			{TEXT("SM_NicchiaStudio"), {-438,0,166}, 0., true},
			{TEXT("SM_PannelloLuce"), {-438,72.5,145}, 0., true},
			{TEXT("SM_ManopolaLuce"), {-438,72.5,144.5}, 0., true}
		};
		TMap<FName,TArray<FTransform>> Found;
		TMap<FName,TArray<FVector>> Furniture;
		for (const FMount& Mount : Mounts) { Found.Add(Mount.Mesh); }
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			if (!IsValid(*It) || !It->IsRegistered() || It->GetWorld()!=&World || !It->GetStaticMesh()) { continue; }
			if (auto* Poses = Found.Find(It->GetStaticMesh()->GetFName()))
			{
				Poses->Add(It->GetComponentTransform());
			}
			if (It->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/VoxShow/Modelli/Stanze/")))
			{
				Furniture.FindOrAdd(It->GetStaticMesh()->GetFName()).Add(It->GetComponentLocation());
			}
		}
		TMap<FName,int32> Reference;
		for (int32 N=1; N<=8; ++N)
		{
			const FString Id = FString::Printf(TEXT("stanza_%d"),N);
			const FVector* Floor = Floors.Find(FName(*Id));
			if (!Floor || !Floor->Equals(FVector(500+900*((N-1)%4),N<=4 ? -1110 : 1110,0),1.))
			{
				return FString::Printf(TEXT("centro del pavimento errato in %s"),*Id);
			}
			// Dopo l'assestamento della fisica confronta anche gli oggetti liberi.
			// Il numero e la composizione botanica sono specifici di ogni studio.
			const FBox Bounds(*Floor-FVector(440,450,1),*Floor+FVector(440,450,320));
			const FName Number(*FString::Printf(TEXT("SM_NumeroStudio%02d"),N));
			int32 Pots = 0;
			for (const auto& Pose : VoxStudioPlants::Layout[N-1])
			{
				const auto* Locations = Furniture.Find(FName(Pose.Species.Model));
				const FVector At = *Floor + StudioPhotoOffset(N,Pose.Local);
				if (!Locations || !Locations->ContainsByPredicate([&](const FVector& P) { return P.Equals(At,1.); }))
				{
					return FString::Printf(TEXT("%s mancante in %s a %s"),Pose.Species.Model,*Id,*At.ToCompactString());
				}
			}
			for (const auto& Pair : Furniture)
			{
				int32 Count = 0;
				for (const FVector& P : Pair.Value) { if (Bounds.IsInsideOrOn(P)) { ++Count; } }
				if (Pair.Key.ToString().StartsWith(TEXT("SM_NumeroStudio")))
				{
					if (Count != (Pair.Key==Number ? 1 : 0)) { return TEXT("numero errato in ") + Id; }
					continue;
				}
				if (Pair.Key.ToString().StartsWith(TEXT("SM_Pianta"))) { Pots += Count; continue; }
				if (N==1) { Reference.Add(Pair.Key,Count); }
				else if (Count != Reference.FindChecked(Pair.Key))
				{
					return FString::Printf(TEXT("%s in %s, trovati %d, attesi %d come in 01"),
						*Pair.Key.ToString(),*Id,Count,Reference.FindChecked(Pair.Key));
				}
			}
			if (Pots != VoxStudioPlants::PotsPerRoom) { return TEXT("numero di vasi errato in ") + Id; }
			if (!Furniture.Contains(Number)) { return TEXT("numero mancante in ") + Id; }
			for (TActorIterator<APointLight> It(&World); It; ++It)
			{
				if (It->ActorHasTag(TEXT("VoxGenerato")) && Bounds.IsInside(It->GetActorLocation()) &&
					(It->PointLightComponent->IsVisible() || !It->GetComponentsByTag(ULightComponent::StaticClass(),TEXT("VoxHouseLight")).IsEmpty()))
				{
					return TEXT("luce di servizio fuori dal dimmer in ") + Id;
				}
			}
			for (const FMount& Mount : Mounts)
			{
				const FVector At = *Floor + StudioPhotoOffset(N,Mount.Local);
				const double Yaw = N<=4 || Mount.bFacesEast ? Mount.Yaw : 180.-Mount.Yaw;
				int32 Matches = 0;
				for (const FTransform& Pose : Found.FindChecked(Mount.Mesh))
				{
					if (Pose.GetLocation().Equals(At,1.) && FMath::Abs(FMath::FindDeltaAngleDegrees(Pose.Rotator().Yaw,Yaw)) < 1.)
					{
						++Matches;
					}
				}
				if (Matches!=1)
				{
					return FString::Printf(TEXT("%s in %s, trovati %d a %s con angolo %.0f"),
						*Mount.Mesh.ToString(),*Id,Matches,*At.ToCompactString(),Yaw);
				}
			}
		}
		int32 Types = 0, Instances = 0;
		for (const auto& Pair : Reference)
		{
			if (Pair.Value>0) { ++Types; Instances += Pair.Value; }
		}
		UE_LOG(LogVoxShow,Display,TEXT("foto: verificati 8 studi, %d agganci, %d piante, %d modelli comuni in %d istanze per studio, seconda ala a specchio"),
			int32(UE_ARRAY_COUNT(Mounts))*8,VoxStudioPlants::PotsPerRoom,Types,Instances);
		return FString();
	}

	// Partita singola reale. Nessun arredamento o punto luce aggiunto dalla prova.
	void HousePhotoRun(const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
		if (!Player || World->GetNetMode()!=NM_Standalone || !Args.Contains(TEXT("esci")) ||
			FParse::Param(FCommandLine::Get(),TEXT("VoxDemo")) || World->GetMapName()!=TEXT("L_Casa"))
		{
			UE_LOG(LogVoxShow,Display,TEXT("foto: FALLITO, Vox.FotoCasa esci richiede L_Casa in partita singola"));
			return;
		}
		TSharedRef<FPhotoSession> Tour = MakeShared<FPhotoSession>();
		Tour->World = World;
		Tour->Name = TEXT("Partita");
		Tour->Folder = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Foto/Partita")));
		Tour->bQuit = true;
		Tour->GroupSeconds = 1.;
		IFileManager::Get().MakeDirectory(*Tour->Folder,true);
		TMap<FName,FVector> Floors;
		for (TActorIterator<AVoxRoom> It(World); It; ++It)
		{
			const FBox Space = It->GetSpaceBounds();
			Floors.Add(It->RoomId,FVector(Space.GetCenter().X,Space.GetCenter().Y,Space.Min.Z));
		}
		int32 Houses = 0;
		for (TActorIterator<AVoxHouse> It(World); It; ++It)
		{
			if (It->ActorHasTag(TEXT("VoxGenerato")) && It->IsActorTickEnabled()) { ++Houses; }
		}
		const auto* Lighting = World->GetSubsystem<UVoxHouseLighting>();
		if (Houses!=1 || Floors.Num()!=14 || !Lighting || !Floors.Contains(TEXT("cinema")))
		{
			PhotoFinish(Tour,TEXT("FALLITO, casa di gioco incompleta"));
			return;
		}
		const FString LayoutError = CheckPhotoStudios(*World,Floors);
		if (!LayoutError.IsEmpty())
		{
			PhotoFinish(Tour,TEXT("FALLITO, ") + LayoutError);
			return;
		}
		auto Shot = [&](const FString& File, FName Anchor, FVector Eye, FVector Aim, float Fov)
		{
			const FVector* Base = Floors.Find(Anchor);
			if (!Base) { return; }
			auto* Camera = World->SpawnActor<ACameraActor>(*Base+Eye,(Aim-Eye).Rotation());
			if (!Camera) { return; }
			auto* Lens = Camera->GetCameraComponent();
			Lens->SetConstraintAspectRatio(false);
			Lens->SetFieldOfView(Fov);
			Lighting->SetCamera(*Lens);
			Tour->Cameras.Add(Camera);
			Tour->HouseViews.Add(File);
		};
		if (Args.Contains(TEXT("verde")))
		{
			// Le viste d'insieme lasciano fuori campo le piante ai lati del
			// banco e dietro chi entra. Cambia solo la camera, a luci di gioco.
			Tour->Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Foto/Verde"));
			IFileManager::Get().MakeDirectory(*Tour->Folder,true);
			for (int32 N=1; N<=8; ++N)
			{
				const FName Id(*FString::Printf(TEXT("stanza_%d"),N));
				auto View = [&](const TCHAR* Name,FVector Eye,FVector Aim,float Fov)
				{
					Shot(FString::Printf(TEXT("%02d-%s"),N,Name),Id,StudioPhotoOffset(N,Eye),StudioPhotoOffset(N,Aim),Fov);
				};
				View(TEXT("salotto"),{128,76,122},{309,251,91},76);
				View(TEXT("angolo"),{-80,80,132},{-268,276,95},74);
				View(TEXT("vetrata"),{205,26,132},{344,-178,96},76);
				View(TEXT("banco"),{-41,-265,146},{-208,-432,92},79);
				if (VoxStudioPlants::Layout[N-1][4].Local.Y < 0.)
				{
					View(TEXT("rack"),{42,-264,145},{209,-432,92},79);
				}
				if (N==1 || N==5)
				{
					View(TEXT("dalla-regia"),{-68,-385,163},{109,104,144},82);
					View(TEXT("verso-ingresso"),{307,-119,154},{76,238,126},90);
				}
			}
			if (APawn* Pawn = Player->GetPawn()) { Pawn->SetActorHiddenInGame(true); }
			Tour->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Tour](float) { return PhotoStep(Tour); }));
			return;
		}
		const bool bColors = Args.Contains(TEXT("colore"));
		if (Args.Contains(TEXT("luci")) || bColors)
		{
			APawn* Pawn = Player->GetPawn();
			TActorIterator<AVoxHouse> HouseIt(World);
			if (!Pawn || !HouseIt || !Floors.Contains(TEXT("stanza_1")))
			{
				PhotoFinish(Tour,TEXT("FALLITO, nessuna postazione per la prova luci"));
				return;
			}
			if (auto* Local = Cast<AVoxPlayerController>(Player)) { Local->SetMenuOpen(false); }
			const FVector Floor = Floors.FindChecked(TEXT("stanza_1"));
			Pawn->SetActorLocation(Floor+StudioPhotoOffset(1,{-312,72.5,92}),false,nullptr,ETeleportType::TeleportPhysics);
			Pawn->SetActorHiddenInGame(true);
			Tour->Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/(bColors ? TEXT("Foto/ColoreStudio") : TEXT("Foto/LuciStudio")));
			IFileManager::Get().MakeDirectory(*Tour->Folder,true);
			// Tutti gli scatti usano le luci montate e lo stesso comando dell'host.
			TArray<FVoxLightSetting> Sequence;
			auto Studio = [&](const TCHAR* Name,FVector Eye,FVector Aim,float Fov,FVoxLightSetting Scene={})
			{
				Shot(Name,TEXT("stanza_1"),StudioPhotoOffset(1,Eye),StudioPhotoOffset(1,Aim),Fov);
				Sequence.Add(Scene);
			};
			const FVector Eye(-334,210,161), Aim(164,-23,135);
			if (bColors)
			{
				// Apri davvero il pannello con C. Il drag cambia soltanto la luce
				// locale, Applica cambia lo stato e Annulla lascia il valore di prima.
				const FVector2f Ocean(214.f,.99f), Jade(159.f,.96f), Rose(329.f,.935f);
				auto Color = [](FVector2f HS, int32 Level)
				{
					return FVoxLightSetting{2,Level,FVoxLightSetting::EncodeTint(FLinearColor(HS.X,HS.Y,1.f).HSVToLinearRGB())};
				};
				Studio(TEXT("pannello"),{-381,79,148},{-435,72.5,145},79);
				Studio(TEXT("selettore"),Eye,Aim,83);
				Studio(TEXT("oceano"),Eye,Aim,83,Color(Ocean,7));
				Studio(TEXT("giada"),Eye,Aim,83,Color(Jade,3));
				Studio(TEXT("rosa"),Eye,Aim,83,Color(Rose,8));
				Studio(TEXT("personale"),{-385,93,150},{-435,72.5,145},80,Color(Rose,8));
				Studio(TEXT("annulla"),{248,-292,145},{-36,-448,108},81,Color(Rose,8));
				Studio(TEXT("bianco"),Eye,Aim,83,{2,10,0xffffffu});
				Studio(TEXT("ripristino"),Eye,Aim,83,{2,10});
				Studio(TEXT("minimo"),{-385,74,145},{-435,72.5,145},80,{2,1});
				Shot(TEXT("specchio"),TEXT("stanza_5"),StudioPhotoOffset(5,{-358,94,152}),
					StudioPhotoOffset(5,{-435,61,145}),66);
				Sequence.Add(FVoxLightSetting{});
				// Una tinta e una posizione diverse per ogni manopola. Dopo ogni
				// conferma ricontrolliamo anche gli altri sette studi.
				const int32 FirstVisit = Sequence.Num();
				auto VisitColor = [](int32 N) { return FVector2f(float((N-1)*45),.88f); };
				for (int32 N=2; N<=8; ++N)
				{
					Shot(FString::Printf(TEXT("sala-%02d"),N),FName(*FString::Printf(TEXT("stanza_%d"),N)),
						StudioPhotoOffset(N,{-290,36,157}),StudioPhotoOffset(N,{-435,30,153}),63);
					Sequence.Add(Color(VisitColor(N),N));
				}
				if (Tour->Cameras.Num()!=Sequence.Num()) { PhotoFinish(Tour,TEXT("FALLITO, mancano viste colore")); return; }
				Tour->PrepareShot = [House=TWeakObjectPtr<AVoxHouse>(*HouseIt),Sequence=MoveTemp(Sequence),FirstVisit,Floors]
					(APlayerController& Controller,int32 Index,bool bVerify)
				{
					auto* Local = Cast<AVoxPlayerController>(&Controller);
					APawn* Body = Controller.GetPawn();
					if (!Local || !Body || !House.IsValid()) { return false; }
					const int32 Number = Index>=FirstVisit ? 2+Index-FirstVisit : Index==10 ? 5 : 1;
					if (bVerify)
					{
						const auto Actual = House->GetStudioLight(Number-1);
						UE_LOG(LogVoxShow,Display,TEXT("colore: studio %02d %s %d%% %06X, richiesto %d%% %06X"),
							Number,Actual.Name(),Actual.Level*10,Actual.RGB,Sequence[Index].Level*10,Sequence[Index].RGB);
						if (Local->GetLightPicker().IsValid()!=(Index==1)) { return false; }
						for (int32 N=1; N<=8; ++N)
						{
							const int32 Visit = FirstVisit+N-2;
							const FVoxLightSetting Expected = N==1 ? Sequence[FMath::Min(Index,9)]
								: Visit<=Index ? Sequence[Visit] : FVoxLightSetting{};
							if (House->GetStudioLight(N-1).Pack()!=Expected.Pack())
							{
								UE_LOG(LogVoxShow,Display,TEXT("colore: variazione inattesa nello studio %02d"),N);
								return false;
							}
						}
						return true;
					}
					if (Index==10) { return true; }
					const FVector Here = Floors.FindChecked(FName(*FString::Printf(TEXT("stanza_%d"),Number)));
					if (Index>=FirstVisit && !Body->SetActorLocation(Here+StudioPhotoOffset(Number,{-312,72.5,92}),
						false,nullptr,ETeleportType::TeleportPhysics)) { return false; }
					Controller.SetControlRotation((Here+StudioPhotoOffset(Number,{-435,72.5,145})-Body->GetPawnViewLocation()).Rotation());
					if (Index==0 || Index==5) { return true; }
					if (Index==2)
					{
						auto Picker = Local->GetLightPicker();
						if (!Picker) { return false; }
						Picker->Finish(true);
						return true;
					}
					const FKey Key = Index==8 ? EKeys::E : EKeys::C;
					Controller.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
					Controller.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
					return true;
				};
				// Il controller legge C al fotogramma successivo. Usiamo il selettore
				// solo dopo l'elaborazione del tasto, anche negli studi da 02 a 08.
				Tour->SetPicker = [Ocean,Jade,Rose,FirstVisit,VisitColor](APlayerController& Controller,int32 Index)
				{
					if (Index==0 || Index==2 || Index==5 || Index==8 || Index==10) { return true; }
					auto Picker = CastChecked<AVoxPlayerController>(&Controller)->GetLightPicker();
					if (!Picker) { return false; }
					if (Index>=FirstVisit)
					{
						const int32 N = 2+Index-FirstVisit;
						const FVector2f Tint = VisitColor(N);
						Picker->Pick(Tint.X,Tint.Y);
						Picker->SetLevel(N);
						Picker->Finish(true);
						return true;
					}
					const FVector2f HS = Index==1 ? Ocean : Index==3 ? Jade : Index==4 ? Rose : FVector2f::ZeroVector;
					if (Index!=9) { Picker->Pick(HS.X,HS.Y); }
					Picker->SetLevel(Index==1 ? 7 : Index==3 ? 3 : Index==4 ? 8 : Index==7 ? 10 : 1);
					if (Index!=1) { Picker->Finish(Index!=6); }
					return true;
				};
				Tour->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Tour](float) { return PhotoStep(Tour); }));
				return;
			}
			Studio(TEXT("tramonto-50"),Eye,Aim,83);
			Studio(TEXT("pannello"),{-381,79,148},{-435,72.5,145},79);
			Studio(TEXT("parete"),{-232,28,155},{-430,17,159},68);
			Studio(TEXT("salotto"),{25,86,120},{225,270,85},77);
			Studio(TEXT("regia"),{248,-292,145},{-36,-448,108},81);
			Studio(TEXT("lettura-10"),{9,-34,158},{151,-12,130},77,{2,1});
			Studio(TEXT("tramonto-10"),Eye,Aim,83,{2,1});
			Studio(TEXT("tramonto-100"),Eye,Aim,83,{2,10});
			Studio(TEXT("lavanda-50"),Eye,Aim,83,{0,5});
			Studio(TEXT("laguna-50"),Eye,Aim,83,{1,5});
			Studio(TEXT("pannello-laguna"),{-386,65,147},{-435,72.5,145},82,{1,7});
			Studio(TEXT("dalla-regia"),{-84,-400,172},{132,51,149},77);
			if (Tour->Cameras.Num()!=Sequence.Num()) { PhotoFinish(Tour,TEXT("FALLITO, mancano viste dello studio")); return; }
			Tour->PrepareShot = [House=TWeakObjectPtr<AVoxHouse>(*HouseIt),Sequence=MoveTemp(Sequence),Floor]
				(APlayerController& Controller,int32 Index,bool bVerify)
			{
				APawn* Body = Controller.GetPawn();
				if (!Body || !House.IsValid()) { return false; }
				const FVoxLightSetting Target = Sequence[Index];
				if (bVerify)
				{
					const auto Actual = House->GetStudioLight(0);
					UE_LOG(LogVoxShow,Display,TEXT("luci: %s %d%%, richiesto %s %d%%"),
						Actual.Name(),Actual.Level*10,Target.Name(),Target.Level*10);
					return Actual.Pack()==Target.Pack() && House->GetStudioLight(1).Pack()==FVoxLightSetting{}.Pack();
				}
				const FRotator View = (Floor+StudioPhotoOffset(1,{-435,72.5,145})-Body->GetPawnViewLocation()).Rotation();
				Controller.SetControlRotation(View);
				// Prepara gli scatti più lontani. L'ultimo gesto passa sempre dall'input
				// del giocatore e deve risultare alla casa prima di salvare il PNG.
				for (int32 I=0; I<12; ++I)
				{
					const auto Current = House->GetStudioLight(0);
					if (Current.Pack()==Target.Pack()) { return true; }
					const int32 Step = FMath::Sign(Target.Level-Current.Level);
					if ((Step==0 && (Current.Mode+1)%3==Target.Mode) ||
						(Current.Mode==Target.Mode && FMath::Abs(Target.Level-Current.Level)==1))
					{
						const FKey Key = Step==0 ? EKeys::E : Step>0 ?
							(Target.Level==10 ? EKeys::PageUp : EKeys::MouseScrollUp) :
							(Target.Level==1 ? EKeys::MouseScrollDown : EKeys::PageDown);
						Controller.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
						Controller.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
						return true;
					}
					uint32 Out = 0;
					if (!House->AdjustLight(*Body,View,0,Step,Out)) { return false; }
				}
				return false;
			};
			Tour->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Tour](float) { return PhotoStep(Tour); }));
			return;
		}
		Shot(TEXT("foyer"),TEXT("foyer"),{-240,0,162},{685,0,148},87);
		Shot(TEXT("portone"),TEXT("foyer"),{-107,0,157},{-445,0,153},78);
		for (const TCHAR* Id : {TEXT("corridoio_sx"),TEXT("corridoio_dx")})
		{
			Shot(Id,Id,{-1160,12,162},{800,0,138},84);
		}
		for (int32 N=1; N<=8; ++N)
		{
			const FString Id = FString::Printf(TEXT("stanza_%d"),N);
			const auto StudioShot = [&](const FString& File, FVector Eye, FVector Aim, float Fov)
			{
				Shot(File,FName(*Id),StudioPhotoOffset(N,Eye),StudioPhotoOffset(N,Aim),Fov);
			};
			StudioShot(Id,{-197,135,160},{220,-38,141},87);
			if (N==1 || N==5)
			{
				// Oltre il divisorio (Y -230), sopra lo schienale, tra il mixer e il monitor.
				StudioShot(FString::Printf(TEXT("regia_%d"),N),{-35,-253,183},{-19,-447,87},96);
				// Dal tappeto verso i fogli e la capsula, con lo schermo in secondo piano.
				StudioShot(FString::Printf(TEXT("leggio_%d"),N),{8,-14,159},{129,0,127},76);
			}
		}
		Shot(TEXT("ristoro"),TEXT("ristoro"),{-350,0,162},{38,147,114},95);
		Shot(TEXT("proiettore"),TEXT("proiettore"),{-226,130,162},{83,-60,127},89);
		Shot(TEXT("cinema"),TEXT("proiettore"),FVector(4620,0,-288)-VoxAuditorium::PlanBooth,
			FVector(2400,0,-395)-VoxAuditorium::PlanBooth,88);
		if (Tour->Cameras.Num()!=19)
		{
			PhotoFinish(Tour,TEXT("FALLITO, inquadrature della partita incomplete"));
			return;
		}
		if (APawn* Pawn = Player->GetPawn()) { Pawn->SetActorHiddenInGame(true); }
		Tour->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Tour](float) { return PhotoStep(Tour); }));
	}

	FAutoConsoleCommandWithWorldAndArgs HousePhotoCommand(TEXT("Vox.FotoCasa"),
		TEXT("Vox.FotoCasa esci per la casa. Prima di esci aggiungere verde per le piante, luci per le atmosfere o colore per il selettore."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&HousePhotoRun));
#endif

	UObject* FindPhotoModel(const FString& Name)
	{
		for (const TCHAR* Area : { TEXT("Stanze"), TEXT("Personaggi") })
		{
			const FString Path = FString::Printf(TEXT("/Game/VoxShow/Modelli/%s/%s.%s"), Area, *Name, *Name);
			if (UObject* Found = LoadObject<UObject>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet))
			{
				return Found;
			}
		}
		return nullptr;
	}

	void PhotoRun(const TArray<FString>& Args, UWorld* World)
	{
		FString Name;
		FName Place = TEXT("foyer");
		FString AnimationName = TEXT("Fermo");
		float Mouth = 0.f;
		float AnimationTime = 0.3f;
		const bool bQuit = Args.Contains(TEXT("esci"));
		const bool bHouseLight = Args.Contains(TEXT("solocasa"));
		for (const FString& Arg : Args)
		{
			if (Arg.StartsWith(TEXT("luogo=")))
			{
				Place = FName(*Arg.RightChop(6));
			}
			else if (Arg.StartsWith(TEXT("animazione=")))
			{
				AnimationName = Arg.RightChop(11);
			}
			else if (Arg.StartsWith(TEXT("bocca=")))
			{
				Mouth = FMath::Clamp(FCString::Atof(*Arg.RightChop(6)), 0.f, 1.f);
			}
			else if (Arg.StartsWith(TEXT("tempo=")))
			{
				AnimationTime = FMath::Max(0.f, FCString::Atof(*Arg.RightChop(6)));
			}
			else if (Arg != TEXT("esci") && Arg != TEXT("solocasa") && Name.IsEmpty())
			{
				Name = Arg;
			}
		}
		auto Fail = [World, bQuit](const FString& Why)
		{
			UE_LOG(LogVoxShow, Display, TEXT("foto: FALLITO, %s"), *Why);
			if (bQuit)
			{
				UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
			}
		};
		APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
		if (Name.IsEmpty() || !Player)
		{
			Fail(TEXT("uso: Vox.Foto <modello, es. SM_Leggio> [luogo=foyer] [animazione=Fermo|Cammina|Corsa] [tempo=0.3] [bocca=0..1] [solocasa] [esci]"));
			return;
		}
		UObject* Asset = FindPhotoModel(Name);
		if (!Asset)
		{
			Fail(FString::Printf(TEXT("non trovo %s in /Game/VoxShow/Modelli (Tools/modelli.ps1 lo importa)"), *Name));
			return;
		}
		const AVoxRoom* Room = nullptr;
		TArray<FString> Places;
		for (TActorIterator<AVoxRoom> It(World); It; ++It)
		{
			Places.Add(It->RoomId.ToString());
			if (It->RoomId == Place)
			{
				Room = *It;
			}
		}
		if (!Room)
		{
			Fail(FString::Printf(TEXT("nella mappa non c'è il luogo %s (ci sono: %s)"), *Place.ToString(), *FString::Join(Places, TEXT(", "))));
			return;
		}

		// Il pavimento al centro del luogo: un raggio da un metro e mezzo verso il basso (dall'alto prenderebbe il
		// soffitto, che sta sul bordo del luogo).
		const FBox Space = Room->GetSpaceBounds();
		FVector Spot = Space.GetCenter();
		FHitResult Hit;
		FCollisionQueryParams Query(TEXT("VoxFoto"), false);
		if (World->LineTraceSingleByChannel(Hit, FVector(Spot.X, Spot.Y, Space.Min.Z + 150.0), FVector(Spot.X, Spot.Y, Space.Min.Z - 100.0), ECC_Visibility, Query))
		{
			Spot.Z = Hit.ImpactPoint.Z;
		}
		else
		{
			Spot.Z = Space.Min.Z;
		}

		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (Args.Contains(TEXT("gruppo")))
		{
			if (World->GetNetMode() != NM_Standalone || Name != TEXT("SK_Persona") || Place != FName(TEXT("foyer")) || !bQuit)
			{
				Fail(TEXT("il gruppo è una prova locale di SK_Persona nel foyer con uscita automatica"));
				return;
			}
			// Il proprietario è l'ottavo giocatore. La foto usa sette copie animate, senza connessioni simulate.
			// Il banco e il tavolino fiancheggiano il gruppo. La lente guarda verso il portone.
			const FVector Eye = Spot + FVector(182, 0, 158);
			TSharedRef<FPhotoSession> Group = MakeShared<FPhotoSession>();
			Group->World = World;
			Group->Name = TEXT("Gruppo");
			Group->Folder = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto/Gruppo")));
			IFileManager::Get().MakeDirectory(*Group->Folder, true);
			Group->bQuit = Group->bGroup = true;
			int32 Seconds = 3;
			if (FParse::Value(FCommandLine::Get(),TEXT("VoxGroupSeconds="),Seconds))
			{
				Group->GroupSeconds = FMath::Clamp(Seconds,3,150);
			}
			for (int32 Index = 0; Index < 7; ++Index)
			{
				const float Angle = FMath::DegreesToRadians(float(Index - 3) * 11.f);
				const FVector Facing(FMath::Cos(Angle), FMath::Sin(Angle), 0.);
				const FVector Location = Eye - Facing * 404. - FVector(0, 0, 68);
				AVoxCharacter* Other = World->SpawnActor<AVoxCharacter>(Location, Facing.Rotation(), Params);
				if (!Other || !Other->GetMesh()->GetSkeletalMeshAsset() || !Other->GetMesh()->GetAnimInstance())
				{
					Fail(TEXT("personaggio incompleto nella foto di gruppo"));
					return;
				}
				// Posa sul posto. L'animazione legge la velocità come in partita.
				Other->GetCharacterMovement()->SetComponentTickEnabled(false);
				Other->GetCharacterMovement()->Velocity = Facing * (Index % 3 == 0 ? 0. : Index % 3 == 1 ? 155. : 350.);
				Other->SetNameLabel(FText::FromString(FString::Printf(TEXT("Voce %d"), Index + 1)));
			}
			if (APawn* Pawn = Player->GetPawn())
			{
				Pawn->SetActorHiddenInGame(true);
			}
			ACameraActor* Camera = World->SpawnActor<ACameraActor>(Eye, FRotator(-7, 180, 0), Params);
			Camera->GetCameraComponent()->SetFieldOfView(82.f);
			Camera->GetCameraComponent()->SetConstraintAspectRatio(false);
			FPostProcessSettings& Settings = Camera->GetCameraComponent()->PostProcessSettings;
			Settings.bOverride_MotionBlurAmount = true;
			Settings.MotionBlurAmount = 0.f;
			Settings.bOverride_AutoExposureBias = true;
			Settings.AutoExposureBias = -.35f;
			// Senza flash la foto deve avere la stessa esposizione del giocatore.
			if (bHouseLight)
			{
				if (const auto* Lighting = World->GetSubsystem<UVoxHouseLighting>())
				{
					Lighting->SetCamera(*Camera->GetCameraComponent());
				}
			}
			if (!bHouseLight)
			{
				APointLight* Fill = World->SpawnActor<APointLight>(Eye, FRotator::ZeroRotator, Params);
				UPointLightComponent* Bulb = Fill->PointLightComponent;
				Bulb->SetMobility(EComponentMobility::Movable);
				Bulb->SetIntensityUnits(ELightUnits::Lumens);
				Bulb->SetIntensity(PhotoFillLumens);
				Bulb->SetAttenuationRadius(1200.f);
				Bulb->SetCastShadows(false);
				Group->Fill = Fill;
			}
			Group->Cameras.Add(Camera);
			Group->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Group](float) { return PhotoStep(Group); }));
			return;
		}
		AActor* Model = nullptr;
		if (UStaticMesh* Static = Cast<UStaticMesh>(Asset))
		{
			AStaticMeshActor* Actor = World->SpawnActor<AStaticMeshActor>(Spot, FRotator::ZeroRotator, Params);
			Actor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
			Actor->GetStaticMeshComponent()->SetStaticMesh(Static);
			Model = Actor;
		}
		else if (USkeletalMesh* Skeletal = Cast<USkeletalMesh>(Asset))
		{
			AVoxPuppet* Puppet = World->SpawnActorDeferred<AVoxPuppet>(AVoxPuppet::StaticClass(), FTransform(Spot), nullptr, nullptr,
				ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
			Puppet->Model = Skeletal;
			const FString AnimationPath = FString::Printf(TEXT("/Game/VoxShow/Modelli/Personaggi/Animazioni/%s/%s_%s.%s_%s"),
				*Name, *Name, *AnimationName, *Name, *AnimationName);
			Puppet->Animation = LoadObject<UAnimationAsset>(nullptr, *AnimationPath, nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!Puppet->Animation && AnimationName != TEXT("Fermo"))
			{
				UE_LOG(LogVoxShow, Warning, TEXT("foto: non trovo %s, resta nella posa di riposo"), *AnimationPath);
			}
			Puppet->FinishSpawning(FTransform(Spot));
			Puppet->FreezeAt(AnimationTime);
			Puppet->GetMouth()->Hold(Mouth);
			Model = Puppet;
		}
		else
		{
			Fail(FString::Printf(TEXT("%s non è un modello (%s)"), *Name, *Asset->GetClass()->GetName()));
			return;
		}

		// Niente giocatore nelle foto.
		if (APawn* Pawn = Player->GetPawn())
		{
			Pawn->SetActorHiddenInGame(true);
		}
		FVector Origin, Extent;
		Model->GetActorBounds(false, Origin, Extent);
		const float Radius = FMath::Max(Extent.Size(), 20.f) * 1.05f;
		// Abbastanza lontano da vedere tutto il modello, in alto e in largo, ma dentro il luogo; se non basta, un
		// obiettivo più largo.
		FVector2D Screen(16.f, 9.f);
		if (World->GetGameViewport())
		{
			World->GetGameViewport()->GetViewportSize(Screen);
		}
		const float Aspect = Screen.Y > 0.f ? Screen.X / Screen.Y : 16.f / 9.f;
		auto NarrowHalf = [Aspect](float Fov)
		{
			// Il mezzo angolo più stretto tra orizzontale e verticale.
			const float Horizontal = FMath::DegreesToRadians(Fov / 2.f);
			return FMath::Min(Horizontal, FMath::Atan(FMath::Tan(Horizontal) / Aspect));
		};
		const float MaxDistance = FMath::Max(FMath::Min(Space.GetExtent().X, Space.GetExtent().Y) - 20.f, Radius + 30.f);
		float Fov = PhotoFov;
		float Distance = Radius / FMath::Sin(NarrowHalf(Fov));
		if (Distance > MaxDistance)
		{
			Distance = MaxDistance;
			const float VerticalHalf = FMath::Asin(FMath::Min(Radius / Distance, 0.99f));
			Fov = FMath::Min(PhotoMaxFov, 2.f * FMath::RadiansToDegrees(FMath::Atan(FMath::Tan(VerticalHalf) * FMath::Max(Aspect, 1.f))));
		}
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto"), Name));
		IFileManager::Get().MakeDirectory(*Folder, true);

		TSharedRef<FPhotoSession> Session = MakeShared<FPhotoSession>();
		Session->World = World;
		Session->Model = Model;
		Session->Folder = Folder;
		Session->Name = Name;
		Session->bQuit = bQuit;
		for (const FPhotoView& View : PhotoViews)
		{
			const float Angle = FMath::DegreesToRadians(View.Degrees);
			const FVector Eye = Origin + FVector(FMath::Sin(Angle), FMath::Cos(Angle), 0.f) * Distance + FVector(0.f, 0.f, Radius * 0.3f);
			ACameraActor* Camera = World->SpawnActor<ACameraActor>(Eye, (Origin - Eye).Rotation(), Params);
			UCameraComponent* Lens = Camera->GetCameraComponent();
			Lens->SetFieldOfView(Fov);
			Lens->SetConstraintAspectRatio(false);
			// L'esposizione si ferma in fretta: le tre foto non devono aspettare l'occhio che si abitua.
			Lens->PostProcessSettings.bOverride_AutoExposureSpeedUp = true;
			Lens->PostProcessSettings.AutoExposureSpeedUp = 20.f;
			Lens->PostProcessSettings.bOverride_AutoExposureSpeedDown = true;
			Lens->PostProcessSettings.AutoExposureSpeedDown = 20.f;
			Session->Cameras.Add(Camera);
		}
		if (!bHouseLight)
		{
			APointLight* Fill = World->SpawnActor<APointLight>(Session->Cameras[0]->GetActorLocation(), FRotator::ZeroRotator, Params);
			UPointLightComponent* Bulb = Fill->PointLightComponent;
			Bulb->SetMobility(EComponentMobility::Movable);
			Bulb->SetIntensityUnits(ELightUnits::Lumens);
			Bulb->SetIntensity(PhotoFillLumens);
			Bulb->SetAttenuationRadius(Distance * 4.f);
			Bulb->SetCastShadows(false);
			Session->Fill = Fill;
		}
		UE_LOG(LogVoxShow, Display, TEXT("foto: %s nel luogo %s a %s, macchina a %.0f cm con obiettivo di %.0f gradi, raggio %.0f cm%s"), *Name,
			*Place.ToString(), *Spot.ToCompactString(), Distance, Fov, Radius, bHouseLight ? TEXT(", solo luce della casa") : TEXT(""));
		Session->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Session](float) { return PhotoStep(Session); }));
	}

	FAutoConsoleCommandWithWorldAndArgs PhotoCommand(TEXT("Vox.Foto"),
		TEXT("Mette un modello di Astra in un luogo della casa e lo fotografa da tre punti in Saved/Foto/<nome>/: ")
		TEXT("Vox.Foto <nome> [luogo=foyer] [animazione=Fermo|Cammina|Corsa] [tempo=0.3] [bocca=0..1] [solocasa: senza la luce sulla macchina] [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&PhotoRun));

	// Vox.Scatto: una foto di quello che si vede, dopo qualche secondo di gioco (il livello di prova del personaggio,
	// che cammina e parla da sé). In Saved/Foto/<mappa>/scatto.png. Dice anche quanto si sono aperte le bocche dei
	// personaggi nell'attesa: con l'audio acceso, è la prova che la bocca segue il volume della voce.
	void SnapshotRun(const TArray<FString>& Args, UWorld* World)
	{
		const double Wait = Args.Num() > 0 && Args[0].IsNumeric() ? FMath::Max(0.0, FCString::Atod(*Args[0])) : 4.0;
		const bool bQuit = Args.Contains(TEXT("esci"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto"), World->GetMapName()));
		IFileManager::Get().MakeDirectory(*Folder, true);
		const FString File = FPaths::Combine(Folder, TEXT("scatto.png"));
		IFileManager::Get().Delete(*File, false, true, true);
		const double Start = FPlatformTime::Seconds();
		TWeakObjectPtr<UWorld> WeakWorld = World;
		TSharedRef<bool> bRequested = MakeShared<bool>(false);
		// Il conto dei secondi riparte quando gli shader hanno finito.
		TSharedRef<double> Since = MakeShared<double>(Start);
		TSharedRef<bool> bTold = MakeShared<bool>(false);
		TSharedRef<int32> Puppets = MakeShared<int32>(0);
		TSharedRef<float> Widest = MakeShared<float>(0.f);
		TSharedRef<int32> OpenTicks = MakeShared<int32>(0);
		TSharedRef<int32> Ticks = MakeShared<int32>(0);
		TSharedRef<int32> Playing = MakeShared<int32>(0);
		TSharedRef<float> Loudest = MakeShared<float>(-1.f);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([=](float)
		{
			const double Now = FPlatformTime::Seconds();
			auto End = [&](const FString& Line)
			{
				UE_LOG(LogVoxShow, Display, TEXT("foto: %s"), *Line);
				if (bQuit && WeakWorld.IsValid())
				{
					UKismetSystemLibrary::QuitGame(WeakWorld.Get(), nullptr, EQuitPreference::Quit, false);
				}
				return false;
			};
			if (!*bRequested && WeakWorld.IsValid())
			{
				// La bocca più aperta in questo istante, tra tutti i personaggi.
				int32 Count = 0;
				int32 Voices = 0;
				float Opening = 0.f;
				for (TActorIterator<AVoxPuppet> It(WeakWorld.Get()); It; ++It)
				{
					++Count;
					Opening = FMath::Max(Opening, It->GetMouth()->GetOpening());
					Voices += It->GetVoice() && It->GetVoice()->IsPlaying() ? 1 : 0;
					if (It->GetMouth()->GetLevelAge() >= 0.0)
					{
						*Loudest = FMath::Max(*Loudest, It->GetMouth()->GetLevel());
					}
				}
				*Playing = FMath::Max(*Playing, Voices);
				*Puppets = Count;
				*Widest = FMath::Max(*Widest, Opening);
				*OpenTicks += Opening > 0.2f ? 1 : 0;
				++*Ticks;
			}
			if (!*bRequested)
			{
				if (!WaitForShaders(Now, Start, *Since, *bTold) && Now - *Since >= Wait)
				{
					FScreenshotRequest::RequestScreenshot(File, false, false);
					*bRequested = true;
					*Since = Now;
				}
				return true;
			}
			if (IFileManager::Get().FileSize(*File) > 0)
			{
				const FString Heard = *Loudest < 0.f ? FString(TEXT("nessun campione della voce"))
					: FString::Printf(TEXT("livello sorgente fino a %.2f"), *Loudest);
				const FString Mouths = *Puppets == 0 ? FString()
					: FString::Printf(TEXT("; bocca aperta fino a %.2f, aperta per il %d%% del tempo; voci in onda %d su %d, %s"),
						*Widest, *Ticks > 0 ? *OpenTicks * 100 / *Ticks : 0, *Playing, *Puppets, *Heard);
				return End(FString::Printf(TEXT("FATTO, 1 foto in %s%s"), *File, *Mouths));
			}
			return Now - *Since > PhotoFileWait ? End(TEXT("FALLITO, la foto non arriva")) : true;
		}));
	}

	FAutoConsoleCommandWithWorldAndArgs SnapshotCommand(TEXT("Vox.Scatto"),
		TEXT("Una foto di quello che si vede dopo qualche secondo, in Saved/Foto/<mappa>/scatto.png: Vox.Scatto [secondi=4] [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&SnapshotRun));
}
