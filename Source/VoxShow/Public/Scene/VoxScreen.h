#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Scene/VoxSceneMix.h"
#include "Scene/VoxVideoFollow.h"

#include "VoxScreen.generated.h"

class UFileMediaSource;
class UMaterialInstanceDynamic;
class UMediaPlayer;
class UMediaTexture;
class UStaticMeshComponent;
class UVoxSceneSound;

/** Come sta andando il video rispetto all'audio: per le prove e per il registro. */
struct FVoxScreenStats
{
	int32 Seeks = 0;
	/** Scarto video − audio (secondi; positivo: il video è avanti), solo a video assestato. */
	double LastDrift = 0.0;
	/** Lo scarto alla partenza, appena assestato il video (non entra nella media). */
	double StartDrift = 0.0;
	bool bStartMeasured = false;
	double MaxAbsDrift = 0.0;
	double SumAbsDrift = 0.0;
	int32 Samples = 0;
	TArray<double> AbsDrifts;
	/** Dalla partenza al primo istante in cui il video va davvero; negativo finché non va. */
	double FirstMotion = -1.0;
};

/**
 * Uno schermo: il video del pack su un piano, e il suono della scena (UVoxSceneSound) che gli fa da orologio. È il
 * WatchPlayer di VoxShow 2D in Unreal; lo usano la stanza di doppiaggio e il cinema. Il video non ha audio suo.
 */
UCLASS()
class VOXSHOW_API AVoxScreen : public AActor
{
	GENERATED_BODY()

public:
	AVoxScreen();

	/** Larghezza del quadro in centimetri; l'altezza segue il video (16:9 finché non si sa). */
	void SetWidth(float Centimeters);

	/** Apre il video (MP4) e mostra il quadro a ShowAt, fermo. Il suono si dà a parte con SetMix. */
	void OpenVideo(const FString& Mp4, double ShowAt = 0.0);
	void SetMix(TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Mix);

	/** Parte dal secondo FromScene: l'audio subito, il video appena è pronto. */
	void StartAt(double FromScene);
	void StopScene();
	bool IsRunning() const;

	double GetScenePosition() const;
	/** Il secondo del fotogramma che si vede (il suo centro). */
	double GetVideoTime() const;
	/** Il secondo in cui è il lettore (può essere avanti a quello che si vede). */
	double GetPlayerTime() const;
	bool IsVideoReady() const;
	double GetVideoDuration() const;
	const FVoxScreenStats& GetStats() const { return Stats; }
	UVoxSceneSound* GetSound() const { return Sound; }
	UMediaPlayer* GetPlayer() const { return Player; }

	/** Le regole dell'inseguimento: modificabili per le prove. */
	FVoxVideoFollow Follow;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UStaticMeshComponent> Panel;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UVoxSceneSound> Sound;

	UPROPERTY(Transient)
	TObjectPtr<UMediaPlayer> Player;

	UPROPERTY(Transient)
	TObjectPtr<UMediaTexture> Texture;

	UPROPERTY(Transient)
	TObjectPtr<UFileMediaSource> Source;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Material;

	float Width = 320.f;
	float Aspect = 16.f / 9.f;
	double HalfFrame = 0.0;
	bool bAspectKnown = false;
	double PendingShow = -1.0;
	bool bWasReady = false;
	double LastSeekTime = -1000.0;
	double StartTime = 0.0;
	double LastMediaTime = -1.0;
	/** Chiesto di partire: il lettore ci mette qualche fotogramma a dire che va. */
	double PlayRequested = -1000.0;
	/** Dopo una partenza o un salto, lo scarto misurato regola l'anticipo di quella mossa. */
	EVoxVideoMove MeasureLead = EVoxVideoMove::Nothing;
	/** Lo scarto da quando il video si è assestato dopo l'ultima mossa. */
	double SettledSince = -1.0;
	double SettledSum = 0.0;
	int32 SettledCount = 0;
	/** Da quando lo scarto è oltre la soglia; negativo se non lo è. */
	double OverSince = -1.0;
	FVoxScreenStats Stats;

	void ApplySize();
	void SeekVideo(double Seconds);
};
