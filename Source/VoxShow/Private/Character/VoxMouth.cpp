#include "Character/VoxMouth.h"

#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Actor.h"

namespace
{
	// Un volume che nessuno rinnova vale questo tempo, poi è silenzio: una voce in rete che smette non manda zeri.
	constexpr double MouthLevelHold = 0.1;
}

float FVoxMouthFollower::Target(float Level) const
{
	const float Db = 20.f * FMath::LogX(10.f, FMath::Max(Level, 1e-6f));
	return FMath::Clamp((Db - QuietDb) / (LoudDb - QuietDb), 0.f, 1.f);
}

float FVoxMouthFollower::Update(float Level, float DeltaSeconds)
{
	const float Wanted = Target(Level);
	const float Time = Wanted > Opening ? Attack : Release;
	const float Step = Time > 0.f ? 1.f - FMath::Exp(-FMath::Max(DeltaSeconds, 0.f) / Time) : 1.f;
	Opening += (Wanted - Opening) * Step;
	return Opening;
}

TArray<float> FVoxMouthFollower::Envelope(TConstArrayView<float> Samples, int32 SampleRate, float Seconds)
{
	TArray<float> Out;
	const int32 Block = FMath::Max(1, FMath::RoundToInt(SampleRate * Seconds));
	for (int32 Start = 0; Start < Samples.Num(); Start += Block)
	{
		const int32 End = FMath::Min(Samples.Num(), Start + Block);
		double Sum = 0.0;
		for (int32 i = Start; i < End; ++i)
		{
			Sum += double(Samples[i]) * Samples[i];
		}
		Out.Add(float(FMath::Sqrt(Sum / (End - Start))));
	}
	return Out;
}

UVoxMouthComponent::UVoxMouthComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// Dopo l'animazione del corpo: la forma si mette sulla posa di questo fotogramma.
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UVoxMouthComponent::BeginPlay()
{
	Super::BeginPlay();
	if (!Face.IsValid() && GetOwner())
	{
		Face = GetOwner()->FindComponentByClass<USkeletalMeshComponent>();
	}
}

void UVoxMouthComponent::SetFace(USkeletalMeshComponent* InFace)
{
	Face = InFace;
	Apply();
}

void UVoxMouthComponent::SetLevel(float InLevel)
{
	Level = FMath::Max(InLevel, 0.f);
	LevelTime = FPlatformTime::Seconds();
}

void UVoxMouthComponent::ListenTo(UAudioComponent* Audio)
{
	if (Audio)
	{
		Audio->OnAudioSingleEnvelopeValueNative.AddUObject(this, &UVoxMouthComponent::OnEnvelope);
	}
}

void UVoxMouthComponent::OnEnvelope(const UAudioComponent* Audio, const USoundWave* Wave, float Value)
{
	SetLevel(Value);
}

void UVoxMouthComponent::Hold(float InOpening)
{
	Held = InOpening;
	Apply();
}

void UVoxMouthComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	const bool bFresh = LevelTime >= 0.0 && FPlatformTime::Seconds() - LevelTime <= MouthLevelHold;
	Follower.Update(bFresh ? Level : 0.f, DeltaTime);
	Apply();
}

void UVoxMouthComponent::Apply()
{
	if (USkeletalMeshComponent* Mesh = Face.Get())
	{
		Mesh->SetMorphTarget(MorphName, Held >= 0.f ? FMath::Min(Held, 1.f) : Follower.GetOpening());
	}
}
