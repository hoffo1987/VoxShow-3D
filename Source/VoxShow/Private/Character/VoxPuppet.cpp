#include "Character/VoxPuppet.h"

#include "Animation/AnimationAsset.h"
#include "Character/VoxMouth.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Sound/SoundBase.h"

AVoxPuppet::AVoxPuppet()
{
	Body = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Corpo"));
	RootComponent = Body;
	// Si anima anche fuori dallo sguardo: nelle prove nessuno lo guarda.
	Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Voice = CreateDefaultSubobject<UAudioComponent>(TEXT("Voce"));
	Voice->SetupAttachment(Body);
	Voice->bAutoActivate = false;
	Mouth = CreateDefaultSubobject<UVoxMouthComponent>(TEXT("Bocca"));
}

void AVoxPuppet::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Body->SetSkeletalMesh(Model);
}

void AVoxPuppet::BeginPlay()
{
	Super::BeginPlay();
	Body->SetSkeletalMesh(Model);
	Mouth->SetFace(Body);
	if (Animation)
	{
		Body->PlayAnimation(Animation, true);
	}
	if (Sound)
	{
		Voice->SetSound(Sound);
		Mouth->ListenTo(Voice);
		Voice->Play();
	}
}

void AVoxPuppet::FreezeAt(float Seconds)
{
	if (Animation)
	{
		Body->PlayAnimation(Animation, false);
		Body->SetPosition(Seconds, false);
		Body->Stop();
	}
}
