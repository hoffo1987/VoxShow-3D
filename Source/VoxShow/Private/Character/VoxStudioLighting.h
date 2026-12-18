#pragma once

#include "CoreMinimal.h"

class ULightComponent;
class UMaterialInstanceDynamic;
class USceneComponent;
class UTextRenderComponent;
struct FVoxRoomDresser;

// Un byte per studio, anche quando il primo pacchetto arriva prima del montaggio.
struct FVoxLightSetting
{
	int32 Mode = 2;
	int32 Level = 5;

	bool Adjust(int32 Step)
	{
		if (Step == 0) { Mode = (Mode + 1) % 3; return true; }
		if (Step != 1 && Step != -1) { return false; }
		const int32 Next = FMath::Clamp(Level + Step, 1, 10);
		if (Next == Level) { return false; }
		Level = Next;
		return true;
	}

	uint8 Pack() const { return static_cast<uint8>(10 * Mode + Level - 1); }
	static FVoxLightSetting Unpack(uint8 Value)
	{
		if (Value >= 30) { return {}; }
		return {Value / 10, 1 + Value % 10};
	}
	const TCHAR* Name() const
	{
		return Mode == 0 ? TEXT("Lavanda") : Mode == 1 ? TEXT("Laguna") : TEXT("Tramonto");
	}
};

struct FVoxStudioLighting
{
	struct FSource
	{
		TWeakObjectPtr<ULightComponent> Light;
		float Lumens;
		float Minimum;
		bool bAccent;
	};

	FVoxLightSetting Setting;
	FVector Center = FVector::ZeroVector;
	TArray<FSource> Sources;
	TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> Accents;
	TWeakObjectPtr<UMaterialInstanceDynamic> Shade;
	TWeakObjectPtr<UMaterialInstanceDynamic> Walls;
	TWeakObjectPtr<UTextRenderComponent> Monitor;
	bool bLampOn = true;

	void Install(const FVoxRoomDresser& Set, ULightComponent* Tally, ULightComponent* Reader,
		ULightComponent* Lamp, const TArray<ULightComponent*>& Washes);
	void Select(FVoxLightSetting Next, bool bInitial = false);
	void Tick(float Delta);
	void Paint(int32 Index);
	void UpdateShade();
	bool Near(const FVector& Eye) const;
	bool AimedAt(const FVector& Eye, const FVector& Direction) const;

private:
	void Apply(float Amount, FLinearColor Hue);
	void MountPanel(const FVoxRoomDresser& Set);
	TWeakObjectPtr<UMaterialInstanceDynamic> Indicator;
	TWeakObjectPtr<UTextRenderComponent> Title;
	TWeakObjectPtr<UTextRenderComponent> Percent;
	TWeakObjectPtr<USceneComponent> Needle;
	TWeakObjectPtr<USceneComponent> LevelBar;
	float Elapsed = 0.f;
	float StartAmount = 0.f;
	float CurrentAmount = 0.f;
	FLinearColor StartHue = FLinearColor::Black;
	FLinearColor CurrentHue = FLinearColor::Black;
};
