#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/OnlineReplStructs.h"
#include "VoxCharacter.generated.h"

class UCameraComponent;
class IOnlineVoice;
class UStaticMeshComponent;
class UTextRenderComponent;
class UVoxMouthComponent;

/** Il VOIP conserva l'ultimo valore anche dopo la fine del parlato. Ritardiamo soltanto gli aggiornamenti. */
struct VOXSHOW_API FVoxRemoteLipSync
{
	TOptional<float> Poll(double Now, float BufferSeconds, float Level);

private:
	struct FSample
	{
		double Due;
		float Level;
	};
	TArray<FSample> Queue;
	float Previous = 0.f;
};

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
	FUniqueNetIdRepl Speaker;
	FVoxRemoteLipSync Lips;
	TWeakPtr<IOnlineVoice, ESPMode::ThreadSafe> RemoteVoice;
	bool bReportRemote = false;
};
