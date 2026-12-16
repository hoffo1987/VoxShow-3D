// La prova della serata in rete (compito 015, Tools/rete.ps1 -SoloSerata). Due istanze su questo PC, in rete locale,
// con una cartella di pack in più (-VoxPacks=<cartella>) dove la prova scrive un pack finto, «Prova serata»:
//   host:   -ExecCmds="Vox.Ospita, Vox.ProvaSerata host"
//   ospite: -ExecCmds="Vox.Entra 127.0.0.1, Vox.ProvaSerata esci"
// L'host sceglie la scena e prende Due; l'ospite prende Uno; l'host dà il via. L'ospite prova a mandare una battuta
// dell'host (deve essere rifiutata), poi ognuno manda le sue e dice di aver finito; tutti e due devono vedere il rullo
// pronto con quattro take. Ogni passo scrive una riga «serata-prova:», alla fine FATTO o FALLITO.
// Con «seconda» l'host, uscito l'ospite, chiude la serata e ne apre un'altra da solo: scena, Due, via. Il suo «ho
// finito» della serata di prima non deve valere qui: dopo qualche secondo la serata nuova è ancora in doppiaggio.
// Alla fine «FATTO seconda serata» o «FALLITO seconda serata».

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
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

namespace VoxEveningProbe
{
	const TCHAR* const PackTitle = TEXT("Prova serata");
	const TCHAR* const HostCharacter = TEXT("Due");
	const TCHAR* const GuestCharacter = TEXT("Uno");

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("serata-prova: %s"), *Text);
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

	/** Un suono breve e sempre uguale per lo stesso seme: basta per una battuta o una take finta. */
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

	/** Il pack finto, nel formato di The Choicer Voicer: quattro battute, Uno e Due a turno. */
	bool WritePack(const FString& Root)
	{
		const FString Dir = FPaths::Combine(Root, TEXT("prova-serata"));
		if (IFileManager::Get().FileExists(*FPaths::Combine(Dir, TEXT("_pack_info.ini"))))
		{
			return true;
		}
		IFileManager::Get().MakeDirectory(*Dir, true);
		bool bOk = FFileHelper::SaveStringToFile(TEXT("video finto: la serata non lo guarda\n"), *FPaths::Combine(Dir, TEXT("dub_video.ogv")));
		const TCHAR* Who[] = { GuestCharacter, HostCharacter, GuestCharacter, HostCharacter };
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FString Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			bOk &= FFileHelper::SaveArrayToFile(MakeWav(0.5, Index + 1), *FPaths::Combine(Dir, Id + TEXT(".wav")));
			bOk &= FFileHelper::SaveStringToFile(FString::Printf(
				TEXT("[data]\n\ncaption=\"[%s] Battuta %d della prova\"\ndub_timestamps=[%d.0]\ndub_characters=PackedStringArray(\"%s\")\n"),
				Who[Index], Index + 1, 1 + 2 * Index, Who[Index]), *FPaths::Combine(Dir, Id + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		// Per ultimo: è il file che dice che il pack c'è.
		bOk &= FFileHelper::SaveStringToFile(FString::Printf(TEXT("[data]\n\ntitle=\"%s\"\nauthors=PackedStringArray(\"Prova\")\nsubtitle=\"Pack sintetico\"\n"), PackTitle),
			*FPaths::Combine(Dir, TEXT("_pack_info.ini")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		return bOk;
	}

	class FProbe
	{
	public:
		bool bHost = false;
		bool bQuit = false;
		bool bSecond = false;

		/** Falso quando ha finito. */
		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			if (Step >= SecondStart)
			{
				return SecondTick(World, Now);
			}
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxTakeMail* Mail = UVoxTakeMail::Get(World);
			UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			// Mentre ci si collega il mondo di prima dice già «client»: l'ospite è dentro solo con la connessione all'host.
			const bool bInside = World && World->HasBegunPlay() && World->GetNetMode() == (bHost ? NM_ListenServer : NM_Client)
				&& (bHost || (World->GetNetDriver() && World->GetNetDriver()->ServerConnection));
			if (!Client || !Mail || !Packs || !View || !bInside || Client->GetMyKey().IsEmpty())
			{
				return Now - Start < 120.0 || End(TEXT("FALLITO (la serata non comincia)"));
			}
			const FString Me = Client->GetMyKey();
			if (Now - StepStart > 90.0)
			{
				return End(FString::Printf(TEXT("FALLITO (fermo al passo %d)"), Step));
			}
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
					return End(TEXT("FALLITO (il pack finto non si legge: manca -VoxPacks?)"));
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
				// Tutti e due nella serata, con la scena.
				const FVoxEveningPlayer* MyEntry = View->FindPlayer(Me);
				const bool bBoth = View->Players.Num() >= 2 && View->Players.FilterByPredicate([](const FVoxEveningPlayer& P) { return P.bHere && P.bHasScene; }).Num() >= 2;
				if (!View->Scene.IsSet() || !MyEntry || !MyEntry->bHasScene || !bBoth)
				{
					return true;
				}
				Report(FString::Printf(TEXT("tutti e due hanno la scena, prendo %s"), bHost ? HostCharacter : GuestCharacter));
				Client->Ask(EVoxEveningAsk::Prendo, bHost ? HostCharacter : GuestCharacter);
				Next(Now);
				return true;
			}
			case 2:
				if (bHost && View->Phase == EVoxEveningPhase::Attesa && !View->ClaimOf(GuestCharacter).IsEmpty() && View->ClaimOf(HostCharacter) == Me)
				{
					Report(TEXT("cast fatto, l'host dà il via"));
					Client->Ask(EVoxEveningAsk::Via);
					Next(Now);
				}
				else if (!bHost && View->Phase == EVoxEveningPhase::Doppiaggio)
				{
					Next(Now);
				}
				return true;
			case 3:
			{
				if (View->Phase != EVoxEveningPhase::Doppiaggio)
				{
					return true;
				}
				Mine = Client->GetMyLines();
				if (bHost)
				{
					SendMine(Mail, Client);
					Step = 5;
					return true;
				}
				// L'ospite prova prima una battuta dell'host.
				Report(TEXT("l'ospite prova a mandare la battuta 02_Due, che è dell'host"));
				Mail->Send(TEXT("02_Due"), MakeWav(1.0, 99));
				Next(Now);
				return true;
			}
			case 4:
			{
				const FVoxTakeSent* Sent = Mail->FindSent(TEXT("02_Due"));
				if (!Sent || Sent->State == EVoxSendState::Sending)
				{
					return true;
				}
				const bool bRefused = Sent->State == EVoxSendState::Refused && Sent->Error == TEXT("questa battuta non è tua");
				Report(FString::Printf(TEXT("battuta dell'host %s («%s»)"), bRefused ? TEXT("rifiutata") : TEXT("NON rifiutata"), *Sent->Error));
				if (!bRefused)
				{
					Failure = TEXT("una battuta non sua è passata");
				}
				SendMine(Mail, Client);
				Step = 5;
				StepStart = Now;
				return true;
			}
			case 5:
				if (View->Phase != EVoxEveningPhase::Rullo)
				{
					return true;
				}
				// Prima di uscire, questo PC deve aver scritto il suo rullo nel registro: Tools/rete.ps1 lo confronta.
				if (Client->GetReportedPhase() != EVoxEveningPhase::Rullo)
				{
					return true;
				}
				{
					int32 WithTake = 0;
					for (const FVoxEveningPair& Line : View->Reel)
					{
						WithTake += Line.B.IsEmpty() ? 0 : 1;
					}
					if (WithTake != 4)
					{
						Failure = FString::Printf(TEXT("nel rullo ci sono %d take invece di 4"), WithTake);
					}
					for (const FString& Clip : Mine)
					{
						const FVoxTakeSent* Sent = Mail->FindSent(Clip);
						const FVoxEveningPair* InReel = View->Reel.FindByPredicate([&Clip](const FVoxEveningPair& P) { return P.A == Clip; });
						if (!Sent || !InReel || Sent->Hash != InReel->B)
						{
							Failure = FString::Printf(TEXT("nel rullo la battuta %s non ha la take mandata"), *Clip);
						}
					}
					const FString Verdict = Failure.IsEmpty()
						? FString::Printf(TEXT("FATTO %s: battute mie %s, rullo con %d take"), bHost ? TEXT("host") : TEXT("ospite"), *FString::Join(Mine, TEXT(", ")), WithTake)
						: FString::Printf(TEXT("FALLITO (%s)"), *Failure);
					if (bHost && bSecond && Failure.IsEmpty())
					{
						Report(Verdict);
						Step = SecondStart;
						StepStart = Now;
						return true;
					}
					return End(Verdict);
				}
			default:
				return End(TEXT("FALLITO (passo sconosciuto)"));
			}
		}

		double Start = FPlatformTime::Seconds();
		double StepStart = FPlatformTime::Seconds();

	private:
		static constexpr int32 SecondStart = 100;

		/** La seconda serata dell'host, da solo (revisione di Astra, #18). */
		bool SecondTick(UWorld* World, double Now)
		{
			if (Now - StepStart > 90.0)
			{
				return End(FString::Printf(TEXT("FALLITO seconda serata (fermo al passo %d)"), Step - SecondStart));
			}
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			const FString Me = Client ? Client->GetMyKey() : FString();
			const bool bListening = World && World->HasBegunPlay() && World->GetNetMode() == NM_ListenServer && View && !Me.IsEmpty();
			switch (Step - SecondStart)
			{
			case 0:
				// Prima che esca l'ospite (dopo il suo FATTO), la serata resta aperta.
				if (!View || View->Players.ContainsByPredicate([&Me](const FVoxEveningPlayer& P) { return P.bHere && P.Key != Me; }))
				{
					return true;
				}
				Report(TEXT("l'ospite è uscito: chiudo la serata e ne apro un'altra da solo"));
				GEngine->Exec(World, TEXT("Vox.Lascia"));
				Next(Now);
				return true;
			case 1:
				if (!World || !World->HasBegunPlay() || World->GetNetMode() != NM_Standalone)
				{
					return true;
				}
				GEngine->Exec(World, TEXT("Vox.Ospita"));
				Next(Now);
				return true;
			case 2:
			{
				if (!bListening || !Packs || Packs->IsScanning())
				{
					return true;
				}
				const FVoxDubPack* Pack = Packs->GetPacks().FindByPredicate([](const FVoxDubPack& P) { return P.Title == PackTitle; });
				if (!Pack)
				{
					return End(TEXT("FALLITO seconda serata (il pack non si legge)"));
				}
				Client->Ask(EVoxEveningAsk::Scena, Pack->Key);
				Next(Now);
				return true;
			}
			case 3:
			{
				const FVoxEveningPlayer* MyEntry = bListening ? View->FindPlayer(Me) : nullptr;
				if (!MyEntry || !View->Scene.IsSet() || !MyEntry->bHasScene)
				{
					return true;
				}
				Client->Ask(EVoxEveningAsk::Prendo, HostCharacter);
				Next(Now);
				return true;
			}
			case 4:
				if (!bListening || View->Phase != EVoxEveningPhase::Attesa || View->ClaimOf(HostCharacter) != Me)
				{
					return true;
				}
				Report(FString::Printf(TEXT("seconda serata: via, giro %d"), View->Round + 1));
				Client->Ask(EVoxEveningAsk::Via);
				Next(Now);
				return true;
			case 5:
				if (!bListening || View->Phase == EVoxEveningPhase::Attesa)
				{
					return true;
				}
				if (Now - StepStart < 6.0 && View->Phase == EVoxEveningPhase::Doppiaggio)
				{
					return true;
				}
				return End(View->Phase == EVoxEveningPhase::Doppiaggio
					? FString::Printf(TEXT("FATTO seconda serata: giro %d ancora in doppiaggio dopo 6 s, nessun «ho finito» dalla serata di prima"), View->Round)
					: FString::Printf(TEXT("FALLITO seconda serata: il giro %d è passato da solo a «%s»"), View->Round, FVoxEveningView::PhaseName(View->Phase)));
			default:
				return End(TEXT("FALLITO seconda serata (passo sconosciuto)"));
			}
		}

		void Next(double Now)
		{
			++Step;
			StepStart = Now;
		}

		void SendMine(UVoxTakeMail* Mail, UVoxEveningClient* Client)
		{
			for (int32 Index = 0; Index < Mine.Num(); ++Index)
			{
				Mail->Send(Mine[Index], MakeWav(1.5, (bHost ? 100 : 200) + Index));
			}
			Report(FString::Printf(TEXT("mando le mie %d take (%s) e dico che ho finito"), Mine.Num(), *FString::Join(Mine, TEXT(", "))));
			Client->RequestDone();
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
		TArray<FString> Mine;
		FString Failure;
	};

	FAutoConsoleCommandWithWorldAndArgs EveningProbeCommand(TEXT("Vox.ProvaSerata"),
		TEXT("La prova della serata in rete (Tools/rete.ps1 -SoloSerata), con -VoxPacks=<cartella>: Vox.ProvaSerata host [seconda], o [esci] sull'ospite."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			FString Root;
			if (!FParse::Value(FCommandLine::Get(), TEXT("VoxPacks="), Root) || Root.IsEmpty())
			{
				Report(TEXT("FALLITO (serve -VoxPacks=<cartella>)"));
				return;
			}
			if (!WritePack(Root))
			{
				Report(FString::Printf(TEXT("FALLITO (non riesco a scrivere il pack finto in %s)"), *Root));
				return;
			}
			if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
			{
				Packs->Rescan();
			}
			TSharedRef<FProbe> Probe = MakeShared<FProbe>();
			Probe->bHost = Args.Contains(TEXT("host"));
			Probe->bQuit = Args.Contains(TEXT("esci"));
			Probe->bSecond = Args.Contains(TEXT("seconda"));
			Report(Probe->bHost ? TEXT("host: aspetto la serata e un ospite") : TEXT("ospite: aspetto di entrare"));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.1f);
		}));
}
