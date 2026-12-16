#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "VoxGameMode.generated.h"

/**
 * Le regole della partita, sull'host. Per ora: chi entra ha un personaggio nel corridoio, accanto agli altri, e il
 * registro dice quanti sono (Tools/rete.ps1 lo legge).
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
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void Logout(AController* Exiting) override;

protected:
	virtual APawn* SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot) override;

private:
	int32 SpawnCount = 0;
};
