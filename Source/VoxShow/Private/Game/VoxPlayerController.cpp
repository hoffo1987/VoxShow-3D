#include "Game/VoxPlayerController.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/Character.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "UI/SVoxNetMenu.h"

namespace
{
	// Il menu sta sopra il gioco ma sotto le finestre del motore.
	constexpr int32 MenuZOrder = 10;

	void AddKey(UInputMappingContext* Context, const UInputAction* Action, const FKey& Key, bool bSwizzle, bool bNegate)
	{
		FEnhancedActionKeyMapping& Mapping = Context->MapKey(Action, Key);
		if (bSwizzle)
		{
			// Da asse X a asse Y: avanti e indietro stanno sulla Y del movimento.
			Mapping.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Context));
		}
		if (bNegate)
		{
			Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(Context));
		}
	}
}

void AVoxPlayerController::CreateInputActions()
{
	MoveAction = NewObject<UInputAction>(this, TEXT("Muovi"));
	MoveAction->ValueType = EInputActionValueType::Axis2D;
	LookAction = NewObject<UInputAction>(this, TEXT("Guarda"));
	LookAction->ValueType = EInputActionValueType::Axis2D;
	JumpAction = NewObject<UInputAction>(this, TEXT("Salta"));
	MenuAction = NewObject<UInputAction>(this, TEXT("Menu"));

	Mapping = NewObject<UInputMappingContext>(this, TEXT("Comandi"));
	AddKey(Mapping, MoveAction, EKeys::W, true, false);
	AddKey(Mapping, MoveAction, EKeys::S, true, true);
	AddKey(Mapping, MoveAction, EKeys::D, false, false);
	AddKey(Mapping, MoveAction, EKeys::A, false, true);

	// Il mouse in su dà Y positiva, ma guardare in su vuole un'inclinazione negativa.
	FEnhancedActionKeyMapping& Mouse = Mapping->MapKey(LookAction, EKeys::Mouse2D);
	UInputModifierNegate* FlipY = NewObject<UInputModifierNegate>(Mapping);
	FlipY->bX = false;
	FlipY->bZ = false;
	Mouse.Modifiers.Add(FlipY);

	Mapping->MapKey(JumpAction, EKeys::SpaceBar);
	Mapping->MapKey(MenuAction, EKeys::Escape);
}

void AVoxPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	if (!MoveAction)
	{
		CreateInputActions();
	}
	if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent))
	{
		Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ThisClass::Move);
		Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &ThisClass::Look);
		Input->BindAction(JumpAction, ETriggerEvent::Started, this, &ThisClass::StartJump);
		Input->BindAction(JumpAction, ETriggerEvent::Completed, this, &ThisClass::StopJump);
		Input->BindAction(MenuAction, ETriggerEvent::Started, this, &ThisClass::ToggleMenu);
	}
}

void AVoxPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (!IsLocalController())
	{
		return;
	}
	if (UEnhancedInputLocalPlayerSubsystem* InputSubsystem =
		ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		if (!MoveAction)
		{
			CreateInputActions();
		}
		InputSubsystem->AddMappingContext(Mapping, 0);
	}
	if (GEngine && GEngine->GameViewport)
	{
		Menu = SNew(SVoxNetMenu).Owner(this);
		GEngine->GameViewport->AddViewportWidgetContent(Menu.ToSharedRef(), MenuZOrder);
	}
	// Ogni volta che si arriva nella casa (all'avvio, dopo aver aperto o lasciato una serata) il menu è aperto.
	SetMenuOpen(true);
}

void AVoxPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Menu && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef());
	}
	Menu.Reset();
	Super::EndPlay(EndPlayReason);
}

void AVoxPlayerController::SetMenuOpen(bool bOpen)
{
	bMenuOpen = bOpen;
	if (Menu)
	{
		Menu->SetVisibility(bOpen ? EVisibility::Visible : EVisibility::Collapsed);
	}
	SetShowMouseCursor(bOpen);
	if (bOpen)
	{
		FInputModeGameAndUI InputMode;
		InputMode.SetHideCursorDuringCapture(false);
		InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		SetInputMode(InputMode);
	}
	else
	{
		SetInputMode(FInputModeGameOnly());
	}
}

void AVoxPlayerController::Move(const FInputActionValue& Value)
{
	APawn* ControlledPawn = GetPawn();
	if (bMenuOpen || !ControlledPawn)
	{
		return;
	}
	const FVector2D Axis = Value.Get<FVector2D>();
	const FRotator Yaw(0.f, GetControlRotation().Yaw, 0.f);
	ControlledPawn->AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::X), Axis.Y);
	ControlledPawn->AddMovementInput(FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y), Axis.X);
}

void AVoxPlayerController::Look(const FInputActionValue& Value)
{
	if (bMenuOpen)
	{
		return;
	}
	const FVector2D Axis = Value.Get<FVector2D>();
	AddYawInput(Axis.X);
	AddPitchInput(Axis.Y);
}

void AVoxPlayerController::StartJump()
{
	if (ACharacter* Body = GetPawn<ACharacter>(); Body && !bMenuOpen)
	{
		Body->Jump();
	}
}

void AVoxPlayerController::StopJump()
{
	if (ACharacter* Body = GetPawn<ACharacter>())
	{
		Body->StopJumping();
	}
}
