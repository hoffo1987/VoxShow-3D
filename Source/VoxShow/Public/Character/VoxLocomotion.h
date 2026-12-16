#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "VoxLocomotion.generated.h"

class UAnimSequence;

/** Il passo e le fasi del salto dipendono dalla velocità del movimento già replicato dal motore. */
UCLASS(Transient)
class VOXSHOW_API UVoxLocomotion : public UAnimInstance
{
	GENERATED_BODY()

public:
	virtual void NativeInitializeAnimation() override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

	bool HasClips() const { return Idle && Walk.Num() == 4 && Run.Num() == 4 && Jump && Fall && Land; }

private:
	friend struct FVoxLocomotionProxy;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Idle;

	// In senso orario, a partire dalla marcia avanti.
	UPROPERTY(Transient)
	TArray<TObjectPtr<UAnimSequence>> Walk;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UAnimSequence>> Run;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Jump;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Fall;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Land;
};
