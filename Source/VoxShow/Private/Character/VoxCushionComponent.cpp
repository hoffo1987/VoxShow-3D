#include "VoxCushionComponent.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "KismetProceduralMeshLibrary.h"
#include "StaticMeshResources.h"
#include "VoxShow.h"

namespace
{
	constexpr int32 FoamRows = 9, FoamDepth = 5, FoamLayer = FoamRows*FoamDepth;

	int32 FoamIndex(int32 X, int32 Y, int32 Z)
	{
		return X + FoamRows*Y + FoamLayer*Z;
	}
}

bool UVoxCushionComponent::Fit(UStaticMeshComponent& Core)
{
	UStaticMesh* Model = Core.GetStaticMesh();
	auto* Data = Model ? Model->GetRenderData() : nullptr;
	if (!Data || Data->LODResources.IsEmpty() || !Model->bAllowCPUAccess)
	{
		UE_LOG(LogVoxShow, Error, TEXT("Fodera non leggibile. Rigenerare %s con modelli.ps1"), *GetNameSafe(Model));
		return false;
	}
	const FBox Box = Model->GetBoundingBox();
	Center = Box.GetCenter();
	bRound = Box.GetSize().Z < 26.;
	const int32 Height = bRound ? 5 : 9;
	Spacing = Box.GetSize() / FVector(FoamRows-1, FoamDepth-1, Height-1);
	Nodes.SetNum(FoamLayer*Height);
	for (int32 Z = 0; Z < Height; ++Z)
	for (int32 Y = 0; Y < FoamDepth; ++Y)
	for (int32 X = 0; X < FoamRows; ++X)
	{
		const int32 I = FoamIndex(X,Y,Z);
		Nodes[I].Speed = Nodes[I].Offset = FVector::ZeroVector;
		Nodes[I].Home = Box.Min + Spacing*FVector(X,Y,Z);
		// Collegamenti lungo gli assi e sulle diagonali delle facce per conservare volume.
		for (int32 K = 0; K <= 1; ++K)
		for (int32 J = -1; J <= 1; ++J)
		for (int32 L = -1; L <= 1; ++L)
		{
			const int32 Next = FoamIndex(X+L,Y+J,Z+K);
			if (Next <= I || X+L < 0 || X+L >= FoamRows || Y+J < 0 || Y+J >= FoamDepth ||
				Z+K >= Height || FMath::Abs(L*J*K) > 0) { continue; }
			const FVector Delta = Spacing*FVector(L,J,K);
			Springs.Add({I,Next,Delta.GetSafeNormal(),Delta.Size()});
		}
	}
	const auto& Sections = Data->LODResources[0].Sections;
	for (int32 I = 0; I < Sections.Num(); ++I)
	{
		FPanel& P = Panels.AddDefaulted_GetRef();
		TArray<FVector2D> UV;
		TArray<int32> Indices;
		UKismetProceduralMeshLibrary::GetSectionFromStaticMesh(Model,0,I,P.Rest,Indices,P.Normals,UV,P.Basis);
		if (P.Rest.IsEmpty() || P.Rest.Num() != P.Normals.Num() || P.Rest.Num() != P.Basis.Num()) { return false; }
		CreateMeshSection(I,P.Rest,Indices,P.Normals,UV,{},P.Basis,false);
		SetMaterial(I,Core.GetMaterial(Sections[I].MaterialIndex));
		P.Positions = P.Rest;
		P.BentNormals = P.Normals;
		P.BentBasis = P.Basis;
		P.Binding.Reserve(P.Rest.Num());
		for (const FVector& V : P.Rest)
		{
			const FVector T = ((V-Box.Min)/Spacing).BoundToBox(FVector::ZeroVector,FVector(FoamRows-1,FoamDepth-1,Height-1));
			const int32 X = FMath::Min(FoamRows-2, int32(T.X));
			const int32 Y = FMath::Min(FoamDepth-2, int32(T.Y));
			const int32 Z = FMath::Min(Height-2, int32(T.Z));
			P.Binding.Add({FoamIndex(X,Y,Z), T-FVector(X,Y,Z)});
			// Una sonda per nodo esterno, sulla stoffa e non sulla scatola di collisione.
			auto& N = Nodes[FoamIndex(FMath::RoundToInt(T.X),FMath::RoundToInt(T.Y),FMath::RoundToInt(T.Z))];
			if (!N.bSurface || FVector::DistSquared(V,Center) > FVector::DistSquared(N.Surface,Center))
			{
				N.bSurface = true;
				N.Surface = V;
			}
		}
	}
	return !Panels.IsEmpty();
}

void UVoxCushionComponent::Pinch(FVector WorldPoint)
{
	bHeld = true;
	Tension = 0.f;
	Idle = 0.;
	ImpactPeak = 0.;
	GripLocation = GetComponentTransform().InverseTransformPosition(WorldPoint);
	PinchAxis = bRound ? ((GripLocation-Center)*FVector(0,1,1)).GetSafeNormal() : FVector::YAxisVector;
	if (PinchAxis.IsNearlyZero()) { PinchAxis = FVector::YAxisVector; }
	for (auto& N : Nodes)
	{
		const FVector Radial = FVector::VectorPlaneProject(N.Home-GripLocation,PinchAxis);
		const double Side = FVector::DotProduct(N.Home-Center, PinchAxis);
		N.Grip = FMath::Exp(-Radial.SizeSquared()/83.);
		const FVector InPlane = FVector::VectorPlaneProject(N.Home-Center,PinchAxis);
		const FVector Fold = bRound ? FVector(0.,InPlane.Y,InPlane.Z)*.36
			: FVector(InPlane.X*.26,0.,InPlane.Z*.34);
		// Pressione delle due dita e raccolta della stoffa verso il punto di presa.
		// Il tessuto si gonfia ai lati della piega.
		N.Target = -(Side*PinchAxis*.82 + Radial*.31 + Fold)*N.Grip
			+ Side*PinchAxis*(.24*FMath::Exp(-FMath::Square((Radial.Size()-11.)/3.8)));
	}
}

void UVoxCushionComponent::LetGo()
{
	bHeld = false;
	Tension = 0.f;
	SinceImpact = 1.;
	ImpactPeak = 0.;
}

void UVoxCushionComponent::Push(const FHitResult& Hit, double Speed)
{
	const FTransform Frame = GetOwner()->GetActorTransform();
	const FVector Where = Frame.InverseTransformPosition(Hit.ImpactPoint);
	FVector Normal = Frame.InverseTransformVectorNoScale(Hit.ImpactNormal);
	if (FVector::DotProduct(Normal,Where-Center) > 0.) { Normal *= -1.; }
	const double Kick = FMath::Min(238., Speed*.73);
	for (auto& N : Nodes)
	{
		const FVector D = N.Home-Where;
		const FVector Out = FVector::VectorPlaneProject(D,Normal);
		const double Falloff = FMath::Exp(-D.SizeSquared()/154.);
		N.Speed += (Normal+Out*.031)*Kick*Falloff;
		N.Speed = N.Speed.GetClampedToMaxSize(250.);
	}
	if (Speed > 58.) { SinceImpact = 0.; }
	Idle = 0.;
}

void UVoxCushionComponent::FindContacts(UStaticMeshComponent& Core)
{
	const FTransform Frame = Core.GetComponentTransform();
	FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxUpholstery),false,GetOwner());
	const FVector From = Frame.TransformPosition(Center);
	const FCollisionResponseParams Response(Core.GetCollisionResponseToChannels());
	const auto ProbeBox = FCollisionShape::MakeBox(Core.GetStaticMesh()->GetBoundingBox().GetExtent()+FVector(9.));
	const bool bNear = GetWorld()->OverlapBlockingTestByChannel(From,Frame.GetRotation(),ECC_PhysicsBody,ProbeBox,Query,Response);
	const FVector LinearSpeed = Core.GetPhysicsLinearVelocity();
	const FVector Spin = Core.GetPhysicsAngularVelocityInRadians();
	for (auto& N : Nodes)
	{
		if (!N.bSurface) { continue; }
		N.ContactNormal = FVector::ZeroVector;
		if (!bNear) { continue; }
		const FVector Ray = N.Surface+N.Offset-Center;
		const FVector End = From + Frame.TransformVector(Ray+Ray.GetSafeNormal()*3.);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit,From,End,ECC_PhysicsBody,Query,Response) && !Hit.bStartPenetrating)
		{
			N.ContactNormal = Frame.InverseTransformVectorNoScale(Hit.ImpactNormal);
			N.Limit = FVector::DotProduct(Frame.InverseTransformPosition(Hit.ImpactPoint)-N.Surface,N.ContactNormal);
			// La frangia oltre il nucleo frena anche la rotazione al primo contatto.
			// Nessuna spinta quando il nucleo si sta già allontanando o è in quiete.
			const double Pressure = N.Limit-FVector::DotProduct(N.ContactNormal,N.Offset);
			const FVector Approach = LinearSpeed+FVector::CrossProduct(Spin,Hit.ImpactPoint-From);
			const double Closing = -FVector::DotProduct(Approach,Hit.ImpactNormal);
			if (Pressure > 0. && Closing > 24.)
			{
				const double Resistance = Core.GetMass()*FMath::Min(Pressure*860.+Closing*14.,5800.)/Nodes.Num();
				Core.AddForceAtLocation(Hit.ImpactNormal*Resistance,Hit.ImpactPoint);
			}
		}
	}
}

void UVoxCushionComponent::Integrate(double Step, const FVector& Load, const FVector& Spin)
{
	for (auto& N : Nodes)
	{
		const FVector Radius = N.Home-Center;
		N.Force = Load - N.Offset*342. - .48*FVector::CrossProduct(Spin,FVector::CrossProduct(Spin,Radius));
		if (bHeld)
		{
			// Le estremità libere pendono più delle fibre trattenute dalla mano.
			const double Slack = FMath::Min(1., (N.Home-GripLocation).SizeSquared()/700.);
			N.Force += (N.Target*(.86+.44*Tension)-N.Offset)*(190.+2250.*N.Grip);
			N.Force += Load*(.48+.92*Slack-1.65*N.Grip);
		}
	}
	for (const auto& S : Springs)
	{
		auto& A = Nodes[S.A];
		auto& B = Nodes[S.B];
		const FVector Shear = B.Offset-A.Offset;
		const FVector Link = S.Axis*S.Length+Shear;
		const FVector Pull = (Link-Link.GetSafeNormal()*S.Length)*214. + Shear*48.;
		A.Force += Pull;
		B.Force -= Pull;
	}
	const double Damping = FMath::Exp(-Step*19.);
	for (auto& N : Nodes)
	{
		N.Speed = (N.Speed+N.Force*Step)*Damping;
		N.Offset = (N.Offset+N.Speed*Step).GetClampedToMaxSize(6.6);
		if (N.bSurface && !N.ContactNormal.IsZero())
		{
			const double DepthIn = N.Limit-FVector::DotProduct(N.Offset,N.ContactNormal);
			if (DepthIn > 0.)
			{
				N.Offset += N.ContactNormal*FMath::Min(DepthIn,1.25);
				N.Speed -= N.ContactNormal*FMath::Min(0.,FVector::DotProduct(N.Speed,N.ContactNormal));
			}
		}
	}
	// Limite di taglio per impedire che la fodera si rovesci sugli spigoli.
	for (const auto& S : Springs)
	{
		if (S.Length > 5.1) { continue; }
		auto& A = Nodes[S.A];
		auto& B = Nodes[S.B];
		const FVector Delta = B.Offset-A.Offset;
		const FVector Trim = (Delta-Delta.GetClampedToMaxSize(S.Length*.68))*.5;
		A.Offset += Trim;
		B.Offset -= Trim;
	}
}

bool UVoxCushionComponent::Advance(UStaticMeshComponent& Core, double Seconds)
{
	if (Seconds <= UE_SMALL_NUMBER) { return true; }
	const double Dt = FMath::Min(Seconds,.067);
	const FQuat Orientation = Core.GetComponentQuat();
	const FVector Speed = Core.GetPhysicsLinearVelocity();
	const FVector Gravity(0.,0.,GetWorld()->GetGravityZ());
	const FVector Apparent = Gravity-(Speed-LastVelocity)/Seconds;
	LastVelocity = Speed;
	const FVector Load = Orientation.UnrotateVector(Apparent.GetClampedToMaxSize(3400.))*(bHeld ? .83 : .24);
	const FVector Spin = Orientation.UnrotateVector(Core.GetPhysicsAngularVelocityInRadians());
	FindContacts(Core);
	const int32 Steps = FMath::CeilToInt(Dt*144.);
	for (int32 I = 0; I < Steps; ++I) { Integrate(Dt/Steps,Load,Spin); }
	Skin();
	SinceImpact += Dt;
	if (SinceImpact < .16) { ImpactPeak = FMath::Max(ImpactPeak,Deflection); }
	// Conserva l'appoggio raggiunto senza aggiornare i buffer di una fodera ferma.
	Idle = bHeld || Core.IsAnyRigidBodyAwake() ? 0. : Idle+Dt;
	return Idle < .65;
}

void UVoxCushionComponent::Restore()
{
	LetGo();
	LastVelocity = FVector::ZeroVector;
	ImpactPeak = Idle = 0.;
	SinceImpact = 1.;
	for (auto& N : Nodes) { N.Offset = N.Speed = FVector::ZeroVector; }
	Skin();
}

void UVoxCushionComponent::Skin()
{
	// Derivate centrate ai nodi. La stessa trasformazione per tutte le isole UV
	// mantiene le normali continue lungo le cuciture e le bande colorate.
	const int32 Height = Nodes.Num()/FoamLayer;
	for (int32 I = 0; I < Nodes.Num(); ++I)
	{
		auto& N = Nodes[I];
		auto Derivative = [&](int32 Stride, int32 Count, double Unit)
		{
			const int32 Coord = I/Stride%Count;
			const int32 A = Coord == 0 ? I : I-Stride;
			const int32 B = Coord == Count-1 ? I : I+Stride;
			return (Nodes[B].Offset-Nodes[A].Offset)/((B-A)/Stride*Unit);
		};
		N.Dx = FVector::XAxisVector+Derivative(1,FoamRows,Spacing.X);
		N.Dy = FVector::YAxisVector+Derivative(FoamRows,FoamDepth,Spacing.Y);
		N.Dz = FVector::ZAxisVector+Derivative(FoamLayer,Height,Spacing.Z);
	}
	Deflection = Dent = 0.;
	for (int32 I = 0; I < Panels.Num(); ++I)
	{
		auto& P = Panels[I];
		for (int32 J = 0; J < P.Rest.Num(); ++J)
		{
			const FCell& Cell = P.Binding[J];
			const FVector F = Cell.Blend;
			auto Sample = [&](FVector FPoint::* Field)
			{
				auto Row = [&](int32 K)
				{
					const int32 A = Cell.First+K;
					return FMath::Lerp(Nodes[A].*Field,Nodes[A+1].*Field,F.X);
				};
				return FMath::Lerp(FMath::Lerp(Row(0),Row(FoamRows),F.Y),FMath::Lerp(Row(FoamLayer),Row(FoamLayer+FoamRows),F.Y),F.Z);
			};
			const FVector Delta = Sample(&FPoint::Offset);
			const FVector X = Sample(&FPoint::Dx), Y = Sample(&FPoint::Dy), Z = Sample(&FPoint::Dz);
			const FVector N = P.Normals[J], T = P.Basis[J].TangentX;
			P.Positions[J] = P.Rest[J]+Delta;
			P.BentNormals[J] = ((Y^Z)*N.X+(Z^X)*N.Y+(X^Y)*N.Z).GetSafeNormal();
			P.BentBasis[J].TangentX = (X*T.X+Y*T.Y+Z*T.Z).GetSafeNormal();
			Deflection = FMath::Max(Deflection,Delta.Size());
			if (bHeld)
			{
				const FVector R = P.Rest[J]-GripLocation;
				if (FVector::VectorPlaneProject(R,PinchAxis).SizeSquared() < 36.)
				{
					const double Side = FMath::Sign(FVector::DotProduct(P.Rest[J]-Center,PinchAxis));
					Dent = FMath::Max(Dent,-Side*FVector::DotProduct(Delta,PinchAxis));
				}
			}
		}
		UpdateMeshSection(I,P.Positions,P.BentNormals,{},{},P.BentBasis);
	}
}
