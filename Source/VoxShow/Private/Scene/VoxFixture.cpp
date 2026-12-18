#include "Scene/VoxFixture.h"
#include "GameFramework/Actor.h"

UStaticMeshComponent* UVoxFixture::Create(UObject* Stage, FName Model)
{
	// Coordinate dei modelli Blender in centimetri Unreal. X guarda fuori dal
	// vetro o lungo il perno, Z verso l'alto. L'origine del rullo è sul bordo.
	struct FMount { FName Mesh; FName Socket; FVector Center; double Yaw; };
	static const FMount Mounts[] = {
		{TEXT("SM_Computer"), TEXT("Schermo"), {0,3.225,31}, 90},
		{TEXT("SM_RadioVisione"), TEXT("Schermo"), {0,21,170}, 90},
		{TEXT("SM_TV"), TEXT("Schermo"), {0,7.675,47}, 90},
		{TEXT("SM_Rullo"), TEXT("Presa"), {0,0,23}, 90},
		{TEXT("SM_Proiettore"), TEXT("Rullo"), {43,-2,188}, 180},
	};
	for (const FMount& Entry : Mounts)
	{
		if (Model != Entry.Mesh) { continue; }
		auto* Part = NewObject<UVoxFixture>(Stage, NAME_None, RF_Transient);
		Part->Mount = Entry.Socket;
		Part->Local = FTransform(FRotator(0,Entry.Yaw,0),Entry.Center);
		return Part;
	}
	return NewObject<UStaticMeshComponent>(Stage, NAME_None, RF_Transient);
}

bool UVoxFixture::DoesSocketExist(FName Name) const
{
	return (!Name.IsNone() && Name == Mount) || Super::DoesSocketExist(Name);
}

void UVoxFixture::QuerySupportedSockets(TArray<FComponentSocketDescription>& OutSockets) const
{
	Super::QuerySupportedSockets(OutSockets);
	if (!Mount.IsNone() && !Super::DoesSocketExist(Mount))
	{
		OutSockets.Emplace(Mount, EComponentSocketType::Socket);
	}
}

FTransform UVoxFixture::GetSocketTransform(FName Name, ERelativeTransformSpace Space) const
{
	if (Name.IsNone() || Name != Mount || Super::DoesSocketExist(Name))
	{
		return Super::GetSocketTransform(Name, Space);
	}
	if (Space == RTS_Component || Space == RTS_ParentBoneSpace) { return Local; }
	const FTransform World = Local * GetComponentTransform();
	return Space == RTS_Actor && GetOwner() ? World.GetRelativeTransform(GetOwner()->GetTransform()) : World;
}
