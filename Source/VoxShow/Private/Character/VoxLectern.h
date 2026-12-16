#pragma once

#include "CoreMinimal.h"

class UStaticMeshComponent;
class UTextRenderComponent;

/** Leggio della sala prove. Lo stelo porta il piano e il piano porta i due fogli
 * incernierati. Ogni stampa ha come riferimento la propria superficie. */
struct FVoxLectern
{
	bool Assemble(UStaticMeshComponent& Column, UStaticMeshComponent& Desk, UStaticMeshComponent& Sheets);
	void AddLine(double U, double V, UTextRenderComponent& First, UTextRenderComponent& Second);
	void Adjust(int32 Wheel, int32 Tilt, double Seconds);
	void Step(double Seconds);
	bool TurnPage(bool bShowSecond);
	void Reset();

	FVector2D Setting() const { return Position; }
	bool IsTurning() const { return Time >= 0.; }
	double PageAngle() const { return Angle; }
	FVector PaperPoint(double U, double V, double W) const;
	double TextError() const;
	bool IsSecondPrinted() const;

private:
	struct FLine
	{
		FVector2D At;
		TWeakObjectPtr<UTextRenderComponent> Top;
		TWeakObjectPtr<UTextRenderComponent> Under;
		FText Scenes[2];
		float Sizes[2];
		void Print(UTextRenderComponent* Surface, bool bSecond) const;
	};
	TArray<FLine> Lines;
	TWeakObjectPtr<UStaticMeshComponent> Stem;
	TWeakObjectPtr<UStaticMeshComponent> Board;
	TWeakObjectPtr<UStaticMeshComponent> Paper;
	FVector Home = FVector::ZeroVector;
	FVector2D Position = FVector2D(0.,42.);
	FVector2D Target = Position;
	double Angle = 0.;
	double Time = -1.;
	bool bDestination = false;
	void Pose(bool bReset);
};
