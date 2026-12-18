#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "VoxFixture.generated.h"

/** Un aggancio sul componente montato in casa, anche per gli FBX già importati. */
UCLASS(Transient)
class VOXSHOW_API UVoxFixture final : public UStaticMeshComponent
{
	GENERATED_BODY()
public:
	static UStaticMeshComponent* Create(UObject* Stage, FName Model);
	virtual bool HasAnySockets() const override { return !Mount.IsNone() || Super::HasAnySockets(); }
	virtual bool DoesSocketExist(FName Name) const override;
	virtual void QuerySupportedSockets(TArray<FComponentSocketDescription>& OutSockets) const override;
	virtual FTransform GetSocketTransform(FName Name, ERelativeTransformSpace Space = RTS_World) const override;

private:
	FName Mount;
	FTransform Local;
};
