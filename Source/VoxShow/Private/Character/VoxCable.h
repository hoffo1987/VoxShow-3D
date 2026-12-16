#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;

namespace VoxCable
{
	inline constexpr int32 Sides = 12;

	/** Tubo di gomma sul percorso in cm locali. Un profilo di raggi opzionale
	 * consente di costruire anche le ghiere tornite dei connettori. */
	double Tube(UProceduralMeshComponent& Mesh, const TArray<FVector>& Path, double Radius,
		int32 Section = 0, const TArray<double>& Profile = {});
}
