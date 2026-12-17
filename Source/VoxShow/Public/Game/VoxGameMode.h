#pragma once

#include "CoreMinimal.h"
#include "Game/VoxEvening.h"
#include "GameFramework/GameModeBase.h"
#include "VoxGameMode.generated.h"

class AVoxPlayerController;
struct FVoxTakeArrived;

/**
 * Le regole della partita, sull'host: chi entra ha un personaggio nel corridoio, accanto agli altri, e il registro dice
 * quanti sono (Tools/rete.ps1 lo legge). Tiene la serata (FVoxEvening, compito 015): la mostra a tutti con
 * AVoxGameState, risponde alle richieste dei giocatori e decide quali take tenere (UVoxTakeMail::Policy).
 */
UCLASS()
class VOXSHOW_API AVoxGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AVoxGameMode();

	/** Prima di qualunque ingresso: una partita nuova è una serata nuova (UVoxTakeMail::NewEvening). */
	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual void StartPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void Logout(AController* Exiting) override;

	/** Una richiesta di un giocatore (AVoxPlayerController::ServerEvening). Un errore gli torna come avviso. */
	void HandleEvening(AVoxPlayerController* From, EVoxEveningAsk Ask, const FString& A, const FString& B, int32 N);

	const FVoxEvening& GetEveningRules() const { return Evening; }

protected:
	virtual APawn* SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot) override;

private:
	double ServerNow() const;
	/** Se nella mappa c'è una stanza con questo id e di tipo dubbing (compito 025). */
	bool IsDubbingRoom(FName RoomId) const;
	void PushEvening();
	void OnTakeArrived(APlayerState* Player, const FVoxTakeArrived& Take);

	int32 SpawnCount = 0;
	FVoxEvening Evening;
	FDelegateHandle ArrivedHandle;
	/** La scena che UVoxSceneMail prepara per gli ospiti. */
	FString SharedPrint;
	/** Il rullo che UVoxSceneMail offre agli altri PC (compito 021). */
	FString SharedReel;
};
