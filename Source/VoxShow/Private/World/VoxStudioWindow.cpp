#include "World/VoxStudioWindow.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

namespace
{
	// Quote nel riferimento del davanzale. +Y guarda verso chi aziona il cordino.
	constexpr double RailHeight = 123.;
	constexpr double LiftLine = 14.2;
	constexpr double FoldPitch = 29.5; // distanza tra due cuciture a telo disteso
	constexpr double StackPitch = 7.;
	constexpr float TravelSeconds = 1.45f;
}

AVoxStudioWindow::AVoxStudioWindow()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	SetActorEnableCollision(false);
	Frame = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Frame"));
	SetRootComponent(Frame);
	Frame->SetMobility(EComponentMobility::Static);
	Frame->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
	for (int32 Index = 0; Index < 4; ++Index)
	{
		auto* Fold = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Fold%d"), Index));
		Fold->SetupAttachment(Frame);
		Fold->SetMobility(EComponentMobility::Movable);
		Fold->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
		Fold->SetGenerateOverlapEvents(false);
		Fold->SetCanEverAffectNavigation(false);
		Folds.Add(Fold);
	}
}

void AVoxStudioWindow::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Frame->SetStaticMesh(FrameModel);
	for (const auto& Fold : Folds)
	{
		Fold->SetStaticMesh(FoldModel);
	}
	Drape();
}

bool AVoxStudioWindow::CanReachShade(const FVector& Eye, const FVector& Sight) const
{
	if (!FoldModel) { return false; }
	// Intersezione del raggio di mira con il telo. Include il tirante e il vano
	// quando è scoperto. Il lato del corridoio e la vista di taglio sono esclusi.
	const FVector From = GetActorTransform().InverseTransformPosition(Eye);
	const FVector Ray = GetActorTransform().InverseTransformVectorNoScale(Sight);
	if (From.Y <= LiftLine || Ray.Y > -.25) { return false; }
	const double Reach = (LiftLine - From.Y) / Ray.Y;
	if (Reach > 245.) { return false; }
	const FVector Hit = From + Ray * Reach;
	return FMath::Abs(Hit.X) <= 138. && Hit.Z >= 0. && Hit.Z <= 130.;
}

void AVoxStudioWindow::ToggleShade()
{
	bLower = !bLower;
	SetActorTickEnabled(true);
}

void AVoxStudioWindow::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Drop = FMath::Clamp(Drop + (bLower ? DeltaSeconds : -DeltaSeconds) / TravelSeconds, 0.f, 1.f);
	Drape();
	if (Drop == 0.f || Drop == 1.f) { SetActorTickEnabled(false); }
}

void AVoxStudioWindow::Drape()
{
	// La prima falda si distende dall'alto e trascina il pacchetto sotto di sé.
	// In risalita si raccoglie prima l'ultima. Una sola coordinata rende la corsa
	// reversibile anche fra due pieghe e indipendente dalla frequenza dei fotogrammi.
	double Height = RailHeight;
	for (int32 Index = 0; Index < Folds.Num(); ++Index)
	{
		const double Start = Index * .16;
		const double Flat = FMath::SmoothStep(Start, Start + .52, double(Drop));
		const double Pitch = FMath::Lerp(StackPitch, FoldPitch, Flat);
		const double Fullness = FMath::Lerp(.93 + .04 * Index, .29, Flat);
		Height -= Pitch;
		Folds[Index]->SetRelativeTransform(FTransform(FQuat::Identity, FVector(0., LiftLine, Height),
			FVector(1., Fullness, Pitch / FoldPitch)));
	}
}

double AVoxStudioWindow::GetHemHeight() const
{
	return Folds.Last()->GetRelativeLocation().Z;
}
