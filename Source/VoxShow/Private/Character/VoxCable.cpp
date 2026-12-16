#include "VoxCable.h"

#include "ProceduralMeshComponent.h"

double VoxCable::Tube(UProceduralMeshComponent& Mesh, const TArray<FVector>& Path, double Radius,
	int32 Section, const TArray<double>& Profile)
{
	check(Path.Num() >= 2 && (Profile.IsEmpty() || Profile.Num() == Path.Num()));
	const int32 Width = Profile.IsEmpty() ? Sides : 28;
	const int32 Ring = Width+1;
	const int32 Count = Path.Num()*Ring;
	const auto* Old = Mesh.GetProcMeshSection(Section);
	const bool bCreate = !Old || Old->ProcVertexBuffer.Num() != Count;
	TArray<FVector> Vertices, Normals;
	TArray<FVector2D> UV;
	TArray<FProcMeshTangent> Tangents;
	TArray<int32> Indices;
	Vertices.Reserve(Count);
	Normals.Reserve(Count);
	UV.Reserve(Count);
	Tangents.Reserve(Count);
	if (bCreate) { Indices.Reserve((Path.Num()-1)*Width*6); }

	// Trasporta la cucitura UV da una sezione ortogonale all'altra. Se il primo
	// tratto corre lungo X (spina o jack dell'asta) serve una normale diversa.
	FVector U = FVector::XAxisVector;
	FVector Axis = FVector::ZAxisVector;
	double Distance = 0.;
	for (int32 I=0; I<Path.Num(); ++I)
	{
		if (I>0) { Distance += FVector::Distance(Path[I],Path[I-1]); }
		const int32 Before = FMath::Max(I-1,0), After = FMath::Min(I+1,Path.Num()-1);
		const FVector Segment = Path[After]-Path[Before];
		if (!Segment.IsNearlyZero()) { Axis = Segment.GetSafeNormal(); }
		if (FMath::Abs(FVector::DotProduct(Axis,U)) > .9999)
		{
			U = FMath::Abs(Axis.Y) < .9 ? FVector::YAxisVector : FVector::ZAxisVector;
		}
		const FVector V = FVector::CrossProduct(Axis,U).GetSafeNormal();
		U = FVector::CrossProduct(V,Axis);
		const double Size = Profile.IsEmpty() ? Radius : Profile[I];
		const double Slope = Profile.IsEmpty() ? 0. : (Profile[After]-Profile[Before])/FMath::Max(.0001,Segment.Size());
		for (int32 J=0; J<=Width; ++J)
		{
			const double Angle = 2.*UE_DOUBLE_PI*J/Width;
			const FVector Out = U*FMath::Cos(Angle)+V*FMath::Sin(Angle);
			Vertices.Add(Path[I]+Out*Size);
			Normals.Add(Profile.IsEmpty() ? Out : (Out-Axis*Slope).GetSafeNormal());
			Tangents.Emplace(FVector::CrossProduct(Axis,Out),false);
			UV.Emplace(double(J)/Width,Distance*.5);
			if (bCreate && I>0 && J<Width)
			{
				const int32 K = I*Ring+J;
				Indices.Append({K-Ring,K,K-Ring+1,K-Ring+1,K,K+1});
			}
		}
	}
	if (bCreate) { Mesh.CreateMeshSection(Section,Vertices,Indices,Normals,UV,{},Tangents,false); }
	else { Mesh.UpdateMeshSection(Section,Vertices,Normals,UV,{},Tangents); }
	return Distance;
}
