#include "Game/VoxPlayerState.h"

#include "Net/UnrealNetwork.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"

void AVoxPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AVoxPlayerState, bOnAir);
	DOREPLIFETIME(AVoxPlayerState, Visit);
	DOREPLIFETIME(AVoxPlayerState, Takes);
}

const FVoxTakeArrived* AVoxPlayerState::FindTake(const FString& Clip) const
{
	return Takes.FindByPredicate([&Clip](const FVoxTakeArrived& Take) { return Take.Clip == Clip; });
}

void AVoxPlayerState::SetTake(const FVoxTakeArrived& Take)
{
	if (!HasAuthority())
	{
		return;
	}
	if (FVoxTakeArrived* Old = Takes.FindByPredicate([&Take](const FVoxTakeArrived& Other) { return Other.Clip == Take.Clip; }))
	{
		*Old = Take;
	}
	else
	{
		Takes.Add(Take);
	}
	ForceNetUpdate();
}

void AVoxPlayerState::SetTakes(TArray<FVoxTakeArrived> InTakes)
{
	if (HasAuthority())
	{
		Takes = MoveTemp(InTakes);
		ForceNetUpdate();
	}
}

void AVoxPlayerState::SetOnAir(bool bInOnAir)
{
	if (HasAuthority() && bOnAir != bInOnAir)
	{
		bOnAir = bInOnAir;
		if (bOnAir)
		{
			Visit = FVoxVisitCue();
		}
		else
		{
			// Conserva l'ultima frazione anche dopo lo stop manuale, come il «dal vivo» del 2D.
			Visit.Ends = FMath::Min(Visit.Ends, FPlatformTime::Seconds());
		}
		ForceNetUpdate();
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
