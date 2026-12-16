#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxStudioProp.generated.h"

class UPhysicsHandleComponent;

enum class EVoxMatter : uint8 { Fabric, Paper, Ceramic, Metal, Plastic, Biscuit };

/** Oggetto della sala prove. Il corpo resta simulato anche durante la presa. */
UCLASS(Transient)
class AVoxStudioProp : public AActor
{
	GENERATED_BODY()

public:
	AVoxStudioProp();
	bool Prepare(UStaticMesh* Model, const TCHAR* Name, EVoxMatter Material, float Kg, const FTransform& Pose);
	virtual void Tick(float DeltaSeconds) override;
	void PutBack();
	void Throw(FVector Direction, FVector InheritedVelocity, float Charge);
	FVector Center() const;
	float Mass = 0.f;
	FString Label;
	EVoxMatter Matter = EVoxMatter::Plastic;
	FTransform Home;
	int32 Hits = 0;

	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Cover;

private:
	UFUNCTION()
	void Impact(UPrimitiveComponent* Self, AActor* Other, UPrimitiveComponent* Part,
		FVector Impulse, const FHitResult& Contact);

	double LastSound = -1.;
	double Compression = 0.;
	FVector SqueezeAxis = FVector::ZeroVector;
};

/** Presa elastica e lancio in prima persona. */
struct FVoxStudioHands
{
	void Create(AActor* Owner);
	void Take(AVoxStudioProp* Item);
	void Release();
	void Update(const FVector& Eye, const FRotator& Look, float DeltaTime, int32 Wheel, float Turn);
	void BeginThrow();
	void Launch(const FVector& Aim, const FVector& Movement);
	bool IsHolding() const { return Held.IsValid(); }
	TWeakObjectPtr<AVoxStudioProp> Held;
	TWeakObjectPtr<UPhysicsHandleComponent> Handle;
	float Charge = -1.f;
	float Reach = 0.f;
	float Twist = 0.f;
	bool bExtracting = false;
	FVector ShelfTarget = FVector::ZeroVector;
};
