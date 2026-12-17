#include "Game/VoxCharacter.h"

#include "Camera/CameraComponent.h"
#include "World/VoxHouseLighting.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Character/VoxBodyMesh.h"
#include "Character/VoxGrabComponent.h"
#include "Character/VoxLocomotion.h"
#include "Character/VoxMouth.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Interfaces/VoiceInterface.h"
#include "Net/VoiceConfig.h"
#include "OnlineSubsystem.h"
#include "OnlineSubsystemUtils.h"
#include "VoxShow.h"

namespace
{
	constexpr float CapsuleRadius = 34.f;
	constexpr float CapsuleHalfHeight = 88.f;
	constexpr float EyeHeight = 160.f;
	constexpr float NameHeight = 198.f;
	constexpr float NameSize = 13.f;
	constexpr float WalkSpeed = 350.f;
}

AVoxCharacter::AVoxCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UVoxBodyMesh>(ACharacter::MeshComponentName))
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

	// In Unreal il fronte di SK_Persona è +Y. Il giocatore guarda +X.
	// La capsula in cammino rimane sollevata dal pavimento di circa due centimetri.
	const float Gap = .5f * (UCharacterMovementComponent::MIN_FLOOR_DIST + UCharacterMovementComponent::MAX_FLOOR_DIST);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0, 0, Floor - Gap), FRotator(0, -90, 0));
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetOwnerNoSee(true);
	GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
	Mouth = CreateDefaultSubobject<UVoxMouthComponent>(TEXT("Bocca"));
	CreateDefaultSubobject<UVoxGrabComponent>(TEXT("Presa"));

	NameTag = CreateDefaultSubobject<UTextRenderComponent>(TEXT("NameTag"));
	NameTag->SetupAttachment(GetCapsuleComponent());
	NameTag->SetRelativeLocation(FVector(0.f, 0.f, Floor + NameHeight));
	NameTag->SetHorizontalAlignment(EHTA_Center);
	NameTag->SetVerticalAlignment(EVRTA_TextCenter);
	NameTag->SetWorldSize(NameSize);
	NameTag->SetOwnerNoSee(true);
	NameTag->SetUsingAbsoluteRotation(true);
	NameTag->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	NameTag->SetText(FText::GetEmpty());

	// Il testo bianco da solo sparisce davanti ai muri chiari del foyer.
	NamePlate = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("NamePlate"));
	NamePlate->SetupAttachment(NameTag);
	NamePlate->SetRelativeLocation(FVector(-.75, 0, 0));
	NamePlate->SetCastShadow(false);
	NamePlate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	NamePlate->SetOwnerNoSee(true);
	NamePlate->SetVisibility(false);
}

void AVoxCharacter::BeginPlay()
{
	Super::BeginPlay();
	if (GetNetMode() == NM_DedicatedServer)
	{
		Mouth->SetComponentTickEnabled(false);
		return;
	}

	if (const auto* Lighting = GetWorld()->GetSubsystem<UVoxHouseLighting>())
	{
		Lighting->SetCamera(*Camera);
	}
	bReportRemote = FParse::Param(FCommandLine::Get(), TEXT("VoxLan"));
	if (IOnlineSubsystem* System = Online::GetSubsystem(GetWorld()))
	{
		RemoteVoice = System->GetVoiceInterface();
	}
	NamePlate->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
	if (UMaterialInterface* Background = LoadObject<UMaterialInterface>(nullptr,
		TEXT("/Game/VoxShow/Materiali/MI_Schermo.MI_Schermo"), nullptr, LOAD_NoWarn | LOAD_Quiet))
	{
		NamePlate->SetMaterial(0, Background);
	}
	SetNameLabel(NameTag->Text);

	// Il generatore può avviare l'editor prima che esista il modello. Lo carichiamo solo in partita.
	USkeletalMesh* Persona = LoadObject<USkeletalMesh>(nullptr,
		TEXT("/Game/VoxShow/Modelli/Personaggi/SK_Persona.SK_Persona"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (Persona)
	{
		GetMesh()->SetSkeletalMesh(Persona);
		GetMesh()->SetAnimInstanceClass(UVoxLocomotion::StaticClass());
		Mouth->SetFace(GetMesh());
	}
	else
	{
		// Le forme del motore sono incluse nel pacchetto anche senza gli asset di Blender.
		// Solo la capsula deve bloccare il movimento e determinare gli urti.
		auto AddShape = [this](UStaticMesh* Shape, FVector Location, FVector Size)
		{
			auto* Part = NewObject<UStaticMeshComponent>(this, NAME_None, RF_Transient);
			Part->SetupAttachment(GetCapsuleComponent());
			Part->SetStaticMesh(Shape);
			Part->SetRelativeLocation(Location);
			Part->SetRelativeScale3D(Size / 100.);
			Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Part->SetCanEverAffectNavigation(false);
			Part->SetOwnerNoSee(true);
			Part->RegisterComponent();
		};
		AddShape(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")),
			FVector(0,0,85.-CapsuleHalfHeight), FVector(60,60,170));
		AddShape(NamePlate->GetStaticMesh(), FVector(30,0,BaseEyeHeight), FVector(20,36,10));
		Mouth->SetComponentTickEnabled(false);
		UE_LOG(LogVoxShow, Warning, TEXT("personaggio: manca SK_Persona, uso il segnaposto. Generare con Tools/modelli.ps1"));
	}
	RefreshName();
	if (auto* Lighting = GetWorld()->GetSubsystem<UVoxHouseLighting>())
	{
		Lighting->RegisterBody(*GetMesh());
	}
}

void AVoxCharacter::UnPossessed()
{
	if (HasAuthority())
	{
		if (auto* Grab = FindComponentByClass<UVoxGrabComponent>()) { Grab->ReleaseOnServer(); }
	}
	Super::UnPossessed();
}

void AVoxCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (auto* Lighting = GetWorld()->GetSubsystem<UVoxHouseLighting>())
	{
		Lighting->UnregisterBody(*GetMesh());
	}
	Super::EndPlay(EndPlayReason);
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

	UpdateRemoteVoice();

	// La targhetta guarda sempre chi gioca su questo PC.
	const APlayerController* Local = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	if (Local && Local->PlayerCameraManager && !IsLocallyControlled())
	{
		const FVector ToCamera = Local->PlayerCameraManager->GetCameraLocation() - NameTag->GetComponentLocation();
		NameTag->SetWorldRotation(FRotator(0.f, ToCamera.Rotation().Yaw, 0.f));

		// In Tools/rete.ps1 si verifica la presenza del modello anche senza scheda video.
		if (bReportRemote && Local->GetPawn() && Local->GetPawn() != this && Local->PlayerState
			&& GetPlayerState() && Local->PlayerState != GetPlayerState() && !ShownName.IsEmpty())
		{
			const UVoxLocomotion* Anim = Cast<UVoxLocomotion>(GetMesh()->GetAnimInstance());
			if (Anim && GetMesh()->GetSkeletalMeshAsset() && !NameTag->Text.IsEmpty())
			{
				UE_LOG(LogVoxShow, Display, TEXT("personaggio: remoto %s, nome presente, animazioni direzionali, corpo proprio nascosto=%d"),
					*GetMesh()->GetSkeletalMeshAsset()->GetName(), int32(GetMesh()->bOwnerNoSee && NameTag->bOwnerNoSee));
				bReportRemote = false;
			}
		}
	}
}

void AVoxCharacter::RefreshName()
{
	const FString Name = GetPlayerState() ? GetPlayerState()->GetPlayerName() : FString();
	if (Name != ShownName)
	{
		ShownName = Name;
		SetNameLabel(FText::FromString(Name));
	}
}

void AVoxCharacter::SetNameLabel(const FText& Label)
{
	NameTag->SetText(Label);
	NamePlate->SetVisibility(!Label.IsEmpty());
	NameTag->SetWorldSize(NameSize);
	const double Width = NameTag->GetTextLocalSize().Y;
	if (Width > 65.)
	{
		NameTag->SetWorldSize(NameSize * 65. / Width);
	}
	NamePlate->SetRelativeScale3D(FVector(.003, (FMath::Min(Width, 65.) + 9.) / 100., .18));
}

TOptional<float> FVoxRemoteLipSync::Poll(double Now, float BufferSeconds, float Level)
{
	Level = FMath::IsFinite(Level) ? FMath::Clamp(Level, 0.f, 1.f) : 0.f;
	if (Level != Previous)
	{
		Queue.Add(FSample{ Now + FMath::Max(0.f, BufferSeconds), Level });
		Previous = Level;
	}
	int32 Count = 0;
	while (Count < Queue.Num() && Queue[Count].Due <= Now)
	{
		++Count;
	}
	if (!Count)
	{
		return {};
	}
	// Al rientro da una pausa scarta il ritardo accumulato, anche se l'ultimo pacchetto era sonoro.
	const FSample Last = Queue[Count - 1];
	Queue.RemoveAt(0, Count, EAllowShrinking::No);
	return Now - Last.Due <= .1 ? Last.Level : 0.f;
}

void AVoxCharacter::UpdateRemoteVoice()
{
	const APlayerState* State = GetPlayerState();
	const FUniqueNetIdRepl Id = State && !IsLocallyControlled() ? State->GetUniqueId() : FUniqueNetIdRepl();
	if (Speaker != Id)
	{
		Speaker = Id;
		Lips = FVoxRemoteLipSync();
		Mouth->SetLevel(0.f);
	}
	if (!Id.IsValid())
	{
		return;
	}
	if (IOnlineVoicePtr Voice = RemoteVoice.Pin())
	{
		// Valore trasmesso dal microfono nello stesso pacchetto della voce, prima del mixer locale.
		const float Level = Voice->GetAmplitudeOfRemoteTalker(*Id);
		if (const TOptional<float> Ready = Lips.Poll(FPlatformTime::Seconds(), UVOIPStatics::GetBufferingDelay(), Level))
		{
			Mouth->SetLevel(Ready.GetValue());
		}
	}
}
