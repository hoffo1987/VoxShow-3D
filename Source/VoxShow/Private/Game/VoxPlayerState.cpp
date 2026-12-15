#include "Game/VoxPlayerState.h"

#include "Net/UnrealNetwork.h"
#include "Voice/VoxVoiceSubsystem.h"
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
		OnRep_OnAir();
	}
}

void AVoxPlayerState::RequestOnAir(bool bInOnAir)
{
	if (HasAuthority())
	{
		SetOnAir(bInOnAir);
		return;
	}
	if (bOnAir != bInOnAir)
	{
		// Sul proprio PC il silenzio non aspetta l'host: la replica poi conferma lo stesso valore.
		bOnAir = bInOnAir;
		OnRep_OnAir();
	}
	ServerSetOnAir(bInOnAir);
}

void AVoxPlayerState::OnRep_OnAir()
{
	if (UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(this))
	{
		Voice->OnOnAirChanged();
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
