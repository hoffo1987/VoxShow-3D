// La prova del rullo e del cinema in rete (compito 017, Tools/rete.ps1 -SoloCinema). Due istanze su questo PC, in rete
// locale, con la stessa cartella di pack (-VoxPacks=) e ognuna la sua cartella delle take (-VoxTakeDir=), con il suono
// acceso ma muto (l'orologio della scena è la scheda audio):
//   host:   -ExecCmds="au.LinearGainScalarForFinalOutut 0, Vox.Ospita, Vox.ProvaCinema host"
//   ospite: -ExecCmds="au.LinearGainScalarForFinalOutut 0, Vox.Entra 127.0.0.1, Vox.ProvaCinema esci"
// L'host scrive un pack vero (un video Theora di 40 s fatto con ffmpeg, quattro battute). Scena, cast, via, ognuno
// manda le sue take; al rullo l'host lo monta subito. L'ospite deve prendere dall'host le due take che non ha, e la
// proiezione deve partire solo quando le ha. Tutti e due misurano quanto la scena che suona è lontana dall'orologio
// dell'host; l'ospite esce a metà, rientra e deve riprendere al punto giusto; poi l'host rivede da capo e ferma.
// Le due istanze leggono lo stesso orologio (questo PC): rete.ps1 confronta lo zero dell'una e dell'altra.
// Ogni passo scrive una riga «cinema-prova:», alla fine FATTO o FALLITO.

#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "Game/VoxEveningClient.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Net/VoxHostClock.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Packs/VoxVideo.h"
#include "Scene/VoxCinema.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

namespace VoxCinemaProbe
{
	const TCHAR* const PackTitle = TEXT("Prova cinema");
	const TCHAR* const PackFolder = TEXT("prova-cinema");
	const TCHAR* const HostCharacter = TEXT("Due");
	const TCHAR* const GuestCharacter = TEXT("Uno");
	/** La scena dura tanto: c'è il tempo di uscire e rientrare mentre va. */
	constexpr int32 VideoSeconds = 40;
	/** Più di così, tra la scena che suona e l'orologio dell'host, la prova non passa. */
	constexpr double MaxDrift = 0.05;
	/** E lo zero dopo il rientro non deve spostarsi più di così. */
	constexpr double MaxZeroShift = 0.04;
	/** Il video dietro al suono: gli stessi limiti della prova della scena su un PC (compito 009). */
	constexpr double VideoMeanLimit = 0.04;
	constexpr double VideoP95Limit = 0.1;
	constexpr double VideoStartLimit = 0.15;

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("cinema-prova: %s"), *Text);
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

	/** Un suono breve e sempre uguale per lo stesso seme. */
	TArray<uint8> MakeWav(double Seconds, uint32 Seed)
	{
		TArray<float> Pcm;
		Pcm.SetNumUninitialized(static_cast<int32>(Seconds * FVoxTake::Rate));
		for (int32 I = 0; I < Pcm.Num(); ++I)
		{
			Seed = Seed * 1103515245u + 12345u;
			Pcm[I] = 0.2f * FMath::Sin(2.f * PI * (220.f + 20.f * (Seed % 5)) * I / FVoxTake::Rate);
		}
		return FVoxTake::EncodeWav(Pcm);
	}

	/** Il pack, nel formato di The Choicer Voicer, con un video vero (il cinema lo converte e lo suona). */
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
		const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, FString::Printf(
			TEXT("-y -hide_banner -nostdin -f lavfi -i testsrc=size=320x180:rate=24:duration=%d -f lavfi -i sine=frequency=330:duration=%d ")
			TEXT("-c:v libtheora -q:v 5 -c:a libvorbis -q:a 2 -threads 1 %s"), VideoSeconds, VideoSeconds, *FVoxVideo::QuotePath(Part)), 120.0);
		if (!Error.IsEmpty() || !IFileManager::Get().Move(*FPaths::Combine(Dir, TEXT("dub_video.ogv")), *Part))
		{
			return FString::Printf(TEXT("il video non si fa: %s"), Error.IsEmpty() ? TEXT("non si sposta") : *Error);
		}
		const TCHAR* Who[] = { GuestCharacter, HostCharacter, GuestCharacter, HostCharacter };
		bool bOk = true;
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FString Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			bOk &= FFileHelper::SaveArrayToFile(MakeWav(1.0, Index + 1), *FPaths::Combine(Dir, Id + TEXT(".wav")));
			bOk &= FFileHelper::SaveStringToFile(FString::Printf(
				TEXT("[data]\n\ncaption=\"[%s] Battuta %d della prova\"\ndub_timestamps=[%d.0]\ndub_characters=PackedStringArray(\"%s\")\n"),
				Who[Index], Index + 1, 2 + 4 * Index, Who[Index]), *FPaths::Combine(Dir, Id + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		bOk &= FFileHelper::SaveStringToFile(FString::Printf(TEXT("[data]\n\ntitle=\"%s\"\nauthors=PackedStringArray(\"Prova\")\nsubtitle=\"Pack sintetico\"\n"), PackTitle),
			*FPaths::Combine(Dir, TEXT("_pack_info.ini")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		return bOk ? FString() : FString::Printf(TEXT("non riesco a scrivere in %s"), *Dir);
	}

	/** Quanto la scena che suona si allontana dall'orologio dell'host, in un tratto della prova. */
	struct FDrift
	{
		int32 Samples = 0;
		double Max = 0.0;
		double Sum = 0.0;

		void Add(double Value)
		{
			++Samples;
			Max = FMath::Max(Max, FMath::Abs(Value));
			Sum += FMath::Abs(Value);
		}
		FString Text() const
		{
			return Samples == 0 ? FString(TEXT("nessuna misura"))
				: FString::Printf(TEXT("%d misure, scarto medio %.1f ms, massimo %.1f ms"), Samples, Sum / Samples * 1000.0, Max * 1000.0);
		}
	};

	class FProbe
	{
	public:
		bool bHost = false;
		bool bQuit = false;
		double Start = FPlatformTime::Seconds();
		double StepStart = FPlatformTime::Seconds();

		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxTakeMail* Mail = UVoxTakeMail::Get(World);
			UVoxSceneMail* Scenes = UVoxSceneMail::Get(World);
			UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			UVoxCinema* Cinema = World ? World->GetSubsystem<UVoxCinema>() : nullptr;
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
			if (!Client || !Mail || !Scenes || !Packs || !Cinema || !View || !bInside || Client->GetMyKey().IsEmpty())
			{
				return Now - Start < 180.0 || End(TEXT("FALLITO (la serata non comincia)"));
			}
			if (Now - StepStart > 120.0)
			{
				return End(FString::Printf(TEXT("FALLITO (fermo al passo %d)"), Step));
			}
			Measure(*Cinema, Now);
			if (Step <= 3)
			{
				return Common(Client, Mail, Packs, *View, Now);
			}
			return bHost ? HostTick(Client, *Cinema, *View, Now) : GuestTick(World, Client, Scenes, *Cinema, *View, Now);
		}

	private:
		/** I passi uguali per tutti e due (0–3): la scena, il cast, il via, le take. Falso quando la prova finisce. */
		bool Common(UVoxEveningClient* Client, UVoxTakeMail* Mail, UVoxPackSubsystem* Packs, const FVoxEveningView& View, double Now)
		{
			const FString Me = Client->GetMyKey();
			switch (Step)
			{
			case 0:
			{
				if (Packs->IsScanning())
				{
					return true;
				}
				const FVoxDubPack* Pack = Packs->GetPacks().FindByPredicate([](const FVoxDubPack& P) { return P.Title == PackTitle; });
				if (!Pack)
				{
					return End(TEXT("FALLITO (il pack non si legge: manca -VoxPacks?)"));
				}
				if (bHost)
				{
					Report(FString::Printf(TEXT("l'host sceglie «%s»"), PackTitle));
					Client->Ask(EVoxEveningAsk::Scena, Pack->Key);
				}
				Next(Now);
				return true;
			}
			case 1:
			{
				const FVoxEveningPlayer* MyEntry = View.FindPlayer(Me);
				const bool bBoth = View.Players.FilterByPredicate([](const FVoxEveningPlayer& P) { return P.bHere && P.bHasScene; }).Num() >= 2;
				if (!View.Scene.IsSet() || !MyEntry || !MyEntry->bHasScene || !bBoth)
				{
					return true;
				}
				Client->Ask(EVoxEveningAsk::Prendo, bHost ? HostCharacter : GuestCharacter);
				Next(Now);
				return true;
			}
			case 2:
				if (bHost && View.Phase == EVoxEveningPhase::Attesa && !View.ClaimOf(GuestCharacter).IsEmpty() && View.ClaimOf(HostCharacter) == Me)
				{
					Report(TEXT("cast fatto, l'host dà il via"));
					Client->Ask(EVoxEveningAsk::Via);
					Next(Now);
				}
				else if (!bHost && View.Phase == EVoxEveningPhase::Doppiaggio)
				{
					Next(Now);
				}
				return true;
			case 3:
			{
				if (View.Phase != EVoxEveningPhase::Doppiaggio)
				{
					return true;
				}
				const TArray<FString> Mine = Client->GetMyLines();
				for (int32 Index = 0; Index < Mine.Num(); ++Index)
				{
					Mail->Send(Mine[Index], MakeWav(1.5, (bHost ? 300 : 400) + Index));
				}
				Report(FString::Printf(TEXT("mando le mie %d take (%s) e dico che ho finito"), Mine.Num(), *FString::Join(Mine, TEXT(", "))));
				Client->RequestDone();
				Next(Now);
				return true;
			}
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		bool HostTick(UVoxEveningClient* Client, UVoxCinema& Cinema, const FVoxEveningView& View, double Now)
		{
			const FVoxEveningPlayer* Guest = View.Players.FindByPredicate([&Client](const FVoxEveningPlayer& P) { return P.Key != Client->GetMyKey(); });
			switch (Step)
			{
			case 4:
				if (View.Phase != EVoxEveningPhase::Rullo)
				{
					return true;
				}
				// Subito: la proiezione deve aspettare da sola che l'ospite abbia le take.
				Report(TEXT("rullo pronto: lo monto subito"));
				Client->Ask(EVoxEveningAsk::Proietta);
				Next(Now);
				return true;
			case 5:
			{
				if (View.Phase != EVoxEveningPhase::Proiezione || View.ShowStart <= 0.0)
				{
					return true;
				}
				TArray<FString> Ready;
				for (const FVoxEveningPlayer& Player : View.Players)
				{
					Ready.Add(FString::Printf(TEXT("%s %d%%"), *Player.Name, Player.ReelLoad));
					if (Player.bHere && Player.ReelLoad < 100)
					{
						Failure = FString::Printf(TEXT("la proiezione è partita con %s al %d%%"), *Player.Name, Player.ReelLoad);
					}
				}
				Report(FString::Printf(TEXT("la proiezione parte (%s)"), *FString::Join(Ready, TEXT(", "))));
				Next(Now);
				return true;
			}
			case 6:
				// Si guarda; l'ospite esce e rientra. Quando è di nuovo pronto, si rivede da capo.
				if (Guest && !Guest->bHere)
				{
					bSawLeave = true;
				}
				if (bSawLeave && Guest && Guest->bHere && Guest->ReelLoad == 100)
				{
					if (BackAt == 0.0)
					{
						BackAt = Now;
						Report(TEXT("l'ospite è rientrato e ha di nuovo il rullo pronto"));
					}
					else if (Now - BackAt > 4.0)
					{
						Report(FString::Printf(TEXT("prima proiezione: %s"), *First.Text()));
						ReportVideo(Cinema, true);
						Report(TEXT("rivedo da capo"));
						PlayBefore = View.ShowPlay;
						Client->Ask(EVoxEveningAsk::Rivedi);
						Next(Now);
					}
				}
				return true;
			case 7:
				if (View.ShowPlay == PlayBefore || View.ShowStart <= 0.0 || Cinema.GetShownPlay() != View.ShowPlay || !Cinema.IsShowing())
				{
					return true;
				}
				if (StopAskedAt == 0.0 && Now - Cinema.GetLocalStart() > 2.0)
				{
					StopAskedAt = Now;
					Report(FString::Printf(TEXT("seconda proiezione: %s"), *Second.Text()));
					Report(TEXT("fermo la proiezione"));
					Client->Ask(EVoxEveningAsk::Ferma);
					Next(Now);
				}
				return true;
			case 8:
				if (View.ShowStart > 0.0 || Cinema.IsShowing())
				{
					return true;
				}
				return Finish(Cinema);
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		bool GuestTick(UWorld* World, UVoxEveningClient* Client, UVoxSceneMail* Scenes, UVoxCinema& Cinema, const FVoxEveningView& View, double Now)
		{
			switch (Step)
			{
			case 4:
				if (View.ReelPrint.IsEmpty() || Cinema.GetReelLoad(View.ReelPrint) < 100)
				{
					return true;
				}
				Report(FString::Printf(TEXT("rullo pronto qui: %d take dall'host (%.0f KB)"), Scenes->GetReelFromHost(), Scenes->GetReelBytes() / 1024.0));
				if (Scenes->GetReelFromHost() != 2)
				{
					Failure = FString::Printf(TEXT("dall'host sono arrivate %d take invece di 2 (le mie restano qui)"), Scenes->GetReelFromHost());
				}
				Next(Now);
				return true;
			case 5:
				if (!Cinema.IsShowing() || Now - Cinema.GetLocalStart() < 8.0)
				{
					return true;
				}
				Report(FString::Printf(TEXT("prima del rientro: %s"), *First.Text()));
				ReportVideo(Cinema, true);
				ZeroBefore = Cinema.GetLocalStart();
				PlayBefore = View.ShowPlay;
				Report(FString::Printf(TEXT("esco a %.1f s della scena"), Now - ZeroBefore));
				bLeft = true;
				LeftAt = Now;
				GEngine->Exec(World, TEXT("Vox.Lascia"));
				Next(Now);
				return true;
			case 6:
			{
				if (!Cinema.IsShowing() || Cinema.GetShownPlay() != PlayBefore || !bClockRunning)
				{
					return true;
				}
				const double Shift = Cinema.GetLocalStart() - ZeroBefore;
				Report(FString::Printf(TEXT("rientrato: la scena riprende a %.1f s, zero spostato di %+.1f ms"), Now - Cinema.GetLocalStart(), Shift * 1000.0));
				if (FMath::Abs(Shift) > MaxZeroShift)
				{
					Failure = FString::Printf(TEXT("dopo il rientro lo zero si è spostato di %.0f ms"), Shift * 1000.0);
				}
				bBack = true;
				Next(Now);
				return true;
			}
			case 7:
				if (View.ShowPlay == PlayBefore || View.ShowStart <= 0.0 || Cinema.GetShownPlay() != View.ShowPlay || !Cinema.IsShowing())
				{
					return true;
				}
				Report(TEXT("l'host rivede da capo: riparto con lui"));
				Next(Now);
				return true;
			case 8:
				if (View.ShowStart > 0.0 || Cinema.IsShowing())
				{
					return true;
				}
				return Finish(Cinema);
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		/** Ogni giro della scena: lo zero (per rete.ps1) e quanto si allontana dall'orologio dell'host. */
		void Measure(const UVoxCinema& Cinema, double Now)
		{
			const AVoxScreen* Screen = Cinema.GetScreen();
			const UVoxSceneSound* Sound = Screen ? Screen->GetSound() : nullptr;
			bClockRunning = Cinema.IsShowing() && Sound && Sound->IsClockRunning();
			if (!bClockRunning)
			{
				return;
			}
			const int32 Play = Cinema.GetShownPlay();
			if (Play != ZeroPlay || FMath::Abs(Cinema.GetLocalStart() - ZeroAt) > 0.001)
			{
				ZeroPlay = Play;
				ZeroAt = Cinema.GetLocalStart();
				Report(FString::Printf(TEXT("zero del giro %d a %.4f"), Play, ZeroAt));
			}
			const double Drift = Screen->GetScenePosition() - (FPlatformTime::Seconds() - Cinema.GetLocalStart());
			FDrift& Into = Step >= 7 ? Second : First;
			Into.Add(Drift);
		}

		/**
		 * Il video dietro al suono, da quando lo schermo è partito. Senza scheda video (-nullrhi, le prove di rete) il
		 * lettore non ha il decodificatore e il video non si vede: lo si dice e basta. Si giudica solo la prima partenza.
		 */
		void ReportVideo(const UVoxCinema& Cinema, bool bJudge)
		{
			const AVoxScreen* Screen = Cinema.GetScreen();
			const FVoxScreenStats* Stats = Screen ? &Screen->GetStats() : nullptr;
			if (!Stats || Stats->Samples == 0)
			{
				Report(TEXT("video: non si muove (senza scheda video il lettore non lo decodifica)"));
				return;
			}
			const FString Problem = Stats->Problem(VideoMeanLimit, VideoP95Limit, VideoStartLimit);
			Report(FString::Printf(TEXT("video: scarto medio %.0f ms, 95%% sotto %.0f ms, massimo %.0f ms, salti %d, alla partenza %+.0f ms%s"),
				Stats->MeanAbsDrift() * 1000.0, Stats->P95AbsDrift() * 1000.0, Stats->MaxAbsDrift * 1000.0, Stats->Seeks, Stats->StartDrift * 1000.0,
				Problem.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" (%s)"), *Problem)));
			if (bJudge && !Problem.IsEmpty() && Failure.IsEmpty())
			{
				Failure = FString::Printf(TEXT("il video non sta a tempo (%s)"), *Problem);
			}
		}

		bool Finish(const UVoxCinema& Cinema)
		{
			ReportVideo(Cinema, false);
			Report(FString::Printf(TEXT("%s: %s"), bHost ? TEXT("seconda proiezione") : TEXT("dopo il rientro e da capo"), *Second.Text()));
			const double Max = FMath::Max(First.Max, Second.Max);
			if (Failure.IsEmpty() && (First.Samples == 0 || Second.Samples == 0))
			{
				Failure = TEXT("la scena non si è misurata");
			}
			if (Failure.IsEmpty() && Max > MaxDrift)
			{
				Failure = FString::Printf(TEXT("la scena si è allontanata dall'orologio dell'host di %.0f ms"), Max * 1000.0);
			}
			if (Failure.IsEmpty() && !bHost && !bBack)
			{
				Failure = TEXT("non è rientrato nella proiezione");
			}
			return End(Failure.IsEmpty()
				? FString::Printf(TEXT("FATTO %s: scarto massimo %.1f ms, %d volte riallineata"), bHost ? TEXT("host") : TEXT("ospite"), Max * 1000.0, Cinema.GetResyncs())
				: FString::Printf(TEXT("FALLITO (%s)"), *Failure));
		}

		void Next(double Now)
		{
			++Step;
			StepStart = Now;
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
		FString Failure;
		FDrift First;
		FDrift Second;
		bool bClockRunning = false;
		int32 ZeroPlay = -1;
		double ZeroAt = 0.0;
		int32 PlayBefore = -1;
		double ZeroBefore = 0.0;
		bool bLeft = false;
		bool bRejoined = false;
		bool bBack = false;
		double LeftAt = 0.0;
		bool bSawLeave = false;
		double BackAt = 0.0;
		double StopAskedAt = 0.0;
	};

	FAutoConsoleCommandWithWorldAndArgs CinemaProbeCommand(TEXT("Vox.ProvaCinema"),
		TEXT("La prova del rullo e del cinema in rete (Tools/rete.ps1 -SoloCinema), con -VoxPacks= e -VoxTakeDir=: Vox.ProvaCinema host, o [esci] sull'ospite."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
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
				Report(FString::Printf(TEXT("FALLITO (il pack non si scrive: %s)"), *Error));
				return;
			}
			if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
			{
				Packs->Rescan();
			}
			TSharedRef<FProbe> Probe = MakeShared<FProbe>();
			Probe->bHost = Args.Contains(TEXT("host"));
			Probe->bQuit = Args.Contains(TEXT("esci"));
			Report(Probe->bHost ? TEXT("host: pack pronto, aspetto la serata e un ospite") : TEXT("ospite: aspetto di entrare"));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.1f);
		}));
}
