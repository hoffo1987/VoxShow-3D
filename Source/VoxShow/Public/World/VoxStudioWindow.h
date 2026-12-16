#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxStudioWindow.generated.h"

class UStaticMeshComponent;

/** Un serramento per studio. La lastra fissa e la relativa collisione restano nella pianta. */
UCLASS()
class VOXSHOW_API AVoxStudioWindow : public AActor
{
	GENERATED_BODY()

public:
	AVoxStudioWindow();
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void Tick(float DeltaSeconds) override;

	bool CanReachShade(const FVector& Eye, const FVector& Sight) const;
	void ToggleShade();
	bool IsLowering() const { return bLower; }
	float GetDrop() const { return Drop; }
	double GetHemHeight() const;

	UPROPERTY(EditAnywhere, Category="Studio")
	TObjectPtr<UStaticMesh> FrameModel;
	UPROPERTY(EditAnywhere, Category="Studio")
	TObjectPtr<UStaticMesh> FoldModel;

private:
	void Drape();

	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Frame;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> Folds;

	float Drop = 0.f;
	bool bLower = false;
};
