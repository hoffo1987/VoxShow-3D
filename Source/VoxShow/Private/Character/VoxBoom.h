#pragma once

#include "CoreMinimal.h"

class UMaterialInterface;
class UProceduralMeshComponent;
class UStaticMeshComponent;
struct FHitResult;

/** Braccio della prova locale. Due bielle nel piano verticale e testata controruotata
 * sul polso per tenere il filtro davanti alla capsula. Le quote sono in centimetri. */
struct FVoxBoom
{
	void Assemble(UStaticMeshComponent& Clamp, UStaticMeshComponent& Rocker, UStaticMeshComponent& Forearm,
		UStaticMeshComponent& Microphone, UMaterialInterface& Rubber);
	void Take(const FHitResult& Hit);
	bool IsAdjusting() const { return Grip.IsValid(); }
	void Adjust(FVector Eye, FVector Sight, int32 Wheel, int32 Extension, double Seconds);
	void Release();
	void Reset();

	FVector2D Setting() const { return Position; }
	FVector VoiceTarget() const;
	static FVector VoiceTarget(const UStaticMeshComponent& Microphone);
	/** Posizione di lettura sul tappeto, nella direzione del leggio. */
	static FVector ReaderMark(const UStaticMeshComponent& Microphone, double Floor);
	FVector Elbow() const;
	double CableLength() const { return Length; }

private:
	TWeakObjectPtr<UStaticMeshComponent> Lower;
	TWeakObjectPtr<UStaticMeshComponent> Upper;
	TWeakObjectPtr<UStaticMeshComponent> Head;
	TWeakObjectPtr<UStaticMeshComponent> Grip;
	TWeakObjectPtr<UProceduralMeshComponent> Cable;
	FTransform Rest = FTransform::Identity;
	FVector Contact = FVector::ZeroVector;
	FVector2D Position = FVector2D::ZeroVector;
	FVector2D Target = FVector2D::ZeroVector;
	FVector2D Speed = FVector2D::ZeroVector;
	double Length = 0.;
	void Pose(bool bReset);
};
