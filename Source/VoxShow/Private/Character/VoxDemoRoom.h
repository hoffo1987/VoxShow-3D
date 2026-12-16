#pragma once

#include "CoreMinimal.h"

class UMaterialInstanceDynamic;
class UPointLightComponent;
class USceneComponent;
class UTextRenderComponent;
class AVoxStudioWindow;

/** Scenografia della sola prova locale. Le coordinate sono in spazio mondo. */
struct FVoxDemoRoom
{
	bool Create(UWorld* World, const FBox& Bounds);
	void SetLighting(int32 Mode);
	void SetScreen(bool bOn);
	void SetOnAir(bool bOn);

	FVector Mic = FVector::ZeroVector;
	FVector Screen = FVector::ZeroVector;
	FVector Desk = FVector::ZeroVector;
	TArray<TWeakObjectPtr<AVoxStudioWindow>> Windows;

private:
	TWeakObjectPtr<UMaterialInstanceDynamic> Wall;
	TWeakObjectPtr<UMaterialInstanceDynamic> Accent;
	TWeakObjectPtr<UMaterialInstanceDynamic> Projection;
	TWeakObjectPtr<UMaterialInstanceDynamic> Tally;
	TWeakObjectPtr<UTextRenderComponent> MonitorTheme;
	TWeakObjectPtr<UPointLightComponent> TallyLight;
	TArray<TWeakObjectPtr<UPointLightComponent>> Washes;
	TArray<TWeakObjectPtr<USceneComponent>> Graphics;
};
