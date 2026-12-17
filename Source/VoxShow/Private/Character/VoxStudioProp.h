#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxStudioProp.generated.h"

class UPhysicsHandleComponent;
class UVoxCushionComponent;

enum class EVoxMatter : uint8 { Fabric, Paper, Ceramic, Metal, Plastic, Biscuit };

/** Oggetto della sala prove. Il corpo resta simulato anche durante la presa. */
UCLASS(Transient)
class AVoxStudioProp : public AActor
{
	GENERATED_BODY()

public:
	AVoxStudioProp();
	bool Prepare(UStaticMesh* Model, const TCHAR* Name, EVoxMatter Material, float Kg, const FTransform& Pose, bool bSimulate);
	virtual void Tick(float DeltaSeconds) override;
	bool FitCover();
	void StepHeadband(double DeltaSeconds, bool bHeld, float Charging);
	double Spread = 0.;
	bool bHeadphones = false;
	void PutBack();
	void Throw(FVector Direction, FVector InheritedVelocity, float Charge);
	FVector Center() const;
	float Mass = 0.f;
	FString Label;
	EVoxMatter Matter = EVoxMatter::Plastic;
	FTransform Home;
	int32 Hits = 0;
	// Impulso verticale raccolto da Chaos dall'ultimo passo dei due cuscini.
	FVector2D SeatImpulse = FVector2D::ZeroVector;

	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Body;
	UPROPERTY()
	TObjectPtr<UVoxCushionComponent> Cover;

private:
	UFUNCTION()
	void Impact(UPrimitiveComponent* Self, AActor* Other, UPrimitiveComponent* Part,
		FVector Impulse, const FHitResult& Contact);

	double LastHit = -1.;
	double LastSeatContact = -1.;
	double LastSpread = 0.;
	double FlexSpeed = 0.;
	bool bHeadbandActive = false;
};

/** Presa elastica e lancio in prima persona. */
struct FVoxStudioHands
{
	void Create(AActor* Owner);
	void Take(AVoxStudioProp* Item, const FHitResult& Hit);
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
