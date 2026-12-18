#pragma once

#include "CoreMinimal.h"
#include "Character/VoxMouth.h"
#include "Subsystems/WorldSubsystem.h"
#include "VoxDemoRoom.h"
#include "VoxStudioProp.h"
#include "VoxStudioPreview.generated.h"

class AVoxCharacter;
class AVoxPlayerController;
class UCameraComponent;
class UGameViewportClient;
class USpringArmComponent;
class UAudioComponent;
class STextBlock;
class SWidget;
class IPerformanceDataConsumer;

/** Solo per -VoxDemo in una partita locale. Non scrive sulla mappa né apre il microfono. */
UCLASS()
class UVoxStudioPreview : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual bool IsTickable() const override;
	virtual TStatId GetStatId() const override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void Deinitialize() override;

private:
	enum class EStation { None, Mic, Desk, Screen };
	bool Start(AVoxPlayerController* Controller, AVoxCharacter* Character);
	void ReturnToStart();
	void SetFirstPerson(bool bFirst);
	void SetPlayback(bool bPlay);
	EStation Nearby() const;
	AVoxStudioWindow* AimedWindow() const;
	void Interact();
	int32 AimedLightPanel() const;
	bool AdjustLightPanel(int32 Step);
	FHitResult Aim() const;
	bool AimLeaf(const FHitResult& Hit, bool bPush);
	void Seat(EVoxControl SeatType);
	void StandUp();
	void AdjustMaster(int32 Step);
	void ReleaseGrip();
	void ToggleCable();
	void LaunchHeld();
	void UpdateHands(float Delta);
	FVoxStudioHands Hands;
	bool bSeated = false;
	bool bOnCouch = false;
	float SeatYaw = 0.f;
	FRotator BeforeSeat;
	int32 Paint = 2;
	TSharedPtr<STextBlock> AimPoint;
	void CreateOverlay();
	void UpdateOverlay();
	void CheckDemo();
	void CheckProps();
	void StartCinema();
	void EnterCinema();
	bool InCinema() const;
	bool CinemaChair(FVector& Place) const;
	void SitInCinema();
	bool UpdateCinema(float Delta,bool bMenu);
	void CloseCinema();
	void SetCinemaLighting(float Delta, bool bInside);
	void ReadFilmLight(float Delta);
	bool InBooth() const;
	void RunBooth(float Delta);
	bool bBenchPreview = false;
	float MotorSpeed = 0.f;
	double FilmTravel = 0.;
	TWeakObjectPtr<UStaticMeshComponent> Reels[2];
	FVector Hubs[2];
	TWeakObjectPtr<UStaticMeshComponent> BoothReturn;
	TWeakObjectPtr<class URectLightComponent> BoothSpill;
	FLinearColor ReturnColor = FLinearColor::Black;
	TWeakObjectPtr<USceneComponent> ClockHands[3];
	int32 ClockSecond = -1;
	TWeakObjectPtr<USceneComponent> Needles[2];
	TWeakObjectPtr<class UMaterialInstanceDynamic> Pilots[2];
	float VideoLevel[2] = {};
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> FeedMaterial;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> BoothLens;
	TSharedPtr<struct FVoxProjectionSample,ESPMode::ThreadSafe> FilmSample;
	UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> ScreenMeter;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> StandbyScreen;
	TWeakObjectPtr<class URectLightComponent> ProjectionLight;
	TWeakObjectPtr<class URectLightComponent> FilmWings[2];
	FLinearColor WingSample[2] = {FLinearColor::Black,FLinearColor::Black};
	FLinearColor WingColor[2] = {FLinearColor::Black,FLinearColor::Black};
	TArray<TWeakObjectPtr<class UTextRenderComponent>> CinemaLabels;
	TMap<FName,TWeakObjectPtr<class UMaterialInstanceDynamic>> LightSurfaces;
	float LampDelay = 0.f;
	float MeterInterval = 0.f;
	float LastLightFade = -1.f;
	float Ignition = 0.f;
	FLinearColor ScreenColor = FLinearColor::Black;
	FLinearColor MeterColor = FLinearColor::Black;
	bool bProjectorRunning = false;
	bool bCinemaPaused = false;
	int32 MeterCount = 0;
	void CheckCinema();
	FVector CinemaOrigin = FVector::ZeroVector;
	TWeakObjectPtr<UStaticMeshComponent> CinemaScreen;
	UPROPERTY(Transient) TObjectPtr<class UMediaPlayer> FilmPlayer;
	UPROPERTY(Transient) TObjectPtr<class UMediaTexture> FilmTexture;
	UPROPERTY(Transient) TObjectPtr<class UMediaSoundComponent> FilmSound;
	UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> FilmMaterial;
	UPROPERTY(Transient) TObjectPtr<class UFileMediaSource> FilmFile;
	TSharedPtr<struct FSlateBrush> FilmBrush;
	TSharedPtr<SWidget> FilmLayer;
	TSharedPtr<class SImage> FilmImage;
	TSharedPtr<class SBackgroundBlur> CinemaBlur;
	TSharedPtr<class SBorder> CinemaMask;
	FRotator BeforeFilm;
	float FocusTime = 0.f;
	bool bWatching = false;
	bool bCinemaSeat = false;
	bool bAtCinema = false;
	bool bHouseLights = false;
	bool bFromThirdPerson = false;
	bool bBelow = false;
	TArray<TWeakObjectPtr<class ULightComponent>> Upstairs;
	TArray<TWeakObjectPtr<class ULightComponent>> Downstairs;
	float CinemaFade = 0.f;
	float StudioExposure = 0.f;
	TMap<TWeakObjectPtr<class ULightComponent>,float> CinemaLights;
	double SampledFilmTime = 0;
	int32 CinemaFrame = 0;
	int32 StairTrips = 0;
	void CheckWings();
	bool SampleView(const TCHAR* Name);
	TSharedPtr<struct FVoxWingCheck> Wings;
	FVector BoothFloor = FVector(5120, 0, 0); // cabina del 031, ricalcolata dal volume per il 036
	void CheckMicrophone();
	TSharedPtr<IPerformanceDataConsumer> MicSamples;
	FString MicFolder;
	int32 MicFrame = 0;
	bool bFilmMic = false;
	void FinishCheck(bool bSuccess, const TCHAR* Reason);
	FVoxDemoRoom Room;
	FVector Origin = FVector::ZeroVector;
	TWeakObjectPtr<AVoxCharacter> Player;
	TWeakObjectPtr<AVoxPlayerController> PC;
	TWeakObjectPtr<UCameraComponent> Lens;
	TWeakObjectPtr<USpringArmComponent> Boom;
	TWeakObjectPtr<UAudioComponent> Voice;
	TWeakObjectPtr<UVoxMouthComponent> Mouth;
	FVoxMouthTrack Speech;
	TSharedPtr<SWidget> Overlay;
	TSharedPtr<STextBlock> Status;
	TSharedPtr<STextBlock> Prompt;
	FVector Eye;
	float Fov = 90.f;
	float VoiceTime = 0.f;
	int32 Lighting = 2;
	bool bStarted = false;
	bool bFirstPerson = false;
	bool bScreen = true;
	bool bSpeaking = false;
	bool bChecking = false;
	TWeakObjectPtr<UGameViewportClient> MutedViewport;
	bool bFinished = false;
	bool bShowControls = true;
	bool bCinemaGuide = false;
	int32 Phase = 0;
	int32 LastShadePhase = -1;
	FString LastShadeHint;
	void TraceShade();
	double LastShadeTrace = -1.;
	double StartedAt = 0.;
	double Since = 0.;
	FString PendingPhoto;
	TWeakObjectPtr<AVoxStudioWindow> TestWindow;
	bool bFilmShade = false;
	int32 FilmFrame = 0;
	TWeakObjectPtr<AVoxStudioProp> TestItem;
	int32 PriorHits = 0;
	double MinThickness = 0.;
	bool bFilmProps = false;
	int32 PropFrame = 0;
	bool bFilmLeaves = false;
	int32 LeafFrame = 0;
	int32 PlantView = 0;
	double PeakLeafBend = 0.;
	bool bPassedPlant = false;
	float CheckSeconds = 0.f;
};
