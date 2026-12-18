// La prova della voce in rete (Tools/rete.ps1). Si lancia sull'host insieme alla serata:
//   -ExecCmds="Vox.Ospita, Vox.ProvaVoceRete"
// Entrambi partono nel foyer. L'host entra nello studio 01, chiude la porta, la riapre, poi mette l'ospite
// ON AIR e lo toglie, due secondi per passo. Ogni passo scrive una riga «voce-rete:»; quello che succede alla voce lo
// scrivono le righe «voce:» dell'host (chi arriva a chi in rete) e dell'ospite (come sente l'host). Non serve un
// microfono: si prova chi deve sentire chi, non il suono (quello lo prova Tools/voce.ps1).

#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"

namespace
{
	constexpr double StepSeconds = 2.0;
	constexpr double WaitGuestSeconds = 120.0;

	UWorld* FindHostWorld()
	{
		if (!GEngine)
		{
			return nullptr;
		}
		for (const FWorldContext& Context : GEngine->GetWorldContexts())
		{
			UWorld* World = Context.World();
			if (World && (Context.WorldType == EWorldType::Game || Context.WorldType == EWorldType::PIE)
				&& World->GetNetMode() == NM_ListenServer && World->HasBegunPlay())
			{
				return World;
			}
		}
		return nullptr;
	}

	void NetReport(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("voce-rete: %s"), *Text);
	}

	// Il server senza rendering deve avere gli stessi luoghi e passaggi della visita in prima persona.
	bool CheckHouse(const FVoxAcoustics& Graph)
	{
		if (Graph.GetSpaces().Num() != 14 || Graph.GetPortals().Num() != 13) { return false; }
		auto Passage = [&Graph](FName From, FName To, FName Reverb, bool bLeaf, const FVector& Into)
		{
			const FVoxSpace* Room = Graph.FindSpace(To);
			const FVoxPortal* Portal = Graph.FindPortal(To);
			if (!Room || Room->Reverb != Reverb || !Portal || Portal->SpaceA != From || Portal->SpaceB != To ||
				Portal->bHasDoor != bLeaf || !Portal->Normal.Equals(Into, .01)) { return false; }
			// Sulla scala le orecchie attraversano la quota zero all'altezza del passaggio.
			const FVector Delta = Into * 95. + FVector(0, 0, To == TEXT("cinema") ? -72. : 0.);
			return Graph.SpaceAt(Portal->Center - Delta) == From && Graph.SpaceAt(Portal->Center + Delta) == To;
		};
		for (int32 Index = 1; Index <= 8; ++Index)
		{
			const bool bLeft = Index <= 4;
			const FName Id(*FString::Printf(TEXT("stanza_%d"), Index));
			if (!Passage(bLeft ? TEXT("corridoio_sx") : TEXT("corridoio_dx"), Id, TEXT("studio"), true,
				FVector(0, bLeft ? -1 : 1, 0))) { return false; }
		}
		return Passage(TEXT("foyer"), TEXT("corridoio_sx"), TEXT("corridoio"), false, FVector::ForwardVector)
			&& Passage(TEXT("foyer"), TEXT("corridoio_dx"), TEXT("corridoio"), false, FVector::ForwardVector)
			&& Passage(TEXT("corridoio_sx"), TEXT("ristoro"), TEXT("ristoro"), false, FVector::ForwardVector)
			&& Passage(TEXT("corridoio_dx"), TEXT("proiettore"), TEXT("proiettore"), true, FVector::ForwardVector)
			&& Passage(TEXT("proiettore"), TEXT("cinema"), TEXT("cinema"), false, -FVector::RightVector);
	}

	class FNetVoiceProbe
	{
	public:
		/** Falso quando ha finito. */
		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			if (Step == 0)
			{
				return WaitGuest(Now);
			}
			if (Now - StepStart < StepSeconds)
			{
				return true;
			}
			if (!Door.IsValid() || !Guest.IsValid() || !Guest->GetPawn() || !Host.IsValid())
			{
				NetReport(TEXT("FERMO, l'ospite o la porta non ci sono più"));
				return false;
			}
			StepStart = Now;
			switch (Step++)
			{
			case 1:
				Door->SetState(EVoxDoorState::Closed);
				NetReport(TEXT("porta chiusa"));
				return true;
			case 2:
				Door->SetState(EVoxDoorState::Open);
				NetReport(TEXT("porta riaperta"));
				return true;
			case 3:
				Guest->SetOnAir(true);
				NetReport(TEXT("l'ospite va ON AIR"));
				return true;
			case 4:
				Guest->SetOnAir(false);
				NetReport(TEXT("l'ospite non è più ON AIR"));
				return true;
			case 5:
				// Due posizioni distinte. L'ospite muove il portone e vede la spia dell'host.
				Host->SetOnAir(true);
				if (!Guest->GetPawn()->TeleportTo(FVector(-1035,0,93),FRotator(0,180,0)))
				{
					NetReport(TEXT("FERMO, accesso al portone ostruito"));
					return false;
				}
				return true;
			case 6:
				Host->SetOnAir(false);
				if (!Guest->GetPawn()->TeleportTo(Arrival,FRotator::ZeroRotator))
				{
					NetReport(TEXT("FERMO, ritorno nel foyer ostruito"));
					return false;
				}
				return true;
			default:
				NetReport(TEXT("FATTO"));
				return false;
			}
		}

	private:
		bool WaitGuest(double Now)
		{
			if (Now - Start > WaitGuestSeconds)
			{
				NetReport(FString::Printf(TEXT("FERMO, nessun ospite in %.0f s"), WaitGuestSeconds));
				return false;
			}
			UWorld* World = FindHostWorld();
			AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
			APlayerController* HostPC = World ? GEngine->GetFirstLocalPlayerController(World) : nullptr;
			APawn* HostPawn = HostPC ? HostPC->GetPawn() : nullptr;
			if (!GameState || !HostPawn || GameState->PlayerArray.Num() < 2)
			{
				return true;
			}
			AVoxPlayerState* Other = nullptr;
			for (APlayerState* State : GameState->PlayerArray)
			{
				if (State && State != HostPC->PlayerState && State->GetPawn())
				{
					Other = Cast<AVoxPlayerState>(State);
				}
			}
			// Il server crea il corpo già all'ingresso. Sul client la casa può impiegare
			// più dei due secondi del primo passo a caricarsi. Attendi la sua conferma.
			const APlayerController* GuestPC = Other ? Cast<APlayerController>(Other->GetPawn()->GetController()) : nullptr;
			if (!GuestPC || GuestPC->AcknowledgedPawn != Other->GetPawn())
			{
				return true;
			}
			UVoxVoiceSubsystem* Voice = World->GetSubsystem<UVoxVoiceSubsystem>();
			AVoxDoor* RoomDoor = Voice ? Voice->FindDoor(TEXT("stanza_1")) : nullptr;
			if (!RoomDoor || !CheckHouse(Voice->GetAcoustics()))
			{
				NetReport(TEXT("FERMO, controllare le due ali, gli otto studi e la scala nella mappa generata"));
				return false;
			}
			const FVoxAcoustics& Graph = Voice->GetAcoustics();
			const FVector GuestEar = Other->GetPawn()->GetPawnViewLocation();
			if (Graph.SpaceAt(HostPawn->GetPawnViewLocation()) != TEXT("foyer") || Graph.SpaceAt(GuestEar) != TEXT("foyer"))
			{
				NetReport(TEXT("FERMO, i giocatori devono partire nel foyer"));
				return false;
			}
			NetReport(TEXT("due giocatori nel foyer, 14 luoghi e 13 passaggi verificati"));
			// Stesso punto libero della visita. Il centro dello studio è occupato dalla postazione.
			const FVector Inward = RoomDoor->GetIntoRoom();
			const FVector Spot = RoomDoor->GetActorLocation() + Inward * 143.
				+ FVector(0, 0, HostPawn->GetSimpleCollisionHalfHeight() + 5.f);
			RoomDoor->SetState(EVoxDoorState::Open);
			if (!HostPawn->TeleportTo(Spot, (-Inward).Rotation()) || Graph.SpaceAt(HostPawn->GetPawnViewLocation()) != RoomDoor->SpaceB)
			{
				NetReport(TEXT("FERMO, ingresso nello studio 01 ostruito"));
				return false;
			}
			const FVoxHearing Heard = Graph.Hear({ GuestEar, NAME_None, false }, { HostPawn->GetPawnViewLocation(), NAME_None, false });
			const FVoxPortal* Mouth = Graph.FindPortal(RoomDoor->SpaceA);
			if (!Mouth || Heard.Portals != 2 || Heard.Doors != 1 || Heard.Gain <= 0.f ||
				!Heard.Apparent.Equals(Mouth->Center, .1))
			{
				NetReport(TEXT("FERMO, la voce deve arrivare al foyer dall'imbocco dell'ala sinistra"));
				return false;
			}
			Door = RoomDoor;
			Guest = Other;
			Host = Cast<AVoxPlayerState>(HostPC->PlayerState);
			Arrival = Other->GetPawn()->GetActorLocation();
			NetReport(FString::Printf(TEXT("l'host entra in %s, la porta è aperta, l'ospite è nel foyer"), *RoomDoor->SpaceB.ToString()));
			Step = 1;
			StepStart = Now;
			return true;
		}

		int32 Step = 0;
		double Start = FPlatformTime::Seconds();
		double StepStart = 0.0;
		TWeakObjectPtr<AVoxDoor> Door;
		TWeakObjectPtr<AVoxPlayerState> Guest;
		TWeakObjectPtr<AVoxPlayerState> Host;
		FVector Arrival = FVector::ZeroVector;
	};

	FAutoConsoleCommand NetVoiceProbeCommand(TEXT("Vox.ProvaVoceRete"),
		TEXT("La prova della voce in rete (Tools/rete.ps1), sull'host: porta chiusa e riaperta, ospite ON AIR."),
		FConsoleCommandDelegate::CreateLambda([]()
		{
			NetReport(TEXT("aspetto un ospite"));
			TSharedRef<FNetVoiceProbe> Probe = MakeShared<FNetVoiceProbe>();
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.1f);
		}));
}
