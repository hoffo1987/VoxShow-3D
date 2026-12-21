#pragma once

#include "CoreMinimal.h"
#include "Scene/VoxScene.h"
#include "Subsystems/WorldSubsystem.h"
#include "VoxCinema.generated.h"

class AVoxScreen;
class UMaterialInstanceDynamic;
struct FVoxEveningView;

/**
 * Il cinema su questo PC (compito 021), come il «Guarda» di VoxShow 2D (watch.js): il montaggio non fa un file, ogni PC
 * suona video e take a tempo. Segue la serata (AVoxGameState) da solo:
 * - con il rullo, prende dall'host le take che non ha (UVoxSceneMail::WantReel) e, quando ci sono tutte e c'è la
 *   scena, la prepara con le take al posto degli originali (FVoxScene, compito 009); GetReelLoad dice a che punto è
 *   (UVoxEveningClient lo manda all'host);
 * - con la proiezione, fa partire lo schermo all'istante deciso dall'host (FVoxEveningView::ShowStart, sull'orologio
 *   dell'host portato su quello di qui con UVoxHostClock): tre bip, poi la scena. Chi arriva tardi entra al punto
 *   giusto. Se la scena si allontana dall'orologio dell'host (la scheda audio va un poco più veloce o più lenta, o
 *   l'orologio si è corretto), riparte al punto giusto.
 * Lo schermo va su un attore della mappa con il tag VoxCinemaSchermo (la larghezza è la sua scala X, in metri); se
 * non c'è, sulla parete in fondo alla stanza del proiettore. Il registro: «cinema: …».
 */
UCLASS()
class VOXSHOW_API UVoxCinema : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	/** Oltre questo scarto dall'orologio dell'host la scena riparte al punto giusto. */
	static constexpr double ResyncOver = 0.08;
	/** I tre bip prima dello zero, come in VoxShow 2D: un tono a 1 kHz di un decimo di secondo. */
	static constexpr double BeepSeconds = 0.1;
	static constexpr float BeepGain = 0.16f;

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override;
	virtual TStatId GetStatId() const override;

	/** L'allestimento crea la tela nella sala di questo mondo prima della prima proiezione. */
	void MountAuditorium(AVoxScreen& Canvas, AActor& Stage, UMaterialInstanceDynamic& Standby);

	/** Quanto è pronto su questo PC il rullo con questa impronta: 0–100 (100: si può proiettare). */
	int32 GetReelLoad(const FString& ReelPrint) const;

	/** Se lo schermo sta suonando la proiezione. */
	bool IsShowing() const { return bRunning; }
	bool HasEnded() const { return bEnded; }

	/** Per le prove: lo schermo, l'istante (su questo PC) in cui si sente lo zero, quante volte è ripartita. */
	AVoxScreen* GetScreen() const { return Screen; }
	double GetLocalStart() const { return LocalStart; }
	int32 GetResyncs() const { return Resyncs; }
	int32 GetShownPlay() const { return ShownPlay; }
	const FVoxSceneAssets& GetAssets() const { return Assets; }

	/** I tre bip, da mettere nel mix prima dello zero. */
	static TSharedRef<const FVoxPcm, ESPMode::ThreadSafe> MakeBeep();

private:
	void Follow(const FVoxEveningView& View, double Now);
	void StartPrepare(const FVoxDubPack& Pack, const TMap<FString, FString>& Takes);
	void Forget();
	void StopShow(const TCHAR* Why);
	AVoxScreen* EnsureScreen();
	bool FindPlace(FTransform& OutPlace, float& OutWidth) const;

	UPROPERTY(Transient)
	TObjectPtr<AVoxScreen> Screen;
	TSharedPtr<struct FVoxAuditoriumLights> Auditorium;

	/** Il rullo che si prepara o è pronto qui. */
	FString PreparedPrint;
	bool bPreparing = false;
	bool bReady = false;
	double FailedAt = -1000.0;
	int32 PrepareSerial = 0;
	FVoxSceneAssets Assets;
	/** Dove finisce la scena (l'ultimo suono o il video). */
	double SceneEnd = 0.0;

	int32 ShownPlay = -1;
	double LocalStart = 0.0;
	bool bRunning = false;
	bool bEnded = false;
	double LastCheck = 0.0;
	int32 Resyncs = 0;
};
