#pragma once

#include "CoreMinimal.h"

class ULightComponent;
class UMaterialInstanceDynamic;
class USceneComponent;
class UTextRenderComponent;
struct FVoxRoomDresser;

// Il byte basso mantiene la codifica dei tre preset. Gli altri tre portano la tinta RGB.
struct FVoxLightSetting
{
	int32 Mode = 2;
	int32 Level = 5;
	uint32 RGB = 0;

	static bool ValidTint(uint32 Value)
	{
		// Luminosità separata. Il canale più alto del selettore vale sempre 1.
		return Value <= 0xffffffu && ((Value & 255u) == 255u ||
			((Value >> 8) & 255u) == 255u || (Value >> 16) == 255u);
	}
	static uint32 EncodeTint(FLinearColor Color)
	{
		const float Peak = FMath::Max3(Color.R,Color.G,Color.B);
		if (Peak <= 0.f || !FMath::IsFinite(Peak)) { return 0; }
		const FColor Bytes = (Color / Peak).ToFColor(false);
		return (uint32(Bytes.R)<<16) | (uint32(Bytes.G)<<8) | Bytes.B;
	}
	FLinearColor Tint() const
	{
		if (RGB) { return FLinearColor((RGB>>16)/255.f, ((RGB>>8)&255u)/255.f, (RGB&255u)/255.f); }
		static const FLinearColor Colors[] = {{.54f,.34f,1.f}, {.084f,.79f,.65f}, {1.f,.376f,.125f}};
		return Colors[Mode];
	}

	bool Adjust(int32 Step)
	{
		if (Step == 0 && RGB) { RGB = 0; return true; }
		if (Step == 0) { Mode = (Mode + 1) % 3; return true; }
		if (Step != 1 && Step != -1) { return false; }
		const int32 Next = FMath::Clamp(Level + Step, 1, 10);
		if (Next == Level) { return false; }
		Level = Next;
		return true;
	}

	uint32 Pack() const { return (RGB << 8) | uint32(10 * Mode + Level - 1); }
	static FVoxLightSetting Unpack(uint32 Value)
	{
		const int32 Dial = int32(Value & 255u);
		const uint32 Color = Value >> 8;
		if (Dial >= 30 || (Color && !ValidTint(Color))) { return {}; }
		return {Dial / 10, 1 + Dial % 10, Color};
	}
	const TCHAR* Name() const
	{
		if (RGB) { return TEXT("Personale"); }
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
		bool bAmbient;
		FLinearColor Original;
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
		ULightComponent* Lamp, const TArray<ULightComponent*>& Washes, const TArray<ULightComponent*>& Ambient);
	void Select(FVoxLightSetting Next, bool bInitial = false);
	void Tick(float Delta);
	void Preview(TOptional<uint32> RGB);
	void Paint(int32 Index);
	void UpdateShade();
	bool Near(const FVector& Eye) const;
	bool AimedAt(const FVector& Eye, const FVector& Direction) const;

private:
	void Apply(float Amount, FLinearColor Hue, float Mix);
	TOptional<uint32> PreviewRGB;
	float StartMix = 0.f;
	float CurrentMix = 0.f;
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
