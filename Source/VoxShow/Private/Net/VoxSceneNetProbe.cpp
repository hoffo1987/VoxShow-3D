// La prova della scena agli ospiti (compito 014, Tools/rete.ps1 -SoloScena). Due istanze su questo PC, in rete locale,
// ognuna con le sue cartelle (-VoxPacks=, -VoxSceneDir=):
//   host:   -ExecCmds="Vox.Ospita, Vox.ProvaScenaRete host"
//   ospite: -ExecCmds="Vox.Entra 127.0.0.1, Vox.ProvaScenaRete <modo> esci"
// L'host scrive un pack vero (un video Theora fatto con ffmpeg, battute brevi e una lunga da una decina di MB) e lo
// sceglie. L'ospite, secondo il modo:
//   cade:    la scena non c'è; a un terzo esce, rientra, e la scena riprende da dove era;
//   gia:     la scena è già arrivata prima: niente da scaricare;
//   simile:  ha un pack quasi uguale (rete.ps1 lo copia e cambia un tempo): prende da lì quasi tutto e converte il
//            video da sé.
// Alla fine controlla ogni file con la sua impronta e che i pack la leggano. Ogni passo scrive «scena-rete-prova:», alla
// fine FATTO o FALLITO.

#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/NetConnection.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Net/VoxSceneMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Packs/VoxVideo.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

namespace VoxSceneNetProbe
{
	const TCHAR* const PackTitle = TEXT("Prova scena");
	const TCHAR* const PackFolder = TEXT("prova-scena");

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete-prova: %s"), *Text);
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

	FString Mb(int64 Bytes)
	{
		return FString::Printf(TEXT("%.1f MB"), Bytes / (1024.0 * 1024.0));
	}

	/** Un suono che non si ripete (un tono con del fruscio): un file grande non si comprime per caso lungo la via. */
	TArray<uint8> MakeWav(double Seconds, uint32 Seed)
	{
		TArray<float> Pcm;
		Pcm.SetNumUninitialized(static_cast<int32>(Seconds * FVoxTake::Rate));
		double Phase = 0.0;
		for (int32 I = 0; I < Pcm.Num(); ++I)
		{
			Seed = Seed * 1103515245u + 12345u;
			Phase += 2.0 * PI * (180.0 + 30.0 * FMath::Sin(I / 9600.0)) / FVoxTake::Rate;
			Pcm[I] = static_cast<float>(0.3 * FMath::Sin(Phase) + 0.05 * (static_cast<double>((Seed >> 8) & 0xffff) / 32768.0 - 1.0));
		}
		return FVoxTake::EncodeWav(Pcm);
	}

	/**
	 * Il pack dell'host, nel formato di The Choicer Voicer: un video Theora con l'audio (niente musica: l'host deve
	 * mandare il suono a parte), tre battute brevi e una lunga. I tempi cambiano a ogni pack nuovo: l'impronta della
	 * scena è sempre nuova, e una scena arrivata in una prova di prima non conta.
	 */
	FString WritePack(const FString& Root)
	{
		const FString Dir = FPaths::Combine(Root, PackFolder);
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
		FString Log;
		const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, FString::Printf(
			TEXT("-y -hide_banner -nostdin -f lavfi -i testsrc=size=640x360:rate=24:duration=12 -f lavfi -i sine=frequency=330:duration=12 ")
			TEXT("-c:v libtheora -q:v 6 -c:a libvorbis -q:a 4 -threads 1 %s"), *FVoxVideo::QuotePath(Part)), 120.0, &Log);
		if (!Error.IsEmpty() || !IFileManager::Get().Move(*FPaths::Combine(Dir, TEXT("dub_video.ogv")), *Part))
		{
			return FString::Printf(TEXT("il video non si fa: %s"), Error.IsEmpty() ? TEXT("non si sposta") : *Error);
		}
		const uint32 Seed = GetTypeHash(FGuid::NewGuid());
		const double Shift = (Seed % 997) / 1000.0;
		const TCHAR* Who[] = { TEXT("Uno"), TEXT("Due"), TEXT("Uno"), TEXT("Due") };
		// L'ultima è lunga: 110 s a 48 kHz, circa 10 MB.
		const double Seconds[] = { 0.6, 0.8, 0.5, 110.0 };
		bool bOk = true;
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FString Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			bOk &= FFileHelper::SaveArrayToFile(MakeWav(Seconds[Index], Seed + Index), *FPaths::Combine(Dir, Id + TEXT(".wav")));
			bOk &= FFileHelper::SaveStringToFile(FString::Printf(
				TEXT("[data]\n\ncaption=\"[%s] Battuta %d della prova\"\ndub_timestamps=[%.3f]\ndub_characters=PackedStringArray(\"%s\")\n"),
				Who[Index], Index + 1, 1.0 + 2.0 * Index + Shift, Who[Index]), *FPaths::Combine(Dir, Id + TEXT(".txt")),
				FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		// Un file vuoto: arriva anche lui (si crea sull'ospite).
		bOk &= FFileHelper::SaveStringToFile(FString(), *FPaths::Combine(Dir, TEXT("note.txt")));
		bOk &= FFileHelper::SaveStringToFile(FString::Printf(TEXT("[data]\n\ntitle=\"%s\"\nauthors=PackedStringArray(\"Prova\")\nsubtitle=\"Pack sintetico\"\n"), PackTitle),
			*FPaths::Combine(Dir, TEXT("_pack_info.ini")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		return bOk ? FString() : FString::Printf(TEXT("non riesco a scrivere in %s"), *Dir);
	}

	/** Le misure della linea mentre la scena viaggia. */
	struct FLine
	{
		int32 Ticks = 0;
		int32 Saturated = 0;
		float PingSum = 0.f;
		float PingMax = 0.f;
		int32 Pings = 0;

		void Add(bool bSaturated, float Ping)
		{
			++Ticks;
			Saturated += bSaturated ? 1 : 0;
			if (Ping >= 0.f)
			{
				PingSum += Ping;
				PingMax = FMath::Max(PingMax, Ping);
				++Pings;
			}
		}

		FString Text() const
		{
			return FString::Printf(TEXT("ping medio %.0f ms (massimo %.0f), linea satura in %d giri su %d"), Pings > 0 ? PingSum / Pings : 0.f,
				PingMax, Saturated, Ticks);
		}
	};

	class FProbe
	{
	public:
		bool bHost = false;
		bool bQuit = false;
		FString Mode;
		double Start = FPlatformTime::Seconds();
		double StepStart = FPlatformTime::Seconds();

		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxSceneMail* Scenes = UVoxSceneMail::Get(World);
			UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			const bool bInside = World && World->HasBegunPlay() && World->GetNetMode() == (bHost ? NM_ListenServer : NM_Client)
				&& (bHost || (World->GetNetDriver() && World->GetNetDriver()->ServerConnection));
			if (bLeft && !bInside)
			{
				// Fuori dalla serata, apposta: si rientra dopo un po'.
				if (Now - LeftAt > 3.0 && !bRejoined)
				{
					bRejoined = true;
					Report(TEXT("rientro nella serata"));
					GEngine->Exec(World, TEXT("Vox.Entra 127.0.0.1"));
				}
				return Now - LeftAt < 120.0 || End(TEXT("FALLITO (non si rientra)"));
			}
			if (!Client || !Scenes || !Packs || !View || !bInside || Client->GetMyKey().IsEmpty())
			{
				return Now - Start < 180.0 || End(TEXT("FALLITO (la serata non comincia)"));
			}
			return bHost ? HostTick(World, Client, Scenes, Packs, *View, Now) : GuestTick(World, Client, Scenes, Packs, *View, Now);
		}

	private:
		bool HostTick(UWorld* World, UVoxEveningClient* Client, UVoxSceneMail* Scenes, UVoxPackSubsystem* Packs, const FVoxEveningView& View, double Now)
		{
			if (Step == 0)
			{
				if (Packs->IsScanning())
				{
					return true;
				}
				const FVoxDubPack* Pack = Packs->GetPacks().FindByPredicate([](const FVoxDubPack& P) { return P.Title == PackTitle; });
				if (!Pack)
				{
					return End(TEXT("FALLITO (il pack di prova non si legge)"));
				}
				Report(FString::Printf(TEXT("l'host sceglie «%s»"), PackTitle));
				Client->Ask(EVoxEveningAsk::Scena, Pack->Key);
				Step = 1;
				StepStart = Now;
				return true;
			}
			if (Step == 1)
			{
				const FVoxSceneManifest* Manifest = Scenes->GetHostManifest();
				if (Manifest && !Manifest->Error.IsEmpty())
				{
					return End(FString::Printf(TEXT("FALLITO (la scena non si prepara: %s)"), *Manifest->Error));
				}
				if (!Manifest || !Manifest->bReady)
				{
					return Now - StepStart < 120.0 || End(TEXT("FALLITO (la scena non si prepara in 2 minuti)"));
				}
				int64 Total = 0;
				for (const FVoxSceneFile& File : Manifest->Files)
				{
					Total += File.Size;
				}
				const bool bSound = Manifest->Find(TEXT("dub_video.m4a")) != nullptr;
				Report(FString::Printf(TEXT("scena pronta per gli ospiti: %d file, %s, video %s, suono a parte %s, impronta del video di partenza %s"),
					Manifest->Files.Num(), *Mb(Total), Manifest->Find(TEXT("dub_video.mp4")) ? TEXT("sì") : TEXT("NO"), bSound ? TEXT("sì") : TEXT("NO"),
					Manifest->SourceHash.IsEmpty() ? TEXT("NO") : TEXT("sì")));
				Step = 2;
				return true;
			}
			// Mentre qualcuno la prende, la linea verso di lui; quando ce l'ha, una riga.
			for (const FVoxEveningPlayer& Player : View.Players)
			{
				if (Player.bHost || !Player.bHere)
				{
					continue;
				}
				if (Player.SceneLoad >= 0)
				{
					UNetDriver* Driver = World->GetNetDriver();
					bool bSaturated = false;
					for (UNetConnection* Connection : Driver ? Driver->ClientConnections : TArray<TObjectPtr<UNetConnection>>())
					{
						bSaturated |= Connection && !Connection->IsNetReady();
					}
					Line.Add(bSaturated, -1.f);
				}
				const bool bHad = HadScene.Contains(Player.Key);
				if (Player.bHasScene && !bHad)
				{
					HadScene.Add(Player.Key);
					Report(FString::Printf(TEXT("un ospite ha la scena (%d volte); linea verso gli ospiti: %s"), ++Served, *Line.Text()));
					Line = FLine();
				}
				else if (!Player.bHasScene && bHad)
				{
					HadScene.Remove(Player.Key);
				}
			}
			for (auto It = HadScene.CreateIterator(); It; ++It)
			{
				const FVoxEveningPlayer* Player = View.FindPlayer(*It);
				if (!Player || !Player->bHere)
				{
					It.RemoveCurrent();
				}
			}
			return true;
		}

		bool GuestTick(UWorld* World, UVoxEveningClient* Client, UVoxSceneMail* Scenes, UVoxPackSubsystem* Packs, const FVoxEveningView& View, double Now)
		{
			const FVoxEveningPlayer* Me = View.FindPlayer(Client->GetMyKey());
			if (!View.Scene.IsSet() || !Me)
			{
				return Now - StepStart < 120.0 || End(TEXT("FALLITO (l'host non sceglie la scena)"));
			}
			if (Now - Start > 300.0)
			{
				return End(FString::Printf(TEXT("FALLITO (la scena non arriva: stato %d, %s su %s)"), static_cast<int32>(Scenes->GetFetchState()),
					*Mb(Scenes->GetBytesReceived()), *Mb(Scenes->GetBytesWanted())));
			}
			const EVoxSceneFetch State = Scenes->GetFetchState();
			if (State == EVoxSceneFetch::Failed)
			{
				return End(FString::Printf(TEXT("FALLITO (%s)"), *Scenes->GetFetchError()));
			}
			if (State == EVoxSceneFetch::Receiving)
			{
				if (FetchStart < 0.0)
				{
					FetchStart = Now;
					Report(FString::Printf(TEXT("la scena non c'è, arriva dall'host: %s da prendere"), *Mb(Scenes->GetBytesWanted())));
				}
				const APlayerController* Controller = World->GetFirstPlayerController();
				const AVoxPlayerState* MyState = Controller ? Controller->GetPlayerState<AVoxPlayerState>() : nullptr;
				const UNetConnection* Connection = World->GetNetDriver() ? World->GetNetDriver()->ServerConnection.Get() : nullptr;
				Line.Add(Connection && !Connection->IsNetReady(), MyState ? MyState->GetPingInMilliseconds() : -1.f);
				if (Mode == TEXT("cade") && !bLeft && Scenes->GetFetchProgress() >= 0.3f)
				{
					bLeft = true;
					LeftAt = Now;
					BytesAtLeave = Scenes->GetBytesReceived();
					Report(FString::Printf(TEXT("esco a metà: arrivati %s su %s"), *Mb(BytesAtLeave), *Mb(Scenes->GetBytesWanted())));
					GEngine->Exec(World, TEXT("Vox.Lascia"));
				}
				return true;
			}
			if (!Me->bHasScene)
			{
				return true;
			}
			// L'host sa che c'è: si controlla.
			FString Failure;
			const FString Print = View.Scene.Print;
			if (Mode == TEXT("gia"))
			{
				if (State != EVoxSceneFetch::None || Scenes->GetBytesReceived() > 0)
				{
					Failure = TEXT("ha scaricato una scena che aveva già");
				}
				return End(Failure.IsEmpty() ? TEXT("FATTO ospite: la scena c'era già, niente da scaricare") : FString::Printf(TEXT("FALLITO (%s)"), *Failure));
			}
			if (State != EVoxSceneFetch::Done)
			{
				return End(TEXT("FALLITO (l'host dice che ce l'ha ma non è arrivata da lui)"));
			}
			const FVoxSceneManifest& Manifest = Scenes->GetFetchManifest();
			const FString Dir = FPaths::Combine(FVoxPacks::ReceivedDir(), Print);
			int32 Checked = 0;
			for (const FVoxSceneFile& File : Manifest.Files)
			{
				const FString Path = FPaths::Combine(Dir, File.Name);
				const int64 Size = IFileManager::Get().FileSize(*Path);
				const bool bSame = Size == File.Size && (File.Size == 0 || FVoxVideo::HashFile(Path).ToLower() == File.Hash);
				// Il video convertito qui è uguale a quello dell'host solo se ffmpeg è lo stesso: basta che ci sia.
				const bool bLocalVideo = File.Name == TEXT("dub_video.mp4") && Scenes->IsVideoLocal() && Size > 0;
				if (!bSame && !bLocalVideo)
				{
					Failure = FString::Printf(TEXT("%s non è uguale a quello dell'host (%lld byte invece di %lld)"), *File.Name, Size, File.Size);
					break;
				}
				++Checked;
			}
			const FVoxDubPack* Pack = Packs->GetPacks().FindByPredicate([&Dir](const FVoxDubPack& P)
			{
				return FPaths::IsSamePath(P.Dir, Dir);
			});
			if (Failure.IsEmpty() && (!Pack || !Pack->bVideoReady || Pack->VideoSoundPath.IsEmpty()))
			{
				Failure = TEXT("i pack non la leggono come scena arrivata (video pronto, suono a parte)");
			}
			if (Failure.IsEmpty() && IFileManager::Get().DirectoryExists(*FPaths::Combine(FVoxPacks::ArrivingDir(), Print)))
			{
				Failure = TEXT("la cartella in arrivo è rimasta");
			}
			const int64 Extra = Scenes->GetBytesReceived() - Scenes->GetBytesWanted();
			if (Failure.IsEmpty() && Mode == TEXT("cade"))
			{
				if (!bRejoined)
				{
					Failure = TEXT("non è uscita a metà");
				}
				else if (Extra > BytesAtLeave / 2)
				{
					Failure = FString::Printf(TEXT("dopo il rientro è ripartita da capo (%s in più)"), *Mb(Extra));
				}
			}
			if (Failure.IsEmpty() && Mode == TEXT("simile") && (!Scenes->IsVideoLocal() || Scenes->GetReused() < 3 || Scenes->GetBytesWanted() > 1024 * 1024))
			{
				Failure = FString::Printf(TEXT("dal pack simile doveva prendere quasi tutto: %d file presi qui, video %s, %s dall'host"),
					Scenes->GetReused(), Scenes->IsVideoLocal() ? TEXT("convertito qui") : TEXT("scaricato"), *Mb(Scenes->GetBytesWanted()));
			}
			const double Seconds = FMath::Max(0.001, Now - FetchStart);
			return End(Failure.IsEmpty()
				? FString::Printf(TEXT("FATTO ospite (%s): %d file uguali a quelli dell'host, %s dall'host in %.1f s (%.0f KB/s), %s in più dopo le cadute, %d presi da qui, video %s; %s"),
					*Mode, Checked, *Mb(Scenes->GetBytesWanted()), Seconds, Scenes->GetBytesWanted() / 1024.0 / Seconds, *Mb(FMath::Max<int64>(0, Extra)),
					Scenes->GetReused(), Scenes->IsVideoLocal() ? TEXT("convertito qui") : TEXT("dall'host"), *Line.Text())
				: FString::Printf(TEXT("FALLITO (%s)"), *Failure));
		}

		bool End(const FString& Verdict)
		{
			Report(Verdict);
			if (bQuit)
			{
				if (UWorld* World = GameWorld())
				{
					UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
				}
			}
			return false;
		}

		int32 Step = 0;
		FLine Line;
		TSet<FString> HadScene;
		int32 Served = 0;
		double FetchStart = -1.0;
		bool bLeft = false;
		bool bRejoined = false;
		double LeftAt = 0.0;
		int64 BytesAtLeave = 0;
	};

	FAutoConsoleCommandWithWorldAndArgs SceneProbeCommand(TEXT("Vox.ProvaScenaRete"),
		TEXT("La prova della scena agli ospiti (Tools/rete.ps1 -SoloScena): Vox.ProvaScenaRete host, o cade|gia|simile [esci] sull'ospite."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			TSharedRef<FProbe> Probe = MakeShared<FProbe>();
			Probe->bHost = Args.Contains(TEXT("host"));
			Probe->bQuit = Args.Contains(TEXT("esci"));
			for (const TCHAR* Mode : { TEXT("cade"), TEXT("gia"), TEXT("simile") })
			{
				Probe->Mode = Args.Contains(Mode) ? FString(Mode) : Probe->Mode;
			}
			if (Probe->bHost)
			{
				FString Root;
				if (!FParse::Value(FCommandLine::Get(), TEXT("VoxPacks="), Root) || Root.IsEmpty())
				{
					Report(TEXT("FALLITO (serve -VoxPacks=<cartella>)"));
					return;
				}
				const FString Error = WritePack(Root);
				if (!Error.IsEmpty())
				{
					Report(FString::Printf(TEXT("FALLITO (il pack di prova: %s)"), *Error));
					return;
				}
				if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
				{
					Packs->Rescan();
				}
			}
			else if (Probe->Mode.IsEmpty())
			{
				Report(TEXT("FALLITO (sull'ospite serve cade, gia o simile)"));
				return;
			}
			Report(Probe->bHost ? TEXT("host: aspetto la serata") : FString::Printf(TEXT("ospite (%s): aspetto di entrare"), *Probe->Mode));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.1f);
		}));
}
