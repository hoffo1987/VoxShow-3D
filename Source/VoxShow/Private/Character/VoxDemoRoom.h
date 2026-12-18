#pragma once

#include "CoreMinimal.h"
#include "VoxBoom.h"
#include "VoxFoliage.h"
#include "VoxHeadphoneCable.h"
#include "VoxLectern.h"
#include "VoxScriptBook.h"
#include "VoxStudioLighting.h"

class UMaterialInstanceDynamic;
class UPointLightComponent;
class USceneComponent;
class UTextRenderComponent;
class AVoxStudioWindow;
class AVoxStudioProp;

enum class EVoxControl { None, Lamp, Script, Lectern, Console, Rack, Chair, Sofa, Monitors, Wall, Lights, Arm, Mic, Screen };

/** Allestimento della partita e della prova locale. Le coordinate sono in spazio mondo. */
struct FVoxDemoRoom
{
	bool Create(UWorld* World, const FBox& Bounds, bool bPreview = true);
	void SetLighting(int32 Mode);
	void SetStudioLight(int32 Index, FVoxLightSetting Next);
	FVoxStudioLighting& StudioLighting(int32 Index) { check(Index >= 0 && Index < 8); return LightingRigs[Index]; }
	void TickLighting(float Delta);
	FVoxLightSetting GetStudioLight(int32 Index) const;
	int32 FindLightPanel(const FVector& Eye, const FVector& Direction) const;
	bool IsNearLightPanel(int32 Index, const FVector& Eye) const;
	void SetPaint(int32 Paint);
	void SetScreen(bool bOn);
	void SetOnAir(bool bOn);
	void SetLiveStudios(uint8 Mask);
	void ToggleLamp();
	void TurnPage();
	void SetMaster(int32 Step);
	void SetFilter(bool bRadio);
	void UpdatePanel(float Delta, float Signal);
	bool NearEntrance(const FVector& Position) const;
	void MoveEntrance(bool bOpen, float Delta);
	void UpdateEntrance(const FVector& Position, float Delta) { MoveEntrance(NearEntrance(Position),Delta); }
	TWeakObjectPtr<UStaticMeshComponent> Entrance[2];
	float EntranceTravel = 0.f;
	void ResetItems();
	void LoadSeat(bool bOccupied) { bLoaded = bOccupied; }
	double SeatDrop() const { return (Sink.X+Sink.Y)*.5; }
	double SeatHeight() const;
	double SeatTop(int32 Side) const;
	double SeatImpact = 0.;
	int32 LeafHits() const { return Foliage.Hits; }
	int32 LeafTransfers() const { return Foliage.Transfers; }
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
	FVoxScriptBook Book;
	struct FDemoLectern : FVoxLectern
	{
		TArray<FText> Scenes[2];
		bool IsSecondPrinted() const { return IsPrinted(Scenes[1]); }
	} Lectern;
	FVoxHeadphoneCable Cable;
	FVector Screen = FVector::ZeroVector;
	FVector Desk = FVector::ZeroVector;
	TArray<TWeakObjectPtr<AVoxStudioWindow>> Windows;

private:
	bool BuildStudio(UWorld* World, const FBox& Bounds, bool bPreview, int32 Index);
	FVoxFoliage Foliage;
	bool bLoaded = false;
	FVector2D Sink = FVector2D::ZeroVector;
	FVector2D Rate = FVector2D::ZeroVector;
	TWeakObjectPtr<UStaticMeshComponent> Pads[2];
	TWeakObjectPtr<UStaticMeshComponent> Supports[2];
	void UpdatePad(int32 Side);
	void StepSeat(float Delta);
	TMap<TWeakObjectPtr<UPrimitiveComponent>, EVoxControl> Controls;
	FVoxStudioLighting LightingRigs[8];
	TWeakObjectPtr<UMaterialInstanceDynamic> RackLed;
	TArray<TWeakObjectPtr<USceneComponent>> Reading;
	TArray<TWeakObjectPtr<USceneComponent>> Sliders;
	TArray<TWeakObjectPtr<USceneComponent>> Meters;
	float MixPosition = .75f;
	float Meter = 0.f;
	int32 LastLevel = -1;
	TWeakObjectPtr<UMaterialInstanceDynamic> Projection;
	TWeakObjectPtr<UMaterialInstanceDynamic> StudioLights[8];
	TWeakObjectPtr<UMaterialInstanceDynamic> LoungeLight;
	TWeakObjectPtr<UPointLightComponent> TallyLights[8];
	TArray<TWeakObjectPtr<USceneComponent>> Graphics;
};
