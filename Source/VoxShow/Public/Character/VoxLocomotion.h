#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "VoxLocomotion.generated.h"

/** Il passo e le fasi del salto dipendono dalla velocità del movimento già replicato dal motore. */
UCLASS(Transient)
class VOXSHOW_API UVoxLocomotion : public UAnimInstance
{
	GENERATED_BODY()

public:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

	/** Controllo delle risorse di riferimento, solo su richiesta delle prove. */
	bool HasClips() const;
};
