#pragma once

#include "CoreMinimal.h"
#include "Game/VoxEvening.h"
#include "GameFramework/PlayerController.h"
#include "Scene/VoxComputer.h"
#include "World/VoxDoor.h"
#include "VoxPlayerController.generated.h"

class SVoxLightPicker;
struct FVoxLightPickerSession;
struct FVoxStudioLighting;
class STextBlock;
class SWidget;
class UInputAction;
class UVoxDubbing;
class UInputMappingContext;
struct FInputActionValue;

/**
 * Il giocatore su questo PC usa WASD, mouse, spazio ed Esc. E aziona porte, computer e pannello luci.
 * Sul pannello, rotella e PagSu/PagGiù regolano l'intensità. L usa la chiave e T attiva il microfono
 * se non è sempre aperto. Il controller gestisce anche il menu della serata e gli avvisi in basso.
 *
 * I comandi si creano nel codice, senza asset: quando ci saranno le impostazioni dei tasti diventeranno asset di
 * Enhanced Input. Il menu è quello di prova di M0 (UI/SVoxNetMenu): si rifà con i token di Astra.
 */
UCLASS()
class VOXSHOW_API AVoxPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void SetupInputComponent() override;
	virtual void PostProcessInput(float DeltaTime, bool bGamePaused) override;
	virtual void OnUnPossess() override;

	/** Il menu, o il computer della stanza (compito 026): i tasti del gioco non valgono, si usa il mouse. */
	bool IsMenuOpen() const { return bMenuOpen || UsedComputer.IsValid() || ColorPanel.IsValid(); }
	void SetMenuOpen(bool bOpen);
	/** C sul pannello. L'anteprima resta locale fino ad Applica. */
	void OpenLightPicker(UObject& RigOwner, FVoxStudioLighting& Rig, int32 Studio);
	TSharedPtr<SVoxLightPicker> GetLightPicker() const;
	/** Esc: chiude il computer se lo si usa, altrimenti apre o chiude il menu. */
	void ToggleMenu();
	/** Il comando E, usato anche dalla prova del cinema in rete. */
	void Interact();

	/** Il computer della stanza (AVoxComputer::Begin): la vista va sullo schermo, il mouse ci clicca sopra. */
	void EnterComputer(AVoxComputer& Computer);
	/** Si torna a camminare (E, Esc, un passo). */
	void LeaveComputer();
	AVoxComputer* GetUsedComputer() const { return UsedComputer.Get(); }

	/** Microfono sempre aperto (falso) o solo tenendo premuto T (vero). Si sceglie nel menu e resta per la volta dopo. */
	bool IsPushToTalk() const { return bPushToTalk; }
	void SetPushToTalk(bool bInPushToTalk);

	/** Una riga in basso sullo schermo per qualche secondo. */
	void ShowHint(const FString& Text, float Seconds = 3.f);

	/** L'host abilita la voce a chi entra: con «premi per parlare» il microfono resta chiuso finché non si preme T. */
	virtual void ClientEnableNetworkVoice_Implementation(bool bEnable) override;

	/** Una richiesta alla serata (compito 015). La decide l'host (AVoxGameMode::HandleEvening). */
	UFUNCTION(Server, Reliable)
	void ServerEvening(EVoxEveningAsk Ask, const FString& A, const FString& B, int32 N);

	/** L'host risponde di no: il perché, da far leggere al giocatore. */
	UFUNCTION(Client, Reliable)
	void ClientEveningNotice(const FString& Text);

protected:
	/** Usa una porta (E) o la sua chiave (L). Door nullo: la porta della stanza in cui si è. */
	UFUNCTION(Server, Reliable)
	void ServerUseDoor(AVoxDoor* Door, bool bKey);

	/** Chi è dentro risponde a chi ha bussato, da dove si trova. */
	UFUNCTION(Server, Reliable)
	void ServerAnswerKnock();

	UFUNCTION(Client, Reliable)
	void ClientDoorResult(EVoxDoorResult Result);

	/** Un solo gesto per richiesta. L'host ricalcola il pannello dalla posizione del personaggio. */
	UFUNCTION(Server, Reliable)
	void ServerAdjustLight(int32 Studio, int32 Step, FRotator View, uint32 RGB, int32 Level);

	UFUNCTION(Client, Unreliable)
	void ClientLightResult(uint32 Setting);

private:
	TSharedPtr<FVoxLightPickerSession> ColorPanel;
	void CloseLightPicker(bool bAccept);
	bool TryLightPanel(int32 Step, bool bChooseColor = false);
	bool CanUseLightPanel() const;
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void StartJump();
	void StopJump();
	void UseKey();
	void StartTalk();
	void StopTalk();
	/** I tasti della stanza di doppiaggio (compito 025): valgono solo nella propria stanza, durante il doppiaggio. */
	void DubKey(void (UVoxDubbing::*Key)());
	void CreateInputActions();
	void HideHint();
	AVoxDoor* FindDoorInReach() const;

	UPROPERTY(Transient)
	TObjectPtr<UInputMappingContext> Mapping;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> JumpAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> MenuAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> InteractAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> KeyAction;

	UPROPERTY(Transient)
	TObjectPtr<UInputAction> TalkAction;

	/** R, O, P, Invio, frecce, Backspace: il registratore della stanza (UVoxDubbing). */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UInputAction>> DubActions;

	TSharedPtr<SWidget> Menu;
	TSharedPtr<SWidget> Hint;
	TSharedPtr<STextBlock> HintText;
	FTimerHandle HintTimer;
	bool bMenuOpen = false;
	TWeakObjectPtr<AVoxComputer> UsedComputer;
	bool bPushToTalk = false;
};
