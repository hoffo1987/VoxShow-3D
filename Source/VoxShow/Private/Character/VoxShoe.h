#pragma once

#include "CoreMinimal.h"

// Quattro tasselli longitudinali di shoe_parts in SK_Persona.py, in centimetri.
// Il bordo esterno del tallone e la punta sono rialzati. La piega centrale ha pesi 50/50.
struct FVoxShoe
{
	FVector Heel, Rear, Toe, SoleFoot, SoleBall;

	void Bind(const FTransform& Foot, const FTransform& Ball)
	{
		const FVector O = Foot.GetLocation();
		const FVector D = (Ball.GetLocation() - O).GetSafeNormal2D();
		const FVector Out = FVector(D.Y, -D.X, 0.) * FMath::Sign(O.X);
		const FVector Start(O.X, O.Y, 0.);
		Heel = Foot.InverseTransformPosition(Start - 3.96 * D);
		Rear = Foot.InverseTransformPosition(Start - 7.9 * D + FVector(0., 0., .242));
		Toe = Ball.InverseTransformPosition(Start + 20.52 * D - .27 * Out + FVector(0., 0., .603));
		const FVector Pad = Start + 12. * D - .4 * Out;
		SoleFoot = Foot.InverseTransformPosition(Pad);
		SoleBall = Ball.InverseTransformPosition(Pad);
	}

	struct FPoints
	{
		FVector Heel, Toe, Sole, Rear;
		double Height() const { return FMath::Min(FMath::Min(Heel.Z, Rear.Z), FMath::Min(Toe.Z, Sole.Z)); }
	};

	FPoints Sample(const FTransform& Foot, const FTransform& Ball) const
	{
		return { Foot.TransformPosition(Heel), Ball.TransformPosition(Toe),
			.5 * (Foot.TransformPosition(SoleFoot) + Ball.TransformPosition(SoleBall)), Foot.TransformPosition(Rear) };
	}
};
