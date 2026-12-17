#pragma once
#include "CoreMinimal.h"

// Quote del disegno in centimetri. La traslazione reale viene dal volume della cabina.
namespace VoxAuditorium
{
	inline const FVector PlanBooth(5120,0,0);
	inline const FVector Screen(2400,0,-448);
	constexpr double Width = 1120.;
	constexpr double ScreenHeight = 630.;
	constexpr int32 Rows = 14;
	constexpr int32 Seats = 20;
	constexpr double Pitch = 154.;
	inline FVector Chair(int32 Row, int32 N)
	{
		const double Rank = FMath::Abs(N-9.5)-.5;
		return FVector(2990.+Pitch*Row-.20*Rank*Rank,(N<10 ? -1. : 1.)*(130.+74.*Rank),-802.+34.*Row);
	}
	inline bool HasSnack(int32 Row, int32 N)
	{
		return (Row==11 && N==10) || (Row==6 && N==9) || (Row==4 && N==13) || (Row==9 && N==4);
	}
}
