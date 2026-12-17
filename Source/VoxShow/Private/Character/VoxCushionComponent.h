#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "VoxCushionComponent.generated.h"

struct FVoxPropPose;

/** Imbottitura in coordinate locali. Il corpo Chaos guida volo e rotazione,
 *  la fodera segue le molle, incluse le cuciture sui confini dei materiali. */
UCLASS(Transient)
class UVoxCushionComponent : public UProceduralMeshComponent
{
	GENERATED_BODY()

public:
	bool Fit(UStaticMeshComponent& Core);
	void Pinch(FVector WorldPoint);
	void LetGo();
	void Push(const FHitResult& Hit, double Speed);
	bool Advance(UStaticMeshComponent& Core, double Seconds, const FVoxPropPose* Remote);
	void Restore();
	float Tension = 0.f;
	double HangingAngle() const { return FMath::Clamp((GripLocation.X-Center.X)*1.45,-22.,22.); }

	// Misure in cm sui vertici inviati al renderer, rispetto alla posa di riposo.
	double Deflection = 0.;
	double Dent = 0.;
	double ImpactPeak = 0.;
	double Thickness() const;

private:
	struct FCell
	{
		int32 First;
		FVector Blend;
	};
	struct FPanel
	{
		TArray<FVector> Rest, Normals, Positions, BentNormals;
		TArray<FVector> Midpoints;
		TArray<FVector2D> CurrentXY, BothZ, PreviousXY;
		TArray<FProcMeshTangent> Basis, BentBasis;
		TArray<FCell> Binding;
	};
	struct FPoint
	{
		FVector Home, Offset, Speed, Force, Target, Surface, ContactNormal;
		FVector Dx, Dy, Dz;
		double Grip = 0., Limit = 0.;
		bool bSurface = false;
	};
	struct FSpring
	{
		int32 A, B;
		FVector Axis;
		double Length;
	};
	TArray<FPanel> Panels;
	TArray<FPoint> Nodes;
	TArray<FSpring> Springs;
	FVector Center, Spacing, LastVelocity, GripLocation, PinchAxis;
	bool bRound = false;
	bool bHeld = false;
	double SinceImpact = 1.;
	double Idle = 0.;

	void FindContacts(UStaticMeshComponent& Core);
	void Integrate(double Step, const FVector& Load, const FVector& Spin);
	FQuat LastRotation = FQuat::Identity;
	void Skin(bool bClearHistory = false);
};
