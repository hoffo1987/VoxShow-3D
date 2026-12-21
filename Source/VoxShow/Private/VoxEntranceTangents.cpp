// Correzione d'importazione 106, disponibile solo nell'editor.
#include "Character/VoxModelLibrary.h"

#if WITH_EDITOR
#include "Engine/StaticMesh.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshCompiler.h"
#include "StaticMeshOperations.h"
#include "VoxEntranceBasis.h"

int32 UVoxModelLibrary::PrepareEntranceTangents(UStaticMesh* Mesh)
{
	if (!Mesh || !Mesh->GetPathName().StartsWith(TEXT("/Game/VoxShow/Modelli/Ingresso/")))
	{
		return INDEX_NONE;
	}
	FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
	FMeshDescription* Source = Mesh->GetMeshDescription(0);
	if (!Source || Source->NeedsCompact() || !Source->Triangles().Num()) { return INDEX_NONE; }
	FMeshBuildSettings& Settings = Mesh->GetSourceModel(0).BuildSettings;
	if (Settings.bRecomputeNormals || !Settings.bUseMikkTSpace) { return INDEX_NONE; }

	// Stesso calcolo della costruzione Nanite, su una copia. Non ricompattare gli ID
	// e non importare nella sorgente altre modifiche oltre a tangenti e segni.
	FMeshDescription Work(*Source);
	FStaticMeshAttributes Data(Work);
	const auto UV = Data.GetVertexInstanceUVs();
	if (!UV.GetNumChannels()) { return INDEX_NONE; }
	const auto P = Data.GetVertexPositions();
	const auto N = Data.GetVertexInstanceNormals();
	auto T = Data.GetVertexInstanceTangents();
	auto Signs = Data.GetVertexInstanceBinormalSigns();
	FStaticMeshOperations::ComputeMikktTangents(Work, false);
	int32 Changed = 0;
	for (const FTriangleID Face : Work.Triangles().GetElementIDs())
	{
		const auto Corners = Work.GetTriangleVertexInstances(Face);
		for (int32 Index = 0; Index < 3; ++Index)
		{
			const FVertexInstanceID A = Corners[Index], B = Corners[(Index+1)%3], C = Corners[(Index+2)%3];
			const FVector3f Position = P[Work.GetVertexInstanceVertex(A)];
			const FVector3f Normal = N[A].GetSafeNormal();
			if (Normal.IsZero() || Normal.ContainsNaN()) { return INDEX_NONE; }
			if (VoxEntranceBasis::Repair(Normal,
				P[Work.GetVertexInstanceVertex(B)]-Position, P[Work.GetVertexInstanceVertex(C)]-Position,
				UV.Get(B,0)-UV.Get(A,0), UV.Get(C,0)-UV.Get(A,0), T[A], Signs[A]))
			{
				++Changed;
			}
		}
	}
	for (const FVertexInstanceID Id : Work.VertexInstances().GetElementIDs())
	{
		if (T[Id].ContainsNaN() || !T[Id].IsNormalized() || FMath::Abs(Signs[Id]) != 1.f ||
			FMath::Abs(N[Id].GetSafeNormal() | T[Id]) > 1.e-4f) { return INDEX_NONE; }
	}
	if (!Changed) { return 0; }

	Mesh->ModifyMeshDescription(0);
	FStaticMeshAttributes Dest(*Source);
	auto OutT = Dest.GetVertexInstanceTangents();
	auto OutSigns = Dest.GetVertexInstanceBinormalSigns();
	for (const FVertexInstanceID Id : Source->VertexInstances().GetElementIDs())
	{
		OutT[Id] = T[Id];
		OutSigns[Id] = Signs[Id];
	}
	Settings.bRecomputeTangents = false;
	UStaticMesh::FCommitMeshDescriptionParams Params;
	Params.bUseHashAsGuid = true;
	Mesh->CommitMeshDescription(0, Params);
	Mesh->Build(false);
	FStaticMeshCompilingManager::Get().FinishCompilation({Mesh});
	return Changed;
}
#endif
