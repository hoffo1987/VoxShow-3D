#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "VoxPlayerState.generated.h"

/**
 * Il giocatore come lo vedono tutti. Per ora dice solo se è ON AIR: mentre registra una take non sente nessuno, gli
 * altri lo sentono (brief, «La stanza di doppiaggio»). Lo accende la stanza di doppiaggio quando arriva (compito 010);
 * per provarlo: Vox.InOnda.
 */
UCLASS()
class VOXSHOW_API AVoxPlayerState : public APlayerState
{
	GENERATED_BODY()

public:
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	bool IsOnAir() const { return bOnAir; }

	/** Solo sull'host. Le voci si aggiornano subito, sull'host e (con la replica) sul PC del giocatore. */
	void SetOnAir(bool bInOnAir);

	/**
	 * Dal PC del giocatore (o sull'host): va ON AIR o smette. Sul proprio PC il silenzio è subito, senza aspettare il
	 * giro dall'host; la take comincia quando UVoxVoiceSubsystem::IsQuietForTake lo dice.
	 */
	void RequestOnAir(bool bInOnAir);

	/** Dal PC del giocatore: chiede all'host di andare in onda o di smettere. */
	UFUNCTION(Server, Reliable)
	void ServerSetOnAir(bool bInOnAir);

	/** Quando ha cominciato a parlare, in secondi del server: per misurare il ritardo della voce (Vox.Voce). */
	UFUNCTION(Server, Unreliable)
	void ServerVoiceOnset(double ServerTime);

	UFUNCTION(NetMulticast, Unreliable)
	void MulticastVoiceOnset(double ServerTime);

	/** L'ultimo inizio di voce annunciato, in secondi del server; negativo se nessuno. */
	double GetLastVoiceOnset() const { return LastVoiceOnset; }

private:
	UFUNCTION()
	void OnRep_OnAir();

	UPROPERTY(ReplicatedUsing = OnRep_OnAir)
	bool bOnAir = false;

	double LastVoiceOnset = -1.0;
};
