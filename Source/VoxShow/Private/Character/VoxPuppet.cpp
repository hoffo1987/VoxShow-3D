#include "Character/VoxPuppet.h"

#include "Animation/AnimationAsset.h"
#include "Character/VoxMouth.h"
#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Sound/SoundBase.h"
#if WITH_EDITOR
#include "Sound/SoundWave.h"
#include "UObject/ObjectSaveContext.h"
#include "VoxShow.h"
#endif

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

#if WITH_EDITOR
void AVoxPuppet::PreSave(FObjectPreSaveContext ObjectSaveContext)
{
	Super::PreSave(ObjectSaveContext);
	if (ObjectSaveContext.IsCooking())
	{
		return;
	}
	Speech = FVoxMouthTrack();
	const USoundWave* Wave = Cast<USoundWave>(Sound);
	if (!Wave)
	{
		return;
	}
	TArray<uint8> PCM;
	uint32 Rate = 0;
	uint16 Channels = 0;
	if (!Wave->GetImportedSoundWaveData(PCM, Rate, Channels) || PCM.IsEmpty())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("Bocca: nessun campione nella voce %s"), *Wave->GetName());
		return;
	}
	// Il PCM originale a 16 bit è disponibile solo nell'editor. Nel livello bastano 100 valori al secondo.
	const int16* Data = reinterpret_cast<const int16*>(PCM.GetData());
	TArray<float> Samples;
	Samples.SetNumUninitialized(PCM.Num() / sizeof(int16));
	for (int32 Index = 0; Index < Samples.Num(); ++Index)
	{
		Samples[Index] = Data[Index] / 32768.f;
	}
	Speech.Build(Samples, Rate, Channels);
}
#endif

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
		Mouth->ListenTo(Voice, Speech);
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
