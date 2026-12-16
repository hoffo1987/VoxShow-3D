#include "Character/VoxLocomotion.h"

#include "Animation/AnimationPoseData.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "TwoBoneIK.h"
#include "VoxShoe.h"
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
		StepSeconds = DeltaSeconds;
		Motion = Local.GetSafeNormal2D();
		bWalking = Pawn && Pawn->GetCharacterMovement()->IsMovingOnGround();

		// Conserva la direzione quando ci si arresta. Interpola lungo l'arco breve anche a ±180°.
		Reversal = FMath::Max(0.f, Reversal - DeltaSeconds);
		if (Speed > 4.f)
		{
			const float Desired = FMath::RadiansToDegrees(FMath::Atan2(float(Local.Y), float(Local.X)));
			const float Angle = FMath::FindDeltaAngleDegrees(Heading, Desired);
			// In un'inversione il giocatore non fa un passo laterale. Raccorda direttamente
			// le due pose, così il bacino non gira prima a destra e poi a sinistra.
			if (FilteredSpeed >= 8.f && FMath::Abs(Angle) > 135.f) { Reversal = .24f; }
			Heading = FilteredSpeed < 8.f || FMath::Abs(Angle) > 135.f ? Desired :
				FRotator::NormalizeAxis(Heading + Angle * (1.f - FMath::Exp(-16.f * DeltaSeconds)));
		}
		FilteredSpeed = FMath::FInterpTo(FilteredSpeed, Speed, DeltaSeconds, 14.f);
		const float Running = FMath::SmoothStep(185.f, 335.f, FilteredSpeed);
		const float Moving = FMath::SmoothStep(5.f, 120.f, FilteredSpeed);
		// Nelle diagonali ruota le gambe verso il moto. Così la miscela fra
		// avanti o indietro e laterale non incrocia le scarpe a metà passo.
		const float Bias = 29.f * FMath::Sin(FMath::DegreesToRadians(2.f * Heading));
		BodyYaw += ((bWalking ? Bias * Moving : 0.f) - BodyYaw) * (1.f - FMath::Exp(-16.f * DeltaSeconds));
		const float Sector = FRotator::ClampAxis(Heading - Bias) / 90.f;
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
		// In appoggio la suola delle clip avanza all'indietro a circa 260 e 480 cm/s.
		// Al passo riduciamo anche l'ampiezza, per non rallentare troppo il gesto delle braccia.
		MoveWeight = Moving;
		RunWeight = Running;
		const float Cadence = FMath::Clamp(FilteredSpeed / FMath::Lerp(204.f, 410.f, Running), .35f, 1.3f);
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
		bTakeoff = bFalling && AirTime <= DeltaSeconds;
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
		AdjustPose(Output.Pose);
		return true;
	}

private:
	struct FSupport
	{
		FVoxShoe Shoe;
		FVector LastRaw = FVector::ZeroVector;
		FVector LastHeel = FVector::ZeroVector, LastToe = FVector::ZeroVector;
		FVector Correction = FVector::ZeroVector;
		double Lock = 0.;
	};
	FSupport Support[2];
	TArray<FTransform> History;
	FVector Motion = FVector::ZeroVector;
	FTransform LastWorld = FTransform::Identity;
	float MoveWeight = 0.f, RunWeight = 0.f, StepSeconds = 0.f;
	double Pivot = 0., TurnAmount = 0., Breath = 0.;
	float BodyYaw = 0.f, Reversal = 0.f;
	bool bWalking = false, bTakeoff = false;

	void AdjustPose(FCompactPose& Pose)
	{
		const FTransform& World = GetComponentTransform();
		const double Dt = StepSeconds;
		if (Dt <= 0.) { return; }
		const double Yaw = FRotator::NormalizeAxis(World.Rotator().Yaw - LastWorld.Rotator().Yaw);
		const bool bReset = History.Num() != Pose.GetNumBones() || Dt > .1 ||
			FVector::DistSquared(World.GetLocation(), LastWorld.GetLocation()) > 80.*80. || FMath::Abs(Yaw) > 65.;
		LastWorld = World;
		// Smorza gli stacchi fra clip, soprattutto inversione e salto. Salva solo il moto
		// originale filtrato, senza retroazione delle correzioni della posa precedente.
		if (bReset) { History.SetNum(Pose.GetNumBones()); }
		const double Keep = FMath::Exp(-Dt * (bWalking ? 28. - 18. * FMath::SmoothStep(0.f, .24f, Reversal) : 24.));
		for (const auto I : Pose.ForEachBoneIndex())
		{
			FTransform& Last = History[I.GetInt()];
			if (!bReset) { Pose[I].BlendWith(Last, Keep); }
			Last = Pose[I];
		}
		if (bReset)
		{
			Pivot = TurnAmount = 0.;
			for (auto& Foot : Support) { Foot = FSupport(); }
			return;
		}
		const FBoneContainer& Bones = Pose.GetBoneContainer();
		auto Index = [&Bones](FName Name)
		{
			return Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Bones.GetReferenceSkeleton().FindBoneIndex(Name)));
		};
		const auto Pelvis = Index(TEXT("pelvis"));
		if (Pelvis.GetInt() == INDEX_NONE) { return; }
		const double Stationary = bWalking ? 1. - MoveWeight : 0.;
		const double Intensity = Stationary * FMath::SmoothStep(12., 105., FMath::Abs(Yaw)/Dt);
		TurnAmount += (Intensity - TurnAmount) * (1. - FMath::Exp(-Dt * 18.));
		Pivot = FMath::Fmod(Pivot + FMath::Abs(Yaw) * Stationary * UE_DOUBLE_PI / 48., 2.*UE_DOUBLE_PI);
		const double Shift = TurnAmount * FMath::Sin(Pivot);
		const double Rest = Stationary * (1. - TurnAmount);
		Breath = FMath::Fmod(Breath + Dt * 1.62, 2.*UE_DOUBLE_PI);
		const double Inhale = Rest * FMath::Sin(Breath);
		const double Lead = TurnAmount * FMath::Clamp(Yaw / Dt / 180., -1., 1.);
		// Il peso passa alla gamba opposta. Lo sguardo e le spalle precedono il bacino.
		const FTransform& Root = Pose[Pose.GetParentBoneIndex(Pelvis)];
		const FQuat TurnHip(FVector::UpVector, FMath::DegreesToRadians(BodyYaw));
		const FQuat PelvisRotation = (Pose[Pelvis] * Root).GetRotation();
		Pose[Pelvis].SetRotation(Root.GetRotation().Inverse() * TurnHip * PelvisRotation);
		Pose[Pelvis].AddToTranslation(Root.InverseTransformVectorNoScale(
			FVector(-2.2 * Shift, 0., .35 * MoveWeight - 1.45 * TurnAmount)));
		const auto Spine = Index(TEXT("spine_01"));
		if (Spine.GetInt() != INDEX_NONE)
		{
			// Conserva il busto rivolto verso il giocatore, seguendo il bacino solo per un terzo.
			const FQuat Counter(FVector::UpVector, FMath::DegreesToRadians(-.67 * BodyYaw));
			Pose[Spine].SetRotation(PelvisRotation.Inverse() * Counter * PelvisRotation * Pose[Spine].GetRotation());
		}
		auto Twist = [&](FName Name, const FVector& Axis, double Degrees)
		{
			const auto I = Index(Name);
			if (I.GetInt() != INDEX_NONE)
			{
				Pose[I].SetRotation((Pose[I].GetRotation() * FQuat(Axis, FMath::DegreesToRadians(Degrees))).GetNormalized());
			}
		};
		Twist(TEXT("spine_03"), FVector::ForwardVector, .8 * Inhale);
		Twist(TEXT("spine_05"), FVector::RightVector, 5. * Lead);
		Twist(TEXT("neck_01"), FVector::RightVector, 8. * Lead + .55 * Rest * FMath::Sin(.5 + Breath));
		Twist(TEXT("head"), FVector::ForwardVector, -.45 * Inhale);
		Twist(TEXT("clavicle_l"), FVector::ForwardVector, .8 * Inhale);
		Twist(TEXT("clavicle_r"), FVector::ForwardVector, .8 * Inhale);
		// In corsa la mano accompagna l'avambraccio senza distendere le dita a ventaglio.
		// La flessione attorno a X cambia verso nel passaggio da Blender a Unreal.
		const double Grip = 2. * MoveWeight + 9. * RunWeight + 1.2 * (Rest + Inhale);
		static const FName Knuckles[] = {
			TEXT("index_01_l"), TEXT("middle_01_l"), TEXT("ring_01_l"), TEXT("pinky_01_l"),
			TEXT("index_01_r"), TEXT("middle_01_r"), TEXT("ring_01_r"), TEXT("pinky_01_r"),
			TEXT("index_02_l"), TEXT("middle_02_l"), TEXT("ring_02_l"), TEXT("pinky_02_l"),
			TEXT("index_02_r"), TEXT("middle_02_r"), TEXT("ring_02_r"), TEXT("pinky_02_r")
		};
		for (int32 I = 0; I < int32(UE_ARRAY_COUNT(Knuckles)); ++I)
		{
			Twist(Knuckles[I], FVector::ForwardVector, -Grip * (.68 + .12 * (I % 4)));
		}
		Twist(TEXT("hand_l"), FVector::ForwardVector, -.22 * Grip);
		Twist(TEXT("hand_r"), FVector::ForwardVector, -.22 * Grip);
		// Sul primo fotogramma del salto le suole devono ancora spingere sul pavimento.
		if (!bWalking && !bTakeoff)
		{
			for (auto& Foot : Support) { Foot.Lock = 0.; Foot.Correction = FVector::ZeroVector; }
			return;
		}
		const FTransform Hips = Pose[Pelvis] * Pose[Pose.GetParentBoneIndex(Pelvis)];
		const FVector Travel(-Motion.Y, Motion.X, 0.);
		for (int32 Side : {0, 1})
		{
			const auto Thigh = Index(Side ? TEXT("thigh_r") : TEXT("thigh_l"));
			const auto Calf = Index(Side ? TEXT("calf_r") : TEXT("calf_l"));
			const auto Foot = Index(Side ? TEXT("foot_r") : TEXT("foot_l"));
			const auto Ball = Index(Side ? TEXT("ball_r") : TEXT("ball_l"));
			if (Ball.GetInt() == INDEX_NONE || Foot.GetInt() == INDEX_NONE ||
				Thigh.GetInt() == INDEX_NONE || Calf.GetInt() == INDEX_NONE) { continue; }
			FSupport& Leg = Support[Side];
			const auto Ref = [&](FCompactPoseBoneIndex I) { return Bones.GetRefPoseTransform(I); };
			const FTransform RestAnkle = Ref(Foot) * Ref(Calf) * Ref(Thigh) * Ref(Pelvis) * Ref(Pose.GetParentBoneIndex(Pelvis));
			Leg.Shoe.Bind(RestAnkle, Ref(Ball) * RestAnkle);
			FTransform Hip = Pose[Thigh] * Hips;
			FTransform Knee = Pose[Calf] * Hip;
			FTransform Ankle = Pose[Foot] * Knee;
			const FVector Raw = Ankle.GetLocation();
			const auto Points = Leg.Shoe.Sample(Ankle, Pose[Ball] * Ankle);
			const double Low = Points.Height();
			const FVector Delta = (Raw - Leg.LastRaw) / Dt;
			const double Forward = FVector::DotProduct(Delta, Travel);
			Leg.LastRaw = Raw;
			// In volo la scarpa deve scavalcare il piano anche quando due clip
			// diagonali mescolate la schiacciano. Nella girata si solleva un piede alla volta.
			// Anche una gamba che rientra velocemente nella posa di riposo deve staccarsi.
			const double Swing = FMath::Max(MoveWeight * FMath::SmoothStep(-75., 110., Forward),
				Stationary * (1. - TurnAmount) * FMath::SmoothStep(85., 255., Delta.Size2D()));
			const double Lift = FMath::Max(0., Side ? -Shift : Shift);
			FVector Goal = Raw;
			Goal -= Travel * (FVector::DotProduct(Raw, Travel) * MoveWeight * FMath::Lerp(.21, .145, double(RunWeight)));
			// Lascia spazio alla scarpa in volo quando cambia la diagonale.
			const double Outside = Side ? -1. : 1.;
			Goal.X += Outside * FMath::Max(0., 5.5 - Outside * Goal.X) * Swing;
			Goal.Z += FMath::Max(0., .24 + 3.9 * Swing + 6. * Lift - Low);
			const double Contact = (1. - FMath::SmoothStep(.85, 3.5, Low)) * (1. - Swing) * (1. - FMath::SmoothStep(.04, .6, Lift));
			// Mantieni il punto di contatto nel mondo, lasciando ruotare la caviglia
			// sulla punta. Rilascia gradualmente l'ancora se un cambio di rotta la allontana.
			const double Roll = FMath::SmoothStep(-2., 7., Points.Heel.Z - Points.Toe.Z);
			const FVector Heel = World.TransformPosition(Points.Heel + Goal - Raw);
			const FVector Toe = World.TransformPosition(Points.Toe + Goal - Raw);
			FVector Offset = FMath::Lerp(Leg.LastHeel - Heel, Leg.LastToe - Toe, Roll);
			Offset.Z = 0.;
			const double Hold = Leg.Lock * Contact * (1. - .48 * Rest);
			Offset = FMath::Lerp(Leg.Correction * FMath::Exp(-Dt * 23.), Offset.GetClampedToMaxSize(15.), Hold);
			Leg.Correction = Offset;
			Goal += World.InverseTransformVectorNoScale(Offset);
			Leg.LastHeel = Heel + Offset;
			Leg.LastToe = Toe + Offset;
			Leg.Lock = Contact;
			// Le lunghezze e l'orientamento della scarpa rimangono quelli dello scheletro.
			const FVector Pole = Knee.GetLocation() + FVector(0., 12., 0.);
			AnimationCore::SolveTwoBoneIK(Hip, Knee, Ankle, Pole, Goal, false, 1., 1.);
			Pose[Thigh] = Hip.GetRelativeTransform(Hips);
			Pose[Calf] = Knee.GetRelativeTransform(Hip);
			Pose[Foot] = Ankle.GetRelativeTransform(Knee);
		}
	}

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
