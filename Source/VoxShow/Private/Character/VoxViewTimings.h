#pragma once

#include "CoreMinimal.h"
#include "ChartCreation.h"
#include "VoxShow.h"

// Il motore campiona separatamente i due thread CPU e il tempo GPU del dispositivo.
// Le durate possono sovrapporsi. Un contatore assente non viene stimato dagli altri.
struct FVoxViewTimings final : IPerformanceDataConsumer
{
	explicit FVoxViewTimings(const TCHAR* Where) : View(Where) {}
	FString View;
	TArray<double> Game, Render, GPU, Frames;
	void StartCharting() override {}
	void ProcessFrame(const FFrameData& Sample) override
	{
		Frames.Add(Sample.TrueDeltaSeconds * 1000.);
		Game.Add(Sample.GameThreadTimeSeconds * 1000.);
		Render.Add(Sample.RenderThreadTimeSeconds * 1000.);
		if (Sample.GPUTimeSeconds > 0.) { GPU.Add(Sample.GPUTimeSeconds * 1000.); }
	}
	void StopCharting() override
	{
		auto Summary = [](TArray<double>& Times) -> FString
		{
			if (Times.IsEmpty()) { return TEXT("n.d."); }
			Times.Sort();
			const int32 N = Times.Num();
			return FString::Printf(TEXT("%.2f/%.2f"), (Times[(N-1)/2] + Times[N/2]) * .5, Times[(95*N-1)/100]);
		};
		UE_LOG(LogVoxShow, Display, TEXT("%s: %d campioni, mediana/p95 ms, gioco %s, rendering %s, GPU %s (%d validi), intervallo %s"),
			*View, Frames.Num(), *Summary(Game), *Summary(Render), *Summary(GPU), GPU.Num(), *Summary(Frames));
	}
};
