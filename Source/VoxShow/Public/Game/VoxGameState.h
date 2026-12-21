#pragma once

#include "CoreMinimal.h"
#include "Game/VoxEvening.h"
#include "GameFramework/GameStateBase.h"
#include "VoxGameState.generated.h"

DECLARE_MULTICAST_DELEGATE(FOnVoxEveningChanged);

/**
 * La serata come la vedono tutti (compito 015): fase, scena, cast, battute di ognuno, rullo. La tiene l'host
 * (AVoxGameMode, con le regole di FVoxEvening) e arriva a tutti con la replica.
 */
UCLASS()
class VOXSHOW_API AVoxGameState : public AGameStateBase
{
	GENERATED_BODY()

public:
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	static AVoxGameState* Get(const UObject* WorldContext);
	/** Lo stesso nome che compare nel cast. Nessun identificativo di rete durante la prima replica. */
	static FString GetPublicName(const APlayerState* Player);

	const FVoxEveningView& GetEvening() const { return Evening; }

	/** Solo sull'host. */
	void SetEvening(const FVoxEveningView& InEvening);

	/** Su tutti i PC, quando la serata cambia (sull'host subito, sugli altri con la replica). */
	FOnVoxEveningChanged OnEveningChanged;

private:
	UFUNCTION()
	void OnRep_Evening();

	UPROPERTY(ReplicatedUsing = OnRep_Evening)
	FVoxEveningView Evening;
};
