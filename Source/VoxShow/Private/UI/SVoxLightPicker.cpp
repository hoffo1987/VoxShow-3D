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
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace VoxLightUi
{
	// Tre riflessi sullo stesso profilo, in coordinate Slate anche con DPI diversi.
	static void Coat(FSlateWindowElementList& Out, int32 Layer, const FGeometry& G, FVector2f Offset, FVector2f Size,
		float Radius, FLinearColor Top, FLinearColor Middle, FLinearColor Bottom, FLinearColor Tint)
	{
		TArray<FSlateGradientStop> Stops;
		Stops.Reserve(3);
		Stops.Emplace(FVector2f::ZeroVector,Top*Tint);
		Stops.Emplace(Size*.43f,Middle*Tint);
		Stops.Emplace(Size,Bottom*Tint);
		FSlateDrawElement::MakeGradient(Out,Layer,G.ToPaintGeometry(Size,FSlateLayoutTransform(Offset)),
			MoveTemp(Stops),Orient_Horizontal,ESlateDrawEffect::None,FVector4f(Radius,Radius,Radius,Radius));
	}

	// Il bordo in noce, il filetto d'ottone e la piastra hanno la stessa sagoma
	// del comando sulla parete. Il fregio resta allineato alla sigla dello studio.
	class SPlate final : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SPlate) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&,
			FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool) const override
		{
			const FVoxUiTokens& T = FVoxUiTokens::Get();
			const FVector2f Size = G.GetLocalSize();
			const FLinearColor Tint = Style.GetColorAndOpacityTint();
			const FLinearColor Walnut = FMath::Lerp(T.OnAction,T.Action,.075f);
			const FLinearColor Brass = FMath::Lerp(T.OnAction,T.Focus,.47f);
			auto Edge = [&](float Inset, FLinearColor A, FLinearColor B, FLinearColor C)
			{
				Coat(Out,++Layer,G,FVector2f(Inset),Size-FVector2f(2.f*Inset),T.RadiusPanel+T.Xs-Inset,A,B,C,Tint);
			};
			Edge(0.f,Brass,Walnut,T.OnAction);
			Edge(1.f,Walnut,T.OnAction,Walnut);
			Edge(T.Xs,T.Focus,Brass,FMath::Lerp(Brass,T.Focus,.28f));
			Edge(T.Xs+1.5f,T.Surface,T.Background,FMath::Lerp(T.Background,T.Surface,.25f));
			for (int32 I=-2; I<=2; ++I)
			{
				const float Half = T.Sm-2.5f*FMath::Abs(I);
				const FVector2f Offset(T.Xl+11.f+I*5.f,T.Xl+T.Sm-Half);
				FSlateDrawElement::MakeBox(Out,Layer+1,
					G.ToPaintGeometry(FVector2f(2.5f,Half*2.f),FSlateLayoutTransform(Offset)),
					&Bar,ESlateDrawEffect::None,T.Focus*Tint);
			}
			return Layer+1;
		}
	private:
		FSlateRoundedBoxBrush Bar = FSlateRoundedBoxBrush(FLinearColor::White,1.25f);
	};
}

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

	virtual FReply OnMouseButtonDoubleClick(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		return OnMouseButtonDown(Geometry,Event);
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
	static constexpr float Radius = 108.f;
	static constexpr float Extent = Radius + 16.f;
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(2.f*Extent,2.f*Extent); }

	bool SelectAt(const FGeometry& Geometry, const FPointerEvent& Event, bool bDrag)
	{
		const FVector2f Local = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
		const FVector2f V = (Local - FVector2f(Extent)) / Radius;
		const float Distance = V.Size();
		if (Distance > Extent / Radius && !bDrag) { return false; }
		// In prossimità del centro è facile fermarsi sul bianco senza perdere
		// l'ultima tonalità, che si può poi riprendere con la freccia in alto.
		const bool bWhite = Distance*Radius < 4.f;
		OnPick.ExecuteIfBound(bWhite ? Choice.R : FMath::RadiansToDegrees(FMath::Atan2(V.Y,V.X)),
			bWhite ? 0.f : FMath::Min(1.f,Distance));
		return true;
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&,
		FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool) const override
	{
		const FVector2f Center(Extent);
		const FLinearColor Tint = Style.GetColorAndOpacityTint();
		const FVoxUiTokens& T = FVoxUiTokens::Get();
		// Anello satinato e tacche ogni 10°. Il mirino rimane sopra la ghiera
		// anche quando il cursore viene trascinato all'esterno del disco.
		const float Rim = Radius+4.f;
		VoxLightUi::Coat(Out,Layer,Geometry,Center-FVector2f(Rim),FVector2f(2.f*Rim),Rim,
			T.Focus,FMath::Lerp(T.OnAction,T.Focus,.28f),T.Action,Tint);
		FSlateDrawElement::MakeBox(Out,Layer+1,
			Geometry.ToPaintGeometry(FVector2f(2.f*(Radius+2.f)),FSlateLayoutTransform(Center-FVector2f(Radius+2.f))),
			&Circle,ESlateDrawEffect::None,T.Background*Tint);
		for (int32 I=0; I<36; ++I)
		{
			const float Angle = FMath::DegreesToRadians(10.f*I);
			const FVector2f Axis(FMath::Cos(Angle),FMath::Sin(Angle));
			const bool bMajor = I%3==0;
			FSlateDrawElement::MakeLines(Out,Layer+1,Geometry.ToPaintGeometry(),
				TArray<FVector2f>{Center+Axis*(Rim+3.f), Center+Axis*(Rim+(bMajor ? 10.f : 6.f))},
				ESlateDrawEffect::None,(bMajor ? T.Focus : T.Outline)*Tint,true,bMajor ? 1.5f : 1.f);
		}
		Layer += 2;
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

// Un segmento per posizione della manopola. Anche lo spazio fra i segmenti
// risponde al clic e il trascinamento può uscire dalla pista.
class SVoxLightMeter final : public SLeafWidget
{
public:
	DECLARE_DELEGATE_OneParam(FOnLevelPicked, int32);
	SLATE_BEGIN_ARGS(SVoxLightMeter) {}
		SLATE_EVENT(FOnLevelPicked, OnLevelPicked)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs) { Changed = InArgs._OnLevelPicked; }
	void SetPosition(int32 Position) { Lit = Position; Invalidate(EInvalidateWidgetReason::Paint); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(0.,40.); }

	virtual FReply OnMouseButtonDown(const FGeometry& G, const FPointerEvent& Event) override
	{
		if (Event.GetEffectingButton()!=EKeys::LeftMouseButton) { return FReply::Unhandled(); }
		Changed.ExecuteIfBound(PositionAt(G,Event));
		return FReply::Handled().CaptureMouse(SharedThis(this)).PreventThrottling();
	}
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& G, const FPointerEvent& Event) override
	{
		return OnMouseButtonDown(G,Event);
	}
	virtual FReply OnMouseMove(const FGeometry& G, const FPointerEvent& Event) override
	{
		const int32 Index = PositionAt(G,Event);
		if (Over!=Index) { Over = Index; Invalidate(EInvalidateWidgetReason::Paint); }
		if (HasMouseCapture()) { Changed.ExecuteIfBound(Index); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry& G, const FPointerEvent& Event) override
	{
		if (!HasMouseCapture() || Event.GetEffectingButton()!=EKeys::LeftMouseButton) { return FReply::Unhandled(); }
		Changed.ExecuteIfBound(PositionAt(G,Event));
		return FReply::Handled().ReleaseMouseCapture();
	}
	virtual void OnMouseLeave(const FPointerEvent& Event) override
	{
		SLeafWidget::OnMouseLeave(Event);
		Over = 0;
		Invalidate(EInvalidateWidgetReason::Paint);
	}

private:
	static constexpr float Inset = 4.f;
	int32 PositionAt(const FGeometry& G, const FPointerEvent& Event) const
	{
		const float X = G.AbsoluteToLocal(Event.GetScreenSpacePosition()).X;
		const float Pitch = FMath::Max(1.f,(G.GetLocalSize().X-Inset*2.f)*.1f);
		return FMath::Clamp(1+FMath::FloorToInt((X-Inset)/Pitch),1,10);
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&,
		FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool) const override
	{
		const FVoxUiTokens& T = FVoxUiTokens::Get();
		const FLinearColor Tint = Style.GetColorAndOpacityTint();
		const float Width = G.GetLocalSize().X;
		const float Pitch = (Width-Inset*2.f)*.1f;
		if (Pitch <= Inset) { return Layer; }
		const FLinearColor Well = FMath::Lerp(T.Background,FLinearColor::Black,.63f);
		VoxLightUi::Coat(Out,Layer,G,FVector2f(0,4),FVector2f(Width,32),T.RadiusControl,
			Well,Well,T.Raised,Tint);
		const FVector2f Size(Pitch-Inset,20.f);
		for (int32 I=1; I<=10; ++I)
		{
			const FVector2f Origin(Inset+(I-1)*Pitch+Inset*.5f,10.f);
			const bool bHover = I==Over && IsHovered();
			const FLinearColor Color = I==Lit ? T.Focus : I<Lit ? T.Action : T.Raised;
			const FLinearColor Glint = bHover ? T.Text : I<=Lit ? T.Focus : FMath::Lerp(T.Raised,T.Outline,.18f);
			VoxLightUi::Coat(Out,Layer+1,G,Origin,Size,T.RadiusTag,Glint,Color,FMath::Lerp(Color,Well,.19f),Tint);
			if (I==Lit || bHover)
			{
				// L'indice rimane visibile anche senza distinguere i colori.
				const FLinearColor Mark = I<=Lit ? T.OnAction : T.Text;
				FSlateDrawElement::MakeBox(Out,Layer+2,G.ToPaintGeometry(FVector2f(2.5f,12),
					FSlateLayoutTransform(Origin+FVector2f(Size.X*.5f-1.25f,4.f))),&IndexBrush,
					ESlateDrawEffect::None,Mark*Tint);
			}
		}
		return Layer+2;
	}

	int32 Lit = 5;
	int32 Over = 0;
	FOnLevelPicked Changed;
	FSlateRoundedBoxBrush IndexBrush = FSlateRoundedBoxBrush(FLinearColor::White,1.f);
};

void SVoxLightPicker::Construct(const FArguments& InArgs)
{
	const FVoxUiTokens& T = FVoxUiTokens::Get();
	Preview = InArgs._OnPreview;
	PreviewLevel = InArgs._OnLevel;
	CurrentLevel = FMath::Clamp(InArgs._Percent/10,1,10);
	Complete = InArgs._OnFinish;
	HSV = InArgs._Initial.LinearRGBToHSV();
	HSV.B = HSV.A = 1.f;
	Collar = FSlateRoundedBoxBrush(T.Background,T.Focus,1.5f);
	Chip = FSlateRoundedBoxBrush(FLinearColor::White);

	auto ButtonLook = [](const FSlateBrush& Normal, const FSlateBrush& Hover, const FSlateBrush& Down)
	{
		return FButtonStyle().SetNormal(Normal).SetHovered(Hover).SetPressed(Down)
			.SetNormalPadding(FMargin(0.f)).SetPressedPadding(FMargin(0.f));
	};
	CancelStyle = ButtonLook(FSlateRoundedBoxBrush(T.Raised,T.RadiusControl,T.Outline.CopyWithNewOpacity(.45f),1.f),
		FSlateRoundedBoxBrush(T.Raised,T.RadiusControl,T.Focus,1.f), FSlateRoundedBoxBrush(T.Surface,T.RadiusControl));
	ApplyStyle = ButtonLook(FSlateRoundedBoxBrush(T.Action,T.RadiusControl),
		FSlateRoundedBoxBrush(T.Focus,T.RadiusControl), FSlateRoundedBoxBrush(T.Action,T.RadiusControl,T.OnAction,2.f));
	auto Label = [](const FString& Text, float Size, FLinearColor Color, bool bBold = true, int32 Spacing = 0)
	{
		auto Font = FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", FVoxUiTokens::FontPoints(Size));
		Font.LetterSpacing = Spacing;
		return SNew(STextBlock).Text(FText::FromString(Text)).ColorAndOpacity(FSlateColor(Color))
			.Font(Font);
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
		SampleStyles[I] = ButtonLook(FSlateRoundedBoxBrush(Color,T.Background,2.f),
			FSlateRoundedBoxBrush(Color,T.Text,2.f),FSlateRoundedBoxBrush(Color,T.Ink,3.f));
		Row->AddSlot().FillWidth(1.f).Padding(T.Xs,0.f)
		[
			SNew(SButton).ButtonStyle(&SampleStyles[I]).ContentPadding(0.f).IsFocusable(false).Cursor(EMouseCursor::Hand)
			.OnClicked_Lambda([this,HS]() { Pick(HS.X,HS.Y); return FReply::Handled(); })
			.HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(SBox).WidthOverride(T.Sm).HeightOverride(T.Sm)
				[
					SNew(SImage).Image(&Chip).ColorAndOpacity(FSlateColor(T.Ink))
					.Visibility_Lambda([this,Color]() {
						return HSV.HSVToLinearRGB().Equals(Color,.003f) ? EVisibility::HitTestInvisible : EVisibility::Hidden;
					})
				]
			]
		];
	}

	auto Content = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(T.Xxl,0.f,0.f,0.f)
				[
					Label(FString::Printf(TEXT("STUDIO %02d"),InArgs._StudioNumber), T.Label,T.Focus,true,110)
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f,T.Xs,0.f,0.f)
				[
					Label(TEXT("Luce ambiente"), T.Title,T.Text)
				]
			]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SNew(SBox).WidthOverride(T.Section).HeightOverride(T.Section)
				[
					SNew(SBorder).BorderImage(&Collar).Padding(T.Xs+1.f)
					[
						SNew(SImage).Image(&Chip).ColorAndOpacity_Lambda([this]() { return FSlateColor(HSV.HSVToLinearRGB()); })
					]
				]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f,T.Md,0.f,T.Sm)
		[
			SAssignNew(Wheel,SVoxHueWheel).OnPick(this,&SVoxLightPicker::Pick).Cursor(EMouseCursor::Crosshairs)
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f,0.f,0.f,T.Md)
		[
			Label(TEXT("Trascina al centro per il bianco."),T.Caption,T.TextSecondary,false)
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SBox).HeightOverride(T.Xxl+T.Xs)[Row]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f,T.Xl,0.f,T.Xs)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
			[
				Label(TEXT("Intensità"), T.Body,T.Text)
			]
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
			[
				SNew(STextBlock).ColorAndOpacity(FSlateColor(T.Focus))
				.Font(FCoreStyle::GetDefaultFontStyle("Bold",FVoxUiTokens::FontPoints(T.Dialogue)))
				.Text_Lambda([this]() { return FText::FromString(FString::Printf(TEXT("%d%%"),CurrentLevel*10)); })
			]
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SAssignNew(Meter,SVoxLightMeter).OnLevelPicked(this,&SVoxLightPicker::SetLevel)
			.Cursor(EMouseCursor::ResizeLeftRight)
			.ToolTipText(FText::FromString(TEXT("Trascina o usa la rotella, PagSu o PagGiù.")))
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f,T.Lg,0.f,0.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f,0.f,T.Md,0.f)[Command(false)]
			+ SHorizontalBox::Slot().FillWidth(1.f)[Command(true)]
		];
	Wheel->SetChoice(HSV);
	Meter->SetPosition(CurrentLevel);

	// Mantiene il pannello al margine e lascia libera l'anteprima anche a 720p.
	ChildSlot
	[
		SNew(SScaleBox).Stretch(EStretch::ScaleToFit).HAlign(HAlign_Left).VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(1280.f).HeightOverride(720.f)
			.HAlign(HAlign_Left).VAlign(VAlign_Center).Padding(T.Xxl)
			[
				SNew(SBox).WidthOverride(356.f)
				[
					SNew(SOverlay)
					+ SOverlay::Slot()[SNew(VoxLightUi::SPlate).Visibility(EVisibility::HitTestInvisible)]
					+ SOverlay::Slot().Padding(T.Xl)[Content]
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

void SVoxLightPicker::SetLevel(int32 Level)
{
	const int32 Next = FMath::Clamp(Level,1,10);
	if (bFinished || CurrentLevel==Next) { return; }
	CurrentLevel = Next;
	Meter->SetPosition(Next);
	if (PreviewLevel) { PreviewLevel(Next); }
}

FReply SVoxLightPicker::OnMouseWheel(const FGeometry&, const FPointerEvent& Event)
{
	// Alcuni touchpad inviano frazioni di uno scatto.
	const float Delta = Event.GetWheelDelta();
	if (Delta*WheelRemainder < 0.f) { WheelRemainder = 0.f; }
	WheelRemainder += Delta;
	const int32 Steps = FMath::TruncToInt(WheelRemainder);
	WheelRemainder -= Steps;
	SetLevel(CurrentLevel+Steps);
	return FReply::Handled();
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
	if (Key == EKeys::PageUp || Key == EKeys::PageDown)
	{
		SetLevel(CurrentLevel+(Key==EKeys::PageUp ? 1 : -1));
		return FReply::Handled();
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
