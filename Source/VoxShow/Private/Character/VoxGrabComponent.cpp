#include "VoxGrabComponent.h"

#include "VoxHouse.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Scene/VoxProjector.h"
#include "Misc/CommandLine.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

UVoxGrabComponent::UVoxGrabComponent()
{
	SetIsReplicatedByDefault(true);
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void UVoxGrabComponent::BeginPlay()
{
	Super::BeginPlay();
	if (WITH_EDITOR && FParse::Param(FCommandLine::Get(),TEXT("VoxDemo")))
	{
		SetComponentTickEnabled(false);
		return;
	}
	bActiveInGame = true;
	if (GetOwner()->HasAuthority()) { Hands.Create(GetOwner()); }
}

void UVoxGrabComponent::EndPlay(const EEndPlayReason::Type Reason)
{
	ReleaseOnServer();
	ClearPrompt();
	Super::EndPlay(Reason);
}

AVoxHouse* UVoxGrabComponent::House() const
{
	if (!CachedHouse.IsValid() && bActiveInGame)
	{
		for (TActorIterator<AVoxHouse> It(GetWorld()); It; ++It)
		{
			CachedHouse = *It;
			break;
		}
	}
	return CachedHouse.Get();
}

AVoxStudioProp* UVoxGrabComponent::Held() const
{
	const auto* Player = Cast<AVoxCharacter>(GetOwner());
	if (!Player || !bActiveInGame) { return nullptr; }
	if (Player->HasAuthority()) { return Hands.Held.Get(); }
	const auto* State = Player->GetPlayerState();
	auto* Stage = House();
	return State && Stage ? Stage->CarriedBy(State->GetPlayerId()) : nullptr;
}

FHitResult UVoxGrabComponent::Trace(FRotator View) const
{
	FHitResult Hit;
	const auto* Player = CastChecked<AVoxCharacter>(GetOwner());
	const FVector Eye = Player->GetPawnViewLocation();
	GetWorld()->LineTraceSingleByChannel(Hit,Eye,Eye+View.Vector()*225.,ECC_PhysicsBody,
		FCollisionQueryParams(SCENE_QUERY_STAT(VoxGrabAim),false,Player));
	return Hit;
}

void UVoxGrabComponent::Take(AVoxStudioProp* Item)
{
	if (IsValid(Item)) { ServerAction(EVoxGrabAction::Take,Item->Slot,CastChecked<APawn>(GetOwner())->GetViewRotation(),0,0); }
}

void UVoxGrabComponent::Drop()
{
	ServerAction(EVoxGrabAction::Drop,INDEX_NONE,FRotator::ZeroRotator,0,0);
}

void UVoxGrabComponent::BeginCharge()
{
	ServerAction(EVoxGrabAction::Charge,INDEX_NONE,FRotator::ZeroRotator,0,0);
}

void UVoxGrabComponent::Launch()
{
	ServerAction(EVoxGrabAction::Throw,INDEX_NONE,CastChecked<APawn>(GetOwner())->GetViewRotation(),0,0);
}

void UVoxGrabComponent::Adjust(int32 Wheel, float Turn)
{
	ServerAction(EVoxGrabAction::Adjust,INDEX_NONE,FRotator::ZeroRotator,
		int8(FMath::Clamp(Wheel,-1,1)),int8(FMath::Sign(Turn)));
}

void UVoxGrabComponent::ReleaseOnServer()
{
	if (auto* Item = Hands.Held.Get())
	{
		Item->HolderId = INDEX_NONE;
		Item->GripCharge = -1.f;
		Hands.Release();
		if (CachedHouse.IsValid()) { CachedHouse->ForceNetUpdate(); }
	}
	PendingWheel = 0;
	RotationAxis = 0.f;
}

void UVoxGrabComponent::ServerAction_Implementation(EVoxGrabAction Action, int32 Slot, FRotator View, int8 Wheel, int8 Turn)
{
	auto* Player = CastChecked<AVoxCharacter>(GetOwner());
	const auto* State = Player->GetPlayerState();
	auto* Stage = House();
	if (!bActiveInGame || !Player->GetController() || !State || State->GetPlayerId()==INDEX_NONE || !Stage || View.ContainsNaN()) { return; }
	if (Action == EVoxGrabAction::Take)
	{
		if (AVoxProjector::IsCarrying(*Player)) { return; }
		// In un solo passo sul server si controllano la disponibilità e la prima superficie
		// visibile dagli occhi reali del personaggio. Non ci sono coordinate di presa nel pacchetto.
		auto* Item = Stage->Item(Slot);
		if (!Item || Hands.IsHolding() || Item->HolderId != INDEX_NONE || !Item->Body->IsSimulatingPhysics()) { return; }
		const FHitResult Hit = Trace(View);
		if (!Hit.bBlockingHit || Hit.GetActor() != Item) { return; }
		Hands.Take(Item, Hit);
		if (!Hands.IsHolding()) { return; }
		Item->HolderId = State->GetPlayerId();
		Item->bAtRest = false;
		// Risveglia ciò che poggia sul supporto che si sta sollevando.
		const FBox Support = Item->Body->Bounds.GetBox().ExpandBy(2.);
		for (int32 I=0; auto* Above = Stage->Item(I); ++I)
		{
			if (Above != Item && Above->Center().Z > Item->Center().Z && Support.Intersect(Above->Body->Bounds.GetBox()))
			{
				Above->Body->WakeAllRigidBodies();
			}
		}
		Stage->ForceNetUpdate();
		return;
	}

	auto* Item = Hands.Held.Get();
	if (!Item || Item->HolderId != State->GetPlayerId()) { return; }
	switch (Action)
	{
	case EVoxGrabAction::Drop:
		ReleaseOnServer();
		break;
	case EVoxGrabAction::Charge:
		if (Hands.Charge < 0.f) { Hands.BeginThrow(); Item->GripCharge = 0.f; }
		break;
	case EVoxGrabAction::Throw:
		if (Hands.Charge >= 0.f)
		{
			const float Strength = Hands.Charge;
			ReleaseOnServer();
			Item->Throw(View.Vector(),Player->GetVelocity(),Strength);
		}
		break;
	case EVoxGrabAction::Adjust:
		PendingWheel = FMath::Clamp(PendingWheel+FMath::Clamp<int32>(Wheel,-1,1),-10,10);
		RotationAxis = FMath::Clamp<float>(Turn,-1.f,1.f);
		break;
	default:
		break;
	}
}

void UVoxGrabComponent::TickComponent(float Delta, ELevelTick Type, FActorComponentTickFunction* Tick)
{
	Super::TickComponent(Delta,Type,Tick);
	auto* Player = CastChecked<AVoxCharacter>(GetOwner());
	auto* PC = Cast<AVoxPlayerController>(Player->GetController());
	if (PC && PC->IsLocalController())
	{
		ReadInput(*PC);
	}
	else if (Guide) { ClearPrompt(); }

	if (!Player->HasAuthority() || !Hands.IsHolding()) { return; }
	auto* Item = Hands.Held.Get();
	if (!PC || !Player->GetPlayerState() || Player->GetPlayerState()->GetPlayerId()!=Item->HolderId)
	{
		ReleaseOnServer();
		return;
	}
	Hands.Update(Player->GetPawnViewLocation(),PC->GetControlRotation().GetNormalized(),Delta,PendingWheel,RotationAxis);
	PendingWheel = 0;
	Item->GripCharge = Hands.Charge;
	if (!Hands.IsHolding())
	{
		// La molla si è sganciata contro un ostacolo o per distanza eccessiva.
		Item->HolderId = INDEX_NONE;
		RotationAxis = 0.f;
		if (CachedHouse.IsValid()) { CachedHouse->ForceNetUpdate(); }
	}
}

void UVoxGrabComponent::ReadInput(AVoxPlayerController& PC)
{
	if (PC.IsMenuOpen() || AVoxProjector::IsCarrying(*CastChecked<APawn>(GetOwner())))
	{
		// La risposta alla presa può essere ancora in viaggio. Il rilascio
		// affidabile segue la presa sullo stesso canale anche in questo caso.
		if (!bMenuWasOpen) { Drop(); }
		bMenuWasOpen = true;
		InputTurn = 0;
		ShowPrompt(FString());
		return;
	}
	bMenuWasOpen = false;
	const bool bUse = PC.WasInputKeyJustPressed(EKeys::F);
	if (auto* Item = Held())
	{
		if (bUse || PC.WasInputKeyJustPressed(EKeys::RightMouseButton))
		{
			InputTurn = 0;
			Drop();
			ShowPrompt(FString());
			return;
		}
		const int32 Wheel = int32(PC.WasInputKeyJustPressed(EKeys::MouseScrollUp))-int32(PC.WasInputKeyJustPressed(EKeys::MouseScrollDown));
		const int32 Turn = int32(PC.IsInputKeyDown(EKeys::X))-int32(PC.IsInputKeyDown(EKeys::Z));
		if (Wheel || Turn != InputTurn)
		{
			Adjust(Wheel,float(Turn));
			InputTurn = Turn;
		}
		if (PC.WasInputKeyJustPressed(EKeys::LeftMouseButton)) { BeginCharge(); }
		if (PC.WasInputKeyJustReleased(EKeys::LeftMouseButton)) { Launch(); }
		ShowPrompt(Item->GripCharge >= 0.f
			? FString::Printf(TEXT("Rilascia per lanciare    %d%%      ·      F   Lascia"),FMath::RoundToInt(Item->GripCharge*100.f))
			: FString(TEXT("F   Lascia     ·     Sinistro   Carica e lancia     ·     Rotella   Distanza     ·     Z / X   Ruota")));
		return;
	}
	InputTurn = 0;
	auto* Target = Cast<AVoxStudioProp>(Trace(PC.GetControlRotation()).GetActor());
	if (!Target) { ShowPrompt(FString()); return; }
	if (Target->HolderId != INDEX_NONE)
	{
		ShowPrompt(TEXT("In mano a un altro giocatore"));
		return;
	}
	ShowPrompt(FString::Printf(TEXT("F    Prendi %s"),*Target->Label));
	if (bUse) { Take(Target); }
}

void UVoxGrabComponent::ShowPrompt(const FString& Text)
{
	if (Text == LastPrompt) { return; }
	if (!Guide)
	{
		auto* Viewport = GetWorld()->GetGameViewport();
		if (!Viewport || Text.IsEmpty()) { return; }
		Guide = SNew(SOverlay)
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(STextBlock).Text(FText::FromString(TEXT("•"))).Font(FCoreStyle::GetDefaultFontStyle("Bold",15))
				.ColorAndOpacity(FLinearColor(1.f,.82f,.46f)).ShadowOffset(FVector2D(1,1)).ShadowColorAndOpacity(FLinearColor::Black)
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0,0,0,38)
			[
				SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(FLinearColor(.012f,.04f,.04f,.88f)).Padding(FMargin(18,8))
				[
					SAssignNew(Prompt,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold",12))
					.ColorAndOpacity(FLinearColor(1.f,.89f,.68f))
				]
			];
		Viewport->AddViewportWidgetContent(Guide.ToSharedRef(),8);
	}
	LastPrompt = Text;
	Prompt->SetText(FText::FromString(Text));
	Guide->SetVisibility(Text.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible);
}

void UVoxGrabComponent::ClearPrompt()
{
	if (Guide && GetWorld() && GetWorld()->GetGameViewport())
	{
		GetWorld()->GetGameViewport()->RemoveViewportWidgetContent(Guide.ToSharedRef());
	}
	LastPrompt.Reset();
	Guide.Reset();
	Prompt.Reset();
}
