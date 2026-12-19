#pragma once

#include "CoreMinimal.h"

struct FVoxRoomDresser;
class UStaticMeshComponent;

// Stesse pose per montaggio e controllo, anche nella seconda ala.
// Le coordinate sono locali. La riflessione spetta a FVoxRoomDresser.
namespace VoxStudioPlants
{
	struct FSpecies
	{
		const TCHAR* Model;
		const TCHAR* Crown;
	};
	inline constexpr FSpecies Bird{TEXT("SM_Pianta"), TEXT("MI_Strelitzia")};
	inline constexpr FSpecies Palm{TEXT("SM_PiantaPalma"), TEXT("MI_Palma")};
	inline constexpr FSpecies Snake{TEXT("SM_PiantaSansevieria"), TEXT("MI_Sansevieria")};
	inline constexpr FSpecies Monstera{TEXT("SM_PiantaMonstera"), TEXT("MI_Monstera")};
	inline constexpr FSpecies Ficus{TEXT("SM_PiantaFicus"), TEXT("MI_Ficus")};

	struct FPlacement
	{
		FSpecies Species;
		FVector Local;
		float Yaw;
		double Scale;

		FLinearColor Tint() const
		{
			// Getti chiari e tendenti al giallo negli esemplari giovani,
			// verdi più profondi in quelli grandi. Il secondo atlante resta intatto.
			const float Age = FMath::Clamp(float((Scale - .94) / .16), -1.f, 1.f);
			return FLinearColor(1.f - .15f*Age, 1.f - .08f*Age, 1.f + .055f*Age);
		}
	};

	UStaticMeshComponent* Mount(const FVoxRoomDresser& Set, const FPlacement& Pose);

	// Il fronte delle chiome guarda verso -Y. Orientarlo verso il centro.
	// Vetrata, angolo della sala, regia, lampada, pannelli oppure rack.
	// I cinque posti cambiano specie da una sala alla successiva. La 01 mantiene la
	// strelitzia nella posizione usata dalla prova di contatto con la rivista.
	inline const FPlacement Layout[8][5] = {
		{ // 01
			{Ficus, {356, -212, .3}, -119, 0.98},
			{Palm, {-344, 256, .3}, 43, 1.08},
			{Snake, {-274, -430, .3}, 153, 0.84},
			{Bird, {375, 212, .3}, -64, 0.89},
			{Monstera, {-192, 307, .3}, 23, 0.79}
		},
		{ // 02
			{Snake, {367, -219, .3}, -133, 1.04},
			{Bird, {-355, 272, .3}, 58, 1.05},
			{Ficus, {-275, -425, .3}, 162, 0.86},
			{Monstera, {358, 207, .3}, -71, 0.91},
			{Palm, {257, -411, .3}, -138, 0.96}
		},
		{ // 03
			{Monstera, {354, -216, .3}, -109, 0.96},
			{Ficus, {-341, 293, .3}, 41, 1.09},
			{Bird, {-268, -420, .3}, 169, 0.86},
			{Palm, {353, 204, .3}, -48, 0.90},
			{Snake, {282, -442, .3}, -164, 1.00}
		},
		{ // 04
			{Bird, {363, -224, .3}, -127, 0.98},
			{Monstera, {-337, 298, .3}, 62, 1.10},
			{Palm, {-280, -422, .3}, 149, 0.82},
			{Snake, {371, 211, .3}, -57, 0.96},
			{Ficus, {-184, 261, .3}, 34, 0.81}
		},
		{ // 05
			{Palm, {351, -212, .3}, -115, 0.93},
			{Snake, {-361, 268, .3}, 49, 1.07},
			{Monstera, {-277, -427, .3}, 160, 0.85},
			{Ficus, {359, 210, .3}, -67, 0.91},
			{Bird, {272, -411, .3}, -152, 1.01}
		},
		{ // 06
			{Monstera, {352, -198, .3}, -131, 1.02},
			{Palm, {-333, 283, .3}, 51, 1.01},
			{Bird, {-262, -422, .3}, 136, 0.78},
			{Snake, {368, 214, .3}, -41, 1.02},
			{Ficus, {-202, 311, .3}, 18, 0.94}
		},
		{ // 07
			{Bird, {354, -204, .3}, -113, 1.07},
			{Snake, {-356, 309, .3}, 36, 0.91},
			{Monstera, {-263, -408, .3}, 143, 0.99},
			{Ficus, {361, 199, .3}, -49, 1.03},
			{Palm, {-194, 258, .3}, 28, 1.05}
		},
		{ // 08
			{Palm, {357, -228, .3}, -122, 0.99},
			{Ficus, {-353, 273, .3}, 59, 1.01},
			{Snake, {-285, -437, .3}, 172, 1.10},
			{Bird, {351, 194, .3}, -52, 0.94},
			{Monstera, {265, -429, .3}, -127, 0.88}
		}
	};

	inline constexpr int32 PotsPerRoom = UE_ARRAY_COUNT(Layout[0]);
}
