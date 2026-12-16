#pragma once

#include "CoreMinimal.h"

class AVoxStudioProp;
class UStaticMesh;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Sonde ricavate in gioco da UV1 e UV2 della strelitzia. Lo stesso campione
 * serve a tutte le piante. I moti, in cm mondo, sono indipendenti. */
struct FVoxFoliage
{
	bool Add(UStaticMeshComponent& Pot);
	void Step(double Seconds, const TArray<TWeakObjectPtr<AVoxStudioProp>>& Items);
	bool Touch(FVector Eye, FVector Aim, double Range, bool bPush);
	void Restore();
	int32 Hits = 0;
	int32 Transfers = 0;
	double MaxBend = 0.;

private:
	static constexpr int32 Count = 18;

	struct FSample
	{
		FVector Rest;
		double Weight;
		double Twist;
		int32 Index;

		FVector Position(const FTransform& Frame, const FVector& Offset) const;
	};
	struct FStem
	{
		FVector Offset = FVector::ZeroVector;
		FVector Speed = FVector::ZeroVector;
		bool bHistory = false;
	};
	struct FPlant
	{
		FTransform Frame;
		FStem Stems[Count];
		TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> Surfaces;
		void Publish(int32 Index, const FVector& Previous) const;
	};
	struct FSweep
	{
		FVector Center = FVector::ZeroVector;
		TArray<uint32> Overlap;
	};
	TArray<FSample> Samples;
	// Indici di sonde sulla parte flessibile, distanziate fra loro nello spazio.
	TArray<int32> Edges[Count];
	void Separate(FPlant& Plant, double Seconds);
	TArray<FPlant> Plants;
	TArray<FSweep> Paths;

	bool Sample(UStaticMesh* Mesh);
	void Sweep(AVoxStudioProp& Prop, FSweep& Path, double Dt);
};
