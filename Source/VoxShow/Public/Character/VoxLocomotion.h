#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "VoxLocomotion.generated.h"

class UAnimSequence;

/** Tre clip del 007. Il passo viene dalla velocità del movimento già replicato dal motore. */
UCLASS(Transient)
class VOXSHOW_API UVoxLocomotion : public UAnimInstance
{
	GENERATED_BODY()

public:
	virtual void NativeInitializeAnimation() override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

	bool HasClips() const { return Idle && Walk && Run; }

private:
	friend struct FVoxLocomotionProxy;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Idle;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Walk;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Run;
};
