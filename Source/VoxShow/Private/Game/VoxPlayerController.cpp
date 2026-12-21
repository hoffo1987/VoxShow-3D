#include "Game/VoxPlayerController.h"
#include "Scene/VoxProjector.h"

#include "Character/VoxGrabComponent.h"
#include "Character/VoxHouse.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LocalPlayer.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Game/VoxDubbing.h"
#include "Game/VoxGameMode.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/Character.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Misc/ConfigCacheIni.h"
#include "Net/VoxSessionSubsystem.h"
#include "Styling/AppStyle.h"
#include "Styling/CoreStyle.h"
#include "TimerManager.h"
#include "UI/SVoxNetMenu.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Text/STextBlock.h"
#include "World/VoxDoor.h"

namespace
{
	// Il menu sta sopra il gioco ma sotto le finestre del motore; i messaggi sotto il menu.
	constexpr int32 MenuZOrder = 10;
	constexpr int32 HintZOrder = 9;
	constexpr float HintTextSize = 16.f;
	constexpr float HintPadding = 10.f;
	constexpr float HintBottom = 80.f;
	// Una porta si usa da vicino: dal centro dell'apertura, in pianta.
	constexpr float DoorReach = 180.f;
	// L'host accetta un po' di più, per il ritardo della rete.
	constexpr float ServerDoorReach = 320.f;
	/** Quanto ci mette la vista ad andare sullo schermo del computer e a tornare (s). */
	constexpr float ComputerBlend = 0.35f;
	const TCHAR* SettingsSection = TEXT("VoxShow.Voce");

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

	InteractAction = NewObject<UInputAction>(this, TEXT("Usa"));
	KeyAction = NewObject<UInputAction>(this, TEXT("Chiave"));
	TalkAction = NewObject<UInputAction>(this, TEXT("Parla"));
	Mapping->MapKey(InteractAction, EKeys::E);
	Mapping->MapKey(KeyAction, EKeys::L);
	Mapping->MapKey(TalkAction, EKeys::T);

	// Il registratore della stanza di doppiaggio, come in VoxShow 2D (Spazio e T restano salto e push-to-talk).
	const TPair<const TCHAR*, FKey> DubKeys[] = {
		{ TEXT("Registra"), EKeys::R }, { TEXT("Originale"), EKeys::O }, { TEXT("TuaTake"), EKeys::P }, { TEXT("Invia"), EKeys::Enter },
		{ TEXT("BattutaPrima"), EKeys::Left }, { TEXT("BattutaDopo"), EKeys::Right }, { TEXT("Scarta"), EKeys::BackSpace } };
	DubActions.Reset();
	for (const TPair<const TCHAR*, FKey>& DubKey : DubKeys)
	{
		UInputAction* Action = NewObject<UInputAction>(this, DubKey.Key);
		Mapping->MapKey(Action, DubKey.Value);
		DubActions.Add(Action);
	}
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
		Input->BindAction(InteractAction, ETriggerEvent::Started, this, &ThisClass::Interact);
		Input->BindAction(KeyAction, ETriggerEvent::Started, this, &ThisClass::UseKey);
		Input->BindAction(TalkAction, ETriggerEvent::Started, this, &ThisClass::StartTalk);
		Input->BindAction(TalkAction, ETriggerEvent::Completed, this, &ThisClass::StopTalk);
		// Nello stesso ordine di DubActions.
		void (UVoxDubbing::*const Keys[])() = { &UVoxDubbing::Record, &UVoxDubbing::PlayOriginal, &UVoxDubbing::PlayMine,
			&UVoxDubbing::Enter, &UVoxDubbing::Prev, &UVoxDubbing::Next, &UVoxDubbing::Drop };
		for (int32 Index = 0; Index < DubActions.Num() && Index < UE_ARRAY_COUNT(Keys); ++Index)
		{
			Input->BindAction(DubActions[Index], ETriggerEvent::Started, this, &ThisClass::DubKey, Keys[Index]);
		}
	}
}

void AVoxPlayerController::PostProcessInput(float DeltaTime, bool bGamePaused)
{
	Super::PostProcessInput(DeltaTime, bGamePaused);
	if (bGamePaused || !IsLocalController() || IsMenuOpen() || !GetPawn()) { return; }
	if (WasInputKeyJustPressed(EKeys::C) && TryLightPanel(0,true)) { return; }
	// Lettura senza consumo come nella presa. Computer e oggetti mantengono la rotella.
	const bool bUp = WasInputKeyJustPressed(EKeys::MouseScrollUp) || WasInputKeyJustPressed(EKeys::PageUp);
	const bool bDown = WasInputKeyJustPressed(EKeys::MouseScrollDown) || WasInputKeyJustPressed(EKeys::PageDown);
	if (bUp != bDown) { TryLightPanel(bUp ? 1 : -1); }
}

void AVoxPlayerController::DubKey(void (UVoxDubbing::*Key)())
{
	UVoxDubbing* Dubbing = UVoxDubbing::Get(this);
	if (Dubbing && !IsMenuOpen() && Dubbing->IsActive())
	{
		(Dubbing->*Key)();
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
	GConfig->GetBool(SettingsSection, TEXT("PremiPerParlare"), bPushToTalk, GGameUserSettingsIni);
	if (!HasAuthority())
	{
		if (const auto* Session = UVoxSessionSubsystem::Get(this))
		{
			ServerEvening(EVoxEveningAsk::Nome, Session->GetPublicName(), FString(), 0);
		}
	}
	if (GEngine && GEngine->GameViewport)
	{
		Menu = SNew(SVoxNetMenu).Owner(this);
		GEngine->GameViewport->AddViewportWidgetContent(Menu.ToSharedRef(), MenuZOrder);
		Hint = SNew(SBorder)
			.HAlign(HAlign_Center)
			.VAlign(VAlign_Bottom)
			.Padding(FMargin(0.f, 0.f, 0.f, HintBottom))
			.BorderImage(FAppStyle::Get().GetBrush("NoBorder"))
			.Visibility(EVisibility::HitTestInvisible)
			[
				SNew(SBorder)
				.BorderImage(FAppStyle::Get().GetBrush("Brushes.Panel"))
				.Padding(HintPadding)
				[
					SAssignNew(HintText, STextBlock)
					.Font(FCoreStyle::GetDefaultFontStyle("Regular", HintTextSize))
				]
			];
		Hint->SetVisibility(EVisibility::Collapsed);
		GEngine->GameViewport->AddViewportWidgetContent(Hint.ToSharedRef(), HintZOrder);
	}
	// Ogni volta che si arriva nella casa (all'avvio, dopo aver aperto o lasciato una serata) il menu è aperto.
	SetMenuOpen(true);
}

void AVoxPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CloseLightPicker(false);
	if (UsedComputer.IsValid())
	{
		LeaveComputer();
	}
	if (GEngine && GEngine->GameViewport)
	{
		if (Menu)
		{
			GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef());
		}
		if (Hint)
		{
			GEngine->GameViewport->RemoveViewportWidgetContent(Hint.ToSharedRef());
		}
	}
	Menu.Reset();
	Hint.Reset();
	HintText.Reset();
	Super::EndPlay(EndPlayReason);
}

void AVoxPlayerController::ToggleMenu()
{
	if (ColorPanel) { CloseLightPicker(false); return; }
	if (UsedComputer.IsValid())
	{
		LeaveComputer();
		return;
	}
	SetMenuOpen(!bMenuOpen);
}

void AVoxPlayerController::EnterComputer(AVoxComputer& Computer)
{
	CloseLightPicker(false);
	UsedComputer = &Computer;
	FVector2D Size(16.0, 9.0);
	if (GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->GetViewportSize(Size);
	}
	Computer.AimView(Size.Y > 0.0 ? static_cast<float>(Size.X / Size.Y) : 16.f / 9.f);
	SetViewTargetWithBlend(&Computer, ComputerBlend, VTBlend_Cubic);
	if (APawn* Body = GetPawn())
	{
		// La vista passa dove c'è la testa: il proprio corpo non si vede (solo su questo PC).
		HiddenActors.AddUnique(Body);
	}
	SetShowMouseCursor(true);
	FInputModeGameAndUI InputMode;
	InputMode.SetHideCursorDuringCapture(false);
	InputMode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	SetInputMode(InputMode);
	SetMouseLocation(FMath::RoundToInt(Size.X / 2.0), FMath::RoundToInt(Size.Y / 2.0));
	// I tasti di uscita sono ora sulla cornice della pagina. Un avviso coprirebbe il timer e il via.
	GetWorldTimerManager().ClearTimer(HintTimer);
	HideHint();
}

void AVoxPlayerController::LeaveComputer()
{
	AVoxComputer* Computer = UsedComputer.Get();
	UsedComputer.Reset();
	if (Computer)
	{
		Computer->Finish();
	}
	if (APawn* Body = GetPawn())
	{
		HiddenActors.Remove(Body);
		SetViewTargetWithBlend(Body, ComputerBlend, VTBlend_Cubic);
	}
	if (!bMenuOpen)
	{
		SetShowMouseCursor(false);
		SetInputMode(FInputModeGameOnly());
	}
}

void AVoxPlayerController::OnUnPossess()
{
	CloseLightPicker(false);
	if (UsedComputer.IsValid())
	{
		LeaveComputer();
	}
	Super::OnUnPossess();
}

void AVoxPlayerController::SetMenuOpen(bool bOpen)
{
	CloseLightPicker(false);
	if (bOpen && UsedComputer.IsValid())
	{
		LeaveComputer();
	}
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
	if (UsedComputer.IsValid())
	{
		// Un passo fa tornare a camminare.
		if (!Value.Get<FVector2D>().IsNearlyZero())
		{
			LeaveComputer();
		}
		return;
	}
	if (IsMenuOpen() || !ControlledPawn)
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
	if (IsMenuOpen())
	{
		return;
	}
	const FVector2D Axis = Value.Get<FVector2D>();
	AddYawInput(Axis.X);
	AddPitchInput(Axis.Y);
}

void AVoxPlayerController::StartJump()
{
	if (ACharacter* Body = GetPawn<ACharacter>(); Body && !IsMenuOpen())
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

void AVoxPlayerController::ShowHint(const FString& Text, float Seconds)
{
	if (!IsLocalController() || Text.IsEmpty())
	{
		return;
	}
	UE_LOG(LogVoxShow, Display, TEXT("messaggio: %s"), *Text);
	if (!Hint || !HintText)
	{
		return;
	}
	HintText->SetText(FText::FromString(Text));
	Hint->SetVisibility(EVisibility::HitTestInvisible);
	GetWorldTimerManager().SetTimer(HintTimer, this, &ThisClass::HideHint, Seconds, false);
}

void AVoxPlayerController::HideHint()
{
	if (Hint)
	{
		Hint->SetVisibility(EVisibility::Collapsed);
	}
}

void AVoxPlayerController::SetPushToTalk(bool bInPushToTalk)
{
	bPushToTalk = bInPushToTalk;
	GConfig->SetBool(SettingsSection, TEXT("PremiPerParlare"), bPushToTalk, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
	// Da soli il microfono non si accende mai: non c'è nessuno a cui mandarlo.
	if (GetNetMode() != NM_Standalone)
	{
		ToggleSpeaking(!bPushToTalk);
	}
	ShowHint(bPushToTalk ? TEXT("Microfono: tieni premuto T per parlare") : TEXT("Microfono: sempre aperto"));
}

void AVoxPlayerController::ClientEnableNetworkVoice_Implementation(bool bEnable)
{
	Super::ClientEnableNetworkVoice_Implementation(bEnable && !bPushToTalk);
}

void AVoxPlayerController::StartTalk()
{
	if (bPushToTalk && GetNetMode() != NM_Standalone)
	{
		StartTalking();
	}
}

void AVoxPlayerController::StopTalk()
{
	if (bPushToTalk && GetNetMode() != NM_Standalone)
	{
		StopTalking();
	}
}

AVoxDoor* AVoxPlayerController::FindDoorInReach() const
{
	const APawn* Body = GetPawn();
	const UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(this);
	if (!Body || !Voice)
	{
		return nullptr;
	}
	AVoxDoor* Best = nullptr;
	double BestDistance = FMath::Square(DoorReach);
	for (const FVoxPortal& Portal : Voice->GetAcoustics().GetPortals())
	{
		if (!Portal.bHasDoor)
		{
			continue;
		}
		const double Distance = FVector::DistSquared2D(Portal.Center, Body->GetActorLocation());
		if (Distance < BestDistance)
		{
			if (AVoxDoor* Door = Voice->FindDoor(Portal.Id))
			{
				Best = Door;
				BestDistance = Distance;
			}
		}
	}
	return Best;
}

void AVoxPlayerController::Interact()
{
	if (UsedComputer.IsValid())
	{
		LeaveComputer();
		return;
	}
	if (bMenuOpen || ColorPanel || !GetPawn())
	{
		return;
	}
	if (AVoxProjector::Interact(*this))
	{
		return;
	}
	// Prima il computer che si guarda da vicino (compito 026), poi la porta.
	if (AVoxComputer* Computer = AVoxComputer::FindLookedAt(*this))
	{
		const FString Why = Computer->Begin(*this);
		if (!Why.IsEmpty())
		{
			ShowHint(Why);
		}
		return;
	}
	if (TryLightPanel(0)) { return; }
	if (AVoxDoor* Door = FindDoorInReach())
	{
		ServerUseDoor(Door, false);
	}
	else
	{
		ServerAnswerKnock();
	}
}

bool AVoxPlayerController::CanUseLightPanel() const
{
	const APawn* Body = GetPawn();
	if (!Body || Body->GetController() != this || IsMenuOpen() || AVoxProjector::IsCarrying(*Body)) { return false; }
	const auto* State = Body->GetPlayerState<AVoxPlayerState>();
	const auto* Grab = Body->FindComponentByClass<UVoxGrabComponent>();
	if (!State || State->IsOnAir() || (Grab && Grab->Held())) { return false; }
	if (IsLocalController())
	{
		const auto* Dubbing = UVoxDubbing::Get(this);
		if (Dubbing && (Dubbing->IsRecording() || Dubbing->GetPlaying() != EVoxDubPlay::Nothing)) { return false; }
	}
	return true;
}

bool AVoxPlayerController::TryLightPanel(int32 Step, bool bChooseColor)
{
	const APawn* Body = GetPawn();
	if (!IsLocalController() || !Body) { return false; }
	const FRotator View = GetControlRotation();
	for (TActorIterator<AVoxHouse> It(GetWorld()); It; ++It)
	{
		const int32 Studio = It->AimedLightPanel(*Body, View);
		if (Studio == INDEX_NONE) { continue; }
		if (CanUseLightPanel())
		{
			if (bChooseColor) { OpenLightPicker(**It, It->StudioLighting(Studio), Studio); }
			else { ServerAdjustLight(Studio, Step, View, 0, 0); }
		}
		// Se il pannello è inquadrato, E non deve anche aprire la porta accanto.
		return true;
	}
	return false;
}

void AVoxPlayerController::ServerAdjustLight_Implementation(int32 Studio, int32 Step, FRotator View, uint32 RGB, int32 Level)
{
	if (!CanUseLightPanel()) { return; }
	for (TActorIterator<AVoxHouse> It(GetWorld()); It; ++It)
	{
		uint32 Result = 0;
		if (It->AdjustLight(*GetPawn(), View, Studio, Step, Result, RGB, Level))
		{
			ClientLightResult(Result);
			return;
		}
	}
}

void AVoxPlayerController::ClientLightResult_Implementation(uint32 Setting)
{
	const auto* Dubbing = UVoxDubbing::Get(this);
	if (IsMenuOpen() || (Dubbing && Dubbing->IsActive())) { return; }
	const FVoxLightSetting Light = FVoxLightSetting::Unpack(Setting);
	ShowHint(FString::Printf(TEXT("%s   ·   %d%%      C   Colore      E   Atmosfera      Rotella   Intensità"),
		Light.Name(), Light.Level * 10), 2.f);
}

void AVoxPlayerController::UseKey()
{
	if (!IsMenuOpen() && GetPawn())
	{
		ServerUseDoor(FindDoorInReach(), true);
	}
}

void AVoxPlayerController::ServerEvening_Implementation(EVoxEveningAsk Ask, const FString& A, const FString& B, int32 N)
{
	// Le stringhe vengono da un altro PC: misure ragionevoli, il resto lo controllano le regole.
	if (A.Len() > 400 || B.Len() > 400)
	{
		return;
	}
	if (AVoxGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<AVoxGameMode>() : nullptr)
	{
		Mode->HandleEvening(this, Ask, A, B, N);
	}
}

void AVoxPlayerController::ClientEveningNotice_Implementation(const FString& Text)
{
	UE_LOG(LogVoxShow, Display, TEXT("serata: l'host dice: %s"), *Text);
	ShowHint(Text, 4.f);
}

void AVoxPlayerController::ServerUseDoor_Implementation(AVoxDoor* Door, bool bKey)
{
	APawn* Body = GetPawn();
	UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(this);
	if (!Body || !Voice)
	{
		return;
	}
	if (!Door)
	{
		// Senza porta vicina, la chiave vale per la porta della stanza in cui si è.
		const TArray<AVoxDoor*> Doors = Voice->DoorsOf(Voice->SpaceAt(Body->GetActorLocation()));
		Door = Doors.IsEmpty() ? nullptr : Doors[0];
		if (!Door)
		{
			ClientDoorResult(EVoxDoorResult::Nothing);
			return;
		}
	}
	else if (FVector::Dist2D(Door->GetOpeningCenter(), Body->GetActorLocation()) > ServerDoorReach)
	{
		return;
	}
	const bool bSomeoneInside = Voice->CountPawnsIn(Door->SpaceB, Body) > 0;
	const EVoxDoorResult Result = Door->Use(Body, bKey, bSomeoneInside);
	UE_LOG(LogVoxShow, Display, TEXT("porte: %s, %s"), *Door->DoorId.ToString(), *AVoxDoor::ResultMessage(Result));
	ClientDoorResult(Result);
}

void AVoxPlayerController::ServerAnswerKnock_Implementation()
{
	const APawn* Body = GetPawn();
	UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(this);
	if (!Body || !Voice)
	{
		return;
	}
	const FName Here = Voice->SpaceAt(Body->GetActorLocation());
	for (AVoxDoor* Door : Voice->DoorsOf(Here))
	{
		if (Door->AnswerKnock(Here, Body->GetActorLocation()))
		{
			UE_LOG(LogVoxShow, Display, TEXT("porte: %s, aperta a chi ha bussato"), *Door->DoorId.ToString());
			ClientDoorResult(EVoxDoorResult::Opened);
			return;
		}
	}
}

void AVoxPlayerController::ClientDoorResult_Implementation(EVoxDoorResult Result)
{
	if (Result == EVoxDoorResult::Nothing)
	{
		ShowHint(TEXT("Qui non c'è una porta: avvicinati"));
		return;
	}
	ShowHint(AVoxDoor::ResultMessage(Result));
}
