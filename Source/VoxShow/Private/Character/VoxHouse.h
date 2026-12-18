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
	FVoxLightSetting GetStudioLight(int32 Studio) const { return House.GetStudioLight(Studio); }
	int32 AimedLightPanel(const APawn& User, FRotator View) const;
	bool AdjustLight(const APawn& User, FRotator View, int32 Studio, int32 Step, uint32& Result, uint32 RGB=0, int32 Level=0);
	FVoxStudioLighting& StudioLighting(int32 Studio) { return House.StudioLighting(Studio); }

private:
	void ReadPlayers();
	UFUNCTION()
	void ReceiveProps();
	UFUNCTION()
	void ReceiveLights();

	UPROPERTY(ReplicatedUsing=ReceiveProps)
	TArray<FVoxPropPose> Props;

	/** Tinta e regolazione indivisibili, in ordine da stanza_1 a stanza_8. */
	UPROPERTY(ReplicatedUsing=ReceiveLights)
	TArray<uint32> LightSettings;

	FVoxDemoRoom House;
	FBox Studios[8];
	uint8 Displayed = 0;

	UPROPERTY(Replicated)
	uint8 LiveStudios = 0;

	UPROPERTY(Replicated)
	bool bEntranceOpen = false;
};
