#pragma once

#include "CoreMinimal.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/SlateTypes.h"
#include "Widgets/SCompoundWidget.h"

class SVoxHueWheel;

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
		SLATE_ARGUMENT(TFunction<void(bool)>, OnFinish)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);
	void Pick(float HueDegrees, float Saturation);
	void Finish(bool bAccept);
	virtual bool SupportsKeyboardFocus() const override { return true; }
	virtual FReply OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event) override;
	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override;

private:
	TFunction<void(FLinearColor)> Preview;
	TFunction<void(bool)> Complete;
	TSharedPtr<SVoxHueWheel> Wheel;
	FLinearColor HSV = FLinearColor(0,0,1);
	bool bFinished = false;

	FSlateRoundedBoxBrush Panel = FSlateRoundedBoxBrush(FLinearColor::Black);
	FSlateRoundedBoxBrush Chip = FSlateRoundedBoxBrush(FLinearColor::White);
	FButtonStyle CancelStyle;
	FButtonStyle ApplyStyle;
	FButtonStyle SampleStyles[7];
};
