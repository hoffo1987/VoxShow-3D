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
		if (!GetSkeletalMeshAsset() || !IsInGameThread()) { return Body; }
		// Il buffer di lettura contiene la posa completata. Segui le ossa, incluse
		// falangi e metatarsi, senza riservare lo spazio della corsa a chi è fermo.
		const TArray<FTransform>& Pose = GetComponentSpaceTransforms();
		const int32 Head = GetBoneIndex(TEXT("head"));
		if (!Pose.IsValidIndex(Head) || Pose[Head].GetTranslation().Z < 50.) { return Body; }
		FBox Shape(ForceInit);
		for (const FTransform& Bone : Pose) { Shape += Bone.GetTranslation(); }
		// Margine per punta e tallone, risvolti e gomiti. Il collo sostiene i capelli
		// e il busto col cardigan è più largo della sola colonna vertebrale.
		Shape = Shape.ExpandBy(13.);
		const FVector Skull = Pose[Head].GetTranslation();
		Shape += FBox(Skull - FVector(21.), Skull + FVector(21., 21., 36.));
		for (const FName Name : { FName(TEXT("pelvis")), FName(TEXT("spine_03")) })
		{
			const int32 Index = GetBoneIndex(Name);
			if (!Pose.IsValidIndex(Index)) { return Body; }
			const FVector Center = Pose[Index].GetTranslation();
			Shape += FBox(Center - FVector(24.), Center + FVector(24.));
		}
		return FBoxSphereBounds(Shape).TransformBy(LocalToWorld);
	}
};
