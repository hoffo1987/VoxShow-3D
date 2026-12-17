#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "TimerManager.h"
#include "VoxHouseLighting.generated.h"

class UCameraComponent;
class USkeletalMeshComponent;

// Una sola installazione locale per ogni caricamento della casa, anche dopo il viaggio in rete.
UCLASS()
class UVoxHouseLighting final : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Deinitialize() override;
	void SetCamera(UCameraComponent& Lens) const;
	void RegisterBody(USkeletalMeshComponent& Body);
	void UnregisterBody(USkeletalMeshComponent& Body);

private:
	void UpdateShadows();
	FTimerHandle ShadowTimer;
};
