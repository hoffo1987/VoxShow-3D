#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxDemoRoom.h"
#include "VoxStudioProp.h"
#include "VoxHouse.generated.h"

/** Un solo regista degli arredi in L_Casa. La geometria resta locale, lo stato viene dall'host. */
UCLASS()
class AVoxHouse final : public AActor
{
	GENERATED_BODY()

public:
	AVoxHouse();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	AVoxStudioProp* Item(int32 Slot) const;
	AVoxStudioProp* CarriedBy(int32 PlayerId) const;
	const FVoxScriptBook& GetBook() const { return House.Book; }
	uint8 GetDisplayedStudios() const { return Displayed; }

private:
	void ReadPlayers();
	UFUNCTION()
	void ReceiveProps();

	UPROPERTY(ReplicatedUsing=ReceiveProps)
	TArray<FVoxPropPose> Props;

	FVoxDemoRoom House;
	FBox Studios[8];
	uint8 Displayed = 0;

	UPROPERTY(Replicated)
	uint8 LiveStudios = 0;

	UPROPERTY(Replicated)
	bool bEntranceOpen = false;
};
