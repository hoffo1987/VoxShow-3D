#include "Character/VoxLocomotion.h"

#include "Animation/AnimationPoseData.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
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
	Walk.Reset();
	Run.Reset();
	for (const TCHAR* Label : { TEXT("Cammina"), TEXT("Destra"), TEXT("Indietro"), TEXT("Sinistra") })
	{
		if (auto* Sequence = LoadVoxGait(Label)) { Walk.Add(Sequence); }
	}
	for (const TCHAR* Label : { TEXT("Corsa"), TEXT("CorsaDestra"), TEXT("CorsaIndietro"), TEXT("CorsaSinistra") })
	{
		if (auto* Sequence = LoadVoxGait(Label)) { Run.Add(Sequence); }
	}
	Jump = LoadVoxGait(TEXT("Salto"));
	Fall = LoadVoxGait(TEXT("Caduta"));
	Land = LoadVoxGait(TEXT("Atterraggio"));
	if (!HasClips())
	{
		UE_LOG(LogVoxShow, Error, TEXT("personaggio: mancano animazioni di SK_Persona, rigenerare il modello"));
	}
}

struct FVoxLocomotionProxy final : public FAnimInstanceProxy
{
	explicit FVoxLocomotionProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}

	// Il thread di gioco sceglie i campioni. Evaluate legge solo le clip e i pesi già calcolati.
	virtual void PreUpdate(UAnimInstance* InInstance, float DeltaSeconds) override
	{
		FAnimInstanceProxy::PreUpdate(InInstance, DeltaSeconds);
		Count = 0;
		const UVoxLocomotion* Anim = CastChecked<UVoxLocomotion>(InInstance);
		if (!Anim->HasClips()) { return; }
		const ACharacter* Pawn = Cast<ACharacter>(Anim->TryGetPawnOwner());
		const FVector Velocity = Pawn ? Pawn->GetVelocity() : FVector::ZeroVector;
		const float Speed = float(Velocity.Size2D());
		const FVector Local = Pawn ? Pawn->GetActorQuat().UnrotateVector(Velocity) : Velocity;
		const bool bFalling = Pawn && Pawn->GetCharacterMovement()->IsFalling();

		// Conserva la direzione quando ci si arresta. Interpola lungo l'arco breve anche a ±180°.
		if (Speed > 4.f)
		{
			const float Desired = FMath::RadiansToDegrees(FMath::Atan2(float(Local.Y), float(Local.X)));
			Heading = FilteredSpeed < 8.f ? Desired :
				FRotator::NormalizeAxis(Heading + FMath::FindDeltaAngleDegrees(Heading, Desired) *
					(1.f - FMath::Exp(-16.f * DeltaSeconds)));
		}
		FilteredSpeed = FMath::FInterpTo(FilteredSpeed, Speed, DeltaSeconds, 14.f);
		const float Running = FMath::SmoothStep(185.f, 335.f, FilteredSpeed);
		const float Moving = FMath::SmoothStep(5.f, 120.f, FilteredSpeed);
		const float Sector = FRotator::ClampAxis(Heading) / 90.f;
		const int32 From = FMath::FloorToInt(Sector) % 4;
		const int32 To = (From + 1) % 4;
		const float Turn = FMath::Frac(Sector);
		// Cicli completi nelle clip importate e sfasamento in cicli rispetto a Cammina.
		// Allineamento stimato sulla quota alternata di piede e avampiede (avanti, destra, indietro, sinistra).
		static constexpr float WalkCycles[] = {2.f, 2.f, 3.f, 2.f};
		static constexpr float WalkOffset[] = {0.f, .521f, .720f, .832f};
		static constexpr float RunOffset[] = {.060f, .529f, .674f, .196f};
		constexpr float RunCycles = 3.f;
		auto PeriodFor = [&](int32 Direction)
		{
			return FMath::Lerp(Anim->Walk[Direction]->GetPlayLength() / WalkCycles[Direction],
				Anim->Run[Direction]->GetPlayLength() / RunCycles, Running);
		};
		const float Period = FMath::Lerp(PeriodFor(From), PeriodFor(To), Turn);
		const float Cadence = FMath::Clamp(FilteredSpeed / FMath::Lerp(155.f, 350.f, Running), .35f, 1.3f);
		// Sei è il minimo comune multiplo delle durate in cicli.
		Stride = FMath::Fmod(Stride + DeltaSeconds * Moving * Cadence / FMath::Max(.01f, Period), 6.f);
		IdleTime = FMath::Fmod(IdleTime + DeltaSeconds, FMath::Max(.01f, Anim->Idle->GetPlayLength()));

		// Il movimento verticale resta quello della capsula. L'animazione assorbe il contatto col suolo.
		if (bFalling != bWasFalling)
		{
			if (!bFalling) { LastFallTime = AirTime; }
			AirTime = 0.f;
			bWasFalling = bFalling;
		}
		AirTime += DeltaSeconds;
		// Raccorda la caduta al piegamento delle gambe. Dopo un gradino basso evita l'accosciata completa.
		const float Contact = bFalling ? 0.f : FMath::SmoothStep(0.f, .14f, LastFallTime) *
			(1.f - FMath::SmoothStep(.11f, FMath::Lerp(.60f, .34f, Moving), AirTime));
		const float Landing = Contact * FMath::SmoothStep(0.f, .075f, AirTime);
		const float Air = bFalling ? FMath::SmoothStep(0.f, .09f, AirTime) : 0.f;
		const float Ground = 1.f - Air - Contact;
		Add(Anim->Idle, IdleTime, Ground * (1.f - Moving));
		auto Gait = [&](int32 Direction, float Amount)
		{
			const auto* Walking = Anim->Walk[Direction].Get();
			const auto* Jogging = Anim->Run[Direction].Get();
			const float WalkPhase = FMath::Frac((Stride + WalkOffset[Direction]) / WalkCycles[Direction]);
			const float RunPhase = FMath::Frac((Stride + RunOffset[Direction]) / RunCycles);
			Add(Walking, WalkPhase * Walking->GetPlayLength(), Amount * (1.f - Running));
			Add(Jogging, RunPhase * Jogging->GetPlayLength(), Amount * Running);
		};
		Gait(From, Ground * Moving * (1.f - Turn));
		Gait(To, Ground * Moving * Turn);
		if (Air > 0.f)
		{
			const float Rising = FMath::SmoothStep(-70.f, 120.f, float(Velocity.Z));
			Add(Anim->Jump, FMath::Min(AirTime, Anim->Jump->GetPlayLength()), Air * Rising);
			Add(Anim->Fall, FMath::Fmod(AirTime, FMath::Max(.01f, Anim->Fall->GetPlayLength())), Air * (1.f - Rising));
		}
		Add(Anim->Fall, FMath::Fmod(LastFallTime + AirTime, FMath::Max(.01f, Anim->Fall->GetPlayLength())), Contact - Landing);
		Add(Anim->Land, FMath::Min(AirTime, Anim->Land->GetPlayLength()), Landing);
	}

	virtual bool Evaluate(FPoseContext& Output) override
	{
		if (Count == 0)
		{
			Output.ResetToRefPose();
			return true;
		}
		FAnimationPoseData Pose(Output);
		Samples[0].Clip->GetAnimationPose(Pose, FAnimExtractContext(Samples[0].Time));
		float Total = Samples[0].Weight;
		if (Count > 1)
		{
			FPoseContext Other(Output);
			FAnimationPoseData OtherPose(Other);
			for (int32 Index = 1; Index < Count; ++Index)
			{
				const FSample& Sample = Samples[Index];
				Sample.Clip->GetAnimationPose(OtherPose, FAnimExtractContext(Sample.Time));
				FAnimationRuntime::BlendTwoPosesTogetherInPlace(Pose, OtherPose, Total / (Total + Sample.Weight));
				Total += Sample.Weight;
			}
		}
		return true;
	}

private:
	struct FSample
	{
		const UAnimSequence* Clip;
		float Time;
		float Weight;
	};
	void Add(const UAnimSequence* Clip, float Time, float Weight)
	{
		if (Weight > .0001f)
		{
			check(Count < UE_ARRAY_COUNT(Samples));
			Samples[Count++] = {Clip, Time, Weight};
		}
	}
	FSample Samples[7] = {};
	int32 Count = 0;
	float Heading = 0.f;
	float FilteredSpeed = 0.f;
	float Stride = 0.f;
	float IdleTime = 0.f;
	float AirTime = 1.f;
	float LastFallTime = 0.f;
	bool bWasFalling = false;
};

FAnimInstanceProxy* UVoxLocomotion::CreateAnimInstanceProxy()
{
	return new FVoxLocomotionProxy(this);
}

void UVoxLocomotion::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete InProxy;
}
