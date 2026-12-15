#include "Character/VoxLocomotion.h"

#include "Animation/AnimationPoseData.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "GameFramework/Pawn.h"
#include "VoxShow.h"

namespace
{
	UAnimSequence* LoadVoxGait(const TCHAR* Label)
	{
		const FString Path = FString::Printf(
			TEXT("/Game/VoxShow/Modelli/Personaggi/Animazioni/SK_Persona/SK_Persona_%s.SK_Persona_%s"), Label, Label);
		return LoadObject<UAnimSequence>(nullptr, *Path);
	}
}

void UVoxLocomotion::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();
	Idle = LoadVoxGait(TEXT("Fermo"));
	Walk = LoadVoxGait(TEXT("Cammina"));
	Run = LoadVoxGait(TEXT("Corsa"));
	if (!HasClips())
	{
		UE_LOG(LogVoxShow, Error, TEXT("personaggio: mancano animazioni di SK_Persona, rigenerare il modello"));
	}
}

struct FVoxLocomotionProxy final : public FAnimInstanceProxy
{
	explicit FVoxLocomotionProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}

	// Solo qui, sul thread di gioco, leggiamo il giocatore e scegliamo le due pose da fondere.
	virtual void PreUpdate(UAnimInstance* InInstance, float DeltaSeconds) override
	{
		FAnimInstanceProxy::PreUpdate(InInstance, DeltaSeconds);
		const UVoxLocomotion* Anim = CastChecked<UVoxLocomotion>(InInstance);
		if (!Anim->HasClips())
		{
			First = Second = nullptr;
			return;
		}
		const APawn* Pawn = Anim->TryGetPawnOwner();
		const FVector Velocity = Pawn ? Pawn->GetVelocity() : FVector::ZeroVector;
		const float Speed = float(Velocity.Size2D());
		const float Direction = Pawn && (Velocity | Pawn->GetActorForwardVector()) < -0.5 * Speed ? -1.f : 1.f;
		// 350 cm/s a WASD pieno. Ignora la velocità verticale e le piccole correzioni di rete a riposo.
		FilteredSpeed = FMath::FInterpTo(FilteredSpeed, Speed, DeltaSeconds, 14.f);
		const float Running = FMath::SmoothStep(185.f, 335.f, FilteredSpeed);
		const float Moving = FMath::SmoothStep(5.f, 120.f, FilteredSpeed);
		const float Cycle = FMath::Lerp(Anim->Walk->GetPlayLength(), Anim->Run->GetPlayLength(), Running);
		const float Cadence = FMath::Clamp(FilteredSpeed / FMath::Lerp(155.f, 350.f, Running), .5f, 1.3f);
		// Camminata e corsa condividono la fase anche quando cambia la durata del ciclo.
		Stride += DeltaSeconds * Direction * Moving * Cadence / FMath::Max(.01f, Cycle);
		Stride -= FMath::FloorToFloat(Stride);
		IdleTime = FMath::Fmod(IdleTime + DeltaSeconds, FMath::Max(.01f, Anim->Idle->GetPlayLength()));

		First = Running > 0.f ? Anim->Run.Get() : Anim->Idle.Get();
		FirstTime = Running > 0.f ? Stride * First->GetPlayLength() : IdleTime;
		Second = Anim->Walk.Get();
		SecondTime = Stride * Second->GetPlayLength();
		Weight = Running > 0.f ? Running : 1.f - Moving;
	}

	virtual bool Evaluate(FPoseContext& Output) override
	{
		if (!First)
		{
			Output.ResetToRefPose();
			return true;
		}
		FAnimationPoseData Pose(Output);
		if (Weight < .001f)
		{
			Second->GetAnimationPose(Pose, FAnimExtractContext(SecondTime));
			return true;
		}
		First->GetAnimationPose(Pose, FAnimExtractContext(FirstTime));
		if (Weight < .999f)
		{
			FPoseContext Other(Output);
			FAnimationPoseData OtherPose(Other);
			Second->GetAnimationPose(OtherPose, FAnimExtractContext(SecondTime));
			FAnimationRuntime::BlendTwoPosesTogetherInPlace(Pose, OtherPose, Weight);
		}
		return true;
	}

private:
	const UAnimSequence* First = nullptr;
	const UAnimSequence* Second = nullptr;
	float FirstTime = 0.f;
	float SecondTime = 0.f;
	float Weight = 0.f;
	float IdleTime = 0.f;
	float FilteredSpeed = 0.f;
	float Stride = 0.f;
};

FAnimInstanceProxy* UVoxLocomotion::CreateAnimInstanceProxy()
{
	return new FVoxLocomotionProxy(this);
}

void UVoxLocomotion::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete InProxy;
}
