#include "Character/VoxModelLibrary.h"

#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "ReferenceSkeleton.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

namespace
{
	TArray<TSharedPtr<FJsonValue>> SkeletonNumbers(std::initializer_list<double> Values)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (double Value : Values)
		{
			Out.Add(MakeShared<FJsonValueNumber>(FMath::RoundToDouble(Value * 1000.0) / 1000.0));
		}
		return Out;
	}
}

FString UVoxModelLibrary::DescribeSkeleton(USkeletalMesh* Mesh)
{
	if (!Mesh)
	{
		return FString();
	}
	const FReferenceSkeleton& Skeleton = Mesh->GetRefSkeleton();
	const TArray<FTransform>& Local = Skeleton.GetRefBonePose();
	TArray<FTransform> Global;
	Global.SetNum(Local.Num());
	TArray<TSharedPtr<FJsonValue>> Bones;
	for (int32 i = 0; i < Local.Num(); ++i)
	{
		const int32 Parent = Skeleton.GetParentIndex(i);
		Global[i] = Parent == INDEX_NONE ? Local[i] : Local[i] * Global[Parent];
		const FRotator Rotation = Local[i].Rotator();
		const FVector Position = Local[i].GetLocation();
		const FVector World = Global[i].GetLocation();
		TSharedRef<FJsonObject> Bone = MakeShared<FJsonObject>();
		Bone->SetStringField(TEXT("nome"), Skeleton.GetBoneName(i).ToString());
		Bone->SetStringField(TEXT("padre"), Parent == INDEX_NONE ? FString() : Skeleton.GetBoneName(Parent).ToString());
		Bone->SetArrayField(TEXT("posizione"), SkeletonNumbers({ Position.X, Position.Y, Position.Z }));
		Bone->SetArrayField(TEXT("rotazione"), SkeletonNumbers({ Rotation.Pitch, Rotation.Yaw, Rotation.Roll }));
		const FVector Scale = Local[i].GetScale3D();
		Bone->SetArrayField(TEXT("scala"), SkeletonNumbers({ Scale.X, Scale.Y, Scale.Z }));
		Bone->SetArrayField(TEXT("nel_modello"), SkeletonNumbers({ World.X, World.Y, World.Z }));
		Bones.Add(MakeShared<FJsonValueObject>(Bone));
	}
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("modello"), Mesh->GetPathName());
	Root->SetStringField(TEXT("unita"), TEXT("cm e gradi di Unreal (X avanti, Y a destra, Z in alto); rotazione: pitch, yaw, roll"));
	Root->SetArrayField(TEXT("ossa"), Bones);
	FString Out;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Out));
	return Out;
}
