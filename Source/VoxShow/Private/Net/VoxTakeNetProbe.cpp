// La prova delle take in rete (compito 012, Tools/rete.ps1 -SoloTake). Due istanze su questo PC, in rete locale:
//   host:   -ExecCmds="Vox.Ospita, Vox.ProvaTakeRete host"
//   ospite: -ExecCmds="Vox.Entra 127.0.0.1, Vox.ProvaTakeRete esci"
// L'host rifiuta la battuta «rifiutata» («questa battuta non è tua»). L'ospite, appena ha la via con l'host:
//   1. manda una take di 3 s e aspetta che arrivi identica (stessa impronta) e che lo stato della serata la dica;
//   2. ne manda una di 8 s, esce dalla serata a un terzo dell'invio, rientra, e la take deve riprendere da dove
//      l'host l'aveva lasciata, non da capo; dopo il rientro lo stato deve avere tutte e due le take;
//   3. manda la battuta rifiutata: deve fermarsi subito, con il motivo;
//   4. rifà la prima take: quella nuova prende il posto della vecchia.
// Mentre le take viaggiano misura il ping e i giri in cui la linea dell'ospite è satura (in quei giri il motore butta
// la voce): devono restare a zero. Ogni passo scrive una riga «take-rete-prova:», alla fine FATTO o FALLITO.

#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/NetConnection.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "Hash/Blake3.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Net/VoxSessionSubsystem.h"
#include "Net/VoxTakeMail.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

namespace VoxTakeNetProbe
{
	const TCHAR* const RefusedClip = TEXT("rifiutata");
	const TCHAR* const RefusedWhy = TEXT("questa battuta non è tua");

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("take-rete-prova: %s"), *Text);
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

	/** Una take finta ma credibile: un tono che sale, con un po' di fruscio (sempre la stessa per lo stesso seme). */
	TArray<uint8> MakeTake(double Seconds, uint32 Seed)
	{
		TArray<float> Pcm;
		Pcm.SetNumUninitialized(static_cast<int32>(Seconds * FVoxTake::Rate));
		double Phase = 0.0;
		for (int32 I = 0; I < Pcm.Num(); ++I)
		{
			Seed = Seed * 1103515245u + 12345u;
			const double T = static_cast<double>(I) / FVoxTake::Rate;
			Phase += 2.0 * PI * (180.0 + 40.0 * T) / FVoxTake::Rate;
			Pcm[I] = static_cast<float>(0.3 * FMath::Sin(Phase) + 0.01 * (static_cast<double>((Seed >> 8) & 0xffff) / 32768.0 - 1.0));
		}
		return FVoxTake::EncodeWav(Pcm);
	}

	FString HashOf(const TArray<uint8>& Bytes)
	{
		return LexToString(FBlake3::HashBuffer(Bytes.GetData(), Bytes.Num())).Left(40);
	}

	/** Le misure della linea in un tratto della prova. */
	struct FLine
	{
		int32 Ticks = 0;
		int32 Saturated = 0;
		float PingSum = 0.f;
		float PingMax = 0.f;
		int32 Pings = 0;

		float PingAvg() const { return Pings > 0 ? PingSum / Pings : 0.f; }
		FString Text() const
		{
			return FString::Printf(TEXT("ping medio %.0f ms (massimo %.0f), linea satura in %d giri su %d"), PingAvg(), PingMax, Saturated, Ticks);
		}
	};

	class FGuestProbe
	{
	public:
		bool bQuit = false;

		/** Falso quando ha finito. */
		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxTakeMail* Mail = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVoxTakeMail>() : nullptr;
			if (!Mail)
			{
				return Now - Start < 120.0 || End(TEXT("FALLITO (nessuna partita)"));
			}
			// Appena si entra la linea è piena dello stato della casa: quei giri non contano.
			const bool bRemoteLink = Mail->HasLink() && World->GetNetMode() == NM_Client;
			if (bRemoteLink && LinkSince <= 0.0)
			{
				LinkSince = Now;
			}
			else if (!bRemoteLink)
			{
				LinkSince = 0.0;
			}
			if (LinkSince > 0.0 && Now - LinkSince > SettleSeconds)
			{
				Sample(World);
			}
			switch (Step)
			{
			case 0:
				// Prima di entrare si è da soli, host di sé stessi: serve la via con l'host vero.
				if (!Mail->HasLink() || World->GetNetMode() != NM_Client)
				{
					return Now - Start < 90.0 || End(TEXT("FALLITO (la via con l'host non arriva)"));
				}
				Report(FString::Printf(TEXT("via con l'host pronta, linea a %d byte/s; misuro la linea ferma per 2 s"), Speed(World)));
				Next(Now, Quiet);
				return true;
			case 1:
				if (Now - StepStart < SettleSeconds + 2.0)
				{
					return true;
				}
				Report(FString::Printf(TEXT("linea ferma: %s"), *Quiet.Text()));
				TakeA = MakeTake(3.0, 1);
				Mail->Send(TEXT("prova-a"), TakeA);
				Next(Now, DuringA);
				return true;
			case 2:
				return WaitArrived(Mail, World, TEXT("prova-a"), TakeA, Now, DuringA, [this, Mail](double T)
				{
					TakeB = MakeTake(8.0, 2);
					Mail->Send(TEXT("prova-b"), TakeB);
					Next(T, DuringB);
				});
			case 3:
				// A un terzo dell'invio si esce dalla serata.
				if (const FVoxPieceSender* Sending = Mail->FindSending(TEXT("prova-b")))
				{
					if (Sending->GetHave() >= Sending->GetSize() / 3)
					{
						HaveAtLeave = Sending->GetHave();
						Report(FString::Printf(TEXT("esco dalla serata con %lld byte su %lld arrivati all'host"), HaveAtLeave, Sending->GetSize()));
						GEngine->Exec(World, TEXT("Vox.Lascia"));
						Next(Now, DuringB);
					}
					return Now - StepStart < 60.0 || End(TEXT("FALLITO (la seconda take non va avanti)"));
				}
				return End(TEXT("FALLITO (la seconda take è finita prima di uscire)"));
			case 4:
			{
				const UVoxSessionSubsystem* Session = UVoxSessionSubsystem::Get(World);
				if (Now - StepStart < 1.0 || World->GetNetMode() == NM_Client || !Session || Session->GetMode() != EVoxNetMode::Solo || !World->HasBegunPlay())
				{
					return Now - StepStart < 60.0 || End(TEXT("FALLITO (dopo l'uscita non torno da solo)"));
				}
				Report(TEXT("rientro nella serata"));
				GEngine->Exec(World, TEXT("Vox.Entra 127.0.0.1"));
				Next(Now, DuringB);
				return true;
			}
			case 5:
				return WaitArrived(Mail, World, TEXT("prova-b"), TakeB, Now, DuringB, [this, Mail](double T)
				{
					const FVoxTakeSent* B = Mail->FindSent(TEXT("prova-b"));
					const double Extra = B ? static_cast<double>(B->BytesSent - B->Bytes) : 0.0;
					Report(FString::Printf(TEXT("ripresa: %d domande, rimandati %.0f KB (all'uscita l'host ne aveva %.0f KB)"), B ? B->Asks : 0,
						Extra / 1024.0, HaveAtLeave / 1024.0));
					if (!B || B->Asks < 1 || Extra > 0.5 * HaveAtLeave)
					{
						Fail(TEXT("la seconda take è ripartita da capo invece di riprendere"));
					}
					Mail->Send(RefusedClip, MakeTake(1.0, 3));
					Next(T, Quiet);
				});
			case 6:
			{
				const FVoxTakeSent* R = Mail->FindSent(RefusedClip);
				if (!R || R->State == EVoxSendState::Sending)
				{
					return Now - StepStart < 10.0 || End(TEXT("FALLITO (la battuta rifiutata non torna)"));
				}
				const bool bOk = R->State == EVoxSendState::Refused && R->Error == RefusedWhy && Now - StepStart < 2.0;
				Report(FString::Printf(TEXT("battuta rifiutata: %s in %.2f s, «%s»"), bOk ? TEXT("ferma subito") : TEXT("SBAGLIATO"), Now - StepStart, *R->Error));
				if (!bOk)
				{
					Fail(TEXT("il rifiuto non ha fermato l'invio come doveva"));
				}
				TakeA2 = MakeTake(3.0, 4);
				Mail->Send(TEXT("prova-a"), TakeA2);
				Next(Now, DuringA);
				return true;
			}
			case 7:
				return WaitArrived(Mail, World, TEXT("prova-a"), TakeA2, Now, DuringA, [this, World](double T)
				{
					const AVoxPlayerState* Me = MyState(World);
					const int32 Count = Me ? Me->GetTakes().Num() : 0;
					Report(FString::Printf(TEXT("take rifatta: nello stato %d take, la prima ha l'impronta nuova"), Count));
					if (Count != 2)
					{
						Fail(FString::Printf(TEXT("nello stato ci sono %d take invece di 2"), Count));
					}
					Step = 8;
				});
			default:
			{
				const bool bLineOk = DuringA.Saturated == 0 && DuringB.Saturated == 0 && DuringA.PingAvg() < Quiet.PingAvg() + 50.f;
				if (!bLineOk)
				{
					Fail(FString::Printf(TEXT("la linea non è rimasta libera (%s; %s)"), *DuringA.Text(), *DuringB.Text()));
				}
				return End(Failure.IsEmpty() ? FString::Printf(TEXT("FATTO, %s"), *Summary) : FString::Printf(TEXT("FALLITO (%s), %s"), *Failure, *Summary));
			}
			}
		}

		double Start = FPlatformTime::Seconds();

	private:
		AVoxPlayerState* MyState(UWorld* World) const
		{
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			return PC ? PC->GetPlayerState<AVoxPlayerState>() : nullptr;
		}

		int32 Speed(UWorld* World) const
		{
			UNetDriver* Driver = World ? World->GetNetDriver() : nullptr;
			return Driver && Driver->ServerConnection ? Driver->ServerConnection->CurrentNetSpeed : 0;
		}

		void Sample(UWorld* World)
		{
			if (!Line)
			{
				return;
			}
			UNetDriver* Driver = World ? World->GetNetDriver() : nullptr;
			UNetConnection* Connection = Driver ? Driver->ServerConnection.Get() : nullptr;
			if (!Connection)
			{
				return;
			}
			++Line->Ticks;
			if (!Connection->IsNetReady())
			{
				++Line->Saturated;
			}
			if (const AVoxPlayerState* Me = MyState(World))
			{
				const float Ping = Me->GetPingInMilliseconds();
				Line->PingSum += Ping;
				Line->PingMax = FMath::Max(Line->PingMax, Ping);
				++Line->Pings;
			}
		}

		void Next(double Now, FLine& Measure)
		{
			++Step;
			StepStart = Now;
			Line = &Measure;
		}

		void Fail(const FString& Why)
		{
			Report(FString::Printf(TEXT("ERRORE: %s"), *Why));
			if (Failure.IsEmpty())
			{
				Failure = Why;
			}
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

		/** Aspetta che la take arrivi identica e che lo stato della serata la dica, poi Then. */
		bool WaitArrived(UVoxTakeMail* Mail, UWorld* World, const TCHAR* Clip, const TArray<uint8>& Bytes, double Now, FLine& Measure,
			TFunction<void(double)> Then)
		{
			const FVoxTakeSent* Sent = Mail->FindSent(Clip);
			if (!Sent || Sent->State == EVoxSendState::Sending)
			{
				return Now - StepStart < 90.0 || End(FString::Printf(TEXT("FALLITO (la battuta %s non arriva)"), Clip));
			}
			if (Sent->State != EVoxSendState::Done)
			{
				return End(FString::Printf(TEXT("FALLITO (la battuta %s: %s)"), Clip, *Sent->Error));
			}
			const FString Want = HashOf(Bytes);
			const AVoxPlayerState* Me = MyState(World);
			const FVoxTakeArrived* InState = Me ? Me->FindTake(Clip) : nullptr;
			if (!InState || InState->Hash != Sent->Hash)
			{
				// Lo stato arriva con la replica: un attimo dopo la conferma.
				if (!Arriving)
				{
					Arriving = Now;
				}
				return Now - Arriving < 5.0 || End(FString::Printf(TEXT("FALLITO (lo stato non dice la battuta %s)"), Clip));
			}
			Arriving = 0.0;
			const bool bSame = Sent->Hash == Want;
			Report(FString::Printf(TEXT("battuta %s arrivata %s: %.0f KB in %.1f s (%.0f KB/s), %d pezzi; %s"), Clip,
				bSame ? TEXT("identica") : TEXT("DIVERSA"), Sent->Bytes / 1024.0, Sent->Seconds,
				Sent->Seconds > 0.0 ? Sent->Bytes / 1024.0 / Sent->Seconds : 0.0, Sent->Pieces, *Measure.Text()));
			if (!bSame)
			{
				Fail(FString::Printf(TEXT("la battuta %s è arrivata diversa"), Clip));
			}
			if (Summary.IsEmpty())
			{
				Summary = FString::Printf(TEXT("take di %.0f KB in %.1f s (%.0f KB/s)"), Sent->Bytes / 1024.0, Sent->Seconds,
					Sent->Seconds > 0.0 ? Sent->Bytes / 1024.0 / Sent->Seconds : 0.0);
			}
			else if (FCString::Strcmp(Clip, TEXT("prova-b")) == 0)
			{
				Summary += FString::Printf(TEXT(", ripresa dopo l'uscita in %.1f s"), Sent->Seconds);
			}
			Then(Now);
			return true;
		}

		static constexpr double SettleSeconds = 3.0;

		int32 Step = 0;
		double StepStart = 0.0;
		double LinkSince = 0.0;
		double Arriving = 0.0;
		int64 HaveAtLeave = 0;
		FLine* Line = nullptr;
		FLine Quiet;
		FLine DuringA;
		FLine DuringB;
		TArray<uint8> TakeA;
		TArray<uint8> TakeB;
		TArray<uint8> TakeA2;
		FString Failure;
		FString Summary;
	};

	FAutoConsoleCommandWithWorldAndArgs TakeNetProbeCommand(TEXT("Vox.ProvaTakeRete"),
		TEXT("La prova delle take in rete (Tools/rete.ps1 -SoloTake). Sull'host: Vox.ProvaTakeRete host; sull'ospite: Vox.ProvaTakeRete [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (Args.Contains(TEXT("host")))
			{
				// La serata (compito 015) mette la sua Policy quando la partita in rete comincia: questa prova la
				// sostituisce dopo, così tiene qualsiasi battuta tranne «rifiutata».
				const double Since = FPlatformTime::Seconds();
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Since](float)
				{
					UWorld* Host = GameWorld();
					UVoxTakeMail* Mail = UVoxTakeMail::Get(Host);
					if (!Mail || Host->GetNetMode() != NM_ListenServer || !Host->HasBegunPlay())
					{
						if (FPlatformTime::Seconds() - Since > 120.0)
						{
							Report(TEXT("FERMO, la serata non si apre"));
							return false;
						}
						return true;
					}
					Mail->Policy = [](const APlayerState*, const FString& Clip)
					{
						return Clip == RefusedClip ? FString(RefusedWhy) : FString();
					};
					Mail->PolicyOwner = nullptr;
					Report(TEXT("host pronto: tiene le take e rifiuta la battuta «rifiutata»"));
					return false;
				}), 0.2f);
				return;
			}
			Report(TEXT("aspetto la via con l'host"));
			TSharedRef<FGuestProbe> Probe = MakeShared<FGuestProbe>();
			Probe->bQuit = Args.Contains(TEXT("esci"));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}));
		}));
}
