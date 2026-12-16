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

	virtual void StartPlay() override;
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void Logout(AController* Exiting) override;

protected:
	virtual APawn* SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot) override;

private:
	int32 SpawnCount = 0;
};
