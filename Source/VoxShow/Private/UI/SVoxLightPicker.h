#pragma once

#include "CoreMinimal.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/SlateTypes.h"
#include "Widgets/SCompoundWidget.h"

class SVoxHueWheel;
class SVoxLightMeter;

/** Il quadrante dello studio, con anteprima locale fino alla conferma. */
class SVoxLightPicker : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SVoxLightPicker)
		: _Initial(FLinearColor::White), _StudioNumber(1), _Percent(50) {}
		SLATE_ARGUMENT(FLinearColor, Initial)
		SLATE_ARGUMENT(int32, StudioNumber)
		SLATE_ARGUMENT(int32, Percent)
		SLATE_ARGUMENT(TFunction<void(FLinearColor)>, OnPreview)
		SLATE_ARGUMENT(TFunction<void(int32)>, OnLevel)
		SLATE_ARGUMENT(TFunction<void(bool)>, OnFinish)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	void Pick(float HueDegrees, float Saturation);
	/** Posizione della manopola da 1 a 10, indipendente dalla tinta. */
	void SetLevel(int32 Level);
	void Finish(bool bAccept);
	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event) override;
	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override;
	virtual FReply OnMouseWheel(const FGeometry& Geometry, const FPointerEvent& Event) override;

private:
	TFunction<void(FLinearColor)> Preview;
	TFunction<void(int32)> PreviewLevel;
	TFunction<void(bool)> Complete;
	TSharedPtr<SVoxHueWheel> Wheel;
	TSharedPtr<SVoxLightMeter> Meter;
	FLinearColor HSV = FLinearColor(0,0,1);
	int32 CurrentLevel = 5;
	float WheelRemainder = 0.f;
	bool bFinished = false;

	FSlateRoundedBoxBrush Collar = FSlateRoundedBoxBrush(FLinearColor::Black);
	FSlateRoundedBoxBrush Chip = FSlateRoundedBoxBrush(FLinearColor::White);
	FButtonStyle CancelStyle;
	FButtonStyle ApplyStyle;
	FButtonStyle SampleStyles[7];
};
