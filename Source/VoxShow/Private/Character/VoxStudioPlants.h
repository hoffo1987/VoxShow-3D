#pragma once

#include "CoreMinimal.h"

// Stesse pose per montaggio e controllo, anche nella seconda ala.
// Le coordinate sono locali. La riflessione spetta a FVoxRoomDresser.
namespace VoxStudioPlants
{
	inline constexpr const TCHAR* Bird = TEXT("SM_Pianta");
	inline constexpr const TCHAR* Palm = TEXT("SM_PiantaPalma");
	inline constexpr const TCHAR* Snake = TEXT("SM_PiantaSansevieria");
	inline constexpr const TCHAR* Monstera = TEXT("SM_PiantaMonstera");
	inline constexpr const TCHAR* Ficus = TEXT("SM_PiantaFicus");

	struct FPlacement
	{
		const TCHAR* Model;
		FVector Local;
		float Yaw;
		double Scale;
	};

	// Il fronte delle chiome guarda verso -Y. Orientarlo verso il centro.
	// Vetrata, angolo della sala, regia, lampada. La 01 mantiene la
	// strelitzia nella posizione usata dalla prova di contatto con la rivista.
	inline const FPlacement Layout[8][4] = {
		{ // 01
			{Ficus, {356, -212, .3}, -119, 0.98},
			{Palm, {-347, 278, .3}, 43, 1.02},
			{Snake, {-274, -430, .3}, 153, 0.84},
			{Bird, {375, 212, .3}, -64, 0.89}
		},
		{ // 02
			{Snake, {367, -219, .3}, -133, 1.04},
			{Bird, {-355, 272, .3}, 58, 1.05},
			{Ficus, {-275, -425, .3}, 162, 0.86},
			{Monstera, {358, 207, .3}, -71, 0.91}
		},
		{ // 03
			{Monstera, {354, -216, .3}, -109, 0.96},
			{Ficus, {-348, 286, .3}, 41, 1.04},
			{Bird, {-268, -432, .3}, 169, 0.86},
			{Palm, {353, 204, .3}, -48, 0.90}
		},
		{ // 04
			{Bird, {363, -224, .3}, -127, 0.98},
			{Monstera, {-343, 281, .3}, 62, 1.06},
			{Palm, {-280, -422, .3}, 149, 0.82},
			{Snake, {371, 211, .3}, -57, 0.96}
		},
		{ // 05
			{Palm, {351, -212, .3}, -115, 0.93},
			{Snake, {-361, 268, .3}, 49, 1.07},
			{Monstera, {-277, -427, .3}, 160, 0.85},
			{Ficus, {359, 210, .3}, -67, 0.91}
		},
		{ // 06
			{Monstera, {353, -221, .3}, -131, 1.00},
			{Palm, {-345, 287, .3}, 51, 0.98},
			{Ficus, {-271, -428, .3}, 141, 0.83},
			{Snake, {368, 214, .3}, -41, 1.02}
		},
		{ // 07
			{Ficus, {358, -219, .3}, -113, 0.95},
			{Bird, {-348, 283, .3}, 36, 1.09},
			{Snake, {-280, -435, .3}, 159, 0.89},
			{Palm, {354, 209, .3}, -59, 0.87}
		},
		{ // 08
			{Snake, {371, -216, .3}, -122, 1.01},
			{Ficus, {-353, 273, .3}, 59, 1.01},
			{Bird, {-272, -429, .3}, 153, 0.87},
			{Monstera, {357, 212, .3}, -52, 0.94}
		}
	};
}
