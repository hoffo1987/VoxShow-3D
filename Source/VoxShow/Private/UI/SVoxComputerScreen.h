#pragma once

#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "CoreMinimal.h"
#include "Scene/VoxComputerPage.h"
#include "Styling/SlateTypes.h"
#include "Widgets/SCompoundWidget.h"

class SScrollBox;
struct FVoxUiTokens;

/**
 * Lo schermo del computer della stanza (compito 026): disegna una FVoxComputerPage con i token di Astra
 * (FVoxUiTokens), su una superficie di AVoxComputer::PixelsX × PixelsY pixel. In alto la stanza, la fase e il timer;
 * sotto cosa fare; poi i giocatori, due elenchi e in fondo le azioni, con l'ambra a destra. Il timer si conta qui senza
 * rifare la pagina; la pagina si rifà solo quando cambia.
 */
class SVoxComputerScreen : public SCompoundWidget
{
public:
	DECLARE_DELEGATE_OneParam(FOnPress, const FVoxComputerButton&);

	SLATE_BEGIN_ARGS(SVoxComputerScreen) {}
		SLATE_ATTRIBUTE(FText, TimeLeft)
		SLATE_EVENT(FOnPress, OnPress)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);

	/** Rifà lo schermo se la pagina è cambiata. */
	void SetPage(const FVoxComputerPage& Page);

	/** Il pulsante con questo Id (FVoxComputerButton::Id), per la prova che ci clicca sopra. */
	TSharedPtr<SWidget> FindButton(const FString& Id) const;

	/** Se il pulsante è in un elenco scorso via, lo riporta in vista. */
	void Reveal(const FString& Id);

private:
	TSharedRef<SWidget> MakeText(const FString& Text, float Pixels, const FLinearColor& Color, bool bBold = false, bool bWrap = false) const;
	TSharedRef<SWidget> MakeButton(const FVoxComputerButton& Button, const TSharedPtr<SScrollBox>& Scroll);
	TSharedRef<SWidget> MakeChip(const FVoxComputerButton& Button, const TSharedPtr<SScrollBox>& Scroll);
	TSharedRef<SWidget> MakeRow(const FVoxComputerRow& Row, const TSharedPtr<SScrollBox>& Scroll);
	TSharedRef<SWidget> MakeList(const FVoxComputerList& List, TWeakPtr<SScrollBox>& Previous);
	TSharedRef<SWidget> MakePlayers(const FVoxComputerPage& Page) const;
	TSharedRef<SWidget> MakeFooter(const FVoxComputerPage& Page);
	TSharedRef<SWidget> Clickable(const FVoxComputerButton& Button, const FButtonStyle& Style, const FMargin& Padding,
		const TSharedRef<SWidget>& Content, const TSharedPtr<SScrollBox>& Scroll);
	FLinearColor ToneColor(EVoxComputerTone Tone) const;

	const FVoxUiTokens* Look = nullptr;
	FOnPress PressHandler;
	TAttribute<FText> TimeText;
	/** FVoxComputerPage::Describe della pagina che si vede. */
	FString Shown;
	FString ShownScene;
	FString ShownPhase;
	FString ExpandedRole;
	TWeakPtr<SScrollBox> LeftScroll;
	TWeakPtr<SScrollBox> RightScroll;
	TMap<FString, TWeakPtr<SWidget>> ButtonWidgets;
	TMap<FString, TWeakPtr<SScrollBox>> ButtonScrolls;

	FButtonStyle PrimaryStyle;
	FButtonStyle SecondaryStyle;
	FButtonStyle ChipStyle;
	FButtonStyle ChipOnStyle;
	FButtonStyle RowStyle;
	FButtonStyle RowOnStyle;
	FSlateColorBrush PageBrush = FSlateColorBrush(FLinearColor::Black);
	FSlateRoundedBoxBrush PanelBrush = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush PlayerBrush = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush RowOnBrush = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush NoBrush = FSlateRoundedBoxBrush(FLinearColor::Transparent, 0.f);
	FSlateRoundedBoxBrush PhaseBrush = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush PilotOn = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush PilotOff = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
	FSlateRoundedBoxBrush PaperBrush = FSlateRoundedBoxBrush(FLinearColor::Black, 0.f);
};
