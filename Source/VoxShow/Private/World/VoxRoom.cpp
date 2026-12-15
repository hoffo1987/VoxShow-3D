#include "World/VoxRoom.h"

#include "Components/BoxComponent.h"

AVoxRoom::AVoxRoom()
{
	PrimaryActorTick.bCanEverTick = false;
	Bounds = CreateDefaultSubobject<UBoxComponent>(TEXT("Luogo"));
	Bounds->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Bounds->SetGenerateOverlapEvents(false);
	Bounds->SetHiddenInGame(true);
	Bounds->ShapeColor = FColor(255, 170, 60);
	RootComponent = Bounds;
}

void AVoxRoom::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Bounds->SetBoxExtent(Size / 2.f);
}

FBox AVoxRoom::GetSpaceBounds() const
{
	const FVector Center = GetActorLocation();
	return FBox(Center - Size / 2.f, Center + Size / 2.f);
}
