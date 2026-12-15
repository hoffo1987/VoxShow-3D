#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxPuppet.generated.h"

class UAnimationAsset;
class UAudioComponent;
class USkeletalMesh;
class USkeletalMeshComponent;
class USoundBase;
class UVoxMouthComponent;

/**
 * Un personaggio di Astra da guardare, senza giocatore dentro (compito 007): fa un'animazione in giro e, se ha un
 * suono, lo suona e apre la bocca col suo volume. Sta nel livello di prova del personaggio e nelle foto (Vox.Foto).
 */
UCLASS()
class VOXSHOW_API AVoxPuppet : public AActor
{
	GENERATED_BODY()

public:
	AVoxPuppet();

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<USkeletalMesh> Model;

	/** Fatta in giro dall'inizio del gioco; vuota, il personaggio resta nella posa di riposo. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<UAnimationAsset> Animation;

	/** Suonato in giro dall'inizio del gioco; la bocca ne segue il volume. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<USoundBase> Sound;

	USkeletalMeshComponent* GetBody() const { return Body; }
	UVoxMouthComponent* GetMouth() const { return Mouth; }
	UAudioComponent* GetVoice() const { return Voice; }
	/** Ferma l'animazione a questo secondo (le foto). */
	void FreezeAt(float Seconds);

	virtual void OnConstruction(const FTransform& Transform) override;

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USkeletalMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UAudioComponent> Voice;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UVoxMouthComponent> Mouth;
};
