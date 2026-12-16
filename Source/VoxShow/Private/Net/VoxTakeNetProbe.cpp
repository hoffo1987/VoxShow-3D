// La prova delle take in rete (compito 012, Tools/rete.ps1 -SoloTake). Due istanze su questo PC, in rete locale:
//   host:   -ExecCmds="Vox.Ospita, Vox.ProvaTakeRete host"
//   ospite: -ExecCmds="Vox.Entra 127.0.0.1, Vox.ProvaTakeRete esci"
// L'host rifiuta la battuta «rifiutata» («questa battuta non è tua») e manda una take sua, che gli arriva da sé.
// L'ospite, appena ha la via con l'host (la serata A):
//   1. manda una take di 3 s e aspetta che arrivi identica (stessa impronta) e che lo stato della serata la dica;
//   2. ne manda una di 8 s; a un terzo dell'invio la via cade (per finta) e proprio allora finisce un'altra take,
//      «fuori»: è della serata A. Esce dalla serata, e da solo (un'altra serata) le due take non mandano un byte;
//      rientra in A, e la take di 8 s riprende da dove l'host l'aveva lasciata, non da capo; «fuori» arriva ad A;
//   3. manda la battuta rifiutata: deve fermarsi subito, con il motivo; poi un WAV vuoto e uno troncato: l'host li
//      rifiuta («WAV non valido»);
//   4. rifà la prima take: quella nuova prende il posto della vecchia; nello stato ci sono le sue 3 take;
//   5. manda «riapri»: l'host chiude la serata e ne apre un'altra (B) allo stesso indirizzo. Prima che chiuda la via
//      cade per finta e finisce «fuori2», della serata A. In B «fuori2» non manda un byte, lo stato dell'ospite è
//      vuoto, e una take nuova arriva.
// L'host, quando chiude A e apre B (stesso PC, stessa chiave), non deve ritrovarsi le take di A.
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
#include "Misc/Guid.h"
#include "Net/VoxSessionSubsystem.h"
#include "Net/VoxTakeMail.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

namespace VoxTakeNetProbe
{
	const TCHAR* const RefusedClip = TEXT("rifiutata");
	const TCHAR* const RefusedWhy = TEXT("questa battuta non è tua");
	/** Quando arriva questa, l'host chiude la serata e ne apre un'altra. */
	const TCHAR* const ReopenClip = TEXT("riapri");
	/** Finita con la via caduta prima che l'host chiuda: non deve mai arrivare alla serata dopo. */
	const TCHAR* const StrandedClip = TEXT("fuori2");
	const TCHAR* const InBClip = TEXT("dentro-b");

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

	AVoxPlayerState* MyState(UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		return PC ? PC->GetPlayerState<AVoxPlayerState>() : nullptr;
	}

	EVoxNetMode ModeOf(UWorld* World)
	{
		const UVoxSessionSubsystem* Session = UVoxSessionSubsystem::Get(World);
		return Session ? Session->GetMode() : EVoxNetMode::Solo;
	}

	FString Short(const FString& Evening)
	{
		return Evening.Left(8);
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
			// Appena si entra la linea è piena dello stato della casa: quei giri non contano. Mentre ci si collega il mondo
			// dice già «client», ma la via è ancora quella di quando si era da soli: conta solo una via in rete.
			const bool bRemoteLink = Mail->HasLink() && World->GetNetMode() == NM_Client && Mail->GetLinkHost() != TEXT("locale");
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
				if (!bRemoteLink)
				{
					return Now - Start < 90.0 || End(TEXT("FALLITO (la via con l'host non arriva)"));
				}
				EveningA = Mail->GetSendEvening();
				Report(FString::Printf(TEXT("via con l'host pronta (serata %s), linea a %d byte/s; misuro la linea ferma per 2 s"), *Short(EveningA), Speed(World)));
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
				// A un terzo dell'invio la via cade (per finta), e proprio allora finisce un'altra take; poi si esce.
				if (const FVoxPieceSender* Sending = Mail->FindSending(TEXT("prova-b")))
				{
					if (Sending->GetHave() >= Sending->GetSize() / 3)
					{
						HaveAtLeave = Sending->GetHave();
						SentAtLeave = Sending->GetBytesSent();
						Mail->SimulateLinkLost();
						TakeF = MakeTake(2.0, 5);
						Mail->Send(TEXT("fuori"), TakeF);
						Report(FString::Printf(TEXT("esco dalla serata con %lld byte su %lld arrivati all'host; la take «fuori» è finita a via caduta, per la serata %s"),
							HaveAtLeave, Sending->GetSize(), *Short(Mail->GetSendEvening())));
						if (Mail->GetSendEvening() != EveningA)
						{
							Fail(TEXT("a via caduta la take non è legata alla serata di prima"));
						}
						GEngine->Exec(World, TEXT("Vox.Lascia"));
						Next(Now, DuringB);
					}
					return Now - StepStart < 60.0 || End(TEXT("FALLITO (la seconda take non va avanti)"));
				}
				return End(TEXT("FALLITO (la seconda take è finita prima di uscire)"));
			case 4:
			{
				// Da soli si è in un'altra serata: le take di A aspettano, senza mandare un byte.
				if (World->GetNetMode() == NM_Client || ModeOf(World) != EVoxNetMode::Solo || !World->HasBegunPlay() || !Mail->HasLink())
				{
					SoloSince = 0.0;
					return Now - StepStart < 60.0 || End(TEXT("FALLITO (dopo l'uscita non torno da solo)"));
				}
				if (SoloSince <= 0.0)
				{
					SoloSince = Now;
				}
				if (Now - SoloSince < 3.0)
				{
					return true;
				}
				const FVoxPieceSender* B = Mail->FindSending(TEXT("prova-b"));
				const FVoxPieceSender* F = Mail->FindSending(TEXT("fuori"));
				const bool bStill = B && F && B->GetBytesSent() == SentAtLeave && F->GetBytesSent() == 0;
				Report(FString::Printf(TEXT("da soli (serata %s) le take di A %s: prova-b %lld byte mandati, fuori %lld"), *Short(Mail->GetSendEvening()),
					bStill ? TEXT("restano ferme") : TEXT("SONO ANDATE AVANTI"), B ? B->GetBytesSent() : -1, F ? F->GetBytesSent() : -1));
				if (!bStill)
				{
					Fail(TEXT("da soli una take della serata A è andata avanti"));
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
					Next(T, DuringB);
				});
			case 6:
				return WaitArrived(Mail, World, TEXT("fuori"), TakeF, Now, DuringB, [this, Mail](double T)
				{
					Report(TEXT("la take finita a via caduta è arrivata alla sua serata"));
					Mail->Send(RefusedClip, MakeTake(1.0, 3));
					Next(T, Quiet);
				});
			case 7:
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
				Mail->Send(TEXT("vuota"), FVoxTake::EncodeWav({}));
				TArray<uint8> Cut = MakeTake(1.0, 6);
				Cut.SetNum(Cut.Num() / 2);
				Mail->Send(TEXT("troncata"), MoveTemp(Cut));
				Next(Now, Quiet);
				return true;
			}
			case 8:
			{
				const FVoxTakeSent* Empty = Mail->FindSent(TEXT("vuota"));
				const FVoxTakeSent* Cut = Mail->FindSent(TEXT("troncata"));
				if (!Empty || !Cut || Empty->State == EVoxSendState::Sending || Cut->State == EVoxSendState::Sending)
				{
					return Now - StepStart < 20.0 || End(TEXT("FALLITO (i WAV sbagliati non tornano)"));
				}
				const bool bOk = Empty->State == EVoxSendState::Refused && Empty->Error.StartsWith(TEXT("WAV non valido"))
					&& Cut->State == EVoxSendState::Refused && Cut->Error.StartsWith(TEXT("WAV non valido"));
				Report(FString::Printf(TEXT("WAV vuoto e troncato: %s («%s»; «%s»)"), bOk ? TEXT("rifiutati") : TEXT("SBAGLIATO"), *Empty->Error, *Cut->Error));
				if (!bOk)
				{
					Fail(TEXT("l'host ha tenuto un WAV vuoto o troncato"));
				}
				TakeA2 = MakeTake(3.0, 4);
				Mail->Send(TEXT("prova-a"), TakeA2);
				Next(Now, DuringA);
				return true;
			}
			case 9:
				return WaitArrived(Mail, World, TEXT("prova-a"), TakeA2, Now, DuringA, [this, World, Mail](double T)
				{
					const AVoxPlayerState* Me = MyState(World);
					const int32 Count = Me ? Me->GetTakes().Num() : 0;
					Report(FString::Printf(TEXT("take rifatta: nello stato %d take, la prima ha l'impronta nuova"), Count));
					// prova-a (rifatta), prova-b e fuori: prova-a c'era già prima di uscire, l'host l'ha ridata al rientro.
					if (Count != 3)
					{
						Fail(FString::Printf(TEXT("nello stato ci sono %d take invece di 3"), Count));
					}
					Mail->Send(ReopenClip, MakeTake(0.5, 7));
					Next(T, Quiet);
				});
			case 10:
			{
				const FVoxTakeSent* R = Mail->FindSent(ReopenClip);
				if (!R || R->State == EVoxSendState::Sending)
				{
					return Now - StepStart < 20.0 || End(TEXT("FALLITO («riapri» non arriva)"));
				}
				// L'host chiuderà la serata: prima, la via cade per finta e finisce una take della serata A.
				Mail->SimulateLinkLost();
				Mail->Send(StrandedClip, MakeTake(1.0, 8));
				Report(FString::Printf(TEXT("l'host chiude la serata %s; la take «%s» finisce a via caduta"), *Short(EveningA), StrandedClip));
				Next(Now, Quiet);
				return true;
			}
			case 11:
			{
				// Da soli si riprova a entrare finché c'è la serata nuova (l'host chiude e riapre).
				const EVoxNetMode Mode = ModeOf(World);
				const bool bInB = bRemoteLink && Mail->GetSendEvening() != EveningA;
				if (bInB)
				{
					EveningB = Mail->GetSendEvening();
					Report(FString::Printf(TEXT("entrato nella serata nuova %s, allo stesso indirizzo"), *Short(EveningB)));
					Next(Now, Quiet);
					return true;
				}
				if (Mode == EVoxNetMode::Solo && World->HasBegunPlay() && World->GetNetMode() != NM_Client && Now - LastTry > 4.0)
				{
					LastTry = Now;
					GEngine->Exec(World, TEXT("Vox.Entra 127.0.0.1"));
				}
				return Now - StepStart < 120.0 || End(TEXT("FALLITO (la serata nuova non arriva)"));
			}
			case 12:
			{
				if (Now - StepStart < 4.0)
				{
					return true;
				}
				const FVoxPieceSender* Stranded = Mail->FindSending(StrandedClip);
				const AVoxPlayerState* Me = MyState(World);
				const int32 Count = Me ? Me->GetTakes().Num() : -1;
				const bool bStill = Stranded && Stranded->GetBytesSent() == 0;
				Report(FString::Printf(TEXT("nella serata nuova «%s» %s (%lld byte mandati), nello stato %d take"), StrandedClip,
					bStill ? TEXT("resta ferma") : TEXT("È ANDATA AVANTI"), Stranded ? Stranded->GetBytesSent() : -1, Count));
				if (!bStill)
				{
					Fail(TEXT("una take della serata A ha mandato byte alla serata B"));
				}
				if (Count != 0)
				{
					Fail(TEXT("nella serata nuova lo stato ha le take di prima"));
				}
				// «Ho finito» nella serata nuova conta solo le sue take: quella ferma della serata A non lo blocca.
				Report(FString::Printf(TEXT("take in viaggio: %s in tutto, %s verso la serata nuova"), Mail->IsSending() ? TEXT("sì") : TEXT("no"),
					Mail->IsSendingTo(EveningB) ? TEXT("sì") : TEXT("no")));
				if (!Mail->IsSending() || Mail->IsSendingTo(EveningB) || !Mail->IsSendingTo(EveningA))
				{
					Fail(TEXT("la take ferma della serata A conta per la serata nuova"));
				}
				TakeInB = MakeTake(1.0, 10);
				Mail->Send(InBClip, TakeInB);
				Next(Now, DuringA);
				return true;
			}
			case 13:
				return WaitArrived(Mail, World, InBClip, TakeInB, Now, DuringA, [this](double T)
				{
					Step = 14;
				});
			default:
			{
				if (Mail->IsSendingTo(EveningB))
				{
					Fail(TEXT("arrivata la take della serata nuova, risulta ancora in viaggio"));
				}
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
		double SoloSince = 0.0;
		double LastTry = 0.0;
		int64 HaveAtLeave = 0;
		int64 SentAtLeave = 0;
		FLine* Line = nullptr;
		FLine Quiet;
		FLine DuringA;
		FLine DuringB;
		TArray<uint8> TakeA;
		TArray<uint8> TakeB;
		TArray<uint8> TakeF;
		TArray<uint8> TakeA2;
		TArray<uint8> TakeInB;
		FString EveningA;
		FString EveningB;
		FString Failure;
		FString Summary;
	};

	/** L'host: rifiuta «rifiutata», manda una take sua, e quando arriva «riapri» chiude la serata e ne apre un'altra. */
	class FHostProbe
	{
	public:
		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxTakeMail* Mail = UVoxTakeMail::Get(World);
			const bool bListening = Mail && World->GetNetMode() == NM_ListenServer && World->HasBegunPlay() && Mail->HasLink();
			if (Now - Start > 300.0)
			{
				return End(FString::Printf(TEXT("FALLITO (fermo al passo %d dell'host)"), Step));
			}
			switch (Step)
			{
			case 0:
				if (!bListening)
				{
					return true;
				}
				SetPolicy(Mail);
				Listen(Mail);
				EveningA = Mail->GetEveningId();
				Report(FString::Printf(TEXT("host pronto (serata %s): tiene le take e rifiuta la battuta «rifiutata»"), *Short(EveningA)));
				HostTake = MakeTake(1.0, 9);
				Mail->Send(TEXT("host-a"), HostTake);
				++Step;
				return true;
			case 1:
			{
				const FVoxTakeSent* Sent = Mail ? Mail->FindSent(TEXT("host-a")) : nullptr;
				const AVoxPlayerState* Me = MyState(World);
				if (!Sent || Sent->State == EVoxSendState::Sending || !Me || !Me->FindTake(TEXT("host-a")))
				{
					return true;
				}
				Report(FString::Printf(TEXT("la take dell'host è arrivata all'host stesso: nello stato %d take"), Me->GetTakes().Num()));
				++Step;
				return true;
			}
			case 2:
				if (ReopenAt <= 0.0 || Now - ReopenAt < 1.0)
				{
					return true;
				}
				Report(TEXT("arrivata «riapri»: chiudo la serata"));
				GEngine->Exec(World, TEXT("Vox.Lascia"));
				++Step;
				return true;
			case 3:
			{
				if (!World || World->GetNetMode() != NM_Standalone || !World->HasBegunPlay() || ModeOf(World) != EVoxNetMode::Solo || !MyState(World))
				{
					return true;
				}
				const int32 Count = MyState(World)->GetTakes().Num();
				Report(FString::Printf(TEXT("da solo, serata %s: nello stato %d take"), Mail ? *Short(Mail->GetEveningId()) : TEXT("?"), Count));
				if (Count != 0)
				{
					Fail(TEXT("da solo l'host si è ritrovato le take della serata di prima"));
				}
				GEngine->Exec(World, TEXT("Vox.Ospita"));
				++Step;
				return true;
			}
			case 4:
			{
				if (!bListening || !MyState(World))
				{
					return true;
				}
				SetPolicy(Mail);
				Listen(Mail);
				const int32 Count = MyState(World)->GetTakes().Num();
				Report(FString::Printf(TEXT("serata nuova %s aperta allo stesso indirizzo: nello stato dell'host %d take"), *Short(Mail->GetEveningId()), Count));
				if (Count != 0)
				{
					Fail(TEXT("nella serata nuova l'host si è ritrovato le take di quella di prima"));
				}
				if (Mail->GetEveningId() == EveningA)
				{
					Fail(TEXT("la serata nuova ha lo stesso id di quella di prima"));
				}
				++Step;
				return true;
			}
			case 5:
				if (!bInB)
				{
					return true;
				}
				return End(Failure.IsEmpty() ? FString(TEXT("FATTO host: la serata nuova non eredita le take e non riceve quelle della serata di prima"))
					: FString::Printf(TEXT("FALLITO host (%s)"), *Failure));
			default:
				return false;
			}
		}

		double Start = FPlatformTime::Seconds();

	private:
		/** La serata (compito 015) mette la sua Policy quando la partita in rete comincia: questa prova la sostituisce dopo. */
		void SetPolicy(UVoxTakeMail* Mail)
		{
			Mail->Policy = [](const APlayerState*, const FString& Clip)
			{
				return Clip == RefusedClip ? FString(RefusedWhy) : FString();
			};
			Mail->PolicyOwner = nullptr;
		}

		void Listen(UVoxTakeMail* Mail)
		{
			Mail->OnArrived.Remove(Arrived);
			TWeakPtr<FHostProbe> Weak = Self;
			Arrived = Mail->OnArrived.AddLambda([Weak](APlayerState*, const FVoxTakeArrived& Take)
			{
				const TSharedPtr<FHostProbe> Pinned = Weak.Pin();
				if (!Pinned.IsValid())
				{
					return;
				}
				if (Take.Clip == ReopenClip && Pinned->ReopenAt <= 0.0)
				{
					Pinned->ReopenAt = FPlatformTime::Seconds();
				}
				else if (Take.Clip == StrandedClip)
				{
					Pinned->Fail(TEXT("una take della serata di prima è arrivata alla serata nuova"));
				}
				else if (Take.Clip == InBClip)
				{
					Pinned->bInB = true;
				}
			});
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
			if (UVoxTakeMail* Mail = UVoxTakeMail::Get(GameWorld()))
			{
				Mail->OnArrived.Remove(Arrived);
			}
			Step = 99;
			return false;
		}

	public:
		TWeakPtr<FHostProbe> Self;

	private:
		int32 Step = 0;
		double ReopenAt = 0.0;
		bool bInB = false;
		FString EveningA;
		FString Failure;
		TArray<uint8> HostTake;
		FDelegateHandle Arrived;
	};

	FAutoConsoleCommandWithWorldAndArgs TakeNetProbeCommand(TEXT("Vox.ProvaTakeRete"),
		TEXT("La prova delle take in rete (Tools/rete.ps1 -SoloTake). Sull'host: Vox.ProvaTakeRete host; sull'ospite: Vox.ProvaTakeRete [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (Args.Contains(TEXT("host")))
			{
				TSharedRef<FHostProbe> Host = MakeShared<FHostProbe>();
				Host->Self = Host;
				Report(TEXT("host: aspetto la serata"));
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Host](float)
				{
					return Host->Tick();
				}), 0.1f);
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
