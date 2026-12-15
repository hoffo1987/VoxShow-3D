// La prova della voce in rete (Tools/rete.ps1). Si lancia sull'host insieme alla serata:
//   -ExecCmds="Vox.Ospita, Vox.ProvaVoceRete"
// Appena c'è un ospite: l'host entra nella prima sala di doppiaggio, chiude la porta, la riapre, poi mette l'ospite
// ON AIR e lo toglie, due secondi per passo. Ogni passo scrive una riga «voce-rete:»; quello che succede alla voce lo
// scrivono le righe «voce:» dell'host (chi arriva a chi in rete) e dell'ospite (come sente l'host). Non serve un
// microfono: si prova chi deve sentire chi, non il suono (quello lo prova Tools/voce.ps1).

#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"
#include "World/VoxRoom.h"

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
			if (!Door.IsValid() || !Guest.IsValid())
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
			if (!Other)
			{
				return true;
			}
			AVoxRoom* Room = nullptr;
			AVoxDoor* RoomDoor = nullptr;
			for (TActorIterator<AVoxDoor> It(World); It && !RoomDoor; ++It)
			{
				if (!It->bHasLeaf)
				{
					continue;
				}
				for (TActorIterator<AVoxRoom> R(World); R; ++R)
				{
					if (R->RoomId == It->SpaceB && R->Kind == FName(TEXT("dubbing")))
					{
						Room = *R;
						RoomDoor = *It;
						break;
					}
				}
			}
			if (!RoomDoor)
			{
				NetReport(TEXT("FERMO, nella mappa non c'è una sala di doppiaggio con la porta (Tools/genera_mappa.ps1)"));
				return false;
			}
			const FBox Bounds = Room->GetSpaceBounds();
			const FVector Center = Bounds.GetCenter();
			const FVector Spot(Center.X, Center.Y, Bounds.Min.Z + HostPawn->GetSimpleCollisionHalfHeight() + 5.f);
			RoomDoor->SetState(EVoxDoorState::Open);
			HostPawn->TeleportTo(Spot, (RoomDoor->GetOpeningCenter() - Spot).GetSafeNormal2D().Rotation());
			Door = RoomDoor;
			Guest = Other;
			NetReport(FString::Printf(TEXT("l'host entra in %s, la porta è aperta, l'ospite è in corridoio"), *Room->RoomId.ToString()));
			Step = 1;
			StepStart = Now;
			return true;
		}

		int32 Step = 0;
		double Start = FPlatformTime::Seconds();
		double StepStart = 0.0;
		TWeakObjectPtr<AVoxDoor> Door;
		TWeakObjectPtr<AVoxPlayerState> Guest;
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
