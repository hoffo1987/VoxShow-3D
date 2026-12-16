#pragma once

#include "CoreMinimal.h"
#include "Character/VoxMouth.h"
#include "GameFramework/Actor.h"
#include "VoxPuppet.generated.h"

class UAnimationAsset;
class UAudioComponent;
class USkeletalMesh;
class USkeletalMeshComponent;
class USoundBase;

/**
 * Personaggio senza giocatore del livello di prova e delle foto (Vox.Foto).
 * L'animazione si ripete e la bocca segue la registrazione originale.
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

	/** Voce importata (SoundWave). Il salvataggio del livello ne calcola l'inviluppo. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<USoundBase> Sound;

	USkeletalMeshComponent* GetBody() const { return Body; }
	UVoxMouthComponent* GetMouth() const { return Mouth; }
	UAudioComponent* GetVoice() const { return Voice; }
	/** Ferma l'animazione a questo secondo (le foto). */
	void FreezeAt(float Seconds);

	virtual void OnConstruction(const FTransform& Transform) override;
#if WITH_EDITOR
	virtual void PreSave(FObjectPreSaveContext ObjectSaveContext) override;
#endif

protected:
	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USkeletalMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UAudioComponent> Voice;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UVoxMouthComponent> Mouth;

private:
	UPROPERTY()
	FVoxMouthTrack Speech;
};
