#include "VoxFoliage.h"

#include "VoxStudioProp.h"
#include "VoxShow.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "StaticMeshResources.h"

FVector FVoxFoliage::FSample::Position(const FTransform& Frame, const FVector& Offset) const
{
	// Stessa flessione e stessa rotazione dei lembi di M_VoxLamina.
	const FVector Motion = Weight * Offset;
	return Frame.TransformPosition(Rest) + Motion + FVector(0.,0.,Twist*(.15*Motion.X-.13*Motion.Y));
}

bool FVoxFoliage::FPlant::Sample(UStaticMesh* Mesh)
{
	auto* Render = Mesh ? Mesh->GetRenderData() : nullptr;
	if (!Render || !Mesh->bAllowCPUAccess || Render->LODResources.IsEmpty()) { return false; }
	const auto& Buffers = Render->LODResources[0].VertexBuffers;
	const auto& UV = Buffers.StaticMeshVertexBuffer;
	if (UV.GetNumTexCoords() < 3) { return false; }

	// Una sonda ogni 2 cm circa. L'indice fa sì che due foglie in contatto
	// conservino due sonde indipendenti. Nessuna sonda su vaso, terra o piede.
	TSet<FIntVector> Cells[Count];
	for (uint32 I = 0; I < UV.GetNumVertices(); ++I)
	{
		const auto Field = UV.GetVertexUV(I,1);
		const int32 Index = FMath::RoundToInt(Field.X)-1;
		if (Index < 0 || Index >= Count || Field.Y < .045 || Field.Y > 1.01) { continue; }
		const FVector Point(Buffers.PositionVertexBuffer.VertexPosition(I));
		if (Point.Z <= 36.) { continue; }
		const FIntVector Cell = FIntVector(FMath::FloorToInt(Point.X*.5),FMath::FloorToInt(Point.Y*.5),FMath::FloorToInt(Point.Z*.5));
		if (Cells[Index].Contains(Cell)) { continue; }
		Cells[Index].Add(Cell);
		Radius = FMath::Max(Radius,Point.Size2D());
		Height = FMath::Max(Height,Point.Z);
		const auto Tip = UV.GetVertexUV(I,2);
		Samples.Add({Point,Field.Y,Tip.Y*FMath::Sin(UE_DOUBLE_PI*Tip.X),Index});
	}
	for (const auto& Group : Cells)
	{
		if (Group.Num() < 12)
		{
			UE_LOG(LogVoxShow,Error,TEXT("foglie: UV1 incomplete, rigenerare SM_Pianta"));
			Samples.Reset();
			return false;
		}
	}
	// Campionamento rado della chioma per il contatto fra due lamine. La mano
	// e i piccoli oggetti conservano l'intero insieme di sonde.
	for (int32 I=0; I<Count; ++I)
	{
		auto& Group = Edges[I];
		for (int32 K=0; K<12; ++K)
		{
			int32 Index = INDEX_NONE;
			double Best = 0.;
			for (int32 J=0; J<Samples.Num(); ++J)
			{
				const auto& S = Samples[J];
				if (S.Index != I || S.Weight < .28) { continue; }
				double Min = Group.IsEmpty() ? S.Weight : UE_DOUBLE_BIG_NUMBER;
				for (int32 L : Group) { Min = FMath::Min(Min,FVector::DistSquared(Samples[L].Rest,S.Rest)); }
				if (Min > Best) { Best = Min; Index = J; }
			}
			if (Index == INDEX_NONE) { break; }
			Group.Add(Index);
		}
	}
	UE_LOG(LogVoxShow,Display,TEXT("foglie: %s, %d sonde su %d getti"),*Mesh->GetName(),Samples.Num(),Count);
	return true;
}

bool FVoxFoliage::Add(UStaticMeshComponent& Pot)
{
	auto& Plant = Plants.AddDefaulted_GetRef();
	if (!Plant.Sample(Pot.GetStaticMesh())) { Plants.Pop(); return false; }
	Plant.Frame = Pot.GetComponentTransform();
	Pot.SetBoundsScale(1.34f);
	Pot.SetEvaluateWorldPositionOffset(true);
	// Oltre la stanza la flessione delle singole lamine non è più leggibile.
	Pot.SetWorldPositionOffsetDisableDistance(1200);
	// La nuova pianta raggruppa tutta la chioma in un atlante. Accettiamo
	// ancora le sette sezioni della versione precedente fino alla reimportazione.
	int32 AtlasCount = 0;
	for (int32 I=0; I<Pot.GetNumMaterials(); ++I)
	{
		auto* Source = Pot.GetMaterial(I);
		if (!Source) { continue; }
		const FName Parent = Source->GetMaterial()->GetFName();
		const bool bAtlas = Parent == TEXT("M_VoxStrelitzia") || Parent == TEXT("M_VoxFicus")
			|| Parent == TEXT("M_VoxPalma") || Parent == TEXT("M_VoxMonstera") || Parent == TEXT("M_VoxSansevieria");
		if (bAtlas || Parent == TEXT("M_VoxLamina"))
		{
			AtlasCount += bAtlas ? 1 : 0;
			auto* Surface = Pot.CreateDynamicMaterialInstance(I);
			if (!Surface) { return false; }
			Plant.Surfaces.Add(Surface);
		}
	}
	if (AtlasCount > 1 || Plant.Surfaces.Num() != (AtlasCount ? 1 : 7))
	{
		UE_LOG(LogVoxShow,Error,TEXT("foglie: %d materiali mobili (%d atlanti), rigenerare SM_Pianta"),Plant.Surfaces.Num(),AtlasCount);
		return false;
	}
	return true;
}

void FVoxFoliage::FPlant::Publish(int32 Index, const FVector& Previous) const
{
	const auto& Now = Stems[Index].Offset;
	const FName CurrentKey(*FString::Printf(TEXT("Leaf%02d"), Index+1));
	const FName LastKey(*FString::Printf(TEXT("PrevLeaf%02d"), Index+1));
	for (const auto& Ref : Surfaces)
	{
		if (auto* Material = Ref.Get())
		{
			Material->SetVectorParameterValue(CurrentKey,FLinearColor(Now.X,Now.Y,Now.Z));
			Material->SetVectorParameterValue(LastKey,FLinearColor(Previous.X,Previous.Y,Previous.Z));
		}
	}
}

bool FVoxFoliage::Touch(FVector Eye, FVector Aim, double Range, bool bPush)
{
	FStem* Best = nullptr;
	double Weight = 0.;
	for (auto& Plant : Plants)
	{
		if (FVector::DistSquared2D(Eye,Plant.Frame.GetLocation()) > FMath::Square(Range+80.)) { continue; }
		for (const auto& S : Plant.Samples)
		{
			auto& Stem = Plant.Stems[S.Index];
			const FVector Delta = S.Position(Plant.Frame,Stem.Offset)-Eye;
			const double Along = FVector::DotProduct(Aim,Delta);
			if (Along > 0. && Along < Range && (Delta-Aim*Along).SizeSquared() < 10.)
			{
				Range = Along;
				Best = &Stem;
				Weight = S.Weight;
			}
		}
	}
	if (Best && bPush)
	{
		Best->Speed += (Aim+FVector(0,0,-.17))*(110.+115.*Weight);
		Best->Speed = Best->Speed.GetClampedToMaxSize(340.);
	}
	return Best != nullptr;
}

void FVoxFoliage::Sweep(AVoxStudioProp& Prop, FSweep& Path, double Dt)
{
	// Il segmento fra due passi attraversa anche una foglia più sottile del
	// tragitto in un frame. Nello spazio dell'oggetto la sezione è ellittica.
	auto* Body = Prop.Body.Get();
	const FBox Bounds = Body->GetStaticMesh()->GetBoundingBox();
	const FTransform Frame = Body->GetComponentTransform();
	const FVector Here = Frame.TransformPosition(Bounds.GetCenter());
	const FVector Last = Path.Center;
	Path.Center = Here;
	const FVector Travel = Here-Last;
	const double Distance = Travel.Size();
	if (Path.Overlap.Num()!=Plants.Num() || Distance > 8.+1450.*Dt)
	{
		// Inizializzazione, riordino oppure teletrasporto.
		Path.Overlap.Init(0,Plants.Num());
		return;
	}
	if (Distance < .001) { return; }
	const FVector Size = Bounds.GetExtent()*Frame.GetScale3D().GetAbs()+FVector(1.7);
	const FVector Direction = Travel/Distance;
	const FVector LocalTravel = Frame.InverseTransformVectorNoScale(Travel)/Size;
	const double LengthSq = LocalTravel.SizeSquared();
	const double Speed = FMath::Min(1150.,Distance/Dt);
	for (int32 P=0; P<Plants.Num(); ++P)
	{
		auto& Plant = Plants[P];
		const double Scale = Plant.Frame.GetScale3D().Z;
		const FVector Base = Plant.Frame.GetLocation();
		const double Reach = Plant.Radius*Scale+Size.Size()+Distance+25.;
		if (FVector::DistSquared2D(Here, Base) > Reach*Reach || Here.Z < Base.Z+35.*Scale-Size.Size()-Distance ||
			Here.Z > Base.Z+Plant.Height*Scale+Size.Size()+Distance+25.)
		{
			Path.Overlap[P] = 0;
			continue;
		}
		uint32 Contact = 0;
		double Weights[Count] = {};
		for (const auto& S : Plant.Samples)
		{
			const auto& Stem = Plant.Stems[S.Index];
			const FVector Point = S.Position(Plant.Frame,Stem.Offset);
			const FVector Rel = Frame.InverseTransformVectorNoScale(Point-Last)/Size;
			const double T = FMath::Clamp(FVector::DotProduct(Rel,LocalTravel)/LengthSq,0.,1.);
			const double D = (Rel-LocalTravel*T).SizeSquared();
			if (D > 1.) { continue; }
			Contact |= 1u << S.Index;
			Weights[S.Index] = FMath::Max(Weights[S.Index], S.Weight*(1.-.56*D));
		}
		const uint32 Enter = Contact & ~Path.Overlap[P];
		Path.Overlap[P] = Contact;
		if (!Enter || Speed < 5.) { continue; }
		double Drag = 0.;
		for (int32 J=0; J<Count; ++J)
		{
			if (!(Enter & (1u << J))) { continue; }
			auto& Leaf = Plant.Stems[J];
			const double MassRatio = Prop.Mass/(Prop.Mass+.055);
			const double Kick = FMath::Min(390.,MassRatio*Speed*(.27+.92*Weights[J]));
			Leaf.Speed += Kick*(Direction-FVector(0.,0.,.11));
			Leaf.Speed = Leaf.Speed.GetClampedToMaxSize(410.);
			Drag += .012 + .024*Weights[J];
			++Hits;
		}
		// Le lamine cedono al passaggio, ma sottraggono una parte dell'impulso.
		if (Body->IsSimulatingPhysics())
		{
			Body->AddImpulse(-Direction*(Prop.Mass*Speed*FMath::Min(.095,Drag)));
		}
	}
}

void FVoxFoliage::Separate(FPlant& Plant, double Seconds)
{
	// Un solo scambio per coppia e per fotogramma. Non forzare le foglie
	// già vicine nel modello a riposo e non spostare mai le guaine del vaso.
	const double Scale = Plant.Frame.GetScale3D().Z;
	for (int32 I=0; I<Count; ++I)
	for (int32 J=I+1; J<Count; ++J)
	{
		auto& A = Plant.Stems[I];
		auto& B = Plant.Stems[J];
		const double Reach = A.Offset.Size()+B.Offset.Size();
		if (Reach < .13) { continue; }
		const double Limit = 4.*Scale;
		const double Range2 = FMath::Square(4.+1.4*Reach/Scale);
		double Compression = 0.;
		FVector Normal = FVector::ZeroVector;
		for (int32 M : Plant.Edges[I])
		for (int32 N : Plant.Edges[J])
		{
			const auto& U = Plant.Samples[M];
			const auto& V = Plant.Samples[N];
			const double Rest2 = FVector::DistSquared(U.Rest,V.Rest);
			if (Rest2 > Range2) { continue; }
			const FVector Gap = U.Position(Plant.Frame,A.Offset)-V.Position(Plant.Frame,B.Offset);
			if (Gap.SizeSquared() >= Limit*Limit) { continue; }
			const double Depth = FMath::Min(Limit,FMath::Sqrt(Rest2)*Scale)-Gap.Size();
			if (Depth > Compression)
			{
				Normal = Gap.GetSafeNormal();
				Compression = Depth;
			}
		}
		if (Compression < .04) { continue; }
		const double Approach = FVector::DotProduct(B.Speed-A.Speed,Normal);
		const double Push = FMath::Clamp((Compression*125.+Approach*5.5)*FMath::Min(Seconds,.04),0.,28.);
		if (Push < .08) { continue; }
		A.Speed = (A.Speed+Normal*Push).GetClampedToMaxSize(410.);
		B.Speed = (B.Speed-Normal*Push).GetClampedToMaxSize(410.);
		++Transfers;
	}
}

void FVoxFoliage::Step(double Seconds, const TArray<TWeakObjectPtr<AVoxStudioProp>>& Items)
{
	if (Seconds <= 0. || Plants.IsEmpty()) { return; }
	Paths.SetNum(Items.Num());
	for (int32 I=0; I<Items.Num(); ++I)
	{
		if (auto* Item = Items[I].Get()) { Sweep(*Item,Paths[I],Seconds); }
	}
	MaxBend = 0.;
	for (auto& Plant : Plants) { Separate(Plant,Seconds); }
	const int32 Steps = FMath::Clamp(FMath::CeilToInt(Seconds*120.),1,24);
	const double Dt = FMath::Min(Seconds,.2)/Steps;
	for (auto& Plant : Plants)
	for (int32 I=0; I<Count; ++I)
	{
		auto& Leaf = Plant.Stems[I];
		if (!Leaf.bHistory && Leaf.Speed.IsZero() && Leaf.Offset.IsZero()) { continue; }
		const FVector Old = Leaf.Offset;
		// Le foglie basse e corte sono più rigide degli steli lunghi.
		const double Omega = (I<6 ? 16.8 : I<11 ? 12.6 : 10.1) + .47*((I*11)%5);
		const double Damping = 6.1 + .26*(I%4);
		for (int32 N=0; N<Steps; ++N)
		{
			Leaf.Speed -= (Leaf.Offset*(Omega*Omega)+Leaf.Speed*Damping)*Dt;
			Leaf.Offset = (Leaf.Offset + Leaf.Speed*Dt).GetClampedToMaxSize(23.);
		}
		if (Leaf.Offset.SizeSquared()<.0004 && Leaf.Speed.SizeSquared()<.025)
		{
			Leaf.Offset = Leaf.Speed = FVector::ZeroVector;
		}
		MaxBend = FMath::Max(MaxBend,Leaf.Offset.Size());
		Plant.Publish(I,Old);
		Leaf.bHistory = !Old.IsZero();
	}
}

void FVoxFoliage::Restore()
{
	Paths.Reset();
	Hits = 0;
	Transfers = 0;
	MaxBend = 0.;
	for (auto& Plant : Plants)
	for (int32 I=0; I<Count; ++I)
	{
		auto& Stem = Plant.Stems[I];
		if (!Stem.bHistory && Stem.Offset.IsZero() && Stem.Speed.IsZero()) { continue; }
		Stem = FStem{};
		Plant.Publish(I,FVector::ZeroVector);
	}
}
