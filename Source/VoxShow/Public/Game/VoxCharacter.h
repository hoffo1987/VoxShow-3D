#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "VoxCharacter.generated.h"

class APlayerState;
class UCameraComponent;
class UStaticMeshComponent;
class UTextRenderComponent;
class UVoxMouthComponent;

/** In prima persona si vede solo la casa. Gli altri giocatori vedono corpo, volto e nome di Steam. */
UCLASS()
class VOXSHOW_API AVoxCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AVoxCharacter(const FObjectInitializer& ObjectInitializer = FObjectInitializer::Get());

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void UnPossessed() override;
	virtual void OnRep_PlayerState() override;

	/** Aggiorna il testo e dimensiona il fondo. Permette anche le targhette della foto di gruppo. */
	void SetNameLabel(const FText& Label);

protected:
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UVoxMouthComponent> Mouth;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> NameTag;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> NamePlate;

private:
	void RefreshName();
	void UpdateRemoteVoice();
	FString ShownName;
	TWeakObjectPtr<APlayerState> Speaker;
	bool bReportRemote = false;
};
