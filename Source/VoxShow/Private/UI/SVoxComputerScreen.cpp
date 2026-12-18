#include "UI/SVoxComputerScreen.h"

#include "Styling/CoreStyle.h"
#include "UI/VoxUiTokens.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace VoxComputerScreen
{
	/** Le parti dello schermo: quanto è larga la colonna di sinistra e quanto spazio hanno i titoli degli elenchi. */
	constexpr float LeftShare = 0.44f;
	constexpr float RightShare = 0.56f;
	constexpr float Outline = 1.f;
	constexpr float OutlineOn = 2.f;

	// Alcuni titoli usano la barra lunga U+29F8 per i nomi di file Windows.
	// Il font di Slate ha la barra normale. Titolo originale e chiave restano invariati.
	FText DisplayText(const FString& Value)
	{
		return FText::FromString(Value.Replace(TEXT("\u29F8"), TEXT("/")));
	}

	FButtonStyle MakeStyle(const FSlateBrush& Normal, const FSlateBrush& Hovered, const FSlateBrush& Pressed, const FSlateBrush& Disabled)
	{
		return FButtonStyle()
			.SetNormal(Normal)
			.SetHovered(Hovered)
			.SetPressed(Pressed)
			.SetDisabled(Disabled)
			.SetNormalPadding(FMargin(0.f))
			.SetPressedPadding(FMargin(0.f));
	}

	FLinearColor Darker(const FLinearColor& Color, float Amount)
	{
		return FLinearColor(Color.R * Amount, Color.G * Amount, Color.B * Amount, Color.A);
	}
}

void SVoxComputerScreen::Construct(const FArguments& InArgs)
{
	using namespace VoxComputerScreen;
	Look = &FVoxUiTokens::Get();
	PressHandler = InArgs._OnPress;
	TimeText = InArgs._TimeLeft;
	const FVoxUiTokens& T = *Look;
	const float Control = T.RadiusControl;
	PageBrush = FSlateColorBrush(T.Background);
	PanelBrush = FSlateRoundedBoxBrush(T.Surface, T.RadiusPanel);
	PaperBrush = FSlateRoundedBoxBrush(T.Paper, T.RadiusTag);
	PlayerBrush = FSlateRoundedBoxBrush(T.Surface, Control);
	RowOnBrush = FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, Outline);
	PhaseBrush = FSlateRoundedBoxBrush(T.Surface, T.RadiusTag, T.Outline, Outline);
	PilotOn = FSlateRoundedBoxBrush(T.Ready, T.Sm);
	PilotOff = FSlateRoundedBoxBrush(T.Background, T.Sm, T.Outline, Outline);
	PrimaryStyle = MakeStyle(FSlateRoundedBoxBrush(T.Action, Control), FSlateRoundedBoxBrush(T.Focus, Control),
		FSlateRoundedBoxBrush(Darker(T.Action, 0.8f), Control), FSlateRoundedBoxBrush(T.Raised, Control, T.Outline, Outline));
	SecondaryStyle = MakeStyle(FSlateRoundedBoxBrush(T.Raised, Control, T.Outline, Outline), FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, Outline),
		FSlateRoundedBoxBrush(T.Surface, Control, T.Focus, Outline), FSlateRoundedBoxBrush(T.Surface, Control, T.Raised, Outline));
	ChipStyle = MakeStyle(FSlateRoundedBoxBrush(T.Surface, Control, T.Outline, Outline), FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, Outline),
		FSlateRoundedBoxBrush(T.Background, Control, T.Focus, Outline), FSlateRoundedBoxBrush(T.Surface, Control, T.Raised, Outline));
	ChipOnStyle = MakeStyle(FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, OutlineOn), FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, OutlineOn),
		FSlateRoundedBoxBrush(T.Background, Control, T.Focus, OutlineOn), FSlateRoundedBoxBrush(T.Surface, Control, T.Raised, Outline));
	RowStyle = MakeStyle(FSlateRoundedBoxBrush(FLinearColor::Transparent, Control), FSlateRoundedBoxBrush(T.Raised, Control),
		FSlateRoundedBoxBrush(T.Background, Control), FSlateRoundedBoxBrush(FLinearColor::Transparent, Control));
	RowOnStyle = MakeStyle(FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, Outline), FSlateRoundedBoxBrush(T.Raised, Control, T.Focus, OutlineOn),
		FSlateRoundedBoxBrush(T.Background, Control, T.Focus, Outline), FSlateRoundedBoxBrush(T.Raised, Control));
	ChildSlot
	[
		SNew(SBorder).BorderImage(&PageBrush)
	];
}

FLinearColor SVoxComputerScreen::ToneColor(EVoxComputerTone Tone) const
{
	switch (Tone)
	{
	case EVoxComputerTone::Ready:
		return Look->Ready;
	case EVoxComputerTone::Missing:
		return Look->Recording;
	default:
		return Look->TextSecondary;
	}
}

TSharedRef<SWidget> SVoxComputerScreen::MakeText(const FString& Text, float Pixels, const FLinearColor& Color, bool bBold, bool bWrap) const
{
	return SNew(STextBlock)
		.Text(VoxComputerScreen::DisplayText(Text))
		.Font(FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", FVoxUiTokens::FontPoints(Pixels)))
		.ColorAndOpacity(FSlateColor(Color))
		.AutoWrapText(bWrap);
}

TSharedRef<SWidget> SVoxComputerScreen::Clickable(const FVoxComputerButton& Button, const FButtonStyle& Style, const FMargin& Padding,
	const TSharedRef<SWidget>& Content, const TSharedPtr<SScrollBox>& Scroll)
{
	const FVoxComputerButton Copy = Button;
	TSharedRef<SButton> Widget = SNew(SButton)
		.ButtonStyle(&Style)
		.ContentPadding(Padding)
		.IsEnabled(Button.bEnabled)
		.IsFocusable(false)
		// Alla pressione: il puntatore del computer (UWidgetInteractionComponent) perde lo stato «sopra il pulsante»
		// prima del rilascio, e un clic al rilascio non partirebbe mai.
		.ClickMethod(EButtonClickMethod::MouseDown)
		.OnClicked_Lambda([this, Copy]()
		{
			PressHandler.ExecuteIfBound(Copy);
			return FReply::Handled();
		})
		[
			Content
		];
	ButtonWidgets.Add(Button.Id, Widget);
	if (Scroll.IsValid())
	{
		ButtonScrolls.Add(Button.Id, Scroll);
	}
	return Widget;
}

TSharedRef<SWidget> SVoxComputerScreen::MakeButton(const FVoxComputerButton& Button, const TSharedPtr<SScrollBox>& Scroll)
{
	const FVoxUiTokens& T = *Look;
	const FLinearColor Color = !Button.bEnabled ? T.TextSecondary : Button.bPrimary ? T.OnAction
		: Button.Ask == EVoxEveningAsk::Lascio ? T.Recording : T.Text;
	return Clickable(Button, Button.bPrimary ? PrimaryStyle : SecondaryStyle,
		Button.bPrimary ? FMargin(T.Xl, T.Md) : FMargin(T.Lg, T.Sm),
		SNew(SBox).HAlign(HAlign_Center)[MakeText(Button.Label, T.Body, Color, Button.bPrimary)], Scroll);
}

TSharedRef<SWidget> SVoxComputerScreen::MakeChip(const FVoxComputerButton& Button, const TSharedPtr<SScrollBox>& Scroll)
{
	const FVoxUiTokens& T = *Look;
	const bool bRelease = Button.Do == EVoxComputerDo::ClearCast || Button.Do == EVoxComputerDo::LeaveAll;
	const bool bTake = Button.Do == EVoxComputerDo::TakeAll;
	const FLinearColor Color = !Button.bEnabled ? T.TextSecondary : bRelease ? T.Recording
		: (Button.bOn || bTake) ? T.Focus : T.Text;
	return Clickable(Button, Button.bOn ? ChipOnStyle : ChipStyle, FMargin(T.Md, T.Xs),
		MakeText(Button.Label, T.Caption, Color, Button.bOn || bTake), Scroll);
}

TSharedRef<SWidget> SVoxComputerScreen::MakeRow(const FVoxComputerRow& Row, const TSharedPtr<SScrollBox>& Scroll)
{
	const FVoxUiTokens& T = *Look;
	TSharedRef<SHorizontalBox> Line = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[MakeText(Row.Name, T.Body, T.Text, Row.bOn, true)]
			+ SVerticalBox::Slot().AutoHeight()[MakeText(Row.Detail, T.Caption, T.TextSecondary, false, true)]
		];
	if (Row.bPilot)
	{
		Line->InsertSlot(0).AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, T.Md, 0.f)
		[
			SNew(SBox).WidthOverride(T.Md).HeightOverride(T.Md)
			[SNew(SBorder).Padding(0.f).BorderImage(Row.Tone == EVoxComputerTone::Ready ? &PilotOn : &PilotOff)]
		];
	}
	if (!Row.State.IsEmpty())
	{
		Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(T.Md, 0.f, 0.f, 0.f)
		[
			SNew(SBox).MaxDesiredWidth(15.f * T.Body)
			[
				SNew(STextBlock)
				.Text(FText::FromString(Row.State))
				.Font(FCoreStyle::GetDefaultFontStyle(Row.bOn ? "Bold" : "Regular", FVoxUiTokens::FontPoints(T.Body)))
				.ColorAndOpacity(FSlateColor(ToneColor(Row.Tone)))
				.OverflowPolicy(ETextOverflowPolicy::Ellipsis)
				.Clipping(EWidgetClipping::ClipToBounds)
			]
		];
	}
	for (const FVoxComputerButton& Button : Row.Buttons)
	{
		Line->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(T.Md, 0.f, 0.f, 0.f)[MakeButton(Button, Scroll)];
	}
	const FMargin Inside(T.Md, T.Sm);
	TSharedRef<SWidget> Top = !Row.Click.Id.IsEmpty() && Row.Click.bEnabled
		? Clickable(Row.Click, Row.bOn ? RowOnStyle : RowStyle, Inside, Line, Scroll)
		: StaticCastSharedRef<SWidget>(SNew(SBorder).BorderImage(Row.bOn ? &RowOnBrush : &NoBrush).Padding(Inside)[Line]);
	if (Row.Choices.Num() == 0)
	{
		return Top;
	}
	TSharedRef<SWrapBox> Choices = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(T.Sm, T.Sm));
	Choices->AddSlot().VAlign(VAlign_Center)[MakeText(TEXT("Interprete"), T.Caption, T.TextSecondary)];
	for (const FVoxComputerButton& Choice : Row.Choices)
	{
		Choices->AddSlot()[MakeChip(Choice, Scroll)];
	}
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Top]
		+ SVerticalBox::Slot().AutoHeight().Padding(T.Md, T.Sm, T.Md, T.Md)[Choices];
}

TSharedRef<SWidget> SVoxComputerScreen::MakeList(const FVoxComputerList& List, TWeakPtr<SScrollBox>& Previous)
{
	const FVoxUiTokens& T = *Look;
	TSharedRef<SHorizontalBox> Heading = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)[MakeText(List.Title.ToUpper(), T.Body, T.Text, true, true)];
	for (const FVoxComputerButton& Tool : List.Tools)
	{
		Heading->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(T.Sm, 0.f, 0.f, 0.f)[MakeChip(Tool, nullptr)];
	}
	TSharedPtr<SScrollBox> Scroll;
	TSharedRef<SVerticalBox> Panel = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(T.Md, 0.f, 0.f, T.Sm)[Heading];
	if (!List.Summary.IsEmpty())
	{
		Panel->AddSlot().AutoHeight().Padding(0.f, 0.f, 0.f, T.Md)
		[
			SNew(SBorder).BorderImage(&PaperBrush).Padding(FMargin(T.Md, T.Sm))
			[
				SNew(STextBlock)
				.Text(FText::FromString(List.Summary))
				.Font(FCoreStyle::GetDefaultFontStyle("Bold", FVoxUiTokens::FontPoints(T.Body)))
				.ColorAndOpacity(FSlateColor(T.Ink))
				.OverflowPolicy(ETextOverflowPolicy::Ellipsis)
				.Clipping(EWidgetClipping::ClipToBounds)
			]
		];
	}
	Panel->AddSlot().FillHeight(1.f)[SAssignNew(Scroll, SScrollBox).ScrollBarThickness(FVector2D(T.Xs, T.Xs))];
	if (List.Rows.Num() == 0)
	{
		Scroll->AddSlot().Padding(T.Md, T.Sm)[MakeText(List.Empty, T.Body, T.TextSecondary, false, true)];
	}
	for (const FVoxComputerRow& Row : List.Rows)
	{
		Scroll->AddSlot().Padding(0.f, 0.f, 0.f, T.Xs)[MakeRow(Row, Scroll)];
	}
	// Durante i download arrivano molti aggiornamenti percentuali. Si resta sul punto che si stava leggendo.
	if (const TSharedPtr<SScrollBox> Old = Previous.Pin())
	{
		Scroll->SetScrollOffset(Old->GetScrollOffset());
	}
	Previous = Scroll;
	return SNew(SBorder).BorderImage(&PanelBrush).Padding(T.Lg)[Panel];
}

TSharedRef<SWidget> SVoxComputerScreen::MakePlayers(const FVoxComputerPage& Page) const
{
	const FVoxUiTokens& T = *Look;
	TSharedRef<SWrapBox> Players = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(T.Sm, T.Sm));
	for (const FVoxComputerChip& Chip : Page.Players)
	{
		FString Name = Chip.Name;
		if (Chip.bHost)
		{
			Name += TEXT(" · host");
		}
		TSharedRef<SHorizontalBox> Content = SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[MakeText(Name, T.Caption, Chip.bMe ? T.Focus : T.Text, Chip.bMe)];
		if (!Chip.State.IsEmpty())
		{
			Content->AddSlot().AutoWidth().Padding(T.Sm, 0.f, 0.f, 0.f)[MakeText(Chip.State, T.Caption, ToneColor(Chip.Tone))];
		}
		Players->AddSlot()[SNew(SBorder).BorderImage(&PlayerBrush).Padding(FMargin(T.Md, T.Xs))[Content]];
	}
	return Players;
}

TSharedRef<SWidget> SVoxComputerScreen::MakeFooter(const FVoxComputerPage& Page)
{
	const FVoxUiTokens& T = *Look;
	TSharedRef<SHorizontalBox> Footer = SNew(SHorizontalBox);
	if (Page.Options.Num() > 0)
	{
		Footer->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, T.Md, 0.f)
			[MakeText(Page.OptionsTitle.ToUpper(), T.Label, T.TextSecondary, true)];
		for (const FVoxComputerButton& Option : Page.Options)
		{
			Footer->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, T.Sm, 0.f)[MakeChip(Option, nullptr)];
		}
	}
	Footer->AddSlot().FillWidth(1.f).VAlign(VAlign_Center).Padding(T.Lg, 0.f)
	[
		SNew(STextBlock)
		.Text(FText::FromString(Page.Note))
		.Font(FCoreStyle::GetDefaultFontStyle("Regular", FVoxUiTokens::FontPoints(T.Caption)))
		.ColorAndOpacity(FSlateColor(Page.NoteTone == EVoxComputerTone::Normal ? T.TextSecondary : ToneColor(Page.NoteTone)))
		.AutoWrapText(true)
		.Justification(Page.Options.Num() > 0 ? ETextJustify::Left : ETextJustify::Right)
	];
	for (const FVoxComputerButton& Action : Page.Actions)
	{
		Footer->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(T.Md, 0.f, 0.f, 0.f)[MakeButton(Action, nullptr)];
	}
	return Footer;
}

void SVoxComputerScreen::SetPage(const FVoxComputerPage& Page)
{
	using namespace VoxComputerScreen;
	const FString Description = Page.Describe();
	if (Description == Shown)
	{
		return;
	}
	Shown = Description;
	if (Page.SceneKey != ShownScene || Page.Phase != ShownPhase)
	{
		LeftScroll.Reset();
		RightScroll.Reset();
		ShownScene = Page.SceneKey;
		ShownPhase = Page.Phase;
		ExpandedRole.Reset();
	}
	ButtonWidgets.Reset();
	ButtonScrolls.Reset();
	const FVoxUiTokens& T = *Look;
	const FLinearColor PhaseColor = Page.PhaseTone == EVoxComputerTone::Normal ? T.Outline : ToneColor(Page.PhaseTone);
	PhaseBrush = FSlateRoundedBoxBrush(T.Surface, T.RadiusTag, PhaseColor, Outline);

	TSharedRef<SHorizontalBox> Header = SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[MakeText(Page.Heading, T.Title, T.Text, true)];
	if (!Page.Phase.IsEmpty())
	{
		Header->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(T.Lg, 0.f, 0.f, 0.f)
		[
			SNew(SBorder).BorderImage(&PhaseBrush).Padding(FMargin(T.Sm, T.Xs))
			[
				MakeText(Page.Phase.ToUpper(), T.Label, Page.PhaseTone == EVoxComputerTone::Normal ? T.TextSecondary : PhaseColor, true)
			]
		];
	}
	if (Page.SceneTitle.IsEmpty())
	{
		Header->AddSlot().FillWidth(1.f)[SNew(SSpacer)];
	}
	else
	{
		// La scheda di carta del 2D diventa un'etichetta leggibile anche a elenco scorso.
		Header->AddSlot().FillWidth(1.f).Padding(T.Xl, 0.f).VAlign(VAlign_Center)
		[
			SNew(SBorder).BorderImage(&PaperBrush).Padding(FMargin(T.Lg, T.Sm))
			[
				SNew(STextBlock)
				.Text(VoxComputerScreen::DisplayText(Page.SceneTitle))
				.Font(FCoreStyle::GetDefaultFontStyle("Bold", FVoxUiTokens::FontPoints(T.Dialogue)))
				.ColorAndOpacity(FSlateColor(T.Ink))
				.OverflowPolicy(ETextOverflowPolicy::Ellipsis)
				.Clipping(EWidgetClipping::ClipToBounds)
			]
		];
	}
	if (Page.bInUse)
	{
		Header->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, T.Lg, 0.f)
			[MakeText(TEXT("E o Esc per tornare in stanza"), T.Caption, T.TextSecondary)];
	}
	if (Page.Timer.EndSeconds > 0.0)
	{
		Header->AddSlot().AutoWidth().VAlign(VAlign_Center)
		[
			SNew(STextBlock)
			.Text(TimeText)
			.Font(FCoreStyle::GetDefaultFontStyle("Bold", FVoxUiTokens::FontPoints(T.Display)))
			.ColorAndOpacity(FSlateColor(T.Text))
		];
	}

	const bool bLeft = !Page.Left.Title.IsEmpty();
	const bool bRight = !Page.Right.Title.IsEmpty();
	TSharedRef<SHorizontalBox> Body = SNew(SHorizontalBox);
	if (bLeft)
	{
		Body->AddSlot().FillWidth(bRight ? LeftShare : 1.f).Padding(0.f, 0.f, bRight ? T.Lg : 0.f, 0.f)[MakeList(Page.Left, LeftScroll)];
	}
	if (bRight)
	{
		Body->AddSlot().FillWidth(bLeft ? RightShare : 1.f)[MakeList(Page.Right, RightScroll)];
	}

	TSharedRef<SVerticalBox> Screen = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Header]
		+ SVerticalBox::Slot().AutoHeight().Padding(0.f, T.Sm, 0.f, 0.f)[MakeText(Page.Lead, T.Dialogue, T.Text, false, true)];
	if (Page.Players.Num() > 0)
	{
		Screen->AddSlot().AutoHeight().Padding(0.f, T.Lg, 0.f, 0.f)[MakePlayers(Page)];
	}
	Screen->AddSlot().FillHeight(1.f).Padding(0.f, T.Lg, 0.f, 0.f)[bLeft || bRight ? StaticCastSharedRef<SWidget>(Body) : StaticCastSharedRef<SWidget>(SNew(SSpacer))];
	if (Page.Actions.Num() > 0 || Page.Options.Num() > 0 || !Page.Note.IsEmpty())
	{
		Screen->AddSlot().AutoHeight().Padding(0.f, T.Lg, 0.f, 0.f)[MakeFooter(Page)];
	}
	ChildSlot
	[
		SNew(SBorder).BorderImage(&PageBrush).Padding(FMargin(T.Xxl, T.Xl))[Screen]
	];
	// Se il personaggio è in fondo alla parte visibile, porta in vista anche gli interpreti.
	const FVoxComputerRow* Expanded = Page.Right.Rows.FindByPredicate([](const FVoxComputerRow& Row) { return !Row.Choices.IsEmpty(); });
	if (Expanded && Expanded->Click.Id != ExpandedRole)
	{
		Reveal(Expanded->Choices.Last().Id);
	}
	ExpandedRole = Expanded ? Expanded->Click.Id : FString();
}

TSharedPtr<SWidget> SVoxComputerScreen::FindButton(const FString& Id) const
{
	const TWeakPtr<SWidget>* Found = ButtonWidgets.Find(Id);
	return Found ? Found->Pin() : nullptr;
}

void SVoxComputerScreen::Reveal(const FString& Id)
{
	const TWeakPtr<SScrollBox>* Scroll = ButtonScrolls.Find(Id);
	const TSharedPtr<SWidget> Widget = FindButton(Id);
	if (Scroll && Scroll->IsValid() && Widget.IsValid())
	{
		Scroll->Pin()->ScrollDescendantIntoView(Widget, false);
	}
}
