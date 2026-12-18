#include "UI/SVoxNetMenu.h"

#include "Engine/World.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Net/VoxSessionSubsystem.h"
#include "Styling/AppStyle.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace VoxMenuLook
{
	// Misure provvisorie del menu di prova, tutte qui: il menu vero userà i token di Astra.
	constexpr float Width = 560.f;
	constexpr float Padding = 28.f;
	constexpr float Gap = 10.f;
	constexpr float TitleSize = 26.f;
	constexpr float TextSize = 13.f;
	constexpr float ButtonPadding = 8.f;
}

namespace
{
	FSlateFontInfo MenuFont(bool bTitle = false)
	{
		return FCoreStyle::GetDefaultFontStyle(bTitle ? "Bold" : "Regular",
			bTitle ? VoxMenuLook::TitleSize : VoxMenuLook::TextSize);
	}
}

void SVoxNetMenu::Construct(const FArguments& InArgs)
{
	Owner = InArgs._Owner;

	auto MakeLine = [](TAttribute<FText> Text, bool bTitle = false) -> TSharedRef<SWidget>
	{
		return SNew(STextBlock).Text(Text).Font(MenuFont(bTitle)).AutoWrapText(true);
	};

	auto MakeButton = [this](TAttribute<FText> Label, FOnClicked OnClicked, TAttribute<bool> Enabled,
		TAttribute<EVisibility> Visible) -> TSharedRef<SWidget>
	{
		return SNew(SButton)
			.HAlign(HAlign_Center)
			.ContentPadding(VoxMenuLook::ButtonPadding)
			.OnClicked(OnClicked)
			.IsEnabled(Enabled)
			.Visibility(Visible)
			[
				SNew(STextBlock).Text(Label).Font(MenuFont())
			];
	};

	auto Shown = [this](TFunction<bool(const UVoxSessionSubsystem&)> Test) -> TAttribute<EVisibility>
	{
		return TAttribute<EVisibility>::CreateLambda([this, Test]()
		{
			const UVoxSessionSubsystem* S = Session();
			return S && Test(*S) ? EVisibility::Visible : EVisibility::Collapsed;
		});
	};

	ChildSlot
	.HAlign(HAlign_Center)
	.VAlign(VAlign_Center)
	[
		SNew(SBox)
		.WidthOverride(VoxMenuLook::Width)
		[
			SNew(SBorder)
			.BorderImage(FAppStyle::Get().GetBrush("Brushes.Panel"))
			.Padding(VoxMenuLook::Padding)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, VoxMenuLook::Gap)
				[
					MakeLine(FText::FromString(TEXT("VoxShow 3D")), true)
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, VoxMenuLook::Gap)
				[
					MakeLine(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetStatusText))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, VoxMenuLook::Gap)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, VoxMenuLook::Gap, 0.f)
					[
						SNew(STextBlock).Text(FText::FromString(TEXT("Nome in sala"))).Font(MenuFont())
					]
					+ SHorizontalBox::Slot().FillWidth(1.f)
					[
						SNew(SEditableTextBox)
						.Font(MenuFont())
						.Text_Lambda([this]()
						{
							const auto* S = Session();
							return S ? FText::FromString(S->GetNickname()) : FText::GetEmpty();
						})
						.HintText_Lambda([this]()
						{
							const auto* S = Session();
							return S ? FText::FromString(S->GetDefaultNickname()) : FText::GetEmpty();
						})
						.SelectAllTextWhenFocused(true)
						.RevertTextOnEscape(true)
						.ToolTipText(FText::FromString(TEXT("Fino a 24 caratteri. Lascia vuoto per usare il nome di Steam o Giocatore.")))
						.OnTextCommitted_Lambda([this](const FText& Text, ETextCommit::Type)
						{
							UVoxSessionSubsystem* S = Session();
							AVoxPlayerController* Controller = Owner.Get();
							if (S && Controller && S->GetNickname() != Text.ToString())
							{
								S->SetNickname(Text.ToString());
								Controller->ServerEvening(EVoxEveningAsk::Nome, S->GetPublicName(), FString(), 0);
							}
						})
					]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, VoxMenuLook::Gap)
				[
					MakeLine(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetModeText))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, VoxMenuLook::Gap)
				[
					MakeLine(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetNoticeText))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(FText::FromString(TEXT("Ospita una serata")), FOnClicked::CreateSP(this, &SVoxNetMenu::OnHost),
						TAttribute<bool>::CreateLambda([this]() { const UVoxSessionSubsystem* S = Session(); return S && S->CanHost(); }),
						Shown([](const UVoxSessionSubsystem& S) { return S.GetMode() == EVoxNetMode::Solo; }))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(FText::FromString(TEXT("Invita amici")), FOnClicked::CreateSP(this, &SVoxNetMenu::OnInvite),
						true,
						Shown([](const UVoxSessionSubsystem& S) { return S.CanInvite(); }))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetLeaveText),
						FOnClicked::CreateSP(this, &SVoxNetMenu::OnLeave), true,
						Shown([](const UVoxSessionSubsystem& S)
						{
							return S.GetMode() == EVoxNetMode::Host || S.GetMode() == EVoxNetMode::Guest;
						}))
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetPlayText),
						FOnClicked::CreateSP(this, &SVoxNetMenu::OnPlay), true, EVisibility::Visible)
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetMicText),
						FOnClicked::CreateSP(this, &SVoxNetMenu::OnMic), true, EVisibility::Visible)
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap, 0.f, 0.f)
				[
					MakeButton(FText::FromString(TEXT("Esci da VoxShow")), FOnClicked::CreateSP(this, &SVoxNetMenu::OnQuit),
						true, EVisibility::Visible)
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, VoxMenuLook::Gap * 2.f, 0.f, 0.f)
				[
					MakeLine(TAttribute<FText>::CreateSP(this, &SVoxNetMenu::GetHintText))
				]
			]
		]
	];
}

UVoxSessionSubsystem* SVoxNetMenu::Session() const
{
	return UVoxSessionSubsystem::Get(Owner.Get());
}

FText SVoxNetMenu::GetStatusText() const
{
	const UVoxSessionSubsystem* S = Session();
	return FText::FromString(S ? S->GetStatusLine() : FString());
}

FText SVoxNetMenu::GetModeText() const
{
	const UVoxSessionSubsystem* S = Session();
	if (!S)
	{
		return FText::GetEmpty();
	}
	const UWorld* World = Owner.IsValid() ? Owner->GetWorld() : nullptr;
	const AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
	const int32 Players = GameState ? GameState->PlayerArray.Num() : 0;
	switch (S->GetMode())
	{
	case EVoxNetMode::Solo:
		return FText::FromString(TEXT("Sei nella casa, da solo."));
	case EVoxNetMode::Opening:
		return FText::FromString(TEXT("Apro la serata…"));
	case EVoxNetMode::Host:
		return FText::FromString(FString::Printf(TEXT("Ospiti la serata: %d giocatori su %d."), Players,
			S->GetMaxPlayers()));
	case EVoxNetMode::Joining:
		return FText::FromString(TEXT("Entro nella serata…"));
	case EVoxNetMode::Guest:
		return FText::FromString(FString::Printf(TEXT("Sei nella serata: %d giocatori."), Players));
	case EVoxNetMode::Leaving:
	default:
		return FText::FromString(TEXT("Esco dalla serata…"));
	}
}

FText SVoxNetMenu::GetNoticeText() const
{
	const UVoxSessionSubsystem* S = Session();
	return FText::FromString(S ? S->GetNotice() : FString());
}

FText SVoxNetMenu::GetHintText() const
{
	const UVoxSessionSubsystem* S = Session();
	const TCHAR* Keys = TEXT("Esc apre e chiude questo menu. E apre e chiude le porte e bussa, L chiude a chiave da dentro.");
	if (S && S->IsSteamReady())
	{
		return FText::FromString(FString(Keys) + TEXT(" Per entrare nella serata di un amico: apri VoxShow, "
			"poi accetta il suo invito in Steam."));
	}
	return FText::FromString(Keys);
}

FText SVoxNetMenu::GetPlayText() const
{
	const UVoxSessionSubsystem* S = Session();
	return FText::FromString(S && S->GetMode() == EVoxNetMode::Solo ? TEXT("Doppia da solo") : TEXT("Torna in gioco"));
}

FText SVoxNetMenu::GetLeaveText() const
{
	const UVoxSessionSubsystem* S = Session();
	return FText::FromString(S && S->GetMode() == EVoxNetMode::Host ? TEXT("Chiudi la serata") : TEXT("Lascia la serata"));
}

FText SVoxNetMenu::GetMicText() const
{
	const AVoxPlayerController* Controller = Owner.Get();
	return FText::FromString(Controller && Controller->IsPushToTalk() ? TEXT("Microfono: tieni premuto T per parlare")
		: TEXT("Microfono: sempre aperto"));
}

FReply SVoxNetMenu::OnMic()
{
	if (AVoxPlayerController* Controller = Owner.Get())
	{
		Controller->SetPushToTalk(!Controller->IsPushToTalk());
	}
	return FReply::Handled();
}

FReply SVoxNetMenu::OnHost()
{
	if (UVoxSessionSubsystem* S = Session())
	{
		S->HostEvening();
	}
	return FReply::Handled();
}

FReply SVoxNetMenu::OnInvite()
{
	if (UVoxSessionSubsystem* S = Session())
	{
		S->InviteFriends();
	}
	return FReply::Handled();
}

FReply SVoxNetMenu::OnLeave()
{
	if (UVoxSessionSubsystem* S = Session())
	{
		S->LeaveEvening();
	}
	return FReply::Handled();
}

FReply SVoxNetMenu::OnPlay()
{
	if (AVoxPlayerController* Controller = Owner.Get())
	{
		Controller->SetMenuOpen(false);
	}
	return FReply::Handled();
}

FReply SVoxNetMenu::OnQuit()
{
	if (AVoxPlayerController* Controller = Owner.Get())
	{
		UKismetSystemLibrary::QuitGame(Controller, Controller, EQuitPreference::Quit, false);
	}
	return FReply::Handled();
}
