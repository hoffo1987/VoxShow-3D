#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxProjector.generated.h"

class AVoxPlayerController;
class UStaticMeshComponent;
class UTextRenderComponent;

/** Un solo rullo fisico per il giro. La radice coincide con Presa, al centro del mozzo. */
UCLASS(Transient, NotPlaceable)
class VOXSHOW_API AVoxReel final : public AActor
{
	GENERATED_BODY()
public:
	AVoxReel();
	void Place(const FTransform& Pose, bool bOnStand);
	void PutAway();
};

/** La cabina della casa. La posizione del rullo discende dalla serata replicata,
 * anche quando la cabina viene costruita dopo l'arrivo della replica. */
UCLASS(Transient, NotPlaceable)
class VOXSHOW_API AVoxProjector final : public AActor
{
	GENERATED_BODY()
public:
	AVoxProjector();
	static void Install(UStaticMeshComponent& Unit, UStaticMeshComponent& Feed, USceneComponent& Takeup,
		UTextRenderComponent& Sign, const FVector& Stand);
	static AVoxProjector* Find(UWorld* World);
	static bool Interact(AVoxPlayerController& PC);
	static bool IsCarrying(const APawn& Player);
	static FTransform Hand(const APawn& Player);
	bool CanUse(const AVoxPlayerController& PC, bool bMount) const;
	FVector Target(bool bMount) const;
	bool IsMounted() const;
	virtual void Tick(float DeltaSeconds) override;

private:
	bool InReach(const AVoxPlayerController& PC, bool bMount) const;
	UPROPERTY(Transient)
	TObjectPtr<AVoxReel> Reel;
	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Machine;
	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Film;
	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Winder;
	UPROPERTY(Transient)
	TObjectPtr<UTextRenderComponent> Panel;
	FVector Bench = FVector::ZeroVector;
	FString LastMessage;
	FString LastLabel;
};
