#include "Game/VoxCharacter.h"

#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	// Misure del segnaposto, in centimetri: una persona di 170 cm, gli occhi a 160 da terra. Le forme di base di
	// Unreal sono cubi e cilindri da 100 cm con l'origine al centro.
	constexpr float CapsuleRadius = 34.f;
	constexpr float CapsuleHalfHeight = 88.f;
	constexpr float BodyDiameter = 60.f;
	constexpr float BodyHeight = 170.f;
	constexpr float EyeHeight = 160.f;
	constexpr float VisorSize = 20.f;
	constexpr float NameHeight = 190.f;
	constexpr float NameSize = 18.f;
	constexpr float WalkSpeed = 350.f;
	constexpr float BasicShapeSize = 100.f;
}

AVoxCharacter::AVoxCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	bUseControllerRotationYaw = true;
	GetCapsuleComponent()->InitCapsuleSize(CapsuleRadius, CapsuleHalfHeight);
	GetCharacterMovement()->bOrientRotationToMovement = false;
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;

	// Dal piede del capsule (a -CapsuleHalfHeight) in su.
	const float Floor = -CapsuleHalfHeight;
	BaseEyeHeight = Floor + EyeHeight;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0.f, 0.f, BaseEyeHeight));
	Camera->bUsePawnControlRotation = true;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));

	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(GetCapsuleComponent());
	Body->SetStaticMesh(Cylinder.Object);
	Body->SetRelativeScale3D(FVector(BodyDiameter, BodyDiameter, BodyHeight) / BasicShapeSize);
	Body->SetRelativeLocation(FVector(0.f, 0.f, Floor + BodyHeight / 2.f));
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetOwnerNoSee(true);

	Visor = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Visor"));
	Visor->SetupAttachment(GetCapsuleComponent());
	Visor->SetStaticMesh(Cube.Object);
	Visor->SetRelativeScale3D(FVector(VisorSize, BodyDiameter * 0.6f, VisorSize / 2.f) / BasicShapeSize);
	Visor->SetRelativeLocation(FVector(BodyDiameter / 2.f, 0.f, BaseEyeHeight));
	Visor->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Visor->SetOwnerNoSee(true);

	NameTag = CreateDefaultSubobject<UTextRenderComponent>(TEXT("NameTag"));
	NameTag->SetupAttachment(GetCapsuleComponent());
	NameTag->SetRelativeLocation(FVector(0.f, 0.f, Floor + NameHeight));
	NameTag->SetHorizontalAlignment(EHTA_Center);
	NameTag->SetVerticalAlignment(EVRTA_TextCenter);
	NameTag->SetWorldSize(NameSize);
	NameTag->SetOwnerNoSee(true);
	NameTag->SetUsingAbsoluteRotation(true);
	NameTag->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void AVoxCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	RefreshName();
}

void AVoxCharacter::OnRep_PlayerState()
{
	Super::OnRep_PlayerState();
	RefreshName();
}

void AVoxCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}
	// Il nome può arrivare dopo il personaggio, e cambia se cambia su Steam.
	RefreshName();

	// La targhetta guarda sempre chi gioca su questo PC.
	const APlayerController* Local = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	if (Local && Local->PlayerCameraManager)
	{
		const FVector ToCamera = Local->PlayerCameraManager->GetCameraLocation() - NameTag->GetComponentLocation();
		NameTag->SetWorldRotation(FRotator(0.f, ToCamera.Rotation().Yaw, 0.f));
	}
}

void AVoxCharacter::RefreshName()
{
	const FString Name = GetPlayerState() ? GetPlayerState()->GetPlayerName() : FString();
	if (Name != ShownName)
	{
		ShownName = Name;
		NameTag->SetText(FText::FromString(Name));
	}
}
