#include "Character/VoxLocomotion.h"

#include "Character/VoxMouth.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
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

bool UVoxLocomotion::HasClips() const
{
	for (const TCHAR* Label : { TEXT("Fermo"), TEXT("Cammina"), TEXT("Destra"), TEXT("Indietro"), TEXT("Sinistra"),
		TEXT("Corsa"), TEXT("CorsaDestra"), TEXT("CorsaIndietro"), TEXT("CorsaSinistra"),
		TEXT("Salto"), TEXT("Caduta"), TEXT("Atterraggio") })
	{
		if (!LoadVoxGait(Label)) { return false; }
	}
	return true;
}

// Movimento originale del doppiatore 03. Il personaggio guarda verso +Y, la sua sinistra è +X.
// Le distanze sono centimetri. Un ciclo va dal contatto del tallone sinistro al successivo.
namespace VoxActing
{
	constexpr double Tau = 2. * UE_DOUBLE_PI;
	const FVector X(1., 0., 0.), Y(0., 1., 0.), Z(0., 0., 1.);

	double Ease(double A, double B, double T) { return FMath::SmoothStep(A, B, T); }
	double Beat(double A, double B, double C, double D, double T)
	{
		return Ease(A,B,T) * (1. - Ease(C,D,T));
	}
	double Follow(double Current, double Target, double Rate, double Dt)
	{
		return Target + (Current - Target) * FMath::Exp(-Rate * Dt);
	}
	FQuat Rotate(const FVector& Axis, double Angle)
	{
		return FQuat(Axis, FMath::DegreesToRadians(Angle));
	}
	FQuat Stance(double Lean, double Tilt, double Yaw)
	{
		return Rotate(Z, Yaw) * Rotate(Y, Tilt) * Rotate(X, -Lean);
	}

	struct FStep
	{
		double Along, Lift, Pitch, Tip;
	};

	// Pose disegnate per lo stacco, il richiamo del tallone, il passaggio sotto il
	// ginocchio e il calcio in avanti. Tangenti Catmull-Rom fra chiavi interne.
	FStep Swing(double T, bool bRun)
	{
		static constexpr FStep Walk[] = {
			{-43.8, 0., -52., -22.}, {-41., 7., -60., -42.}, {-25., 10., -46., -42.},
			{ -5., 8., -18., -16.}, { 17., 11.,  7., 7.}, {34., 7., 23., 23.}, {31., 0., 20., 20.}
		};
		static constexpr FStep Run[] = {
			{-45.4, 0., -57., -27.}, {-60., 17., -69., -49.}, {-52., 31., -72., -56.},
			{-28., 33., -56., -44.}, {  1., 31., -35., -30.}, {25., 25., -13., -13.},
			{ 41., 17.,  7., 7.}, {36., 7., 14., 14.}, {19., 0., 8., 8.}
		};
		const FStep* Keys = bRun ? Run : Walk;
		const int32 N = bRun ? UE_ARRAY_COUNT(Run)-1 : UE_ARRAY_COUNT(Walk)-1;
		const double V = FMath::Clamp(T, 0., 1.) * N;
		const int32 I = FMath::Min(N - 1, FMath::FloorToInt(V));
		const double U = V-I;
		auto Sample = [&](double FStep::* Field)
		{
			const double A = Keys[FMath::Max(0,I-1)].*Field;
			const double B = Keys[I].*Field, C = Keys[I+1].*Field;
			const double D = Keys[FMath::Min(I+2,N)].*Field;
			return FMath::CubicInterp(B, .5*(C-A), C, .5*(D-B), U);
		};
		return {Sample(&FStep::Along), Sample(&FStep::Lift), Sample(&FStep::Pitch), Sample(&FStep::Tip)};
	}

	FStep FootPath(double Phase, double Run)
	{
		const double Duration = .56 - .26 * Run;
		if (Phase < Duration)
		{
			const double ToeOff = Ease(.31-.19*Run, Duration, Phase);
			const double Strike = (20.-12.*Run)*(1.-Ease(0., .115-.04*Run, Phase));
			return {31.-12.*Run - Phase*(155./1.16 + Run*(350./1.63 - 155./1.16)), 0.,
				Strike - (52.+5.*Run)*ToeOff, Strike - (22.+5.*Run)*Ease(.28,1.,ToeOff)};
		}
		const double T = (Phase - Duration) / (1. - Duration);
		const FStep Walk = Swing(T, false), Sprint = Swing(T, true);
		return {FMath::Lerp(Walk.Along, Sprint.Along, Run), FMath::Lerp(Walk.Lift, Sprint.Lift, Run),
			FMath::Lerp(Walk.Pitch, Sprint.Pitch, Run), FMath::Lerp(Walk.Tip, Sprint.Tip, Run)};
	}

	struct FFoot
	{
		FVector Offset = FVector::ZeroVector;
		FVoxShoe::FPoints Contact{FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector};
		double Hold = 0.;
	};

	// Stato della recitazione, solo locale. Non sposta il giocatore né la sua camera.
	struct FMotion
	{
		double Clock = 0., Phase = .26, Speed = 0., Move = 0., Run = 0.;
		double Start = 2., Stop = 2., Landing = 2., Flight = 0., Air = 0., Push = 0.;
		double Brake = 0., Turn = 0., Pivot = 0., Twist = 0., SwingSide = 1.;
		double Phrase = 4., Silence = 1., Voice = 0., Speech = 0., Accent = 0.;
		double Delta = 0., PreviousSpeed = 0., PreviousYaw = 0., StopPower = 0.;
		bool bFlying = false, bInitial = true, bReset = true;
		FVector Direction = Y, LastLocation = FVector::ZeroVector;
		FFoot Feet[2];

		void Advance(double Dt, const FTransform& World, FVector Velocity, bool bFalling, double Level)
		{
			if (Dt <= 0.) { Delta = 0.; return; }
			const double Yaw = World.Rotator().Yaw;
			const double Spin = FRotator::NormalizeAxis(Yaw - PreviousYaw);
			bReset = bInitial || Dt > .14 || FMath::Abs(Spin) > 65. ||
				FVector::DistSquared(World.GetLocation(), LastLocation) > 110.*110.;
			bInitial = false;
			PreviousYaw = Yaw;
			LastLocation = World.GetLocation();
			Delta = FMath::Min(Dt,.09);
			Clock = FMath::Fmod(Clock + Delta, 720.);
			const double Target = Velocity.Size2D();
			const bool bStart = PreviousSpeed < 8. && Target >= 8.;
			if (bStart)
			{
				Start = 0.;
				if (Speed < 15.) { Phase = .26; }
			}
			else { Start += Delta; }
			Stop += Delta;
			if (PreviousSpeed > Target + 310.*Delta && Stop > .6 && !bFalling)
			{
				Stop = 0.;
				StopPower = Ease(70.,335.,Speed);
			}
			Brake = StopPower * (Beat(.015,.23,.30,.57,Stop) - .32 * Beat(.36,.6,.64,.92,Stop));
			Push = Beat(.0,.075,.09,.26,Start);
			const FVector Desired = Velocity.GetSafeNormal2D();
			if (Target > 4.)
			{
				if (bStart && Speed < 12.) { Direction = Desired; }
				Direction = FMath::Lerp(Direction, Desired, 1.-FMath::Exp(-Delta*19.));
			}
			PreviousSpeed = Target;
			Speed = Follow(Speed, Target, 19., Delta);
			Move = Follow(Move, Ease(2.,112.,Speed), 18., Delta);
			Run = Ease(180.,326.,Speed);
			const double Rate = 1.16 + .47 * Run;
			if (!bFalling) { Phase = FMath::Frac(Phase + Delta * Rate * FMath::Lerp(.6,1.,Ease(0.,120.,Speed)) * Move); }
			if (!bFalling && bFlying) { Landing = 0.; }
			else { Landing += Delta; }
			// Conserva il tempo dell'arco durante il raccordo. Riavvolgerlo allo zero
			// richiamerebbe di colpo il tallone e il braccio nella posa di decollo.
			if (bFalling) { Flight = (bFlying ? Flight : 0.) + Delta; }
			Air = Ease(0.,.135,Flight) * (bFalling ? 1. : 1.-Ease(0.,.13,Landing));
			bFlying = bFalling;
			const double Still = (1.-Move)*(1.-Air);
			const double Angular = bReset ? 0. : Spin / Delta;
			Turn = Follow(Turn, Still * Ease(18.,120.,FMath::Abs(Angular)), 22., Delta);
			Twist = Follow(Twist, Still * FMath::Clamp(Angular/215.,-1.,1.), 14., Delta);
			Pivot = FMath::Fmod(Pivot + FMath::Abs(Angular)*Delta*Still*UE_DOUBLE_PI/49., Tau);
			if (bReset)
			{
				Turn = Twist = 0.;
				Feet[0] = Feet[1] = FFoot();
			}
			// Le battute si leggono dalla stessa apertura che guida il viso, mai dal mixer.
			Phrase += Delta;
			if (Level > .18)
			{
				if (Silence > .28) { Phrase = 0.; SwingSide = -SwingSide; }
				Silence = 0.;
			}
			else { Silence += Delta; }
			Voice = Follow(Voice, Level, Level > Voice ? 19. : 7., Delta);
			Speech = Follow(Speech, Silence < .19 ? 1. : 0., 9., Delta);
			Accent = Beat(0.,.14,.20,.42,Phrase);
		}
	};

	struct FTarget
	{
		FTransform Ankle, Ball;
	};

	// Costruisce la posa dallo scheletro del 03. Le rotazioni assolute dei segmenti
	// evitano che un gomito o una spalla impongano la torsione del manichino.
	struct FActorPose
	{
		FCompactPose& Pose;
		FMotion& M;
		const FTransform& World;
		TArray<FTransform>& Ref;
		TArray<FTransform>& CS;

		FCompactPoseBoneIndex Bone(FName Name) const
		{
			const auto& Bones = Pose.GetBoneContainer();
			const int32 Index = Bones.GetReferenceSkeleton().FindBoneIndex(Name);
			return Index == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : Bones.MakeCompactPoseIndex(FMeshPoseBoneIndex(Index));
		}
		const FTransform& Rest(FCompactPoseBoneIndex I) const { return Ref[I.GetInt()]; }
		const FTransform& At(FCompactPoseBoneIndex I) const { return CS[I.GetInt()]; }
		FTransform Attach(FCompactPoseBoneIndex I) const { return Pose[I] * At(Pose.GetParentBoneIndex(I)); }
		void Put(FCompactPoseBoneIndex I, const FTransform& T)
		{
			CS[I.GetInt()] = T;
			Pose[I] = T.GetRelativeTransform(At(Pose.GetParentBoneIndex(I)));
		}
		void Orient(FCompactPoseBoneIndex I, const FQuat& Q)
		{
			FTransform T = Attach(I);
			T.SetRotation((Q * Rest(I).GetRotation()).GetNormalized());
			Put(I,T);
		}
		void Finger(FName Name, const FVector& Axis, double Angle)
		{
			const auto I = Bone(Name);
			if (I.GetInt() != INDEX_NONE)
			{
				Pose[I].SetRotation((Pose[I].GetRotation() * Rotate(Axis,Angle)).GetNormalized());
			}
		}

		double Clearance(bool Left, double Phase, double Shift) const
		{
			// Il piede di richiamo parte solo quando l'altro ha preso il peso.
			// Deve oltrepassare la scarpa piantata prima di riprendere contatto.
			const double Tap = M.StopPower * Beat(.24,.336,.36,.48,M.Stop);
			const double SwingHeight = FootPath(Phase,M.Run).Lift * (.74+.26*Ease(-.15,.85,M.Direction.Y));
			return M.Move*SwingHeight + 10.*FMath::Max(0.,Left ? Shift : -Shift) + (Left ? 4.*M.Push + 12.*Tap : 0.);
		}

		FTarget Foot(bool Left, double Phase, double Shift, double Squash, double Rise)
		{
			const double S = Left ? 1. : -1.;
			const auto FootBone = Bone(Left ? TEXT("foot_l") : TEXT("foot_r"));
			const auto Ball = Bone(Left ? TEXT("ball_l") : TEXT("ball_r"));
			const auto& Ankle0 = Rest(FootBone);
			const auto& Ball0 = Rest(Ball);
			const FVector Natural = (Ball0.GetLocation()-Ankle0.GetLocation()).GetSafeNormal2D();
			const double LiftTurn = FMath::Max(0.,S*Shift);
			const double Still = 1.-M.Move;
			const FStep Step = FootPath(Phase,M.Run);
			const double Gather = FMath::Max(0., M.Brake) * Still;
			const double Side = FMath::Abs(M.Direction.X) * M.Move;
			const double ForwardStep = Ease(-.15,.85,M.Direction.Y);
			const double Width = 12.5 - M.Move*(5.+M.Run) + 2.8*Gather + 10.*Side;
			// In diagonale e di lato si allarga la base del passo. In retromarcia
			// accorciamo il richiamo del tallone e rovesciamo la rullata.
			const double Across = S*Width + M.Direction.X*Step.Along*M.Move*.52;
			const double Along = Step.Along * M.Direction.Y * M.Move * (.78+.22*ForwardStep);
			FVector Point = X*(S*FMath::Max(6.5,S*Across)) + Y*(S*7.*Still + Gather*(S*9.+5.) + Along);
			const double Rock = M.Move * (.35*M.Direction.Y + .65*ForwardStep);
			double Pitch = Rock * Step.Pitch + 14.*Gather - 15.*LiftTurn;
			double Tip = Rock * Step.Tip + 14.*Gather - 15.*LiftTurn;
			const double Fold = Ease(.10,.30,M.Flight)*(1.-Ease(.50,.78,M.Flight));
			const double Reach = 1.-Ease(.44,.77,M.Flight);
			const FVector InAir = FVector(S*13.,Left ? 4.+12.*Fold : -5.-25.*Reach,0.);
			Point = FMath::Lerp(Point, InAir, M.Air);
			Rise = FMath::Lerp(Rise, Left ? 32.*Fold : 27.*Reach, M.Air);
			Pitch = FMath::Lerp(Pitch, Left ? -28.*Fold : -58.*Reach, M.Air);
			Tip = FMath::Lerp(Tip, Left ? -23.*Fold : -47.*Reach, M.Air);
			const double ToeOut = S*(8.+Still*(Left ? 6. : 15.) + 6.*Squash);
			const FVector Forward = Rotate(Z, -ToeOut + 17.*M.Twist*LiftTurn).RotateVector(Y);
			const FVector Axis = FVector::CrossProduct(Forward,Z);
			const FQuat Aim = FQuat::FindBetweenNormals(Natural,Forward);
			const FQuat Roll = Rotate(Axis,Pitch) * Aim;
			FTarget Goal;
			Goal.Ankle = FTransform(Roll*Ankle0.GetRotation());
			Goal.Ball = FTransform(Rotate(Axis,Tip)*Aim*Ball0.GetRotation(), Roll.RotateVector(Ball0.GetLocation()-Ankle0.GetLocation()));
			FVoxShoe Shoe;
			Shoe.Bind(Ankle0, Ball0);
			const auto P = Shoe.Sample(Goal.Ankle,Goal.Ball);
			// Nella rullata il perno passa dal bordo del tallone alla punta.
			const double Toe = Ease(0.,39.,-Pitch);
			const FVector Pivot = FMath::Lerp(P.Rear,P.Toe,Toe);
			Point += Forward * FMath::Lerp(-7.9,20.52,Toe) - Pivot;
			Point.Z = .16 + Rise - P.Height();
			// Ancoraggio in coordinate del mondo. Durante la spinta il perno segue
			// la punta. In volo la scarpa recupera il ritardo dell'appoggio.
			FFoot& State = M.Feet[Left ? 0 : 1];
			const double Contact = (1.-Ease(.8,2.7,Rise)) * (1.-M.Air);
			auto WorldPoint = [&](const FVector& Local) { return World.TransformPosition(Point + Local); };
			FVoxShoe::FPoints Now{WorldPoint(P.Heel),WorldPoint(P.Toe),WorldPoint(P.Sole),WorldPoint(P.Rear)};
			// Conserva il contatto dello stesso tassello fra due pose, anche quando
			// la scarpa si flette o ruota. Il piede libero ritrova la propria traiettoria.
			const auto& Last = State.Contact;
			FVector Anchor = Last.Heel - Now.Heel;
			if (P.Rear.Z < P.Heel.Z) { Anchor = Last.Rear - Now.Rear; }
			if (P.Sole.Z < P.Heel.Z-.01) { Anchor = Last.Sole - Now.Sole; }
			if (P.Toe.Z < P.Sole.Z) { Anchor = Last.Toe - Now.Toe; }
			const double Grip = Contact*State.Hold*(1.-.52*Still*(1.-M.Turn));
			FVector Offset = FMath::Lerp(State.Offset*FMath::Exp(-16.*M.Delta),
				Anchor.GetClampedToMaxSize2D(13.+5.*Side),Grip);
			Offset.Z = 0.;
			const FVector Lateral = World.TransformVectorNoScale(S*X);
			Offset += Lateral * FMath::Max(0., 5.8 - S*Point.X - FVector::DotProduct(Lateral,Offset));
			if (M.Delta > 0.)
			{
				State.Offset = Offset;
				State.Contact = {Now.Heel+Offset,Now.Toe+Offset,Now.Sole+Offset,Now.Rear+Offset};
				State.Hold = Contact;
			}
			else { Offset = State.Offset; }
			Point += World.InverseTransformVectorNoScale(Offset);
			Goal.Ankle.SetTranslation(Point);
			Goal.Ball.AddToTranslation(Point);
			return Goal;
		}

		void Leg(bool Left, const FTarget& Goal)
		{
			const double S = Left ? 1. : -1.;
			const auto Thigh = Bone(Left ? TEXT("thigh_l") : TEXT("thigh_r"));
			const auto Calf = Bone(Left ? TEXT("calf_l") : TEXT("calf_r"));
			const auto Ankle = Bone(Left ? TEXT("foot_l") : TEXT("foot_r"));
			const auto Ball = Bone(Left ? TEXT("ball_l") : TEXT("ball_r"));
			FTransform Hip = Attach(Thigh);
			FTransform Knee = Pose[Calf] * Hip;
			FTransform End = Pose[Ankle] * Knee;
			const FVector Pole = Hip.GetLocation() + FVector(S*(13.+9.*(1.-M.Move))-20.*M.Twist,86.,-14.);
			AnimationCore::SolveTwoBoneIK(Hip,Knee,End,Pole,Goal.Ankle.GetLocation(),false,1.,1.);
			Put(Thigh,Hip);
			Put(Calf,Knee);
			End.SetRotation(Goal.Ankle.GetRotation());
			Put(Ankle,End);
			FTransform Toe = Goal.Ball;
			Toe.AddToTranslation(End.GetLocation()-Goal.Ankle.GetLocation());
			Put(Ball,Toe);
		}

		void Arm(bool Left, double Sweep, double Recoil, double RestWeight, double Breath, double SwingYaw)
		{
			const double S = Left ? 1. : -1.;
			const auto Shoulder = Bone(Left ? TEXT("clavicle_l") : TEXT("clavicle_r"));
			const auto Upper = Bone(Left ? TEXT("upperarm_l") : TEXT("upperarm_r"));
			const auto Lower = Bone(Left ? TEXT("lowerarm_l") : TEXT("lowerarm_r"));
			const auto Hand = Bone(Left ? TEXT("hand_l") : TEXT("hand_r"));
			const double Throw = -S*Sweep;
			const double BeatArm = Left ? .50 : 1.;
			const double Act = M.Speech * RestWeight;
			const double Cue = Act * BeatArm;
			const double Flourish = Beat(.06,.32,.44,.84,M.Phrase)*Cue;
			const double Finish = Beat(.55,.87,1.02,1.32,M.Phrase)*Act;
			// Il gomito dà il tempo, poi il polso completa il gesto. A riposo
			// una mano si avvicina al cardigan mentre l’altra rimane libera.
			const double Wind = M.Move*(1.-M.Air);
			const double Run = M.Run*Wind;
			const double Panic = FMath::Max(0.,M.Brake);
			const double Rise = 3. + 2.8*Breath + Wind*(4.+4.*Throw) + Cue*(8.+8.*M.Accent)
				+ 13.*M.Air + 9.*Panic + Left*3.*RestWeight;
			const FQuat Clavicle = Rotate(Y,-S*Rise)*Rotate(Z,S*(3.+7.*Wind*Throw));
			FTransform Joint = Attach(Shoulder);
			Joint.SetRotation((Stance(0.,0.,SwingYaw) * Clavicle * Rest(Shoulder).GetRotation()).GetNormalized());
			Put(Shoulder,Joint);
			// I gomiti si alzano nella corsa. In frenata le mani scattano
			// in avanti e precedono il ritorno del busto al centro.
			double UpperAngle = (Left ? -16. : -14.)*RestWeight +
				Wind*(-14. + 37.*Throw) + Run*(-13.+19.*Throw) - 25.*M.Push + 63.*Panic - 21.*Recoil;
			double Elbow = (Left ? 67. : 23.)*RestWeight + Wind*(28.+14.*Throw) +
				Run*(43.+6.*Throw) + 10.*Breath + 24.*Recoil;
			double Open = (Left ? 30. : 10.)*RestWeight + Wind*(12.+5.*(1.-Throw)) +
				9.*Run + 26.*Panic + 23.*Recoil;
			double Cross = (Left ? 17. : 7.) * RestWeight + Wind*(8.+9.*Throw);
			double Roll = -10. + 18.*Wind + 26.*Run;
			double Palm = -5.*Breath - 13.*Wind*FMath::Sin(Tau*M.Phase)*S - 24.*Panic;
			double Curl = .22 + .1*Breath + .12*Wind + .52*Run;
			if (Act > 0.)
			{
				UpperAngle += Cue*(40.+18.*M.Accent) + 18.*Flourish + 23.*Finish*S;
				Elbow += Cue*(68.+13.*M.Voice) - 28.*Flourish - 18.*Finish;
				Open += Cue*12.+Finish*19.;
				Cross -= Cue*14. + Flourish*15.;
				Palm += Cue*(8.+20.*M.Voice) - 34.*Flourish;
				Roll -= 68.*Flourish;
				Curl += .38*Cue - .29*Flourish;
			}
			const double Reach = 1.-Ease(.35,.76,M.Flight);
			UpperAngle = FMath::Lerp(UpperAngle,Left ? 46.+57.*Reach : -39.-19.*Reach,M.Air);
			Elbow = FMath::Lerp(Elbow,Left ? 29. : 42.,M.Air);
			Open = FMath::Lerp(Open,Left ? 28. : 57.,M.Air);
			Cross = FMath::Lerp(Cross,-12.,M.Air);
			Palm += 23.*M.Air;
			Curl *= 1.-.81*FMath::Max(Panic,M.Air);
			auto Swing = [&](FCompactPoseBoneIndex BoneId, FCompactPoseBoneIndex Tip, double Pitch, double Width, double Yaw)
			{
				const FVector Axis = (Rest(Tip).GetLocation()-Rest(BoneId).GetLocation()).GetSafeNormal();
				return Rotate(Z,Yaw)*Rotate(X,Pitch)*Rotate(Y,-S*Width)*FQuat::FindBetweenNormals(Axis,-Z);
			};
			const FQuat Humerus = Swing(Upper,Lower,UpperAngle,Open,.54*SwingYaw);
			const FQuat Forearm = Swing(Lower,Hand,UpperAngle+Elbow,Left ? -7.+5.*RestWeight : 1.,S*Cross+.46*SwingYaw);
			Orient(Upper,Humerus);
			Orient(Lower,Forearm);
			const FVector PalmAxis = (Rest(Hand).GetLocation()-Rest(Lower).GetLocation()).GetSafeNormal();
			Orient(Hand,Forearm*Rotate(PalmAxis,-S*Roll));
			Finger(Left ? TEXT("hand_l") : TEXT("hand_r"), FVector(.46556,0.,-.88501*S), Palm);
			static const FName Fingers[2][15] = {
				{TEXT("index_01_l"),TEXT("index_02_l"),TEXT("index_03_l"),TEXT("middle_01_l"),TEXT("middle_02_l"),TEXT("middle_03_l"),
				 TEXT("ring_01_l"),TEXT("ring_02_l"),TEXT("ring_03_l"),TEXT("pinky_01_l"),TEXT("pinky_02_l"),TEXT("pinky_03_l"),
				 TEXT("thumb_01_l"),TEXT("thumb_02_l"),TEXT("thumb_03_l")},
				{TEXT("index_01_r"),TEXT("index_02_r"),TEXT("index_03_r"),TEXT("middle_01_r"),TEXT("middle_02_r"),TEXT("middle_03_r"),
				 TEXT("ring_01_r"),TEXT("ring_02_r"),TEXT("ring_03_r"),TEXT("pinky_01_r"),TEXT("pinky_02_r"),TEXT("pinky_03_r"),
				 TEXT("thumb_01_r"),TEXT("thumb_02_r"),TEXT("thumb_03_r")}
			};
			static constexpr double Knuckle[] = {29.,42.,19.,31.,42.,18.,31.,39.,14.,31.,35.,11.,12.,7.,5.};
			for (int32 I=0; I<15; ++I)
			{
				const auto Name = Fingers[Left ? 0 : 1][I];
				const double Grip = I<3 ? Curl-.7*Cue : Curl;
				Finger(Name,X,-FMath::Clamp(Grip,-.18,.92)*Knuckle[I]);
				if (I < 12 && I%3 == 0) { Finger(Name,Z,-S*(1.5-I/3)*(2.+5.*(Panic+Flourish+M.Air))); }
			}
		}

		void Build()
		{
			if (Ref.Num()!=Pose.GetNumBones())
			{
				Ref.SetNum(Pose.GetNumBones());
				CS.SetNum(Pose.GetNumBones());
				for (const auto I : Pose.ForEachBoneIndex())
				{
					const auto Parent = Pose.GetParentBoneIndex(I);
					Ref[I.GetInt()] = Parent.GetInt()==INDEX_NONE ? Pose[I] : Pose[I]*Rest(Parent);
				}
			}
			if (Ref.IsEmpty()) { return; }
			CS[0]=Ref[0];
			// Le dita possono essere escluse dai livelli di dettaglio. Le catene
			// principali devono invece essere intere prima di calcolare la posa.
			static const FName Required[] = {
				TEXT("pelvis"),TEXT("spine_01"),TEXT("spine_02"),TEXT("spine_03"),TEXT("spine_04"),TEXT("spine_05"),
				TEXT("neck_01"),TEXT("neck_02"),TEXT("head"),
				TEXT("clavicle_l"),TEXT("upperarm_l"),TEXT("lowerarm_l"),TEXT("hand_l"),
				TEXT("clavicle_r"),TEXT("upperarm_r"),TEXT("lowerarm_r"),TEXT("hand_r"),
				TEXT("thigh_l"),TEXT("calf_l"),TEXT("foot_l"),TEXT("ball_l"),
				TEXT("thigh_r"),TEXT("calf_r"),TEXT("foot_r"),TEXT("ball_r")
			};
			for (FName Name : Required) { if (Bone(Name).GetInt()==INDEX_NONE) { return; } }
			const auto Pelvis = Bone(TEXT("pelvis"));
			const double T = M.Phase, Step = FMath::Fmod(T,.5);
			const double Cycle = Tau*T;
			const double Sweep = FMath::Cos(Cycle-.14);
			const double Move = M.Move*(1.-M.Air), Run = M.Run*Move;
			const double RestWeight = (1.-M.Move)*(1.-M.Air);
			const double Breathe = RestWeight*FMath::Sin(2.45*M.Clock);
			const double Swivel = M.Turn*FMath::Sin(M.Pivot);
			const double Land = Beat(0.,.115,.145,.49,M.Landing);
			const double Recoil = Land + .36*Beat(.28,.48,.52,.76,M.Landing);
			const double Pause = RestWeight*(1.-M.Turn);
			const double Talk = Pause*M.Speech;
			const double Sneak = Beat(.02,.15,.23,.47,M.Start);
			const double Weight = FMath::Sin(Cycle+.1);
			// Tallone, compressione, piccolo contraccolpo, passaggio alto e distensione.
			const double WalkZ = 80.8 - 4.0*Ease(0.,.09,Step) + 1.8*Ease(.09,.157,Step)
				- .55*Ease(.157,.2,Step) + 4.4*Ease(.2,.30,Step) - 2.05*Ease(.30,.426,Step)
				+ .4*Ease(.426,.5,Step);
			const double RunZ = 78.5 - 4.9*FMath::Cos(2.*Tau*(Step-.128));
			double Height = FMath::Lerp(82.+.72*Breathe, FMath::Lerp(WalkZ,RunZ,M.Run),Move);
			Height -= 7.8*M.Push + 7.*M.Brake + 16.*Land + 3.8*M.Turn + 1.8*Talk*M.Accent;
			Height += 1.8*Beat(.28,.46,.48,.72,M.Landing);
			const double HipsYaw = 9.*Pause + 11.*Sweep*Move - 14.*M.Twist - 13.*M.Air;
			const double Roll = 4.*Pause - 4.*Move*Weight + 5.*Swivel;
			const double Lateral = 3.8*Pause + Move*Weight*(4.-2.*M.Run) - 3.2*Swivel;
			const double Back = -1.5 - 2.4*Run - 4.7*M.Brake - 4.*Land;
			const FQuat HipSpin = Stance(1.+6.*Run,Roll,HipsYaw);
			// Una falcata in corsa ha una fase di volo. Partenza, frenata e inversione
			// hanno sempre un appoggio, anche se due gesti sollevano piedi diversi.
			const double Opposite = FMath::Frac(T+.5);
			const double LeftLift = Clearance(true,T,Swivel), RightLift = Clearance(false,Opposite,Swivel);
			const double Common = FMath::Min(LeftLift,RightLift) * (1.-M.Run);
			const FTarget Goals[] = {Foot(true,T,Swivel,Land,LeftLift-Common),Foot(false,Opposite,Swivel,Land,RightLift-Common)};
			// L'estensione massima delle due gambe limita la quota del bacino prima della cinematica inversa.
			for (int32 Side=0; Side<2; ++Side)
			{
				const auto Thigh = Bone(Side==0 ? TEXT("thigh_l") : TEXT("thigh_r"));
				const FVector Link = HipSpin.RotateVector(Rest(Thigh).GetLocation()-Rest(Pelvis).GetLocation());
				const FVector Planar = Goals[Side].Ankle.GetLocation()-FVector(Lateral,Back,0.)-Link;
				const double Limit = Planar.Z + FMath::Sqrt(FMath::Max(0.,75.45*75.45-Planar.SizeSquared2D()));
				// Dosa l'estensione negli ultimi centimetri per evitare un colpo al ginocchio.
				const double Ceiling = FMath::Max(59.,Limit);
				const double Blend = FMath::Max(0.,4.-FMath::Abs(Height-Ceiling));
				Height = FMath::Min(Height,Ceiling) - Blend*Blend/16.;
			}
			Put(Pelvis,FTransform(HipSpin*Rest(Pelvis).GetRotation(),FVector(Lateral,Back,Height)));
			Leg(true,Goals[0]);
			Leg(false,Goals[1]);

			const double Bounce = FMath::Sin(2.*Cycle-.56);
			const double Quip = Beat(.13,.25,.285,.53,M.Phrase)*Talk;
			const double Glance = FMath::Sin(1.37*M.Clock + .3);
			const double Lean = 3.5 + Move*(3.+3.7*Bounce) + Run*(17.+2.7*Bounce) + 15.*Sneak
				- 22.*M.Brake + 29.*Land + 12.*M.Air + 11.*Quip - 2.5*Breathe;
			const double ChestRoll = -5.*Pause + 6.*Move*Weight + 4.*Swivel + 10.*M.Air + 7.*Talk*M.SwingSide;
			const double Yaw = -12.*Pause - (16.*Move+9.*Run)*FMath::Cos(Cycle-.37) + 10.*M.Twist
				+ 24.*M.Air + 12.*Talk*M.SwingSide + 8.*M.Brake;
			static const FName Spine[] = {TEXT("spine_01"),TEXT("spine_02"),TEXT("spine_03"),TEXT("spine_04"),TEXT("spine_05")};
			for (int32 I=0; I<5; ++I)
			{
				const double W = (I+1)/5.;
				Orient(Bone(Spine[I]),FQuat::Slerp(HipSpin,Stance(Lean,ChestRoll,Yaw),W));
			}
			const double Chin = -4.*Pause - 5.*Move + 10.*Run + 4.*Move*FMath::Sin(2.*Cycle-1.09)
				+ 10.*M.Push - 15.*M.Brake - 16.*M.Air + 25.*Land + Talk*(21.*M.Accent-15.*Quip+4.*M.Voice);
			const double Look = 38.*M.Twist + Pause*(9.+7.*Glance) + 5.*Sweep*Move + 17.*Talk*M.SwingSide;
			const double Tilt = -9.*Pause + 2.8*Breathe + 5.*Move*FMath::Sin(Cycle-.92) + 9.*M.Air + 15.*Quip;
			const FQuat Face = Stance(Chin,Tilt,Look);
			Orient(Bone(TEXT("neck_01")),FQuat::Slerp(Stance(Lean,ChestRoll,Yaw),Face,.36));
			Orient(Bone(TEXT("neck_02")),FQuat::Slerp(Stance(Lean,ChestRoll,Yaw),Face,.73));
			Orient(Bone(TEXT("head")),Face);
			for (bool Left : {true,false})
			{
				Arm(Left,FMath::Cos(Cycle-.34),Recoil,RestWeight,Breathe,Yaw);
			}
		}
	};
}

struct FVoxLocomotionProxy final : public FAnimInstanceProxy
{
	explicit FVoxLocomotionProxy(UAnimInstance* Instance) : FAnimInstanceProxy(Instance) {}

	virtual void PreUpdate(UAnimInstance* InInstance, float DeltaSeconds) override
	{
		FAnimInstanceProxy::PreUpdate(InInstance,DeltaSeconds);
		const ACharacter* Player = Cast<ACharacter>(InInstance->TryGetPawnOwner());
		if (!Player) { return; }
		const FVector Velocity = Player->GetActorQuat().UnrotateVector(Player->GetVelocity());
		const auto* Mouth = Player->FindComponentByClass<UVoxMouthComponent>();
		Motion.Advance(DeltaSeconds,Player->GetActorTransform(),FVector(-Velocity.Y,Velocity.X,0.),
			Player->GetCharacterMovement()->IsFalling(),Mouth ? Mouth->GetOpening() : 0.);
	}

	virtual bool Evaluate(FPoseContext& Output) override
	{
		Output.ResetToRefPose();
		VoxActing::FActorPose Performance{Output.Pose,Motion,GetComponentTransform(),Reference,Current};
		Performance.Build();
		return true;
	}

private:
	VoxActing::FMotion Motion;
	TArray<FTransform> Reference, Current;
};

FAnimInstanceProxy* UVoxLocomotion::CreateAnimInstanceProxy()
{
	return new FVoxLocomotionProxy(this);
}

void UVoxLocomotion::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete InProxy;
}
