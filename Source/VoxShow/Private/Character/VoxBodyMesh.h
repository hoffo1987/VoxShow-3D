#pragma once

#include "Components/SkeletalMeshComponent.h"
#include "VoxBodyMesh.generated.h"

/** Il corpo visibile agli altri giocatori. Il volume di disegno include la falcata del doppiatore 03. */
UCLASS()
class UVoxBodyMesh final : public USkeletalMeshComponent
{
	GENERATED_BODY()

public:
	virtual FBoxSphereBounds CalcBounds(const FTransform& LocalToWorld) const override
	{
		const FBoxSphereBounds Body = Super::CalcBounds(LocalToWorld);
		if (!GetSkeletalMeshAsset()) { return Body; }
		// In posa di riferimento le gambe sono verticali. In corsa il tallone arretra
		// fino a 75 cm e nel salto la punta scende 12 cm sotto l'origine. Unisci
		// soltanto lo spazio del passo, senza moltiplicare il volume di tutte le ombre.
		const FBoxSphereBounds Stride(FBox(FVector(-80., -84., -16.), FVector(80., 76., 84.)));
		return Body + Stride.TransformBy(LocalToWorld);
	}
};
