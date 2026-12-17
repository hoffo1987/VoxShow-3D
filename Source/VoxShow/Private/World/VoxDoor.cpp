#include "World/VoxDoor.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInterface.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"
#include "Voice/VoxVoiceSubsystem.h"

namespace
{
	// L'anta si apre di 90 gradi verso la stanza in mezzo secondo.
	constexpr float OpenAngle = -90.f;
	constexpr float SwingSpeed = 180.f;
	// Chi è dentro può rispondere a chi ha bussato per questo tempo.
	constexpr double KnockAnswerSeconds = 8.0;
	// L'anta è un po' più piccola dell'apertura: 2 cm di gioco per lato, 1 sopra.
	constexpr float LeafGap = 2.f;
	constexpr float LeafThickness = 4.f;
	constexpr float PlateSize = 18.f;
	// Davanti al muro: nelle ali il rivestimento di Astra sporge, e la sua targa dello studio sta a 8,5 cm dal muro.
	constexpr float PlateOut = 10.f;
}

AVoxDoor::AVoxDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	bReplicates = true;
	bAlwaysRelevant = true;
	SetReplicatingMovement(false);

	Frame = CreateDefaultSubobject<USceneComponent>(TEXT("Telaio"));
	RootComponent = Frame;
	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Cardine"));
	Hinge->SetupAttachment(Frame);
	Leaf = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Anta"));
	Leaf->SetupAttachment(Hinge);
	Leaf->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
	FrameMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TelaioModello"));
	FrameMesh->SetupAttachment(Frame);
	FrameMesh->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
	Plate = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Targhetta"));
	Plate->SetupAttachment(Frame);
	Plate->SetHorizontalAlignment(EHTA_Center);
	Plate->SetVerticalAlignment(EVRTA_TextCenter);
	Plate->SetWorldSize(PlateSize);
	// Crema come i numeri degli studi di Astra (VoxRoomDresser): i muri della casa sono scuri.
	Plate->SetTextRenderColor(FColor(255, 221, 158));
	Plate->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Engine/MapTemplates/Materials/BasicAsset03.BasicAsset03"));
	PlaceholderMesh = Cube.Object;
	PlaceholderMaterial = Wood.Object;
	Layout();
}

void AVoxDoor::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Layout();
}

void AVoxDoor::ShowPlate(const FString& Text)
{
	if (Plate && Plate->Text.ToString() != Text)
	{
		Plate->SetText(FText::FromString(Text));
	}
	// Nella casa le porte non hanno l'etichetta (le targhe degli studi sono di Astra): si vede solo il nome, se c'è.
	if (Plate)
	{
		Plate->SetVisibility(!Text.IsEmpty());
	}
}

FString AVoxDoor::GetPlateText() const
{
	return Plate ? Plate->Text.ToString() : FString();
}

void AVoxDoor::Layout()
{
	// Cardine a sinistra guardando la stanza dal corridoio (Y negativa), maniglia a destra: come SM_Porta di Astra.
	const float LeafWidth = OpeningWidth - 2.f * LeafGap;
	const float LeafHeight = OpeningHeight - 1.f;
	if (LeafModel)
	{
		// Il modello di Astra ha l'origine a terra sotto il cardine, sullo spigolo dell'anta verso la stanza.
		Hinge->SetRelativeLocation(FVector(LeafThickness / 2.f, -OpeningWidth / 2.f + LeafGap, 0.f));
		Leaf->SetStaticMesh(LeafModel);
		Leaf->EmptyOverrideMaterials();
		Leaf->SetRelativeLocation(FVector::ZeroVector);
		Leaf->SetRelativeRotation(FRotator(0.f, ModelYaw, 0.f));
		Leaf->SetRelativeScale3D(FVector::OneVector);
	}
	else
	{
		Hinge->SetRelativeLocation(FVector(0.f, -OpeningWidth / 2.f + LeafGap, 0.f));
		Leaf->SetStaticMesh(PlaceholderMesh);
		Leaf->SetMaterial(0, PlaceholderMaterial);
		Leaf->SetRelativeLocation(FVector(0.f, LeafWidth / 2.f, LeafHeight / 2.f + 0.5f));
		Leaf->SetRelativeRotation(FRotator::ZeroRotator);
		Leaf->SetRelativeScale3D(FVector(LeafThickness, LeafWidth, LeafHeight) / 100.f);
	}
	const bool bFrame = bHasLeaf && FrameModel;
	FrameMesh->SetStaticMesh(bFrame ? FrameModel.Get() : nullptr);
	FrameMesh->SetRelativeRotation(FRotator(0.f, ModelYaw, 0.f));
	FrameMesh->SetVisibility(bFrame);
	FrameMesh->SetCollisionEnabled(bFrame ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	Leaf->SetVisibility(bHasLeaf);
	Leaf->SetCollisionEnabled(bHasLeaf ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	// La targhetta sta sopra l'apertura, sulla faccia del muro verso il corridoio, e guarda il corridoio.
	Plate->SetRelativeLocation(FVector(-(WallThickness / 2.f + PlateOut), 0.f, OpeningHeight + PlateSize + 8.f));
	Plate->SetRelativeRotation(FRotator(0.f, 180.f, 0.f));
	Plate->SetText(FText::FromString(Label));
	Plate->SetVisibility(!Label.IsEmpty());
	Angle = GetState() == EVoxDoorState::Open ? OpenAngle : 0.f;
	Hinge->SetRelativeRotation(FRotator(0.f, Angle, 0.f));
}

void AVoxDoor::BeginPlay()
{
	Super::BeginPlay();
	Layout();
}

void AVoxDoor::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AVoxDoor, State);
}

FVector AVoxDoor::GetOpeningCenter() const
{
	return GetActorTransform().TransformPosition(FVector(0.f, 0.f, OpeningHeight / 2.f));
}

bool AVoxDoor::IsOnRoomSide(const FVector& Point) const
{
	return FVector::DotProduct(Point - GetActorLocation(), GetIntoRoom()) > 0.0;
}

void AVoxDoor::SetState(EVoxDoorState NewState)
{
	if (!HasAuthority() || !bHasLeaf || State == NewState)
	{
		return;
	}
	State = NewState;
	OnRep_State();
}

void AVoxDoor::OnRep_State()
{
	// Un colpo vale per la porta com'era: se intanto la si apre, chiude o chiude a chiave, non si risponde più.
	LastKnockTime = -1000.0;
	StartSwing();
	if (UWorld* World = GetWorld())
	{
		if (UVoxVoiceSubsystem* Voice = World->GetSubsystem<UVoxVoiceSubsystem>())
		{
			Voice->OnDoorChanged(this);
		}
	}
}

void AVoxDoor::StartSwing()
{
	SetActorTickEnabled(true);
}

void AVoxDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const float Target = GetState() == EVoxDoorState::Open ? OpenAngle : 0.f;
	Angle = FMath::FInterpConstantTo(Angle, Target, DeltaSeconds, SwingSpeed);
	Hinge->SetRelativeRotation(FRotator(0.f, Angle, 0.f));
	if (FMath::IsNearlyEqual(Angle, Target))
	{
		SetActorTickEnabled(false);
	}
}

EVoxDoorResult AVoxDoor::Use(const APawn* User, bool bKey, bool bSomeoneElseInside)
{
	if (!HasAuthority() || !bHasLeaf || !User)
	{
		return EVoxDoorResult::Nothing;
	}
	const bool bInside = IsOnRoomSide(User->GetActorLocation());
	if (bKey)
	{
		if (!bInside)
		{
			return State == EVoxDoorState::Locked ? EVoxDoorResult::IsLocked : EVoxDoorResult::KeyInside;
		}
		if (State == EVoxDoorState::Locked)
		{
			SetState(EVoxDoorState::Closed);
			return EVoxDoorResult::Unlocked;
		}
		SetState(EVoxDoorState::Locked);
		return EVoxDoorResult::Locked;
	}
	switch (State)
	{
	case EVoxDoorState::Open:
		SetState(EVoxDoorState::Closed);
		return EVoxDoorResult::Closed;
	case EVoxDoorState::Closed:
		if (!bInside && bSomeoneElseInside)
		{
			// Si bussa: chi è dentro apre con E, dalla porta o da dove si trova.
			LastKnockTime = GetWorld()->GetTimeSeconds();
			MulticastKnock();
			return EVoxDoorResult::Knocked;
		}
		SetState(EVoxDoorState::Open);
		return EVoxDoorResult::Opened;
	case EVoxDoorState::Locked:
		if (!bInside && bSomeoneElseInside)
		{
			return EVoxDoorResult::IsLocked;
		}
		SetState(EVoxDoorState::Open);
		return EVoxDoorResult::Opened;
	}
	return EVoxDoorResult::Nothing;
}

bool AVoxDoor::AnswerKnock(FName FromSpace, const FVector& From)
{
	if (!HasAuthority() || !bHasLeaf || State != EVoxDoorState::Closed
		|| GetWorld()->GetTimeSeconds() - LastKnockTime > KnockAnswerSeconds)
	{
		return false;
	}
	if (FromSpace != SpaceB || !IsOnRoomSide(From))
	{
		// Chi ha bussato, o chiunque nel corridoio, non può aprirsi da solo la stanza di un altro.
		return false;
	}
	LastKnockTime = -1000.0;
	SetState(EVoxDoorState::Open);
	return true;
}

void AVoxDoor::MulticastKnock_Implementation()
{
	if (!HasAuthority())
	{
		// Anche chi è dentro deve poter rispondere: l'ora del colpo serve sui PC per il suggerimento.
		LastKnockTime = GetWorld()->GetTimeSeconds();
	}
	if (UVoxVoiceSubsystem* Voice = GetWorld()->GetSubsystem<UVoxVoiceSubsystem>())
	{
		Voice->PlayKnock(this);
	}
}

FString AVoxDoor::ResultMessage(EVoxDoorResult Result)
{
	switch (Result)
	{
	case EVoxDoorResult::Opened:
		return TEXT("Porta aperta");
	case EVoxDoorResult::Closed:
		return TEXT("Porta chiusa");
	case EVoxDoorResult::Locked:
		return TEXT("Porta chiusa a chiave: non si può nemmeno bussare");
	case EVoxDoorResult::Unlocked:
		return TEXT("Porta aperta con la chiave: ora si può bussare");
	case EVoxDoorResult::Knocked:
		return TEXT("Hai bussato: aspetta che ti aprano");
	case EVoxDoorResult::IsLocked:
		return TEXT("È chiusa a chiave: dentro non vogliono visite");
	case EVoxDoorResult::KeyInside:
		return TEXT("La chiave è dentro la stanza");
	case EVoxDoorResult::Nothing:
		break;
	}
	return FString();
}
