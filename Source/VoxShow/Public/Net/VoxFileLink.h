#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Info.h"
#include "Net/VoxPieces.h"
#include "Net/VoxSceneFiles.h"
#include "VoxFileLink.generated.h"

class APlayerController;

/**
 * La via dei file tra un giocatore e l'host (compito 012): un attore a parte per ogni giocatore, che solo lui riceve.
 * I pezzi viaggiano qui e non sul PlayerController, così un invio lungo non ritarda i messaggi della serata (porte, ON
 * AIR) che passano dal giocatore. L'host lo crea quando uno entra e lo toglie quando esce. Le regole dei pezzi sono in
 * FVoxPieceSender e FVoxPieceInbox; chi decide cosa mandare e cosa tenere è UVoxTakeMail per le take (dal giocatore
 * all'host) e UVoxSceneMail per la scena e le take del rullo (dall'host agli altri PC, compiti 016 e 017). Sulla via
 * passano anche i ping dell'orologio dell'host (UVoxHostClock, compito 017).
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

	/** La scena con questa impronta non c'è su questo PC: l'host risponde con l'elenco dei file (compito 016). */
	UFUNCTION(Server, Reliable)
	void ServerSceneAsk(const FString& Print);

	/** L'elenco dei file della scena, o a che punto l'host la prepara, o perché non la può mandare. */
	UFUNCTION(Client, Reliable)
	void ClientSceneManifest(const FVoxSceneManifest& Manifest);

	/** I file della scena che mancano (vuoto: nessuno, l'host smette di mandare). */
	UFUNCTION(Server, Reliable)
	void ServerSceneWant(const FString& Print, const TArray<FString>& Names);

	/** Un pezzo di un file della scena, dall'host. Name è «<impronta>/<file>». Data vuoto: «a che punto sei?». */
	UFUNCTION(Client, Reliable)
	void ClientScenePiece(const FString& Upload, const FString& Name, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data);

	/** La risposta dell'ospite a quel pezzo. */
	UFUNCTION(Server, Reliable)
	void ServerSceneReply(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply);

	/** Un ping per l'orologio dell'host (compito 017): Sent sull'orologio di chi lo manda. */
	UFUNCTION(Server, Unreliable)
	void ServerClockPing(double Sent);

	/** La risposta: Host è l'orologio dell'host quando l'ha letto. */
	UFUNCTION(Client, Unreliable)
	void ClientClockPong(double Sent, double Host);

private:
	void Register();

	UFUNCTION()
	void OnRep_Evening();

	UPROPERTY(ReplicatedUsing = OnRep_Evening)
	FString Evening;

	bool bRegistered = false;
};
