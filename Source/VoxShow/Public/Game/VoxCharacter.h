#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "VoxCharacter.generated.h"

class UCameraComponent;
class UStaticMeshComponent;
class UTextRenderComponent;

/**
 * Il giocatore, provvisorio finché non arrivano i personaggi di Astra (compito 006): un cilindro con una visiera che
 * dice dove guarda e il nome di Steam sopra la testa. Si gioca in prima persona; il proprio corpo non si vede.
 */
UCLASS()
class VOXSHOW_API AVoxCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AVoxCharacter();

	virtual void Tick(float DeltaSeconds) override;
	virtual void PossessedBy(AController* NewController) override;
	virtual void OnRep_PlayerState() override;

protected:
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> Visor;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> NameTag;

private:
	void RefreshName();
	FString ShownName;
};
