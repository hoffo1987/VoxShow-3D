#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Scene/VoxSceneMix.h"
#include "Scene/VoxVideoFollow.h"

#include "VoxScreen.generated.h"

class UFileMediaSource;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UMediaPlayer;
class UMediaTexture;
class UStaticMeshComponent;
class UVoxSceneSound;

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

	/** Al massimo alto così (il telo di uno studio): un video più stretto del telo si restringe e resta al centro. */
	void SetMaxHeight(float Centimeters);

	/** Un solo piano per il telo a riposo e il film, sempre entro il boccascena. */
	void SetCinemaCanvas(float WidthCm, float HeightCm, UMaterialInterface* Standby, UMaterialInterface* Projection);
	bool IsOnCanvas() const { return bOnCanvas; }

	/** Apre il video (MP4) e mostra il quadro a ShowAt, fermo. Il suono si dà a parte con SetMix. */
	void OpenVideo(const FString& Mp4, double ShowAt = 0.0);

	/**
	 * Vero se questo video è aperto, o si sta aprendo, senza errori: dopo un'apertura fallita (subito o più tardi nel
	 * lettore) è falso, e chi lo vuole lo riapre (compito 021, revisione di Astra).
	 */
	bool HasVideo(const FString& Mp4) const;
	void SetMix(TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Mix);

	/** Parte dal secondo FromScene: l'audio subito, il video appena è pronto. */
	void StartAt(double FromScene);
	/**
	 * Parte in modo che all'istante LocalStart (FPlatformTime) si senta lo zero della scena: prima i secondi negativi
	 * (il video resta fermo sul primo quadro), dopo quelli che seguono. Così il cinema parte insieme su tutti i PC.
	 */
	void StartAtTime(double LocalStart);
	void StopScene();
	bool IsRunning() const;

	double GetScenePosition() const;
	/** Il secondo del fotogramma che si vede (il suo centro). */
	double GetVideoTime() const;
	/** Il secondo in cui è il lettore (può essere avanti a quello che si vede). */
	double GetPlayerTime() const;
	bool IsVideoReady() const;
	double GetVideoDuration() const;
	const FVoxScreenStats& GetStats() const { return Meter.Stats; }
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

	/** Il video aperto (o che si sta aprendo); vuoto se l'apertura non è partita. */
	FString OpenedPath;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Material;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInterface> StandbyMaterial;

	float CanvasHeight = 0.f;
	bool bOnCanvas = false;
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
	/** Lo scarto misurato: decide i salti, regola l'anticipo, tiene i numeri della prova. */
	FVoxDriftMeter Meter;

	void ApplySize();
	void ShowOnCanvas(bool bShow);
	void SeekVideo(double Seconds);
};
