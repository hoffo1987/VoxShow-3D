#pragma once

#include "CoreMinimal.h"

class AActor;
class AVoxStudioProp;
class UMaterialInterface;
class UProceduralMeshComponent;
class UStaticMeshComponent;

enum class EVoxJack : uint8 { None, Rack, Stand };

/** Cavo delle cuffie nella sola sala prove. Il corpo Chaos rimane indipendente.
 * La spina segue il padiglione e si sfila quando il filo finisce. */
struct FVoxHeadphoneCable
{
	void Assemble(AVoxStudioProp& Phones, UStaticMeshComponent& Bay, UStaticMeshComponent& Monitor,
		UMaterialInterface& Rubber, UMaterialInterface& Nickel, UMaterialInterface& Brass);
	void SetCupMotion(const FTransform& LocalDelta) { CupMotion = LocalDelta; }
	bool IsHeadset(const AActor* Item) const;
	bool IsConnected() const { return Active != EVoxJack::None; }
	EVoxJack TargetJack() const;
	const TCHAR* Hint() const;
	void Toggle();
	void Disconnect();
	void Reset();
	void Step(double Seconds);

	FVector Socket() const;
	FVector CupSocket() const;
	double Length() const { return VisibleLength; }
	double ContactError() const;
	FVector LoopPoint() const;

	TWeakObjectPtr<AVoxStudioProp> Headset;
private:
	static constexpr int32 Segments = 30;
	struct FNode
	{
		FVector Point;
		FVector Velocity;
	};
	FNode Nodes[Segments+1];
	TWeakObjectPtr<UStaticMeshComponent> Rack;
	TWeakObjectPtr<UStaticMeshComponent> Stand;
	TWeakObjectPtr<UProceduralMeshComponent> Lead;
	TWeakObjectPtr<UProceduralMeshComponent> Adapter;
	TWeakObjectPtr<UProceduralMeshComponent> Plug;
	FTransform CupMotion = FTransform::Identity;
	FVector LastTip = FVector::ZeroVector;
	EVoxJack Active = EVoxJack::None;
	double VisibleLength = 0.;
	double Still = 0.;
	void Solve(double Dt, FVector End, FVector Out, const FTransform& Cups);
};
