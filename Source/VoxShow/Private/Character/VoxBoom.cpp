#include "VoxBoom.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/HitResult.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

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

	double Route(UProceduralMeshComponent& Cable, const FVector& Joint, const FVector& End)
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

		// Sezioni ortogonali al percorso, senza rotazioni improvvise al cambio di
		// curvatura. La cucitura UV segue lo stesso lato fino al serracavo.
		constexpr int32 Sides = 12;
		constexpr int32 Ring = Sides+1;
		const bool bCreate = Cable.GetNumSections() == 0;
		TArray<FVector> Vertices, Normals;
		TArray<FVector2D> UV;
		TArray<FProcMeshTangent> Tangents;
		TArray<int32> Indices;
		const int32 Count = Path.Num()*Ring;
		Vertices.Reserve(Count);
		Normals.Reserve(Count);
		UV.Reserve(Count);
		Tangents.Reserve(Count);
		if (bCreate) { Indices.Reserve((Path.Num()-1)*Sides*6); }
		FVector U = FVector::XAxisVector;
		double Distance = 0.;
		for (int32 I=0; I<Path.Num(); ++I)
		{
			if (I>0) { Distance += FVector::Distance(Path[I],Path[I-1]); }
			const FVector Axis = (Path[FMath::Min(I+1,Path.Num()-1)] - Path[FMath::Max(I-1,0)]).GetSafeNormal();
			const FVector V = FVector::CrossProduct(Axis,U).GetSafeNormal();
			U = FVector::CrossProduct(V,Axis);
			for (int32 J=0; J<=Sides; ++J)
			{
				const double Angle = 2.*UE_DOUBLE_PI*J/Sides;
				const FVector Normal = U*FMath::Cos(Angle)+V*FMath::Sin(Angle);
				Vertices.Add(Path[I]+Normal*.32);
				Normals.Add(Normal);
				Tangents.Emplace(FVector::CrossProduct(Axis,Normal),false);
				UV.Emplace(double(J)/Sides,Distance*.5);
				if (bCreate && I>0 && J<Sides)
				{
					const int32 K = I*Ring+J;
					Indices.Append({K-Ring,K,K-Ring+1,K-Ring+1,K,K+1});
				}
			}
		}
		if (bCreate) { Cable.CreateMeshSection(0,Vertices,Indices,Normals,UV,{},Tangents,false); }
		else { Cable.UpdateMeshSection(0,Vertices,Normals,UV,{},Tangents); }
		return Distance;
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
	// Intersezione dei cerchi di raggio AB e BC. Il gomito resta sempre sopra la
	// congiungente dei due estremi. La corsa esclude l'allineamento delle bielle.
	const FVector Span(-Position.X,0,Position.Y);
	const double D = Span.Size();
	const double AB2 = (VoxBoom::Hinge-VoxBoom::Base).SizeSquared();
	const double BC2 = (VoxBoom::Wrist-VoxBoom::Hinge).SizeSquared();
	const double Along = (D*D+AB2-BC2)/(2.*D);
	const double Rise = FMath::Sqrt(AB2-Along*Along);
	const FVector Joint = VoxBoom::Base + (Span*Along+FVector(Span.Z,0,-Span.X)*Rise)/D;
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
	Length = VoxBoom::Route(*Cable.Get(),Joint,End);
}

FVector FVoxBoom::VoiceTarget() const
{
	return Head.IsValid() ? Head->GetComponentTransform().TransformPosition({-29.1,-2.5,86}) : FVector::ZeroVector;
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
