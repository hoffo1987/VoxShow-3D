#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Engine/NetSerialization.h"
#include "VoxStudioProp.generated.h"

class UPhysicsHandleComponent;
class UVoxCushionComponent;

enum class EVoxMatter : uint8 { Fabric, Paper, Ceramic, Metal, Plastic, Biscuit, Glass, Food, Wood };

/** Un posto fisso nell'elenco della casa. La replica invia solo i campi cambiati.
 * La posizione è in millimetri, la carica vale zero quando non si prepara un lancio. */
USTRUCT()
struct FVoxPropPose
{
	GENERATED_BODY()

	UPROPERTY() FVector_NetQuantize10 Position = FVector::ZeroVector;
	UPROPERTY() uint16 Pitch = 0;
	UPROPERTY() uint16 Yaw = 0;
	UPROPERTY() uint16 Roll = 0;
	UPROPERTY() int32 Holder = INDEX_NONE;
	UPROPERTY() uint8 Charge = 0;
	UPROPERTY() bool bResting = true;
	UPROPERTY() uint16 Throws = 0;
	UPROPERTY() FVector_NetQuantize10 Pinch = FVector::ZeroVector;
	UPROPERTY() FVector_NetQuantize10 Velocity = FVector::ZeroVector;
	UPROPERTY() FVector_NetQuantize10 Spin = FVector::ZeroVector;
	UPROPERTY() uint16 Impacts = 0;
	UPROPERTY() FVector_NetQuantize10 Contact = FVector::ZeroVector;
	UPROPERTY() FVector_NetQuantizeNormal Normal = FVector::UpVector;
	UPROPERTY() uint16 Speed = 0;

	FRotator Rotation() const;
};

/** Un corpo fisico nell'allestimento. Solo l'host ne decide movimento e presa. */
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
	void Capture(FVoxPropPose& Pose);
	void Receive(const FVoxPropPose& Pose, double Now);
	void Interpolate(float DeltaSeconds);
	int32 Slot = INDEX_NONE;
	int32 HolderId = INDEX_NONE;
	bool bAtRest = true;
	float GripCharge = -1.f;
	uint16 ThrowSerial = 0;
	FVector GripPoint = FVector::ZeroVector;
	float Mass = 0.f;
	FString Label;
	EVoxMatter Matter = EVoxMatter::Plastic;
	FTransform Home;
	FVector Pull = FVector::ZeroVector;
	bool bTwoSidedShelf = false;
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
	double StableSince = -1.;
	double NextSleep = 0.;
	FVector StablePosition = FVector::ZeroVector;
	FQuat StableRotation = FQuat::Identity;
	double LastSeatContact = -1.;
	double LastSpread = 0.;
	double FlexSpeed = 0.;
	bool bHeadbandActive = false;
	FVoxPropPose CushionImpact;
	FVoxPropPose Target;
	FVector StartLocation = FVector::ZeroVector;
	FQuat StartRotation = FQuat::Identity;
	double ReceivedAt = -1.;
	float BlendSeconds = 0.f;
	float Elapsed = 0.f;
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
	FVector ShelfDirection = FVector::ZeroVector;
	float ExtractionTime = 0.f;
};
