#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameSession.h"
#include "VoxGameSession.generated.h"

/**
 * La porta della serata sull'host: lascia entrare al massimo 8 giocatori, host compreso, e al nono dice in italiano
 * perché resta fuori. Il numero si abbassa con -VoxMaxGiocatori=N, per i test.
 */
UCLASS()
class VOXSHOW_API AVoxGameSession : public AGameSession
{
	GENERATED_BODY()

public:
	AVoxGameSession();

	virtual void InitOptions(const FString& Options) override;
	virtual FString ApproveLogin(const FString& Options) override;
};
