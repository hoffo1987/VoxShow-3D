#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "VoxPlayerState.generated.h"

struct FVoxEveningView;

/** Un solo annuncio per registrazione. Il filmato rimane sul PC di chi guarda, la voce arriva via VOIP. */
USTRUCT()
struct VOXSHOW_API FVoxVisitCue
{
	GENERATED_BODY()

	UPROPERTY()
	int32 Round = -1;

	UPROPERTY()
	FName Room;

	UPROPERTY()
	FString Clip;

	/** Attacco e fine della registrazione in secondi dell'orologio dell'host, incluso il pre-roll. */
	UPROPERTY()
	double Started = 0.0;

	UPROPERTY()
	double Ends = 0.0;

	static constexpr double LiveDelay = 0.4;
	bool Start(const FVoxEveningView& View, const FString& Key, FName AtRoom, int32 InRound,
		const FString& InClip, double StartTime, double Length, double HostNow);
	/** Zero è l'istante sull'host che corrisponde al fotogramma zero della scena per questo visitatore. */
	bool Sample(const FVoxEveningView& View, const FString& Key, FName Here, bool bRecording,
		double HostNow, double Delay, double& Zero) const;
};

/** Una take arrivata all'host (compito 012): la battuta, l'impronta del WAV e la sua misura. */
USTRUCT()
struct VOXSHOW_API FVoxTakeArrived
{
	GENERATED_BODY()

	UPROPERTY()
	FString Clip;

	/** BLAKE3, 40 cifre: anche il nome del file sull'host (Saved/Serata/Take/<impronta>.wav). */
	UPROPERTY()
	FString Hash;

	UPROPERTY()
	int64 Bytes = 0;
};

/**
 * ON AIR protegge chi registra. Chi è in visita in quello studio riceve i tempi del video e sente la voce
 * dalla chat. Le take arrivate all'host restano separate dal segnale dal vivo.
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

	UFUNCTION(Server, Reliable)
	void ServerStartVisit(int32 InRound, const FString& InClip, double InHostStart, double Length);

	const FVoxVisitCue& GetVisit() const { return Visit; }

	/** Quando ha cominciato a parlare, in secondi del server: per misurare il ritardo della voce (Vox.Voce). */
	UFUNCTION(Server, Unreliable)
	void ServerVoiceOnset(double ServerTime);

	UFUNCTION(NetMulticast, Unreliable)
	void MulticastVoiceOnset(double ServerTime);

	/** L'ultimo inizio di voce annunciato, in secondi del server; negativo se nessuno. */
	double GetLastVoiceOnset() const { return LastVoiceOnset; }

	/** Le take di questo giocatore che l'host ha già, una per battuta: lo stato della serata le fa vedere a tutti. */
	const TArray<FVoxTakeArrived>& GetTakes() const { return Takes; }
	const FVoxTakeArrived* FindTake(const FString& Clip) const;

	/** Solo sull'host: una take nuova della stessa battuta prende il posto della vecchia. */
	void SetTake(const FVoxTakeArrived& Take);
	void SetTakes(TArray<FVoxTakeArrived> InTakes);

private:
	UFUNCTION()
	void OnRep_OnAir();

	UPROPERTY(ReplicatedUsing = OnRep_OnAir)
	bool bOnAir = false;

	UPROPERTY(Replicated)
	FVoxVisitCue Visit;

	UPROPERTY(Replicated)
	TArray<FVoxTakeArrived> Takes;

	double LastVoiceOnset = -1.0;
};
