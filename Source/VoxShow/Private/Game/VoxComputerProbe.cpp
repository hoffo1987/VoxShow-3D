// Vox.ProvaComputer: il computer della stanza in rete (compito 026), con Tools/rete.ps1 -SoloComputer. Un host e un
// ospite sullo stesso PC, con una cartella di pack in più (-VoxPacks=<cartella>) dove l'host scrive un pack di prova,
// «Prova computer». Ogni scelta passa dallo schermo: il puntatore va sul pulsante e clicca (AVoxComputer::Click).
// - L'host porta sé nella stanza 1 e l'ospite nella stanza 2, davanti ai computer. Dal suo computer sceglie la scena,
//   aspetta che l'ospite prenda Uno, apre Due e lo dà a sé, sceglie 5 minuti e dà il via.
// - L'ospite, dal computer della sua stanza, prende Uno e aspetta il via con il timer.
// Vox.ProvaComputer foto [esci]: da soli, le foto del computer (Tools/foto.ps1 -Computer), in Saved\Foto\Computer.
// Le righe del registro cominciano con «computer-prova:».

#include "AssetCompilingManager.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Packs/VoxPackSubsystem.h"
#include "Packs/VoxVideo.h"
#include "Scene/VoxComputer.h"
#include "ShaderCompiler.h"
#include "Take/VoxTake.h"
#include "UnrealClient.h"
#include "VoxShow.h"

namespace VoxComputerProbe
{
	const TCHAR* const PackTitle = TEXT("Prova computer");
	const TCHAR* const HostCharacter = TEXT("Due");
	const TCHAR* const GuestCharacter = TEXT("Uno");
	const FName HostRoom(TEXT("stanza_1"));
	const FName GuestRoom(TEXT("stanza_2"));
	constexpr int32 TimerMinutes = 5;
	constexpr int32 PhotoMinutes = 10;
	constexpr int32 VideoSeconds = 12;
	constexpr double StepTimeout = 120.0;
	/**
	 * I passi che aspettano la scena sul PC dell'ospite (l'ospite al passo 1, l'host al 4). Con la scheda video, appena
	 * caricata la casa, l'host può metterci due minuti a prepararla: il suono si estrae sui thread di Unreal, occupati
	 * a preparare la grafica.
	 */
	constexpr double SceneTimeout = 360.0;
	constexpr double PhotoTimeout = 400.0;
	/** Dopo ogni spostamento: la vista arriva sullo schermo, la luce si assesta. */
	constexpr double Settle = 2.0;
	/** Davanti al computer, un passo indietro e di lato: davanti alla scrivania c'è la sedia. */
	constexpr float StandBack = 110.f;
	constexpr float StandSide = 60.f;

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("computer-prova: %s"), *Text);
	}

	UWorld* GameWorld()
	{
		if (!GEngine)
		{
			return nullptr;
		}
		for (const FWorldContext& Context : GEngine->GetWorldContexts())
		{
			if ((Context.WorldType == EWorldType::Game || Context.WorldType == EWorldType::PIE) && Context.World())
			{
				return Context.World();
			}
		}
		return nullptr;
	}

	/** Un suono breve, sempre uguale per lo stesso seme (come nella prova della serata). */
	TArray<uint8> MakeWav(double Seconds, uint32 Seed)
	{
		TArray<float> Pcm;
		Pcm.SetNumUninitialized(static_cast<int32>(Seconds * FVoxTake::Rate));
		for (int32 I = 0; I < Pcm.Num(); ++I)
		{
			Seed = Seed * 1103515245u + 12345u;
			Pcm[I] = 0.2f * FMath::Sin(2.f * PI * (200.f + 20.f * (Seed % 7)) * I / FVoxTake::Rate);
		}
		return FVoxTake::EncodeWav(Pcm);
	}

	/**
	 * Il pack, nel formato di The Choicer Voicer: quattro battute, Uno e Due a turno, con un video vero di 12 s fatto da
	 * ffmpeg (come la prova della stanza). Con la scheda video l'ospite lo vuole convertito: un video finto non si
	 * convertirebbe mai, e l'ospite non avrebbe mai la scena. Vuoto se va bene, altrimenti il perché.
	 */
	FString WritePack(const FString& Root)
	{
		const FString Dir = FPaths::Combine(Root, TEXT("prova-computer"));
		if (IFileManager::Get().FileExists(*FPaths::Combine(Dir, TEXT("_pack_info.ini"))))
		{
			return FString();
		}
		const FString Ffmpeg = FVoxVideo::FindFfmpeg();
		if (Ffmpeg.IsEmpty())
		{
			return TEXT("ffmpeg non c'è");
		}
		IFileManager::Get().MakeDirectory(*Dir, true);
		const FString Part = FPaths::Combine(Dir, TEXT("video.part.ogv"));
		const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, FString::Printf(
			TEXT("-y -hide_banner -nostdin -f lavfi -i testsrc=size=320x180:rate=24:duration=%d -f lavfi -i sine=frequency=330:duration=%d ")
			TEXT("-c:v libtheora -q:v 5 -c:a libvorbis -q:a 2 -threads 1 %s"), VideoSeconds, VideoSeconds, *FVoxVideo::QuotePath(Part)), 120.0);
		if (!Error.IsEmpty() || !IFileManager::Get().Move(*FPaths::Combine(Dir, TEXT("dub_video.ogv")), *Part))
		{
			return FString::Printf(TEXT("il video non si fa: %s"), Error.IsEmpty() ? TEXT("non si sposta") : *Error);
		}
		bool bOk = true;
		const TCHAR* Who[] = { GuestCharacter, HostCharacter, GuestCharacter, HostCharacter };
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FString Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			bOk &= FFileHelper::SaveArrayToFile(MakeWav(0.5, Index + 1), *FPaths::Combine(Dir, Id + TEXT(".wav")));
			bOk &= FFileHelper::SaveStringToFile(FString::Printf(
				TEXT("[data]\n\ncaption=\"[%s] Battuta %d della prova del computer\"\ndub_timestamps=[%d.0]\ndub_characters=PackedStringArray(\"%s\")\n"),
				Who[Index], Index + 1, 1 + 2 * Index, Who[Index]), *FPaths::Combine(Dir, Id + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		bOk &= FFileHelper::SaveStringToFile(FString::Printf(TEXT("[data]\n\ntitle=\"%s\"\nauthors=PackedStringArray(\"Prova\")\nsubtitle=\"Pack sintetico\"\n"), PackTitle),
			*FPaths::Combine(Dir, TEXT("_pack_info.ini")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		return bOk ? FString() : FString::Printf(TEXT("non riesco a scrivere in %s"), *Dir);
	}

	/** Porta un corpo davanti al computer, con lo sguardo sullo schermo. Lo fa l'host anche per l'ospite. */
	void StandAt(APawn& Body, const AVoxComputer& Computer)
	{
		const FVector Center = Computer.GetScreenCenter();
		const FVector Normal = Computer.GetScreenNormal().GetSafeNormal2D();
		const FVector Side = FVector::CrossProduct(FVector::UpVector, Normal).GetSafeNormal();
		FVector Feet = Center + Normal * StandBack + Side * StandSide;
		FHitResult Floor;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(VoxComputerProbe), false, &Body);
		Feet.Z = Body.GetWorld()->LineTraceSingleByChannel(Floor, Feet, Feet - FVector(0.f, 0.f, 400.f), ECC_Visibility, Params)
			? Floor.ImpactPoint.Z : Center.Z - 106.f;
		const FVector Where = Feet + FVector(0.f, 0.f, Body.GetSimpleCollisionHalfHeight() + 2.f);
		Body.TeleportTo(Where, FRotator(0.f, (Center - Where).Rotation().Yaw, 0.f));
	}

	void LookAt(APlayerController& Controller, const AVoxComputer& Computer)
	{
		if (const APawn* Body = Controller.GetPawn())
		{
			Controller.SetControlRotation((Computer.GetScreenCenter() - Body->GetPawnViewLocation()).Rotation());
		}
	}

	class FProbe
	{
	public:
		bool bHost = false;
		bool bQuit = false;
		bool bPhotos = false;

		/** Falso quando ha finito. */
		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			const bool bInside = World && World->HasBegunPlay() && World->GetNetMode() == (bHost ? NM_ListenServer : NM_Client)
				&& (bHost || (World->GetNetDriver() && World->GetNetDriver()->ServerConnection));
			AVoxPlayerController* Me = World ? Cast<AVoxPlayerController>(World->GetFirstPlayerController()) : nullptr;
			if (!Client || !Packs || !View || !bInside || !Me || !Me->GetPawn() || Client->GetMyKey().IsEmpty() || Packs->IsScanning())
			{
				return Now - Start < 120.0 || End(TEXT("FALLITO (la serata non comincia)"));
			}
			const bool bWaitsScene = bHost ? Step == 4 : Step == 1;
			if (Now - StepStart > (bPhotos ? PhotoTimeout : bWaitsScene ? SceneTimeout : StepTimeout))
			{
				return End(FString::Printf(TEXT("FALLITO (fermo al passo %d)"), Step));
			}
			const FString MyKey = Client->GetMyKey();
			AVoxComputer* Mine = AVoxComputer::FindInRoom(*World, bHost ? HostRoom : GuestRoom);
			if (Step == 0)
			{
				const FVoxDubPack* Pack = Packs->GetPacks().FindByPredicate([](const FVoxDubPack& P) { return P.Title == PackTitle; });
				if (!Pack)
				{
					return End(TEXT("FALLITO (il pack di prova non si legge: manca -VoxPacks?)"));
				}
				if (!Mine)
				{
					// I computer si mettono con le postazioni, appena la casa è arredata.
					return Now - StepStart < 30.0 || End(TEXT("FALLITO (la stanza non ha il computer)"));
				}
				PackKey = Pack->Key;
				Report(FString::Printf(TEXT("%s: il computer della stanza %s c'è"), bHost ? TEXT("host") : TEXT("ospite"), *Mine->GetRoomId().ToString()));
				return Next(Now);
			}
			return bHost ? HostTick(*World, *View, *Me, *Mine, MyKey, Now) : GuestTick(*View, *Me, *Mine, MyKey, Now);
		}

	private:
		bool HostTick(UWorld& World, const FVoxEveningView& View, AVoxPlayerController& Me, AVoxComputer& Mine,
			const FString& MyKey, double Now)
		{
			const FVoxEveningPlayer* Other = View.Players.FindByPredicate([&MyKey](const FVoxEveningPlayer& P) { return P.Key != MyKey && P.bHere; });
			switch (Step)
			{
			case 1:
			{
				if (!bPhotos && !Other)
				{
					// Il tempo del passo parte quando l'ospite c'è: con la scheda video ci mette più di un minuto a caricare.
					StepStart = Now;
					return true;
				}
				const FVoxEveningPlayer* Self = View.FindPlayer(MyKey);
				const bool bPlaced = Self && Self->Room == HostRoom.ToString() && (!Other || Other->Room == GuestRoom.ToString());
				// Di nuovo ogni tanto: il corpo dell'ospite può arrivare dopo di lui.
				if (!bPlaced && (!bMoved || Now - MovedAt > 3.0))
				{
					Me.SetMenuOpen(false);
					StandAt(*Me.GetPawn(), Mine);
					LookAt(Me, Mine);
					if (!bPhotos)
					{
						AVoxComputer* Theirs = AVoxComputer::FindInRoom(World, GuestRoom);
						for (FConstPlayerControllerIterator It = World.GetPlayerControllerIterator(); It; ++It)
						{
							APlayerController* Controller = It->Get();
							if (Controller && !Controller->IsLocalController() && Controller->GetPawn() && Theirs)
							{
								StandAt(*Controller->GetPawn(), *Theirs);
							}
						}
					}
					bMoved = true;
					MovedAt = Now;
					return true;
				}
				if (!bPlaced)
				{
					return true;
				}
				Report(TEXT("host: le stanze sono prese"));
				return Next(Now);
			}
			case 2:
				if (bPhotos && !Shot(TEXT("1-lontano"), Now))
				{
					return true;
				}
				return Begin(Me, Mine, Now) || End(TEXT("FALLITO (l'host non usa il computer)"));
			case 3:
				if (Now - StepStart < Settle || !Press(Mine, TEXT("scena:") + PackKey) || View.Scene.Title != PackTitle)
				{
					return true;
				}
				Report(TEXT("host: scena scelta dal computer"));
				return Next(Now);
			case 4:
				if (bPhotos)
				{
					// Da solo l'host vede direttamente «Prendo», come nel 2D.
					if (!Mine.GetPage().FindButton(FString(TEXT("prendo:")) + HostCharacter) || !Shot(TEXT("2-cast"), Now))
					{
						return true;
					}
					return Next(Now);
				}
				if (!Other || View.ClaimOf(GuestCharacter) != Other->Key)
				{
					return true;
				}
				if (!Press(Mine, FString(TEXT("personaggio:")) + HostCharacter) || !Mine.GetPage().FindButton(FString::Printf(TEXT("dai:%s:%s"), HostCharacter, *MyKey)))
				{
					return true;
				}
				return Next(Now);
			case 5:
				if (!Press(Mine, bPhotos ? FString(TEXT("prendo:")) + HostCharacter : FString::Printf(TEXT("dai:%s:%s"), HostCharacter, *MyKey))
					|| View.ClaimOf(HostCharacter) != MyKey)
				{
					return true;
				}
				Report(FString::Printf(TEXT("host: ha preso %s dal computer"), HostCharacter));
				return Next(Now);
			case 6:
			{
				const int32 Minutes = bPhotos ? PhotoMinutes : TimerMinutes;
				const FVoxComputerButton* Go = Mine.GetPage().FindButton(TEXT("via"));
				if (!Press(Mine, FString::Printf(TEXT("timer:%d"), Minutes)) || !Go || Go->N != Minutes || !Go->bEnabled)
				{
					return true;
				}
				if (bPhotos && !Shot(TEXT("3-pronti"), Now))
				{
					return true;
				}
				return Next(Now);
			}
			case 7:
			{
				if (!Press(Mine, TEXT("via")) || View.Phase != EVoxEveningPhase::Doppiaggio)
				{
					return true;
				}
				const AGameStateBase* State = World.GetGameState();
				const int32 Left = State ? View.Timer.SecondsLeft(State->GetServerWorldTimeSeconds()) : -1;
				Report(FString::Printf(TEXT("host: via dal computer, timer di %d s"), Left));
				return Next(Now);
			}
			case 8:
				if (bPhotos && (Now - StepStart < Settle || !Shot(TEXT("4-doppiaggio"), Now)))
				{
					return true;
				}
				Me.LeaveComputer();
				if (bPhotos)
				{
					UE_LOG(LogVoxShow, Display, TEXT("foto: FATTO, 4 foto in %s"), *Folder());
				}
				return End(TEXT("FATTO"));
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		bool GuestTick(const FVoxEveningView& View, AVoxPlayerController& Me, AVoxComputer& Mine,
			const FString& MyKey, double Now)
		{
			const FVoxEveningPlayer* Self = View.FindPlayer(MyKey);
			switch (Step)
			{
			case 1:
				if (!Self || Self->Room != GuestRoom.ToString() || !View.Scene.IsSet() || !Self->bHasScene)
				{
					return true;
				}
				Report(TEXT("ospite: sono nella stanza 2 e ho la scena"));
				Me.SetMenuOpen(false);
				LookAt(Me, Mine);
				return Next(Now);
			case 2:
				return Begin(Me, Mine, Now) || End(TEXT("FALLITO (l'ospite non usa il computer)"));
			case 3:
				if (Now - StepStart < Settle || !Press(Mine, FString(TEXT("prendo:")) + GuestCharacter) || View.ClaimOf(GuestCharacter) != MyKey)
				{
					return true;
				}
				Report(FString::Printf(TEXT("ospite: ha preso %s dal computer"), GuestCharacter));
				return Next(Now);
			case 4:
			{
				const FVoxComputerPage& Page = Mine.GetPage();
				if (View.Phase != EVoxEveningPhase::Doppiaggio || Page.Timer.EndSeconds != View.Timer.EndSeconds)
				{
					return true;
				}
				const AGameStateBase* State = Me.GetWorld()->GetGameState();
				const int32 Left = State ? Page.Timer.SecondsLeft(State->GetServerWorldTimeSeconds()) : -1;
				Report(FString::Printf(TEXT("ospite: il doppiaggio parte, il computer conta %s (timer di %d s)"), *Page.Phase, Left));
				Me.LeaveComputer();
				return End(TEXT("FATTO"));
			}
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		bool Begin(AVoxPlayerController& Me, AVoxComputer& Mine, double Now)
		{
			const FString Why = Mine.Begin(Me);
			if (!Why.IsEmpty())
			{
				Report(FString::Printf(TEXT("%s: il computer dice «%s»"), bHost ? TEXT("host") : TEXT("ospite"), *Why));
				return false;
			}
			Report(FString::Printf(TEXT("%s: uso il computer"), bHost ? TEXT("host") : TEXT("ospite")));
			return Next(Now);
		}

		/**
		 * Clicca il pulsante passando dallo schermo; vero quando il clic è finito. Se dopo 5 s il passo non è andato avanti
		 * riclicca, e lo dice: la rete ritarda, ma un clic perso è un errore da vedere nel registro.
		 */
		bool Press(AVoxComputer& Computer, const FString& Id)
		{
			const double Now = FPlatformTime::Seconds();
			if (PressedId == Id && !Computer.IsClicking() && Now - PressedAt > 5.0)
			{
				Report(FString::Printf(TEXT("%s: riclicco %s"), bHost ? TEXT("host") : TEXT("ospite"), *Id));
				PressedId.Reset();
			}
			if (PressedId != Id)
			{
				if (!Computer.Click(Id))
				{
					return false;
				}
				PressedId = Id;
				PressedAt = Now;
				return false;
			}
			return !Computer.IsClicking();
		}

		static FString Folder()
		{
			return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto"), TEXT("Computer"));
		}

		/** Una foto con i messaggi a schermo; vero quando il file c'è. */
		bool Shot(const TCHAR* Name, double Now)
		{
			const FString File = FPaths::Combine(Folder(), FString(Name) + TEXT(".png"));
			if (Shooting != File)
			{
				const bool bBusy = (GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0)
					|| FAssetCompilingManager::Get().GetNumRemainingAssets() > 0;
				if (bBusy || Now - StepStart < Settle)
				{
					return false;
				}
				IFileManager::Get().MakeDirectory(*Folder(), true);
				IFileManager::Get().Delete(*File, false, true, true);
				FScreenshotRequest::RequestScreenshot(File, true, false);
				Shooting = File;
				return false;
			}
			if (IFileManager::Get().FileSize(*File) <= 0)
			{
				return false;
			}
			UE_LOG(LogVoxShow, Display, TEXT("foto: computer %s"), Name);
			return true;
		}

		bool Next(double Now)
		{
			++Step;
			StepStart = Now;
			PressedId.Reset();
			bMoved = false;
			return true;
		}

		bool End(const FString& Verdict)
		{
			Report(Verdict);
			if (bPhotos && !Verdict.StartsWith(TEXT("FATTO")))
			{
				UE_LOG(LogVoxShow, Display, TEXT("foto: %s"), *Verdict);
			}
			if (bQuit)
			{
				if (UWorld* World = GameWorld())
				{
					UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
				}
			}
			return false;
		}

	public:
		double Start = FPlatformTime::Seconds();

	private:
		double StepStart = FPlatformTime::Seconds();
		int32 Step = 0;
		FString PackKey;
		FString PressedId;
		double PressedAt = 0.0;
		FString Shooting;
		bool bMoved = false;
		double MovedAt = 0.0;
	};

	FAutoConsoleCommandWithWorldAndArgs ComputerProbeCommand(TEXT("Vox.ProvaComputer"),
		TEXT("La prova del computer della stanza in rete (Tools/rete.ps1 -SoloComputer), con -VoxPacks=<cartella>: Vox.ProvaComputer host, o [esci] sull'ospite; Vox.ProvaComputer foto [esci]: le foto del computer, da soli (Tools/foto.ps1 -Computer)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			FString Root;
			if (!FParse::Value(FCommandLine::Get(), TEXT("VoxPacks="), Root) || Root.IsEmpty())
			{
				Report(TEXT("FALLITO (serve -VoxPacks=<cartella>)"));
				return;
			}
			TSharedRef<FProbe> Probe = MakeShared<FProbe>();
			Probe->bPhotos = Args.Contains(TEXT("foto"));
			Probe->bHost = Probe->bPhotos || Args.Contains(TEXT("host"));
			Probe->bQuit = Args.Contains(TEXT("esci"));
			if (Probe->bHost)
			{
				// Solo l'host scrive il pack: l'ospite parte dopo («pack pronto»), con la stessa cartella.
				const FString Why = WritePack(Root);
				if (!Why.IsEmpty())
				{
					Report(FString::Printf(TEXT("FALLITO (il pack di prova: %s)"), *Why));
					return;
				}
				Report(TEXT("host: pack pronto"));
			}
			if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
			{
				Packs->Rescan();
			}
			Report(Probe->bPhotos ? TEXT("foto: aspetto la serata") : Probe->bHost ? TEXT("host: aspetto un ospite") : TEXT("ospite: aspetto di entrare"));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.05f);
		}));
}
