#pragma once

#include "CoreMinimal.h"

namespace VoxEntranceBasis
{
	// I due lati e gli scarti UV partono dallo stesso angolo. Unreal ricava B = s (N × T).
	inline bool Repair(const FVector3f& Normal, const FVector3f& Edge1, const FVector3f& Edge2,
		const FVector2f& DeltaUV1, const FVector2f& DeltaUV2, FVector3f& Tangent, float& Sign)
	{
		const bool bValidSign = FMath::IsFinite(Sign) && FMath::Abs(Sign) == 1.f;
		const bool bValidTangent = !Tangent.ContainsNaN() && Tangent.IsNormalized()
			&& FMath::Abs(Normal | Tangent) <= 1.e-4f;
		if (bValidTangent && bValidSign) { return false; }

		// In doppia precisione i dettagli minuti reggono la proiezione anche con UV molto piccole.
		const FVector3d N = FVector3d(Normal).GetSafeNormal();
		const FVector3d A = Edge1.ContainsNaN() ? FVector3d::ZeroVector : FVector3d(Edge1);
		const FVector3d B = Edge2.ContainsNaN() ? FVector3d::ZeroVector : FVector3d(Edge2);
		auto Project = [&N](const FVector3d& V) { return V - N * (N | V); };
		const FVector2d P = DeltaUV1.ContainsNaN() ? FVector2d::ZeroVector : FVector2d(DeltaUV1);
		const FVector2d Q = DeltaUV2.ContainsNaN() ? FVector2d::ZeroVector : FVector2d(DeltaUV2);
		const double Det = P.X * Q.Y - P.Y * Q.X;
		const bool bRegularUV = Det * Det > 1.e-12 * P.SizeSquared() * Q.SizeSquared();
		const double Orientation = Det < 0. ? -1. : 1.;
		if (!bValidTangent)
		{
			// Nelle derivate unitarie basta il segno del determinante. Evita la divisione per aree minime.
			const FVector3d U = (A * Q.Y - B * P.Y) * Orientation;
			FVector3d T = Project(U);
			if (!bRegularUV || T.SizeSquared() <= 1.e-12 * U.SizeSquared())
			{
				T = FVector3d::ZeroVector;
				for (const FVector3d& Side : {A, B, B - A})
				{
					const FVector3d Candidate = Project(Side);
					if (Candidate.SizeSquared() > 1.e-12 * Side.SizeSquared()
						&& Candidate.SizeSquared() > T.SizeSquared())
					{
						T = Candidate;
					}
				}
				if (T.IsZero())
				{
					FVector3d Other;
					N.FindBestAxisVectors(T, Other);
				}
			}
			Tangent = FVector3f(T / FMath::Sqrt(T.SizeSquared()));
		}
		if (!bValidSign) { Sign = 1.f; }
		if (bRegularUV)
		{
			const FVector3d V = (B * P.X - A * Q.X) * Orientation;
			const double AlongV = (N ^ FVector3d(Tangent)) | V;
			if (AlongV * AlongV > 1.e-12 * V.SizeSquared()) { Sign = AlongV < 0. ? -1.f : 1.f; }
		}
		return true;
	}
}
