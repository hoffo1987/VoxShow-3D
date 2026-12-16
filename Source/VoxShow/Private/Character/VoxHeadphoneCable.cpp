#include "VoxHeadphoneCable.h"

#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "VoxCable.h"
#include "VoxStudioProp.h"

namespace VoxHeadphoneCable
{
	// Quote locali in cm dopo l'importazione. Sul rack è libera la presa 13 della
	// fila superiore. Il jack da 3,5 mm è sul padiglione destro, quello da 6,35
	// sul rack o sul controllo d'ascolto dell'asta.
	const FVector Bay(12.6,23.235,113.);
	const FVector Monitor(-11.89,-2.76,76.72);
	const FVector Cup(7.36,10.29367,8.86374);
	const FVector Outlet = FVector(0.,.661614,.749844).GetSafeNormal();
	constexpr double Radius = .18;
	constexpr double Pitch = 4.6;

	void Connector(UProceduralMeshComponent& Part, bool bLarge, UMaterialInterface& Rubber,
		UMaterialInterface& Nickel, UMaterialInterface& Brass)
	{
		const double Length = bLarge ? 4.3 : 3.6;
		const double R = bLarge ? .68 : .43;
		int32 Index = 0;
		auto Sleeve = [&](UMaterialInterface& Material, const TArray<FVector2D>& Profile)
		{
			TArray<FVector> Path;
			TArray<double> Sizes;
			for (const FVector2D& Section : Profile)
			{
				Path.Emplace(Section.X*Length,0.,0.);
				Sizes.Add(Section.Y*R);
			}
			VoxCable::Tube(Part,Path,0.,Index,Sizes);
			Part.SetMaterial(Index++,&Material);
		};
		// Battuta metallica, due ghiere in ottone e pressacavo in gomma a coste.
		Sleeve(Nickel,{{-.04,.4},{.012,.4},{.016,.86},{.036,.96},{.113,.96},{.12,.91}});
		Sleeve(Brass,{{.115,.88},{.123,1.},{.174,1.},{.181,.92}});
		Sleeve(Rubber,{{.173,.89},{.19,.96},{.483,.96},{.50,.90}});
		Sleeve(Brass,{{.49,.89},{.51,.97},{.54,.97},{.552,.86}});
		Sleeve(Rubber,{{.548,.86},{.60,.79},{.64,.72},{.65,.64},{.68,.64},{.69,.71},
			{.74,.69},{.75,.58},{.78,.58},{.79,.65},{.84,.62},{.85,.54},{.88,.54},
			{.89,.59},{.93,.56},{.986,.49},{1.,Radius/R}});
	}

	// Ingombri locali semplificati per le anse. Il ponte davanti al rack resta
	// libero, la parte del cavo che supera il bordo può scendere sul coperchio.
	void Support(FVector& P, bool bRack)
	{
		P.Z = FMath::Max(P.Z,1.);
		if (bRack)
		{
			if (FMath::Abs(P.X)>=32. || FMath::Abs(P.Y)>=32.5 || P.Z>=121.) { return; }
			const double Side = 32.-FMath::Abs(P.X);
			const double Front = 32.5-FMath::Abs(P.Y);
			if (121.-P.Z < FMath::Min(Side,Front)) { P.Z = 121.; }
			else if (Side < Front) { P.X = P.X < 0. ? -32. : 32.; }
			else { P.Y = P.Y < 0. ? -32.5 : 32.5; }
			return;
		}
		const double R = P.Size2D();
		auto KeepOutside = [&](double Size)
		{
			if (R < .0001) { P.X = -Size; return; }
			P.X *= Size/R;
			P.Y *= Size/R;
		};
		if (R < 21.5 && P.Z < 4.) { P.Z = 4.; }
		// Riserva al disco un'altezza maggiore del passo dei nodi. Un tratto
		// teso non deve passare direttamente da sotto a sopra il legno.
		if (P.Z < 70.)
		{
			const double Column = P.Z >= 68. ? 10. : P.Z < 6. ? 6. : 5.;
			if (R < Column) { KeepOutside(Column); }
		}
		else if (R < 24. && P.Z < 76.)
		{
			if (24.-R < 3.-FMath::Abs(P.Z-73.)) { KeepOutside(24.); }
			else { P.Z = P.Z < 73. ? 69.99 : 76.; }
		}
		if (R < 13. && P.Z >= 76. && P.Z < 81.7) { P.Z = 81.7; }
	}
}

void FVoxHeadphoneCable::Assemble(AVoxStudioProp& Phones, UStaticMeshComponent& Bay, UStaticMeshComponent& Monitor,
	UMaterialInterface& Rubber, UMaterialInterface& Nickel, UMaterialInterface& Brass)
{
	Headset = &Phones;
	Rack = &Bay;
	Stand = &Monitor;
	auto Part = [&]()
	{
		auto* Mesh = NewObject<UProceduralMeshComponent>(Bay.GetOwner(),NAME_None,RF_Transient);
		Mesh->SetupAttachment(Bay.GetOwner()->GetRootComponent());
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetCanEverAffectNavigation(false);
		Mesh->SetGenerateOverlapEvents(false);
		Mesh->SetVisibility(false);
		Mesh->RegisterComponent();
		return Mesh;
	};
	Lead = Part();
	Lead->SetMaterial(0,&Rubber);
	Adapter = Part();
	Plug = Part();
	VoxHeadphoneCable::Connector(*Adapter.Get(),true,Rubber,Nickel,Brass);
	VoxHeadphoneCable::Connector(*Plug.Get(),false,Rubber,Nickel,Brass);
}

bool FVoxHeadphoneCable::IsHeadset(const AActor* Item) const
{
	return Item && Item == Headset.Get();
}

FVector FVoxHeadphoneCable::CupSocket() const
{
	return Headset.IsValid() ? Headset->GetActorTransform().TransformPosition(
		CupMotion.TransformPosition(VoxHeadphoneCable::Cup)) : FVector::ZeroVector;
}

EVoxJack FVoxHeadphoneCable::TargetJack() const
{
	if (IsConnected()) { return Active; }
	if (!Headset.IsValid() || !Rack.IsValid() || !Stand.IsValid()) { return EVoxJack::None; }
	const FVector Here = CupSocket();
	const double ToRack = FVector::DistSquared(Here,Rack->GetComponentTransform().TransformPosition(VoxHeadphoneCable::Bay));
	const double ToStand = FVector::DistSquared(Here,Stand->GetComponentTransform().TransformPosition(VoxHeadphoneCable::Monitor));
	if (FMath::Min(ToRack,ToStand)>100.*100.) { return EVoxJack::None; }
	return ToRack < ToStand ? EVoxJack::Rack : EVoxJack::Stand;
}

FVector FVoxHeadphoneCable::Socket() const
{
	const EVoxJack Jack = TargetJack();
	if (Jack == EVoxJack::Rack && Rack.IsValid()) { return Rack->GetComponentTransform().TransformPosition(VoxHeadphoneCable::Bay); }
	if (Jack == EVoxJack::Stand && Stand.IsValid()) { return Stand->GetComponentTransform().TransformPosition(VoxHeadphoneCable::Monitor); }
	return FVector::ZeroVector;
}

FVector FVoxHeadphoneCable::LoopPoint() const
{
	return IsConnected() && Lead.IsValid() ?
		Lead->GetComponentTransform().TransformPosition(Nodes[Segments/2].Point) : FVector::ZeroVector;
}

double FVoxHeadphoneCable::ContactError() const
{
	// Misura sulle mesh effettive. Il primo e l'ultimo anello del filo
	// entrano di mezzo millimetro nei rispettivi pressacavi.
	for (const auto* Part : {Lead.Get(),Adapter.Get(),Plug.Get()})
	{
		if (!Part || Part->IsVisible()!=IsConnected()) { return TNumericLimits<double>::Max(); }
	}
	if (!IsConnected()) { return 0.; }
	const auto* Section = Lead->GetProcMeshSection(0);
	constexpr int32 Ring = VoxCable::Sides+1;
	if (!Section || Section->ProcVertexBuffer.Num()<2*Ring) { return TNumericLimits<double>::Max(); }
	const auto& V = Section->ProcVertexBuffer;
	auto Center = [&](int32 I)
	{
		const FVector Local = (V[I].Position+V[I+VoxCable::Sides/2].Position)*.5;
		return Lead->GetComponentTransform().TransformPosition(Local);
	};
	double Error = FVector::Distance(Adapter->GetComponentLocation(),Socket());
	Error = FMath::Max(Error,FVector::Distance(Plug->GetComponentLocation(),CupSocket()));
	Error = FMath::Max(Error,FVector::Distance(Center(0),Adapter->GetComponentTransform().TransformPosition({4.25,0.,0.})));
	return FMath::Max(Error,FVector::Distance(Center(V.Num()-Ring),Plug->GetComponentTransform().TransformPosition({3.55,0.,0.})));
}

const TCHAR* FVoxHeadphoneCable::Hint() const
{
	if (IsConnected()) { return TEXT("C    Scollega il cavo"); }
	switch (TargetJack())
	{
	case EVoxJack::Rack: return TEXT("C    Collega al rack");
	case EVoxJack::Stand: return TEXT("C    Collega all’asta");
	default: return TEXT("Avvicina le cuffie al rack o all’asta");
	}
}

void FVoxHeadphoneCable::Toggle()
{
	if (IsConnected()) { Disconnect(); return; }
	Active = TargetJack();
	if (IsConnected()) { Step(0.); }
}

void FVoxHeadphoneCable::Disconnect()
{
	Active = EVoxJack::None;
	VisibleLength = Still = 0.;
	for (auto* Part : {Lead.Get(),Adapter.Get(),Plug.Get()})
	{
		if (Part) { Part->SetVisibility(false); }
	}
}

void FVoxHeadphoneCable::Reset()
{
	Disconnect();
	CupMotion = FTransform::Identity;
}

void FVoxHeadphoneCable::Solve(double Dt, FVector End, FVector Out, const FTransform& Cups)
{
	const bool bRack = Active == EVoxJack::Rack;
	FVector Before[Segments];
	const double Loss = FMath::Exp(-5.*Dt);
	for (int32 I=1; I<Segments; ++I)
	{
		auto& N = Nodes[I];
		Before[I] = N.Point;
		N.Velocity = N.Velocity*Loss - FVector::UpVector*(980.*Dt);
		N.Point += N.Velocity*Dt;
	}
	Nodes[Segments].Point = End;
	// Ogni tratto conserva la lunghezza, anche ai capi fissi. Il vincolo fra
	// nodi alterni impedisce che una piega chiuda il cavo su se stesso.
	auto Span = [&](int32 A, int32 B, double Desired, bool bMinimum)
	{
		const FVector Link = Nodes[B].Point-Nodes[A].Point;
		const double Size = Link.Size();
		if (Size < .0001 || (bMinimum && Size >= Desired)) { return; }
		const double Free = A==0 || B==Segments ? 1. : 2.;
		const FVector Delta = Link*((Size-Desired)/(Size*Free));
		if (A>0) { Nodes[A].Point += Delta; }
		if (B<Segments) { Nodes[B].Point -= Delta; }
	};
	for (int32 Pass=0; Pass<10; ++Pass)
	{
		for (int32 I=0; I<Segments; ++I)
		{
			const int32 K = (Pass&1) ? Segments-I-1 : I;
			Span(K,K+1,VoxHeadphoneCable::Pitch,false);
			if (K>0) { Span(K-1,K+1,VoxHeadphoneCable::Pitch*1.6,true); }
		}
		FVector& Relief = Nodes[Segments-1].Point;
		Relief += Out * FMath::Max(0.,.25-FVector::DotProduct(Relief-End,Out));
		// Distanza tra i tratti, non solo tra i nodi. I due jack restano fermi.
		// La piccola tolleranza lascia gioco al rivestimento nei passi successivi.
		if (Pass == 4 || Pass == 8)
		{
			constexpr double Clearance = 2.*VoxHeadphoneCable::Radius+.12;
			for (int32 A=0; A<Segments; ++A)
			for (int32 B=A+3; B<Segments; ++B)
			{
				if (FVector::DistSquared(Nodes[A].Point,Nodes[B].Point) > 12.*12.) { continue; }
				FVector U,V;
				FMath::SegmentDistToSegmentSafe(Nodes[A].Point,Nodes[A+1].Point,
					Nodes[B].Point,Nodes[B+1].Point,U,V);
				const double Gap = FVector::Distance(U,V);
				if (Gap >= Clearance) { continue; }
				FVector Axis = (U-V).GetSafeNormal();
				if (Gap < .0001) { Axis = FVector::CrossProduct(Nodes[A+1].Point-Nodes[A].Point, Nodes[B+1].Point-Nodes[B].Point).GetSafeNormal(UE_SMALL_NUMBER, FVector::UpVector); }
				const FVector Correction = Axis*(.5*(Clearance-Gap));
				if (A > 0) { Nodes[A].Point += Correction; }
				Nodes[A+1].Point += Correction;
				Nodes[B].Point -= Correction;
				if (B+1 < Segments) { Nodes[B+1].Point -= Correction; }
			}
		}
		for (int32 I=1; I<Segments; ++I)
		{
			auto& P = Nodes[I].Point;
			if (FVector::DistSquared(P,Cups.GetLocation()) < 23.*23.)
			{
				FVector Local = Cups.InverseTransformPosition(P);
				const FVector Center(Local.X < 0. ? -7.45 : 7.45,5.82,5.32);
				const FVector Radial = Local-Center;
				if (Radial.SizeSquared() < 5.65*5.65)
				{
					P = Cups.TransformPosition(Center+Radial.GetSafeNormal()*5.65);
				}
			}
			VoxHeadphoneCable::Support(P,bRack);
		}
	}
	for (int32 I=1; I<Segments; ++I)
	{
		Nodes[I].Velocity = ((Nodes[I].Point-Before[I])/Dt).GetClampedToMaxSize(470.);
	}
}

void FVoxHeadphoneCable::Step(double Seconds)
{
	if (!IsConnected()) { return; }
	const bool bRack = Active == EVoxJack::Rack;
	const auto* Source = bRack ? Rack.Get() : Stand.Get();
	if (!Headset.IsValid() || !Source || !Lead.IsValid() || !Adapter.IsValid() || !Plug.IsValid())
	{
		Disconnect();
		return;
	}
	const FTransform& Frame = Source->GetComponentTransform();
	const FTransform Cups = Headset->GetActorTransform().GetRelativeTransform(Frame);
	const FVector SocketPoint = bRack ? VoxHeadphoneCable::Bay : VoxHeadphoneCable::Monitor;
	const FVector Away = bRack ? FVector::YAxisVector : -FVector::XAxisVector;
	const FVector Tip = Cups.TransformPosition(CupMotion.TransformPosition(VoxHeadphoneCable::Cup));
	const FVector Out = Cups.TransformVectorNoScale(CupMotion.TransformVectorNoScale(VoxHeadphoneCable::Outlet));
	// Il primo tratto oltrepassa i ponti del rack oppure il disco di legno dell'asta.
	const FVector Start = SocketPoint+Away*13.6;
	const FVector End = Tip+Out*5.8;
	if (FVector::DistSquared(SocketPoint,Tip)>130.*130. || FVector::DistSquared(Start,End)>137.*137.)
	{
		Disconnect();
		return;
	}
	Plug->SetWorldLocationAndRotation(Frame.TransformPosition(Tip),Frame.TransformVectorNoScale(Out).Rotation());
	if (VisibleLength == 0.)
	{
		Adapter->SetWorldLocationAndRotation(Frame.TransformPosition(SocketPoint),Frame.TransformVectorNoScale(Away).Rotation());
		Lead->SetWorldTransform(Frame);
		for (int32 I=0; I<=Segments; ++I)
		{
			const double T = double(I)/Segments;
			Nodes[I].Point = FMath::Lerp(Start,End,T)+(Away*19.-FVector::UpVector*54.)*FMath::Sin(UE_DOUBLE_PI*T);
			Nodes[I].Velocity = FVector::ZeroVector;
		}
		// Mostrare subito l'ansa appesa anziché farla cadere da una retta tesa.
		for (int32 I=0; I<48; ++I) { Solve(1./120.,End,Out,Cups); }
		for (auto* Part : {Lead.Get(),Adapter.Get(),Plug.Get()}) { Part->SetVisibility(true); }
	}
	else
	{
		const FVector Previous = Nodes[Segments].Point;
		Still = Previous.Equals(End,.005) && LastTip.Equals(Tip,.005) ? Still+Seconds : 0.;
		if (Still>3. || Seconds<=0.) { return; }
		const double Dt = FMath::Min(Seconds,1./15.);
		const int32 Steps = FMath::Max(1,FMath::CeilToInt32(Dt*120.));
		for (int32 I=1; I<=Steps; ++I)
		{
			Solve(Dt/Steps,FMath::Lerp(Previous,End,double(I)/Steps),Out,Cups);
		}
	}
	// Smussa le pieghe lasciando le estremità dentro i due pressacavi.
	TArray<FVector> Path;
	Path.Reserve(3*(Segments+1)+2);
	Path.Add(SocketPoint+Away*4.25);
	for (int32 I=0; I<=Segments; ++I)
	{
		const FVector& P = Nodes[I].Point;
		const FVector In = FMath::Lerp(P,I>0 ? Nodes[I-1].Point : Path[0],.26);
		const FVector Exit = FMath::Lerp(P,I<Segments ? Nodes[I+1].Point : Tip+Out*3.55,.26);
		Path.Add(In);
		Path.Add((In+P*2.+Exit)*.25);
		Path.Add(Exit);
	}
	Path.Add(Tip+Out*3.55);
	VisibleLength = VoxCable::Tube(*Lead.Get(),Path,VoxHeadphoneCable::Radius);
	LastTip = Tip;
}
