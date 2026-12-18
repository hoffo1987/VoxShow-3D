#include "Game/VoxPlayerController.h"

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Character/VoxHouse.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "TimerManager.h"
#include "UI/SVoxLightPicker.h"
#include "World/VoxHouseLighting.h"

// Solo sul PC di chi sta provando il colore. La sorgente può essere la casa
// della partita oppure il sottosistema della visita locale.
struct FVoxLightPickerSession
{
	TWeakObjectPtr<UObject> Owner;
	FVoxStudioLighting* Rig = nullptr;
	TSharedPtr<SVoxLightPicker> Widget;
	TWeakObjectPtr<ACameraActor> Camera;
	TWeakObjectPtr<AActor> Previous;
	TWeakObjectPtr<APawn> Body;
	bool bHideBody = false;
	int32 Studio = INDEX_NONE;
	uint32 Draft = 0;
	int32 DraftLevel = 0;
	FRotator View = FRotator::ZeroRotator;
};

TSharedPtr<SVoxLightPicker> AVoxPlayerController::GetLightPicker() const
{
	return ColorPanel ? ColorPanel->Widget : nullptr;
}

void AVoxPlayerController::OpenLightPicker(UObject& RigOwner, FVoxStudioLighting& Rig, int32 Studio)
{
	UGameViewportClient* Viewport = GetWorld()->GetGameViewport();
	APawn* Body = GetPawn();
	if (!IsLocalController() || IsMenuOpen() || !Body || !Viewport || Studio < 0 || Studio >= 8) { return; }

	// Si guarda la stanza dal lato della targa, col divano e il telo liberi a
	// destra del selettore. Il personaggio resta di fronte alla manopola.
	const double Side = Studio < 4 ? 1. : -1.;
	const FVector Eye = Rig.Center + FVector(101.,137.5*Side,16.);
	const FVector Aim = Eye + FVector(498.,-233.*Side - 42.,-26.);
	FActorSpawnParameters Spawn;
	Spawn.ObjectFlags |= RF_Transient;
	auto* Camera = GetWorld()->SpawnActor<ACameraActor>(Eye,(Aim-Eye).Rotation(),Spawn);
	if (!Camera) { return; }
	auto* Lens = Camera->GetCameraComponent();
	Lens->SetConstraintAspectRatio(false);
	Lens->SetFieldOfView(85.f);
	if (const auto* Lighting = GetWorld()->GetSubsystem<UVoxHouseLighting>()) { Lighting->SetCamera(*Lens); }

	ColorPanel = MakeShared<FVoxLightPickerSession>();
	auto& Session = *ColorPanel;
	Session.Owner = &RigOwner;
	Session.Rig = &Rig;
	Session.Studio = Studio;
	Session.Camera = Camera;
	Session.Body = Body;
	Session.Previous = GetViewTarget();
	Session.View = GetControlRotation();
	Session.bHideBody = !HiddenActors.Contains(Body);
	if (Session.bHideBody) { HiddenActors.Add(Body); }
	if (auto* Walker = Cast<ACharacter>(Body))
	{
		auto* Motion = Walker->GetCharacterMovement();
		if (Motion && Motion->IsMovingOnGround()) { Motion->StopMovementImmediately(); }
	}
	const TWeakPtr<FVoxLightPickerSession> WeakPanel = ColorPanel;
	const TWeakObjectPtr<AVoxPlayerController> WeakPlayer(this);
	auto Preview = [WeakPanel](FLinearColor Color)
	{
		const auto Panel = WeakPanel.Pin();
		if (!Panel || !Panel->Owner.IsValid()) { return; }
		const uint32 RGB = FVoxLightSetting::EncodeTint(Color);
		if (!FVoxLightSetting::ValidTint(RGB) || RGB == Panel->Draft) { return; }
		Panel->Draft = RGB;
		Panel->Rig->Preview(RGB,Panel->DraftLevel);
	};
	auto LevelChanged = [WeakPanel](int32 Level)
	{
		const auto Panel = WeakPanel.Pin();
		if (!Panel || !Panel->Owner.IsValid() || Level < 1 || Level > 10) { return; }
		Panel->DraftLevel = Level;
		Panel->Rig->Preview(Panel->Draft,Level);
	};
	auto Finish = [WeakPlayer,WeakPanel](bool bAccept)
	{
		if (WeakPlayer.IsValid() && WeakPanel.IsValid() && WeakPlayer->ColorPanel == WeakPanel.Pin())
		{
			WeakPlayer->CloseLightPicker(bAccept);
		}
	};
	Session.Widget = SNew(SVoxLightPicker)
		.Initial(Rig.Setting.Tint())
		.StudioNumber(Studio+1)
		.Percent(Rig.Setting.Level*10)
		.OnPreview(Preview)
		.OnLevel(LevelChanged)
		.OnFinish(Finish);

	GetWorldTimerManager().ClearTimer(HintTimer);
	HideHint();
	SetViewTarget(Camera);
	Viewport->AddViewportWidgetContent(Session.Widget.ToSharedRef(),11);
	SetShowMouseCursor(true);
	FInputModeUIOnly Mode;
	Mode.SetWidgetToFocus(Session.Widget);
	Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
	SetInputMode(Mode);
}

void AVoxPlayerController::CloseLightPicker(bool bAccept)
{
	if (!ColorPanel) { return; }
	auto Session = MoveTemp(ColorPanel);
	if (auto* Viewport = GetWorld()->GetGameViewport())
	{
		Viewport->RemoveViewportWidgetContent(Session->Widget.ToSharedRef());
	}
	if (Session->bHideBody) { HiddenActors.Remove(Session->Body.Get()); }
	if (GetViewTarget() == Session->Camera.Get())
	{
		SetViewTarget(Session->Previous.IsValid() ? Session->Previous.Get() : GetPawn());
	}
	if (Session->Camera.IsValid()) { Session->Camera->Destroy(); }
	SetShowMouseCursor(false);
	SetInputMode(FInputModeGameOnly());
	if (Session->Owner.IsValid() && (Session->Draft || Session->DraftLevel))
	{
		Session->Rig->Preview();
		if (!bAccept || !GetPawn() || Session->Body.Get() != GetPawn()) { return; }
		if (Session->Owner->IsA<AVoxHouse>())
		{
			// Una sola richiesta alla conferma. L'host ricontrolla mira e distanza.
			if (CanUseLightPanel()) { ServerAdjustLight(Session->Studio,0,Session->View,Session->Draft,Session->DraftLevel); }
		}
		else
		{
			auto Setting = Session->Rig->Setting;
			Setting.Edit(Session->Draft,Session->DraftLevel);
			Session->Rig->Select(Setting);
		}
	}
}
