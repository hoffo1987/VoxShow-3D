#include "UI/SVoxLightPicker.h"

#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "UI/VoxUiTokens.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"

// Usiamo il disco di Slate. Il puntatore segue il mouse in coordinate locali
// anche a schermi scalati, senza spostare il cursore quando si rilascia.
class SVoxHueWheel final : public SLeafWidget
{
public:
	DECLARE_DELEGATE_TwoParams(FOnPick, float, float);
	SLATE_BEGIN_ARGS(SVoxHueWheel) {}
		SLATE_EVENT(FOnPick, OnPick)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs) { OnPick = InArgs._OnPick; }

	void SetChoice(FLinearColor InHSV)
	{
		Choice = InHSV;
		Invalidate(EInvalidateWidgetReason::Paint);
	}

	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		if (Event.GetEffectingButton() != EKeys::LeftMouseButton || !SelectAt(Geometry,Event,false))
		{
			return FReply::Unhandled();
		}
		return FReply::Handled().CaptureMouse(SharedThis(this)).PreventThrottling();
	}

	virtual FReply OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		if (!HasMouseCapture()) { return FReply::Unhandled(); }
		SelectAt(Geometry,Event,true);
		return FReply::Handled();
	}

	virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		if (!HasMouseCapture() || Event.GetEffectingButton() != EKeys::LeftMouseButton) { return FReply::Unhandled(); }
		SelectAt(Geometry,Event,true);
		return FReply::Handled().ReleaseMouseCapture();
	}

private:
	static constexpr float Radius = 120.f;
	static constexpr float Extent = Radius + 10.f;
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(2.f*Extent,2.f*Extent); }

	bool SelectAt(const FGeometry& Geometry, const FPointerEvent& Event, bool bDrag)
	{
		const FVector2f Local = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
		const FVector2f V = (Local - FVector2f(Extent)) / Radius;
		const float Distance = V.Size();
		if (Distance > 1.f && !bDrag) { return false; }
		OnPick.ExecuteIfBound(FMath::RadiansToDegrees(FMath::Atan2(V.Y,V.X)), FMath::Min(1.f,Distance));
		return true;
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&,
		FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool) const override
	{
		const FVector2f Center(Extent);
		const FLinearColor Tint = Style.GetColorAndOpacityTint();
		FSlateDrawElement::MakeBox(Out,Layer,
			Geometry.ToPaintGeometry(FVector2f(2.f*Radius), FSlateLayoutTransform(Center - FVector2f(Radius))),
			FCoreStyle::Get().GetBrush("ColorWheel.HueValueCircle"), ESlateDrawEffect::None, Tint);
		const float A = FMath::DegreesToRadians(Choice.R);
		const FVector2f At = Center + FVector2f(FMath::Cos(A),FMath::Sin(A)) * (Choice.G * Radius);
		// Doppio contorno, visibile sia al centro bianco sia sui blu del bordo.
		auto Disc = [&](float R, FLinearColor Color)
		{
			FSlateDrawElement::MakeBox(Out,++Layer,
				Geometry.ToPaintGeometry(FVector2f(2.f*R), FSlateLayoutTransform(At-FVector2f(R))),
				&Circle, ESlateDrawEffect::None, Color*Tint);
		};
		Disc(10.f,FLinearColor::Black);
		Disc(8.5f,FLinearColor::White);
		Disc(6.f,Choice.HSVToLinearRGB());
		return Layer;
	}

	FOnPick OnPick;
	FLinearColor Choice = FLinearColor(0,0,1);
	FSlateRoundedBoxBrush Circle = FSlateRoundedBoxBrush(FLinearColor::White);
};

void SVoxLightPicker::Construct(const FArguments& InArgs)
{
	const FVoxUiTokens& T = FVoxUiTokens::Get();
	Preview = InArgs._OnPreview;
	Complete = InArgs._OnFinish;
	HSV = InArgs._Initial.LinearRGBToHSV();
	HSV.B = HSV.A = 1.f;
	Panel = FSlateRoundedBoxBrush(T.Background, T.RadiusPanel, T.Outline.CopyWithNewOpacity(.45f), 1.f);
	Chip = FSlateRoundedBoxBrush(FLinearColor::White,T.RadiusControl);

	auto ButtonLook = [](const FSlateBrush& Normal, const FSlateBrush& Hover, const FSlateBrush& Down)
	{
		return FButtonStyle().SetNormal(Normal).SetHovered(Hover).SetPressed(Down)
			.SetNormalPadding(FMargin(0.f)).SetPressedPadding(FMargin(0.f));
	};
	CancelStyle = ButtonLook(FSlateRoundedBoxBrush(T.Raised,T.RadiusControl),
		FSlateRoundedBoxBrush(T.Raised,T.RadiusControl,T.Focus,1.f), FSlateRoundedBoxBrush(T.Surface,T.RadiusControl));
	ApplyStyle = ButtonLook(FSlateRoundedBoxBrush(T.Action,T.RadiusControl),
		FSlateRoundedBoxBrush(T.Focus,T.RadiusControl), FSlateRoundedBoxBrush(T.Action,T.RadiusControl,T.OnAction,2.f));
	auto Label = [](const FString& Text, float Size, FLinearColor Color, bool bBold = true)
	{
		return SNew(STextBlock).Text(FText::FromString(Text)).ColorAndOpacity(FSlateColor(Color))
			.Font(FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", FVoxUiTokens::FontPoints(Size)));
	};
	auto Command = [&](bool bApply)
	{
		return SNew(SBox).HeightOverride(T.Section)
		[
			SNew(SButton).ButtonStyle(bApply ? &ApplyStyle : &CancelStyle).IsFocusable(false)
			.ContentPadding(0.f).HAlign(HAlign_Center).VAlign(VAlign_Center).Cursor(EMouseCursor::Hand)
			.OnClicked_Lambda([this,bApply]() { Finish(bApply); return FReply::Handled(); })
			[
				Label(bApply ? TEXT("Applica") : TEXT("Annulla"), T.Body, bApply ? T.OnAction : T.Text)
			]
		];
	};

	// Tinta e saturazione, sempre a pari intensità. Il primo campione è il bianco neutro.
	const FVector2f Samples[] = {{0.f,0.f}, {32.f,.79f}, {8.f,.9f}, {328.f,.83f}, {266.f,.86f}, {211.f,.94f}, {164.f,.91f}};
	static_assert(UE_ARRAY_COUNT(Samples) == UE_ARRAY_COUNT(SampleStyles));
	auto Row = SNew(SHorizontalBox);
	for (int32 I=0; I<int32(UE_ARRAY_COUNT(Samples)); ++I)
	{
		const FVector2f HS = Samples[I];
		const FLinearColor Color = FLinearColor(HS.X,HS.Y,1.f).HSVToLinearRGB();
		const float R = T.RadiusControl;
		SampleStyles[I] = ButtonLook(FSlateRoundedBoxBrush(Color,R),
			FSlateRoundedBoxBrush(Color,R,T.Text,2.f),FSlateRoundedBoxBrush(Color,R,T.Ink,2.f));
		Row->AddSlot().FillWidth(1.f).Padding(I ? T.Sm : 0.f,0.f,0.f,0.f)
		[
			SNew(SButton).ButtonStyle(&SampleStyles[I]).ContentPadding(0.f).IsFocusable(false).Cursor(EMouseCursor::Hand)
			.OnClicked_Lambda([this,HS]() { Pick(HS.X,HS.Y); return FReply::Handled(); })
		];
	}

	auto Content = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f)
			[
				Label(FString::Printf(TEXT("STUDIO  %02d"),InArgs._StudioNumber), T.Label,T.Focus)
			]
			+ SHorizontalBox::Slot().AutoWidth()
			[
				Label(FString::Printf(TEXT("Intensità  %d%%"),InArgs._Percent), T.Label,T.TextSecondary)
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f,T.Sm,0.f,T.Md)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
			[
				Label(TEXT("Colore della luce"), T.Title,T.Text)
			]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SNew(SBox).WidthOverride(T.Xxl).HeightOverride(T.Xxl)
				[
					SNew(SImage).Image(&Chip).ColorAndOpacity_Lambda([this]() { return FSlateColor(HSV.HSVToLinearRGB()); })
				]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
		[
			SAssignNew(Wheel,SVoxHueWheel).OnPick(this,&SVoxLightPicker::Pick)
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f,T.Sm,0.f,T.Xl)
		[
			Label(TEXT("Trascina al centro per il bianco."),T.Caption,T.TextSecondary,false)
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f,0.f,0.f,T.Sm)
		[
			Label(TEXT("Scelte rapide"),T.Caption,T.Text)
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).HeightOverride(T.Xxl+T.Xs)[Row]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f,T.Xl,0.f,0.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f,0.f,T.Md,0.f)[Command(false)]
			+ SHorizontalBox::Slot().FillWidth(1.f)[Command(true)]
		];
	Wheel->SetChoice(HSV);

	// Mantiene il pannello al margine e lascia libera l'anteprima anche a 720p.
	ChildSlot
	[
		SNew(SScaleBox).Stretch(EStretch::ScaleToFit).HAlign(HAlign_Left).VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(1280.f).HeightOverride(720.f)
			.HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(T.Xxl)
			[
				SNew(SBox).WidthOverride(344.f)
				[
					SNew(SBorder).BorderImage(&Panel).Padding(T.Xl)[Content]
				]
			]
		]
	];
}

void SVoxLightPicker::Pick(float HueDegrees, float Saturation)
{
	if (bFinished || !FMath::IsFinite(HueDegrees) || !FMath::IsFinite(Saturation)) { return; }
	float Hue = FMath::Fmod(HueDegrees,360.f);
	if (Hue < 0.f) { Hue += 360.f; }
	const FLinearColor Next(Hue,FMath::Clamp(Saturation,0.f,1.f),1.f,1.f);
	if (Next == HSV) { return; }
	HSV = Next;
	Wheel->SetChoice(HSV);
	if (Preview) { Preview(HSV.HSVToLinearRGB()); }
}

void SVoxLightPicker::Finish(bool bAccept)
{
	if (bFinished) { return; }
	bFinished = true;
	// La conferma può rimuovere il widget dal viewport durante la chiamata.
	auto Callback = MoveTemp(Complete);
	if (Callback) { Callback(bAccept); }
}

FReply SVoxLightPicker::OnPreviewKeyDown(const FGeometry& Geometry, const FKeyEvent& Event)
{
	const FKey Key = Event.GetKey();
	if (Key == EKeys::Escape || Key == EKeys::Enter)
	{
		Finish(Key == EKeys::Enter);
		return FReply::Handled().ReleaseMouseCapture();
	}
	if (Key == EKeys::Left || Key == EKeys::Right)
	{
		Pick(HSV.R + (Key == EKeys::Left ? -1.f : 1.f) * (Event.IsShiftDown() ? 1.f : 5.f),HSV.G);
		return FReply::Handled();
	}
	if (Key == EKeys::Up || Key == EKeys::Down)
	{
		Pick(HSV.R,HSV.G + (Key == EKeys::Down ? -1.f : 1.f) * (Event.IsShiftDown() ? .01f : .05f));
		return FReply::Handled();
	}
	return SCompoundWidget::OnPreviewKeyDown(Geometry,Event);
}

FReply SVoxLightPicker::OnMouseButtonDown(const FGeometry&, const FPointerEvent&)
{
	// Anche dopo un clic sull'anteprima, Invio ed Esc restano nel selettore.
	return FReply::Handled().SetUserFocus(SharedThis(this),EFocusCause::Mouse);
}
