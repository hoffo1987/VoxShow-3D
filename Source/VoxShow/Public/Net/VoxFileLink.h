#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Info.h"
#include "Net/VoxPieces.h"
#include "VoxFileLink.generated.h"

class APlayerController;

/**
 * La via dei file tra un giocatore e l'host (compito 012): un attore a parte per ogni giocatore, che solo lui riceve.
 * I pezzi viaggiano qui e non sul PlayerController, così un invio lungo non ritarda i messaggi della serata (porte, ON
 * AIR) che passano dal giocatore. L'host lo crea quando uno entra e lo toglie quando esce. Le regole dei pezzi sono in
 * FVoxPieceSender e FVoxPieceInbox; chi decide cosa mandare e cosa tenere è UVoxTakeMail.
 */
UCLASS(NotPlaceable, Transient)
class VOXSHOW_API AVoxFileLink : public AInfo
{
	GENERATED_BODY()

public:
	AVoxFileLink();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void OnRep_Owner() override;

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** Il giocatore di questa via, se è su questo PC (sull'host anche il suo, che non passa dalla rete). */
	APlayerController* GetLocalOwner() const;

	/** La serata dell'host (UVoxTakeMail::GetEveningId): l'host la mette prima che la via cominci. */
	void SetEvening(const FString& Id) { Evening = Id; }
	const FString& GetEvening() const { return Evening; }

	/** Un pezzo di una take, dal PC di chi doppia all'host. Data vuoto: «a che punto sei?». */
	UFUNCTION(Server, Reliable)
	void ServerTakePiece(const FString& Upload, const FString& Clip, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data);

	/** La risposta dell'host a quel pezzo. */
	UFUNCTION(Client, Reliable)
	void ClientTakeReply(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply);

private:
	void Register();

	UFUNCTION()
	void OnRep_Evening();

	UPROPERTY(ReplicatedUsing = OnRep_Evening)
	FString Evening;

	bool bRegistered = false;
};
