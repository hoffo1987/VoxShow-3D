#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VoxStudioProp.h"
#include "VoxGrabComponent.generated.h"

class AVoxHouse;
class AVoxPlayerController;
class STextBlock;
class SWidget;

UENUM()
enum class EVoxGrabAction : uint8 { Take, Drop, Charge, Throw, Adjust };

/** Una sola mano per giocatore. La richiesta viaggia sulla capsula posseduta.
 * Posizione degli occhi, peso, tempo di carica e impulso vengono calcolati dall'host. */
UCLASS()
class UVoxGrabComponent final : public UActorComponent
{
	GENERATED_BODY()

public:
	UVoxGrabComponent();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void TickComponent(float Delta, ELevelTick Type, FActorComponentTickFunction* Tick) override;

	AVoxStudioProp* Held() const;
	void Take(AVoxStudioProp* Item);
	void Drop();
	void BeginCharge();
	void Launch();
	void Adjust(int32 Wheel, float Turn);
	void ReleaseOnServer();

private:
	UFUNCTION(Server, Reliable)
	void ServerAction(EVoxGrabAction Action, int32 Slot, FRotator View, int8 Wheel, int8 Turn);

	AVoxHouse* House() const;
	FHitResult Trace(FRotator View) const;
	void ReadInput(AVoxPlayerController& PC);
	void ShowPrompt(const FString& Text);
	void ClearPrompt();

	mutable TWeakObjectPtr<AVoxHouse> CachedHouse;
	FVoxStudioHands Hands;
	int32 PendingWheel = 0;
	float RotationAxis = 0.f;
	int32 InputTurn = 0;
	bool bMenuWasOpen = true;
	bool bActiveInGame = false;
	TSharedPtr<SWidget> Guide;
	TSharedPtr<STextBlock> Prompt;
	FString LastPrompt;
};
