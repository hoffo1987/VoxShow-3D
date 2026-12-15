#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "VoxPlayerController.generated.h"

class SWidget;
class UInputAction;
class UInputMappingContext;
struct FInputActionValue;

/**
 * Il giocatore su questo PC: comandi (WASD, mouse, spazio, Esc) e il menu della serata.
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

	bool IsMenuOpen() const { return bMenuOpen; }
	void SetMenuOpen(bool bOpen);
	void ToggleMenu() { SetMenuOpen(!bMenuOpen); }

private:
	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);
	void StartJump();
	void StopJump();
	void CreateInputActions();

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

	TSharedPtr<SWidget> Menu;
	bool bMenuOpen = false;
};
