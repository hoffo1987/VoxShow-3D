#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class AVoxPlayerController;
class UVoxSessionSubsystem;

/**
 * Il menu della serata, quello di prova di M0: dice se Steam c'è, apre la serata, invita, la chiude, o lascia
 * giocare da soli. Esc lo apre e lo chiude.
 *
 * Usa lo stile di base di Slate e poche misure provvisorie in un posto solo (VoxMenuLook nel .cpp). Il menu vero
 * si farà con i token di Astra (Data/ui-token.json, compito 005).
 */
class SVoxNetMenu : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SVoxNetMenu) {}
		SLATE_ARGUMENT(TWeakObjectPtr<AVoxPlayerController>, Owner)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);

private:
	UVoxSessionSubsystem* Session() const;

	FText GetStatusText() const;
	FText GetModeText() const;
	FText GetNoticeText() const;
	FText GetHintText() const;
	FText GetPlayText() const;
	FText GetLeaveText() const;
	FText GetMicText() const;

	FReply OnHost();
	FReply OnInvite();
	FReply OnLeave();
	FReply OnPlay();
	FReply OnMic();
	FReply OnQuit();

	TWeakObjectPtr<AVoxPlayerController> Owner;
};
