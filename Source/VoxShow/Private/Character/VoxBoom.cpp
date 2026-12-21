#include "VoxBoom.h"
#include "VoxCable.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/HitResult.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#endif

namespace VoxBoom
{
	// Spazio comune delle quattro mesh importate. Nel modello Blender si aggiungono
	// 0,9 a X e 2,5 a Y, poi l'importatore cambia il segno di Y. La rotazione di 90°
	// nella sala è già nella trasformazione del morsetto.
	const FVector Base(30.9,-2.5,46);
	const FVector Hinge(14.9,-2.5,85);
	const FVector Wrist(-24.1,-2.5,72);
	const FVector2D Home(55,26);

	// Le tre anse libere tra i passacavi si piegano sul retro, fuori dal piano dei
	// perni. La freccia ha derivata nulla ai capi, dove il filo entra nella guida.
	// La lunghezza imposta è quella della spezzata che genera effettivamente il tubo.
	void Bend(TArray<FVector>& Path, FVector P1, FVector P2, FVector End, double Length = 0.)
	{
		constexpr int32 Steps = 20;
		const int32 Start = Path.Num()-1;
		const FVector P0 = Path[Start];
		for (int32 I=1; I<=Steps; ++I)
		{
			const double T = double(I)/Steps;
			const double S = 1.-T;
			Path.Add(P0*(S*S*S) + P1*(3.*T*S*S) + P2*(3.*T*T*S) + End*(T*T*T));
		}
		if (Length == 0.) { return; }
		// In queste tre tratte i quattro punti di controllo giacciono sullo stesso
		// piano XZ. La lunghezza cresce quindi monotonamente con la freccia.
		double Min = 0., Max = 8.;
		for (int32 Pass=0; Pass<17; ++Pass)
		{
			const double Sag = (Min+Max)*.5;
			double Total = 0.;
			for (int32 I=1; I<=Steps; ++I)
			{
				const double T = double(I)/Steps;
				Path[Start+I].Y = P0.Y - Sag*FMath::Square(4.*T*(1.-T));
				Total += FVector::Distance(Path[Start+I-1],Path[Start+I]);
			}
			if (Total < Length) { Min = Sag; }
			else { Max = Sag; }
		}
	}

	FVector SolveElbow(const FVector& Span)
	{
		// Intersezione dei cerchi di raggio AB e BC, gomito sopra la congiungente.
		const double D = Span.Size();
		const double AB2 = (Hinge-Base).SizeSquared();
		const double BC2 = (Wrist-Hinge).SizeSquared();
		const double Along = (D*D+AB2-BC2)/(2.*D);
		const double Rise = FMath::Sqrt(AB2-Along*Along);
		return Base + (Span*Along+FVector(Span.Z,0,-Span.X)*Rise)/D;
	}

	TArray<FVector> Route(const FVector& Joint, const FVector& End)
	{
		// La porzione diritta attraversa le due fascette a 8,2 cm dai fulcri.
		// Ne prolunghiamo l'asse di 9 mm oltre ciascun foro prima della curva.
		const FVector Rear(0,-3.7,0);
		const FVector First = (Joint-Base).GetSafeNormal();
		const FVector Second = (End-Joint).GetSafeNormal();
		const FVector Inlet = Base + First*7.3 + Rear;
		const FVector Left = Joint - First*7.3 + Rear;
		const FVector Right = Joint + Second*7.3 + Rear;
		const FVector Outlet = End - Second*7.3 + Rear;
		const FVector Loop = End + FVector(0,-3.7,-4.5);
		TArray<FVector> Path;
		Path.Reserve(128);
		Path.Add({30.9,-3.5,11.7});
		Bend(Path,{30.9,-7.35,11.7},{30.9,-4.5,14.4},{30.9,-4.5,17});
		Path.Add({30.9,-4.5,39.4});
		Bend(Path,{30.9,-4.5,40.8},{30.9,-6.2,41.6},{30.9,-6.2,43});
		Bend(Path,{30.9,-6.2,46.6},Inlet - First*3.6,Inlet,10.6);
		Path.Add(Left);
		Bend(Path,Left + First*3.3,Right - Second*3.3,Right,13.8);
		Path.Add(Outlet);
		Bend(Path,Outlet + Second*3.3,Loop + FVector(3.3,0,1.155),Loop,11.3);
		Bend(Path,End + FVector(-3,-3.7,-5.55),End + FVector(-5,0,-6.3),End + FVector(-5,0,-3.4));
		Path.Add(End + FVector(-5,0,-1));

		return Path;
	}
}

void FVoxBoom::Assemble(UStaticMeshComponent& Clamp, UStaticMeshComponent& Rocker, UStaticMeshComponent& Forearm,
	UStaticMeshComponent& Microphone, UMaterialInterface& Rubber)
{
	Rest = Clamp.GetRelativeTransform();
	Lower = &Rocker;
	Upper = &Forearm;
	Head = &Microphone;
	auto* Lead = NewObject<UProceduralMeshComponent>(Clamp.GetOwner(),NAME_None,RF_Transient);
	Lead->SetupAttachment(&Clamp);
	Lead->SetCanEverAffectNavigation(false);
	Lead->SetGenerateOverlapEvents(false);
	Lead->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Lead->SetMaterial(0,&Rubber);
	Lead->RegisterComponent();
	Cable = Lead;
	Reset();
}

void FVoxBoom::Pose(bool bReset)
{
	if (!Lower.IsValid() || !Upper.IsValid() || !Head.IsValid() || !Cable.IsValid()) { return; }
	const FVector Span(-Position.X,0,Position.Y);
	const FVector Joint = VoxBoom::SolveElbow(Span);
	const FVector End = VoxBoom::Base + Span;
	const ETeleportType Mode = bReset ? ETeleportType::TeleportPhysics : ETeleportType::None;
	auto Fit = [&](UStaticMeshComponent& Part, FVector A, FVector B, FVector NewA, FVector NewB)
	{
		const FQuat Turn = FQuat::FindBetweenNormals((B-A).GetSafeNormal(),(NewB-NewA).GetSafeNormal());
		// La stessa trasformazione rigida porta sia la mesh sia le sue UCX sui perni.
		const FTransform Offset(Turn,NewA-Turn.RotateVector(A));
		Part.SetRelativeTransform(bReset ? Rest : Offset*Rest,false,nullptr,Mode);
	};
	Fit(*Lower.Get(),VoxBoom::Base,VoxBoom::Hinge,VoxBoom::Base,Joint);
	Fit(*Upper.Get(),VoxBoom::Hinge,VoxBoom::Wrist,Joint,End);
	Head->SetRelativeTransform(bReset ? Rest : FTransform(End-VoxBoom::Wrist)*Rest,false,nullptr,Mode);
	Length = VoxCable::Tube(*Cable.Get(),VoxBoom::Route(Joint,End),.32);
}

FVector FVoxBoom::VoiceTarget() const
{
	return Head.IsValid() ? VoiceTarget(*Head.Get()) : FVector::ZeroVector;
}

FVector FVoxBoom::VoiceTarget(const UStaticMeshComponent& Microphone)
{
	return Microphone.GetComponentTransform().TransformPosition({-29.1,-2.5,86});
}

FVector FVoxBoom::ReaderMark(const UStaticMeshComponent& Microphone, double Floor)
{
	// 40 cm dietro la capsula e 36 verso il leggio. La scala del giunto
	// orienta il segno verso il lato corretto anche negli studi 05–08.
	FVector Mark = VoiceTarget(Microphone) + Microphone.GetComponentTransform().TransformVector({-36.,40.,0.});
	Mark.Z = Floor;
	return Mark;
}

FVector FVoxBoom::Elbow() const
{
	return Lower.IsValid() ? Lower->GetComponentTransform().TransformPosition(VoxBoom::Hinge) : FVector::ZeroVector;
}

void FVoxBoom::Take(const FHitResult& Hit)
{
	auto* Part = Cast<UStaticMeshComponent>(Hit.GetComponent());
	if (!Part || (Part != Lower.Get() && Part != Upper.Get())) { return; }
	Grip = Part;
	Contact = Part->GetComponentTransform().InverseTransformPosition(Hit.ImpactPoint);
}

void FVoxBoom::Adjust(FVector Eye, FVector Sight, int32 Wheel, int32 Extension, double Seconds)
{
	if (!Grip.IsValid()) { return; }
	const FVector Reach = Grip->GetComponentTransform().TransformPosition(Contact)-Eye;
	if (Reach.SizeSquared() > 235.*235. || FVector::DotProduct(Reach,Sight) <= 0.)
	{
		Release();
		return;
	}
	const double Dt = FMath::Clamp(Seconds,0.,.1);
	Target.X = FMath::Clamp(Target.X + 16.*Extension*Dt,46.,62.);
	Target.Y = FMath::Clamp(Target.Y + 2.*Wheel,16.,36.);
	if (Target == Position && Speed.IsZero()) { return; }
	// Risposta a smorzamento critico integrata in forma chiusa per ogni asse.
	constexpr double Rate = 22.;
	const double Decay = FMath::Exp(-Rate*Dt);
	const FVector2D Offset = Position-Target;
	const FVector2D Force = Speed+Offset*Rate;
	Position = Target+(Offset+Force*Dt)*Decay;
	Speed = (Speed-Force*(Rate*Dt))*Decay;
	if (Position.Equals(Target,.001) && Speed.IsNearlyZero(.01))
	{
		Position = Target;
		Speed = FVector2D::ZeroVector;
	}
	Pose(false);
}

void FVoxBoom::Release()
{
	Grip.Reset();
	Target = Position;
	Speed = FVector2D::ZeroVector;
}

void FVoxBoom::Reset()
{
	Position = VoxBoom::Home;
	Release();
	Pose(true);
}

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxBoomGeometryTest, "VoxShow.Studio.Braccio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxBoomGeometryTest::RunTest(const FString& Parameters)
{
	using namespace VoxBoom;
	// Il margine più stretto è fra il bordo laterale del film e la capsula.
	// Usiamo l'ingombro importato di SM_Microfono, compreso il telaio dell'antipop.
	for (double Side : {1., -1.})
	{
		auto* Mic = NewObject<UStaticMeshComponent>();
		Mic->SetWorldTransform(FTransform(FRotator(0,90,0), FVector(108,30*Side,68.5), FVector(Side,1,1)));
		const FVector Mark = FVoxBoom::ReaderMark(*Mic,0.);
		TestTrue(TEXT("il segno segue il leggio nelle due ali"), Mark.Equals({70.5,-35.1*Side,0.},.01));
		const FVector Eye = Mark + FVector(0,0,160);
		const double Limit = (170.4 - Side * Eye.Y) / (421.2 - Eye.X);
		const FVector Corner = Mic->GetComponentTransform().TransformPosition({-35.7,-8.01,86.});
		TestTrue(TEXT("telo libero dal bordo della testata"), Side*(Corner.Y-Eye.Y) > Limit*(Corner.X-Eye.X));
	}
	const FVector RestSpan(-Home.X,0,Home.Y);
	TestTrue(TEXT("il riposo ritrova entrambi i perni"), SolveElbow(RestSpan).Equals(Hinge,1.e-6)
		&& (Base+RestSpan).Equals(Wrist,1.e-6));
	const double AB = FVector::Dist(Base,Hinge), BC = FVector::Dist(Hinge,Wrist);
	double Worst = 0.;
	for (int32 X = 46; X <= 62; ++X)
	{
		for (int32 Z = 16; Z <= 36; ++Z)
		{
			const FVector Span(-X,0,Z);
			const FVector Joint = SolveElbow(Span), End = Base+Span;
			if (Span.Size() <= FMath::Abs(AB-BC) || Span.Size() >= AB+BC || Joint.ContainsNaN()
				|| !FMath::IsNearlyEqual(FVector::Dist(Base,Joint),AB,1.e-6)
				|| !FMath::IsNearlyEqual(FVector::Dist(Joint,End),BC,1.e-6))
			{
				AddError(FString::Printf(TEXT("snodo fuori portata a %d × %d cm"),X,Z));
				return false;
			}
			const TArray<FVector> Path = Route(Joint,End);
			double Total = 0.;
			for (int32 I=1; I<Path.Num(); ++I) { Total += FVector::Distance(Path[I],Path[I-1]); }
			Worst = FMath::Max(Worst,FMath::Abs(Total-133.33));
		}
	}
	TestTrue(FString::Printf(TEXT("cavo da 133,33 cm, errore massimo %.5f cm"),Worst), Worst <= .01);
	return true;
}
#endif
