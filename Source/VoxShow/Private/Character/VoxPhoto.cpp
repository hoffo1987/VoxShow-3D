// Vox.Foto: mette un modello di Astra in un luogo della casa e lo fotografa da tre punti fissi (davanti, di tre quarti,
// di lato), per vedere misure, materiali e luce dove starà davvero (compito 007). Le foto vanno in
// Saved/Foto/<nome>/; Tools/foto.ps1 lancia il gioco con questo comando e dice dove sono.

#include "Animation/AnimationAsset.h"
#include "AssetCompilingManager.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Character/VoxMouth.h"
#include "Character/VoxPuppet.h"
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
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/Paths.h"
#include "ShaderCompiler.h"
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
		TWeakObjectPtr<APointLight> Fill;
		FString Folder;
		FString Name;
		bool bQuit = false;
		int32 View = 0;
		double Start = FPlatformTime::Seconds();
		double Since = 0.0;
		bool bRequested = false;
		bool bToldShaders = false;
		FTSTicker::FDelegateHandle Ticker;
	};

	void PhotoFinish(const TSharedRef<FPhotoSession>& Session, const FString& Line)
	{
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
		const FString File = FPaths::Combine(Session->Folder, FString(PhotoViews[Session->View].Name) + TEXT(".png"));
		if (Session->Since == 0.0)
		{
			Player->SetViewTarget(Camera);
			if (APointLight* Fill = Session->Fill.Get())
			{
				Fill->SetActorLocation(Camera->GetActorLocation());
			}
			Session->Since = Now;
			return true;
		}
		if (!Session->bRequested)
		{
			if (WaitForShaders(Now, Session->Start, Session->Since, Session->bToldShaders) || Now - Session->Since < PhotoSettle)
			{
				return true;
			}
			IFileManager::Get().Delete(*File, false, true, true);
			FScreenshotRequest::RequestScreenshot(File, false, false);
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
				const FString Heard = *Loudest < 0.f ? FString(TEXT("dall'audio non è arrivato nessun volume"))
					: FString::Printf(TEXT("volume dall'audio fino a %.2f"), *Loudest);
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
