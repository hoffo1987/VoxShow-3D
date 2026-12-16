#pragma once

#include "CoreMinimal.h"
#include "VoxBoom.h"
#include "VoxFoliage.h"
#include "VoxHeadphoneCable.h"
#include "VoxLectern.h"

class UMaterialInstanceDynamic;
class UPointLightComponent;
class USceneComponent;
class UTextRenderComponent;
class AVoxStudioWindow;
class AVoxStudioProp;

enum class EVoxControl { None, Lamp, Script, Lectern, Console, Rack, Chair, Sofa, Monitors, Wall, Lights, Arm, Mic, Screen };

/** Scenografia della sola prova locale. Le coordinate sono in spazio mondo. */
struct FVoxDemoRoom
{
	bool Create(UWorld* World, const FBox& Bounds);
	void SetLighting(int32 Mode);
	void SetPaint(int32 Paint);
	void SetScreen(bool bOn);
	void SetOnAir(bool bOn);
	void ToggleLamp();
	void TurnPage();
	void SetMaster(int32 Step);
	void SetFilter(bool bRadio);
	void UpdatePanel(float Delta, float Signal);
	void ResetItems();
	int32 LeafHits() const { return Foliage.Hits; }
	double LeafBend() const { return Foliage.MaxBend; }
	bool TouchLeaf(FVector Eye, FVector Aim, double Range, bool bPush)
	{
		return Foliage.Touch(Eye, Aim, Range, bPush);
	}
	EVoxControl ControlAt(UPrimitiveComponent* Part) const;
	bool bLampOn = true;
	bool bRadioFilter = false;
	bool bSecondPage = false;
	int32 Master = 3;
	TArray<TWeakObjectPtr<AVoxStudioProp>> Items;

	FVoxBoom Arm;
	FVoxLectern Lectern;
	FVoxHeadphoneCable Cable;
	FVector Screen = FVector::ZeroVector;
	FVector Desk = FVector::ZeroVector;
	TArray<TWeakObjectPtr<AVoxStudioWindow>> Windows;

private:
	FVoxFoliage Foliage;
	TMap<TWeakObjectPtr<UPrimitiveComponent>, EVoxControl> Controls;
	TWeakObjectPtr<UMaterialInstanceDynamic> Bulb;
	TWeakObjectPtr<UMaterialInstanceDynamic> RackLed;
	TArray<TWeakObjectPtr<USceneComponent>> Reading;
	TArray<TWeakObjectPtr<USceneComponent>> Sliders;
	TArray<TWeakObjectPtr<USceneComponent>> Meters;
	float MixPosition = .75f;
	float Meter = 0.f;
	int32 LastLevel = -1;
	TWeakObjectPtr<UMaterialInstanceDynamic> Wall;
	TWeakObjectPtr<UMaterialInstanceDynamic> Accent;
	TWeakObjectPtr<UMaterialInstanceDynamic> Projection;
	TWeakObjectPtr<UMaterialInstanceDynamic> Tally;
	TWeakObjectPtr<UTextRenderComponent> MonitorTheme;
	TWeakObjectPtr<UPointLightComponent> TallyLight;
	TArray<TWeakObjectPtr<UPointLightComponent>> Washes;
	TArray<TWeakObjectPtr<USceneComponent>> Graphics;
};
