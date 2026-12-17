#include "VoxHouse.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Net/UnrealNetwork.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

AVoxHouse::AVoxHouse()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Casa")));
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	bReplicates = true;
	bAlwaysRelevant = true;
}

void AVoxHouse::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AVoxHouse, LiveStudios);
	DOREPLIFETIME(AVoxHouse, bEntranceOpen);
}

void AVoxHouse::BeginPlay()
{
	Super::BeginPlay();
	UWorld* World = GetWorld();
	// La visita locale crea gli stessi arredi con gli strumenti di prova attivi.
	if (WITH_EDITOR && World->WorldType == EWorldType::Game && FParse::Param(FCommandLine::Get(),TEXT("VoxDemo"))) { return; }
	TMap<FName,FBox> Places;
	for (TActorIterator<AVoxRoom> It(World); It; ++It)
	{
		Places.Add(It->RoomId,It->GetSpaceBounds());
	}
	for (int32 I=0; I<8; ++I)
	{
		const FName Id(*FString::Printf(TEXT("stanza_%d"),I+1));
		const FBox* Bounds = Places.Find(Id);
		if (!Bounds)
		{
			UE_LOG(LogVoxShow,Error,TEXT("casa: manca il volume %s"),*Id.ToString());
			return;
		}
		Studios[I] = *Bounds;
	}
	if (!House.Create(World,Studios[0],false) || !House.Entrance[0].IsValid() || !House.Entrance[1].IsValid())
	{
		UE_LOG(LogVoxShow,Error,TEXT("casa: allestimento incompleto, verificare modelli, finiture e mappa"));
		return;
	}
	SetActorTickEnabled(true);
	UE_LOG(LogVoxShow,Display,TEXT("casa: allestimento pronto, %d luoghi, 8 studi, portone, ristoro e cinema (%s)"),
		Places.Num(), HasAuthority() ? TEXT("host") : TEXT("ospite"));
}

void AVoxHouse::ReadPlayers()
{
	uint8 Mask = 0;
	bool bOpen = false;
	for (auto It=GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		const auto* Controller = It->Get();
		const auto* Pawn = Controller ? Cast<AVoxCharacter>(Controller->GetPawn()) : nullptr;
		if (!Pawn) { continue; }
		bOpen |= House.NearEntrance(Pawn->GetActorLocation());
		const auto* State = Pawn->GetPlayerState<AVoxPlayerState>();
		if (!State || !State->IsOnAir()) { continue; }
		for (int32 I=0; I<8; ++I)
		{
			if (Studios[I].IsInside(Pawn->GetPawnViewLocation())) { Mask |= (1 << I); break; }
		}
	}
	if (LiveStudios != Mask || bEntranceOpen != bOpen)
	{
		LiveStudios = Mask;
		bEntranceOpen = bOpen;
		ForceNetUpdate();
	}
}

void AVoxHouse::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (HasAuthority()) { ReadPlayers(); }
	const float LastTravel = House.EntranceTravel;
	House.MoveEntrance(bEntranceOpen,DeltaSeconds);
	if (LastTravel != House.EntranceTravel && (House.EntranceTravel == 1.f || House.EntranceTravel == 0.f))
	{
		UE_LOG(LogVoxShow,Display,TEXT("casa: portone %s"),bEntranceOpen ? TEXT("aperto") : TEXT("chiuso"));
	}
	if (LiveStudios != Displayed)
	{
		House.SetLiveStudios(LiveStudios);
		Displayed = LiveStudios;
		UE_LOG(LogVoxShow,Display,TEXT("casa: spie ON AIR aggiornate, maschera %u"),uint32(Displayed));
	}
}
