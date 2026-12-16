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
			{-43.8, 0., -52., -22.}, {-40., 9., -61., -43.}, {-22., 16., -50., -44.},
			{ -2., 16., -25., -18.}, { 20., 16.,  5., 5.}, {35., 9., 25., 25.}, {31., 0., 20., 20.}
		};
		static constexpr FStep Run[] = {
			{-45.4, 2.5, -57., -27.}, {-55., 12., -65., -47.}, {-48., 23., -65., -52.},
			{-25., 25., -48., -39.}, { -3., 23., -27., -24.}, {20., 22., -10., -10.},
			{ 37., 16.,  7., 7.}, {35., 7., 14., 14.}, {19., 0., 8., 8.}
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
			const double Slope = Field == &FStep::Along ? -(bRun ? .7*350./1.63 : .44*155./1.16)/N : 0.;
			const double Launch = Field == &FStep::Lift && bRun ? 5. : Slope;
			return FMath::CubicInterp(B, I==0 ? Launch : .5*(C-A), C, I==N-1 ? Slope : .5*(D-B), U);
		};
		return {Sample(&FStep::Along), Sample(&FStep::Lift), Sample(&FStep::Pitch), Sample(&FStep::Tip)};
	}

	FStep StraightStep(double Phase, bool bRun)
	{
		const double Duration = bRun ? .30 : .56;
		if (Phase >= Duration) { return Swing((Phase-Duration)/(1.-Duration), bRun); }
		const double ToeOff = Ease(bRun ? .12 : .31, Duration, Phase);
		const double Strike = (bRun ? 8. : 20.)*(1.-Ease(0.,bRun ? .075 : .115,Phase));
		return {(bRun ? 19. : 31.) - Phase*(bRun ? 350./1.63 : 155./1.16),
			bRun ? 2.5*FMath::Square(Ease(.185,.34,Phase)/Ease(.185,.34,.30)) : 0.,
			Strike - (bRun ? 57. : 52.)*ToeOff, Strike - (bRun ? 27. : 22.)*Ease(.28,1.,ToeOff)};
	}

	FStep BlendStep(const FStep& A, const FStep& B, double W)
	{
		return {FMath::Lerp(A.Along,B.Along,W), FMath::Lerp(A.Lift,B.Lift,W),
			FMath::Lerp(A.Pitch,B.Pitch,W), FMath::Lerp(A.Tip,B.Tip,W)};
	}

	// Chassé. La scarpa d'appoggio percorre a ritroso lo spostamento del corpo.
	// La scarpa libera passa alta, flessa, e frena prima del contatto successivo.
	FStep SideStep(double Phase, double Run, double Half)
	{
		const double Duration = .50-.11*Run;
		if (Phase < Duration)
		{
			const double Rock = 7.*(1.-Ease(0.,.12,Phase))-15.*Ease(Duration-.14,Duration,Phase);
			return {Half*(1.-2.*Phase/Duration),0.,Rock,.6*Rock};
		}
		const double T = (Phase-Duration)/(1.-Duration);
		const double Arch = FMath::Square(FMath::Sin(UE_DOUBLE_PI*T));
		const double Tangent = -2.*Half*(1.-Duration)/Duration;
		const double Rock = -15.-9.*Arch + 22.*Ease(.36,.9,T);
		return {FMath::CubicInterp(-Half,Tangent,Half,Tangent,T),(17.+8.*Run)*Arch,Rock,.6*Rock};
	}

	// Sei pose per appoggio. Prima cede il bacino, poi il petto e infine il mento.
	// La curva si chiude con la stessa velocità fra l'ultimo e il primo contatto.
	struct FStride
	{
		double Height, Hips, Chest, Chin, Back, Bend;
	};

	FStride Stride(double Step, double Run)
	{
		static constexpr FStride Walk[] = {
			{79.,  0., -5., -15.,  1., -6.}, {73., 10.,  6., -10., -4., -12.},
			{74.,  8., 17.,   3., -5., -8.}, {81.,  1., 12.,   6., -1.,  1.},
			{85., -5., -2.,  -2.,  2.,  6.}, {83., -6., -9., -13.,  3.,  2.}
		};
		static constexpr FStride Sprint[] = {
			{78., 11., 26.,   4., -4., -5.}, {72., 21., 34.,   7., -7., -12.},
			{73., 18., 42.,  16., -7., -8.}, {78., 12., 36.,  17., -4., -1.},
			{83.,  8., 27.,   8., -3.,  4.}, {84.,  6., 23.,   2., -2.,  1.}
		};
		constexpr int32 Count = UE_ARRAY_COUNT(Walk);
		const double V = Step*2.*Count;
		const int32 I = FMath::FloorToInt(V);
		auto Sample = [&](double FStride::* Field)
		{
			auto Value = [&](int32 N)
			{
				const int32 K = (I+N+Count)%Count;
				return FMath::Lerp(Walk[K].*Field,Sprint[K].*Field,Run);
			};
			const double B = Value(0), C = Value(1);
			return FMath::CubicInterp(B,.5*(C-Value(-1)),C,.5*(Value(2)-B),V-I);
		};
		return {Sample(&FStride::Height),Sample(&FStride::Hips),Sample(&FStride::Chest),
			Sample(&FStride::Chin),Sample(&FStride::Back),Sample(&FStride::Bend)};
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
		double RestTime = 1., Settle = 2., Side = 0., Span = 0., HalfStride = 0., StepLead = 0.;
		double Crunch = 0., DoubleTake = 0.;
		bool bLeftCatch = false;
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
			const FVector Desired = Velocity.GetSafeNormal2D();
			// Una sola lettura a zero fra due diagonali non è una nuova partenza.
			const bool bStart = RestTime >= .105 && Target >= 8. && !bFalling;
			RestTime = Target < 8. ? RestTime + Delta : 0.;
			Start = bStart ? 0. : Start + Delta;
			if (bStart)
			{
				Phase = Desired.X > .24 ? .75 : .25;
				Direction = Desired;
			}
			Stop += Delta;
			if (PreviousSpeed > Target + 310.*Delta && Stop > .6 && !bFalling && Speed > 175.)
			{
				Stop = 0.;
				StopPower = Ease(170.,335.,Speed);
			}
			// L'impulso finisce anche se si cambia idea e si torna a correre.
			if (Target > PreviousSpeed + 50.*Delta || bFalling || (Stop > .3 && Target > 85.))
			{
				StopPower = Follow(StopPower,0.,15.,Delta);
			}
			Brake = StopPower * Beat(.00,.195,.275,.455,Stop);
			Crunch = StopPower * Beat(.285,.465,.50,.695,Stop);
			DoubleTake = StopPower * Beat(.49,.70,.825,1.14,Stop);
			Push = Beat(.0,.09,.11,.29,Start);
			StepLead = 0.;
			if (Target > 4.)
			{
				Direction = FMath::Lerp(Direction, Desired, 1.-FMath::Exp(-Delta*16.));
				const double TurnRate = FMath::Abs(Desired.X-Direction.X);
				const double Response = 19.-16.*Ease(.1,.35,TurnRate);
				Side = Follow(Side,Ease(.16,.68,FMath::Abs(Desired.X)),Response,Delta);
				StepLead = FMath::Clamp(1.3*(Desired.X-Direction.X),-.65,.65)*Side;
				// Nel cambio di lato il busto passa per il centro. La distanza fra le
				// scarpe rimane invece quella del passo, anche mentre cambia il segno.
				Span = Follow(Span,FMath::Abs(Desired.X),Response,Delta);
			}
			Settle += Delta;
			const double Threshold = Stop < .45 && StopPower > .3 ? 80. : 8.;
			if (PreviousSpeed > Threshold && Target <= Threshold && !bFalling && Settle > .35)
			{
				Settle = 0.;
				// Richiama per primo il piede che stava sostenendo il peso.
				bLeftCatch = Feet[0].Hold > Feet[1].Hold || (Feet[0].Hold == Feet[1].Hold && Phase < .5);
			}
			if (Target > Threshold || bFalling) { Settle = 2.; }
			PreviousSpeed = Target;
			Speed = Follow(Speed, Target, 19., Delta);
			Move = Follow(Move, Ease(2.,112.,Speed), 18., Delta);
			Run = Follow(Run,Ease(175.,320.,Speed),19.,Delta);
			const double Rate = FMath::Lerp(1.16+.47*Run,1.84+.63*Run,Side);
			HalfStride = (155.+195.*Run)*(.5-.11*Run)/(2.*Rate);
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

	// Il passo è continuo in tempo di gioco. Le articolazioni sopra il bacino
	// hanno un'esposizione a 24 pose/s. Interpoliamo all'istante di campionamento
	// anche se il rendering non cade esattamente sul fotogramma dell'animazione.
	struct FExposure
	{
		struct FJoint
		{
			FQuat Filtered = FQuat::Identity, Exposed = FQuat::Identity, Shown = FQuat::Identity;
		};
		static constexpr double Period = 1./24.;
		double Age = 0.;
		bool bValid = false;
		FJoint Joints[16];

		void Finish(FCompactPose& Pose, const FCompactPoseBoneIndex (&Bones)[16], const FMotion& M)
		{
			// Ordine della catena principale in Build, da spine_01 a hand_r.
			const bool Reset = M.bReset || !bValid;
			bValid = true;
			Age = Reset ? 0. : Age+M.Delta;
			const bool Sample = Age >= Period-1.e-7;
			if (Sample) { Age = FMath::Fmod(Age+1.e-7,Period)-1.e-7; }
			const double Fraction = M.Delta > 0. ? FMath::Clamp(1.-Age/M.Delta,0.,1.) : 0.;
			// A 30 Hz una tenuta intera ripeterebbe una posa ogni cinque frame.
			// Riduciamo la tenuta quando non ci sono due disegni per esposizione.
			const double Hold = 1.-Ease(Period*.50,Period,M.Delta);
			for (int32 I=0; I<UE_ARRAY_COUNT(Joints); ++I)
			{
				FJoint& Joint = Joints[I];
				FTransform& T = Pose[Bones[I]];
				const FQuat Goal = T.GetRotation();
				if (Reset)
				{
					Joint.Filtered = Joint.Exposed = Joint.Shown = Goal;
					continue;
				}
				if (M.Delta <= 0.) { T.SetRotation(Joint.Shown); continue; }
				// Le mani arrivano dopo i gomiti. La testa assorbe il rimbalzo della schiena.
				const double Rate = (I==11 || I==15) ? 21. : I>=5 && I<=7 ? 27. : 34.;
				const FQuat Next = FQuat::Slerp(Joint.Filtered,Goal,1.-FMath::Exp(-Rate*M.Delta));
				if (Sample) { Joint.Exposed = FQuat::Slerp(Joint.Filtered,Next,Fraction); }
				Joint.Filtered = Next;
				Joint.Shown = FQuat::Slerp(Next,Joint.Exposed,Hold);
				T.SetRotation(Joint.Shown);
			}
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
		FExposure& Timing;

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

		FStep StepAt(bool Left, double Phase, double Shift) const
		{
			// Il raccordo fra due pose complete evita di anticipare lo stacco
			// a metà appoggio durante il passaggio alla corsa.
			const FStep Straight = BlendStep(StraightStep(Phase,false),StraightStep(Phase,true),M.Run);
			FStep Step = BlendStep(Straight,SideStep(Phase,M.Run,M.HalfStride),M.Side);
			const double Plant = Ease(.03,.135,M.Settle);
			const double Weight = M.Move*(M.Settle < 1. ? 1.-Plant : 1.);
			const double ForwardStep = Ease(-.15,.85,M.Direction.Y);
			const double Rock = Weight * FMath::Lerp(.35*M.Direction.Y + .65*ForwardStep,1.,M.Side);
			const double Turn = FMath::Max(0.,Left ? Shift : -Shift);
			const bool bFirst = Left == M.bLeftCatch;
			const double Hop = bFirst ? Beat(.085,.20,.205,.345,M.Settle) : Beat(.325,.43,.45,.585,M.Settle);
			const double Tap = Hop*(1.-M.Turn);
			Step.Along *= Weight;
			Step.Lift = Step.Lift*Weight*(.74+.26*ForwardStep) + 10.*Turn +
				Tap*(bFirst ? 10.+10.*M.StopPower : 7.);
			// Dopo una sterzata, in accelerazione, il piede di spinta può essere
			// già molto indietro. Staccarlo prima che la gamba arrivi a fine corsa.
			if (!M.bReset && M.Run > .05 && Phase < .44 && M.Stop > .35)
			{
				const FVector Rear = World.InverseTransformPosition(M.Feet[Left ? 0 : 1].Contact.Heel);
				const double Early = Beat(.05,.4,.8,1.,M.Run)*(1.-Ease(.32,.44,Phase));
				Step.Lift = FMath::Max(Step.Lift,6.*Early*Ease(31.,49.,-Rear.Y));
			}
			// Se cambia lato alla fine del passo, la scarpa resta libera finché
			// l'altra gamba termina la spinta.
			if (Phase > .70 && Step.Along > 0.)
			{
				Step.Lift += 9.*FMath::Abs(M.StepLead)*Ease(.7,.9,Phase);
			}
			const double Heel = (bFirst ? 20.*M.StopPower : -12.)*Tap - 15.*Turn;
			Step.Pitch = Step.Pitch*Rock + Heel;
			Step.Tip = Step.Tip*Rock + Heel;
			return Step;
		}

		FTarget Foot(bool Left, FStep Step, double Shift, double Squash)
		{
			const double S = Left ? 1. : -1.;
			const auto FootBone = Bone(Left ? TEXT("foot_l") : TEXT("foot_r"));
			const auto Ball = Bone(Left ? TEXT("ball_l") : TEXT("ball_r"));
			const auto& Ankle0 = Rest(FootBone);
			const auto& Ball0 = Rest(Ball);
			const FVector Natural = (Ball0.GetLocation()-Ankle0.GetLocation()).GetSafeNormal2D();
			const double LiftTurn = FMath::Max(0.,S*Shift);
			const double Still = 1.-M.Move;
			// Durante il richiamo si torna alla distanza di riposo prima del contatto.
			const double Gather = M.Brake * Still * (M.Settle < 1. ? 1.-Ease(.125,.295,M.Settle) : 1.);
			const double Side = M.Side * M.Move;
			const double Width = 12.5 - M.Move*(5.+M.Run) + 2.8*Gather
				+ Side*M.Span*M.HalfStride;
			const double Across = S*Width + M.Direction.X*Step.Along + M.StepLead*FMath::Max(0.,Step.Along);
			const double Along = Step.Along * M.Direction.Y;
			FVector Point = X*Across + Y*(S*7.*Still + Gather*(S*9.+5.) + Along);
			double Rise = Step.Lift;
			double Pitch = Step.Pitch;
			double Tip = Step.Tip;
			const double Fold = Ease(.10,.30,M.Flight)*(1.-Ease(.50,.78,M.Flight));
			const double Reach = 1.-Ease(.44,.77,M.Flight);
			const FVector InAir = FVector(S*13.,Left ? 4.+12.*Fold : -5.-25.*Reach,0.);
			Point = FMath::Lerp(Point, InAir, M.Air);
			Rise = FMath::Lerp(Rise, Left ? 32.*Fold : 27.*Reach, M.Air);
			Pitch = FMath::Lerp(Pitch, Left ? -28.*Fold : -58.*Reach, M.Air);
			Tip = FMath::Lerp(Tip, Left ? -23.*Fold : -47.*Reach, M.Air);
			const double ToeOut = S*(8.+Still*(Left ? 6. : 15.) + 6.*Squash) + 14.*Side*M.Direction.X;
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
			const double Contact = (1.-Ease(1.5,3.8,Rise)) * (1.-M.Air);
			auto WorldPoint = [&](const FVector& Local) { return World.TransformPosition(Point + Local); };
			FVoxShoe::FPoints Now{WorldPoint(P.Heel),WorldPoint(P.Toe),WorldPoint(P.Sole),WorldPoint(P.Rear)};
			// Conserva il contatto dello stesso tassello fra due pose, anche quando
			// la scarpa si flette o ruota. Il piede libero ritrova la propria traiettoria.
			const auto& Last = State.Contact;
			FVector Anchor = Last.Heel - Now.Heel;
			if (P.Rear.Z < P.Heel.Z) { Anchor = Last.Rear - Now.Rear; }
			if (P.Sole.Z < P.Heel.Z-.01) { Anchor = Last.Sole - Now.Sole; }
			if (P.Toe.Z < P.Sole.Z) { Anchor = Last.Toe - Now.Toe; }
			const double Grip = Contact*State.Hold;
			const double Release = M.Settle < .6 ? 8.+22.*Ease(.135,.23,M.Settle) : 7.+10.*Ease(2.,11.,Rise);
			FVector Offset = FMath::Lerp(State.Offset*FMath::Exp(-Release*M.Delta),Anchor,Grip);
			Offset.Z = 0.;
			// Il limite è la portata della gamba, non la distanza dalla traiettoria
			// teorica. Così un'inversione non trascina il piede insieme al bacino.
			const FVector Hip(S*10.,0.,0.);
			FVector Local = Point + World.InverseTransformVectorNoScale(Offset);
			// Nell'inversione il piede avanzato può passare davanti all'altro,
			// con tanto più spazio quanto più il tallone è lontano dal bacino.
			const double Cross = 14.*Side*Ease(12.,35.,Local.Y);
			Local.X = S*FMath::Max(3.-Cross,S*Local.X);
			if (Rise < 2.7)
			{
				Local = Hip + (Local-Hip).GetClampedToMaxSize2D(47.);
			}
			Offset = World.TransformVectorNoScale(Local-Point);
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

		void Arm(bool Left, double Recoil, double RestWeight, double Breath, double SwingYaw)
		{
			const double S = Left ? 1. : -1.;
			const auto Shoulder = Bone(Left ? TEXT("clavicle_l") : TEXT("clavicle_r"));
			const auto Upper = Bone(Left ? TEXT("upperarm_l") : TEXT("upperarm_r"));
			const auto Lower = Bone(Left ? TEXT("lowerarm_l") : TEXT("lowerarm_r"));
			const auto Hand = Bone(Left ? TEXT("hand_l") : TEXT("hand_r"));
			const double C = Tau*M.Phase + (Left ? UE_DOUBLE_PI : 0.);
			const double SwingArc = FMath::Cos(C-.12);
			const double Throw = SwingArc*(1.22-.22*SwingArc*SwingArc);
			const double Drag = FMath::Cos(C-.81);
			const double Trail = FMath::Sin(C-.52);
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
			const double Rise = 3. + 2.8*Breath + Wind*(7.+6.*Throw+3.*Trail) + Cue*(8.+8.*M.Accent)
				+ 13.*M.Air + 9.*Panic + Left*3.*RestWeight;
			const FQuat Clavicle = Rotate(Y,-S*Rise)*Rotate(Z,S*(3.+7.*Wind*Throw));
			FTransform Joint = Attach(Shoulder);
			Joint.SetRotation((Stance(0.,0.,SwingYaw) * Clavicle * Rest(Shoulder).GetRotation()).GetNormalized());
			Put(Shoulder,Joint);
			// Il gomito disegna un arco. Il polso si distende dopo il punto basso,
			// il braccio arretrato apre le dita prima di tornare in avanti.
			double UpperAngle = (Left ? -16. : -14.)*RestWeight +
				Wind*(-12.+51.*Throw+5.*Trail) + Run*(-15.+17.*Throw) - 31.*M.Push - 21.*Recoil;
			double Elbow = (Left ? 67. : 23.)*RestWeight + Wind*(37.+23.*Drag+11.*Trail) +
				Run*(35.-9.*Drag) + 10.*Breath + 24.*Recoil;
			double Open = (Left ? 30. : 10.)*RestWeight + Wind*(18.+8.*Trail+5.*Throw*Throw) +
				8.*Run + 23.*Recoil;
			double Cross = (Left ? 17. : 7.) * RestWeight + Wind*(11.+9.*Drag);
			double Roll = -10. + (22.+20.*Trail)*Wind + 26.*Run;
			double Palm = -5.*Breath + Wind*(24.*FMath::Sin(C-1.10)-6.) - 24.*Panic;
			double Curl = .22 + .1*Breath + (.16+.13*Drag)*Wind + .42*Run;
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
			// Nel chassé il braccio esterno si allunga per fare da contrappeso.
			const double Skate = M.Side*Wind;
			const double Lead = FMath::Clamp(.5 + .68*S*M.Direction.X,0.,1.);
			const double SwingOut = FMath::Sin(Tau*M.Phase-.6)*S;
			UpperAngle = FMath::Lerp(UpperAngle,-40.+84.*Lead+22.*SwingOut,Skate);
			Elbow = FMath::Lerp(Elbow,21.+57.*Lead-12.*SwingOut,Skate);
			Open = FMath::Lerp(Open,70.-30.*Lead+10.*SwingOut,Skate);
			Cross = FMath::Lerp(Cross,-21.+34.*Lead,Skate);
			Palm += Skate*(18.-38.*Lead);
			// Prima le mani si aprono sfalsate, poi finiscono dietro la schiena
			// nel contraccolpo. Il polso destro rimane sospeso un istante.
			const double Brace = M.StopPower*(Left ? Beat(.025,.19,.28,.46,M.Stop) : Beat(.04,.25,.32,.49,M.Stop));
			const double SwingBack = M.StopPower*Beat(.32,.505,.54,.75,M.Stop);
			UpperAngle = FMath::Lerp(UpperAngle,Left ? 108. : 59.,Brace);
			Elbow = FMath::Lerp(Elbow,Left ? 31. : 28.,Brace);
			Open = FMath::Lerp(Open,Left ? 27. : 54.,Brace);
			Cross = FMath::Lerp(Cross,-16.,Brace);
			Roll = FMath::Lerp(Roll,-48.,Brace);
			UpperAngle = FMath::Lerp(UpperAngle,Left ? -56. : -73.,SwingBack);
			Elbow = FMath::Lerp(Elbow,Left ? 34. : 14.,SwingBack);
			Open = FMath::Lerp(Open,Left ? 42. : 34.,SwingBack);
			UpperAngle = FMath::Lerp(UpperAngle,Left ? -22. : 16.,M.DoubleTake);
			Elbow = FMath::Lerp(Elbow,Left ? 38. : 108.,M.DoubleTake);
			Open = FMath::Lerp(Open,Left ? 38. : 26.,M.DoubleTake);
			Cross = FMath::Lerp(Cross,Left ? 9. : -24.,M.DoubleTake);
			Palm -= 23.*SwingBack + (Left ? 0. : 29.)*M.DoubleTake;
			Roll -= (Left ? 0. : 71.)*M.DoubleTake;
			Curl *= 1.-.77*FMath::Max(Skate,M.DoubleTake);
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
			const FStride Arc = Stride(Step,M.Run);
			const double Straight = Move*(1.-M.Side);
			double Height = FMath::Lerp(82.+.72*Breathe,Arc.Height,Move);
			const double Skate = M.Side*Move;
			const double Drive = Skate*M.Direction.X;
			const double Skip = FMath::Cos(2.*Cycle-.88);
			Height = FMath::Lerp(Height,74.9-4.1*Skip,Skate);
			Height -= 7.8*M.Push + 9.*M.Brake + 16.*Land + 3.8*M.Turn + 1.8*Talk*M.Accent
				+ 15.*M.Crunch - 2.5*M.DoubleTake;
			Height += 1.8*Beat(.28,.46,.48,.72,M.Landing);
			const double HipsYaw = 9.*Pause + (11.*Move+4.*Straight)*Sweep - 14.*M.Twist - 13.*M.Air
				- 16.*Drive + 12.*M.Brake - 9.*M.Crunch;
			const double Roll = 4.*Pause - (4.*Move+3.*Straight)*Weight + 5.*Swivel - 4.*Skate*Weight - 6.*M.DoubleTake;
			const double Lateral = 3.8*Pause + Move*Weight*(5.6-2.6*M.Run+2.4*Skate) - 3.2*Swivel
				- 6.*M.Brake - 5.*M.Crunch + 2.*M.DoubleTake;
			const double Back = FMath::Lerp(-1.5,Arc.Back,Straight) + 4.*M.Brake - 8.*M.Crunch - 4.*Land;
			const FQuat HipSpin = Stance(FMath::Lerp(1.,Arc.Hips,Straight)-8.*M.Brake+11.*M.Crunch,Roll,HipsYaw);
			// Una falcata in corsa ha una fase di volo. Partenza, frenata e inversione
			// hanno sempre un appoggio, anche se due gesti sollevano piedi diversi.
			const double Opposite = FMath::Frac(T+.5);
			FStep L = StepAt(true,T,Swivel), R = StepAt(false,Opposite,Swivel);
			const double Common = FMath::Min(L.Lift,R.Lift) * (1.-M.Run);
			L.Lift -= Common;
			R.Lift -= Common;
			const FTarget Goals[] = {Foot(true,L,Swivel,Land),Foot(false,R,Swivel,Land)};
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

			const double Quip = Beat(.13,.25,.285,.53,M.Phrase)*Talk;
			const double Glance = FMath::Sin(1.37*M.Clock + .3);
			const double Lean = FMath::Lerp(FMath::Lerp(3.5,Arc.Chest,Move),
				6.+11.*M.Direction.Y+4.*Skip,Skate)*(1.-M.Brake)
				+ 15.*Sneak - 38.*M.Brake + 40.*M.Crunch - 8.*M.DoubleTake
				+ 29.*Land + 12.*M.Air + 11.*Quip - 2.5*Breathe;
			const double ChestRoll = -5.*Pause + 6.*Move*Weight + 5.*Straight*FMath::Sin(Cycle-.52) + 4.*Swivel + 10.*M.Air + 7.*Talk*M.SwingSide
				+ 23.*Drive - 9.*M.Brake + 12.*M.Crunch - 9.*M.DoubleTake;
			const double Yaw = -12.*Pause - (21.*Move+8.*Run)*(1.-.76*Skate)*FMath::Cos(Cycle-.51) + 10.*M.Twist
				+ 24.*M.Air + 12.*Talk*M.SwingSide + 21.*M.Brake - 12.*M.Crunch + 22.*M.DoubleTake - 32.*Drive;
			static const FName Spine[] = {TEXT("spine_01"),TEXT("spine_02"),TEXT("spine_03"),TEXT("spine_04"),TEXT("spine_05")};
			for (int32 I=0; I<5; ++I)
			{
				const double W = (I+1)/5.;
				// La zona lombare si incurva mentre il petto si raddrizza.
				const double Curve = 4.*W*(1.-W)*Straight;
				const FQuat Bow = Stance(Arc.Bend*Curve,-5.*Weight*Curve,0.);
				Orient(Bone(Spine[I]),Bow*FQuat::Slerp(HipSpin,Stance(Lean,ChestRoll,Yaw),W));
			}
			const double Chin = -4.*Pause + Arc.Chin*Straight - 5.*Skate
				+ 10.*M.Push - 19.*M.Brake + 36.*M.Crunch - 6.*M.DoubleTake - 16.*M.Air + 25.*Land + Talk*(21.*M.Accent-15.*Quip+4.*M.Voice);
			const double Look = 38.*M.Twist + Pause*(9.+7.*Glance) + (5.*Move+6.*Straight)*FMath::Cos(Cycle-.91) + 17.*Talk*M.SwingSide
				- 51.*Drive - 35.*M.DoubleTake + 7.*M.Brake;
			const double Tilt = -9.*Pause + 2.8*Breathe + (5.*Move+4.*Straight)*FMath::Sin(Cycle-1.2) + 9.*M.Air + 15.*Quip
				- 11.*Drive + 14.*M.DoubleTake;
			const FQuat Face = Stance(Chin,Tilt,Look);
			Orient(Bone(TEXT("neck_01")),FQuat::Slerp(Stance(Lean,ChestRoll,Yaw),Face,.36));
			Orient(Bone(TEXT("neck_02")),FQuat::Slerp(Stance(Lean,ChestRoll,Yaw),Face,.73));
			Orient(Bone(TEXT("head")),Face);
			for (bool Left : {true,false})
			{
				Arm(Left,Recoil,RestWeight,Breathe,Yaw);
			}
			FCompactPoseBoneIndex UpperBody[16];
			for (int32 I=0; I<UE_ARRAY_COUNT(UpperBody); ++I) { UpperBody[I] = Bone(Required[I+1]); }
			Timing.Finish(Pose,UpperBody,M);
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
		VoxActing::FActorPose Performance{Output.Pose,Motion,GetComponentTransform(),Reference,Current,Exposure};
		Performance.Build();
		return true;
	}

private:
	VoxActing::FMotion Motion;
	VoxActing::FExposure Exposure;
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
