#include "Game/VoxPlayerState.h"

#include "Net/UnrealNetwork.h"
#include "VoxShow.h"

void AVoxPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AVoxPlayerState, bOnAir);
}

void AVoxPlayerState::SetOnAir(bool bInOnAir)
{
	if (HasAuthority() && bOnAir != bInOnAir)
	{
		bOnAir = bInOnAir;
		UE_LOG(LogVoxShow, Display, TEXT("voce: un giocatore %s"), bOnAir ? TEXT("è ON AIR e non sente nessuno") : TEXT("non è più ON AIR"));
	}
}

void AVoxPlayerState::ServerSetOnAir_Implementation(bool bInOnAir)
{
	SetOnAir(bInOnAir);
}

void AVoxPlayerState::ServerVoiceOnset_Implementation(double ServerTime)
{
	MulticastVoiceOnset(ServerTime);
}

void AVoxPlayerState::MulticastVoiceOnset_Implementation(double ServerTime)
{
	LastVoiceOnset = ServerTime;
}
