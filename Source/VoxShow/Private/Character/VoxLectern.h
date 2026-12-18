#pragma once

#include "CoreMinimal.h"

class UStaticMeshComponent;
class UTextRenderComponent;

/** Il leggio mostra una pagina alla volta. Chi lo usa sceglie le battute e l'ordine delle pagine. */
struct FVoxLectern
{
	bool Assemble(UStaticMeshComponent& Column, UStaticMeshComponent& Desk, UStaticMeshComponent& Sheets);
	void AddLine(double U, double V, UTextRenderComponent& Front, UTextRenderComponent& Back);
	// Una riga per posizione di stampa. Le posizioni libere restano bianche.
	// Una pagina troppo lunga o un cambio già in corso lasciano intatto il foglio.
	bool SetLines(TConstArrayView<FText> Page);
	bool BeginTurn(TConstArrayView<FText> Page);
	// In partita le due superfici sono stampate in Slate e girano sullo stesso perno.
	UStaticMeshComponent* Sheet(bool bTop) const;
	static FTransform PrintPose(bool bTop);
	bool BeginSheetTurn();
	bool IsPrinted(TConstArrayView<FText> Page) const;
	void Adjust(int32 Wheel, int32 Tilt, double Seconds);
	void Step(double Seconds);
	void Reset();

	FVector2D Setting() const { return Position; }
	bool IsTurning() const { return Time >= 0.; }
	double PageAngle() const { return Angle; }
	FVector PaperPoint(double U, double V, double W) const;
	double TextError() const;

private:
	struct FLine
	{
		FVector2D At;
		TWeakObjectPtr<UTextRenderComponent> Top;
		TWeakObjectPtr<UTextRenderComponent> Under;
		float Size = 0.f;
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
	bool Print(TConstArrayView<FText> Page, bool bTop);
	void Pose(bool bReset);
};
