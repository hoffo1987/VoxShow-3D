#pragma once

#include "Components/SynthComponent.h"
#include "CoreMinimal.h"
#include "Scene/VoxSceneMix.h"

#include <atomic>

#include "VoxSceneSound.generated.h"

/**
 * Suona un FVoxSceneMix da un punto qualunque e fa da orologio alla scena: la posizione viene da quanti fotogrammi ha
 * chiesto la scheda audio, meno il ritardo dei suoi buffer, come audibleNow in watch.js. Il video la insegue.
 */
UCLASS(ClassGroup = VoxShow)
class VOXSHOW_API UVoxSceneSound : public USynthComponent
{
	GENERATED_BODY()

public:
	UVoxSceneSound(const FObjectInitializer& ObjectInitializer);

	/** Il suono da far sentire; vale dalla prossima partenza. */
	void SetMix(TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> InMix);

	/** Parte dal secondo FromScene della scena. */
	void StartAt(double FromScene);
	void StopScene();
	bool IsRunning() const { return bRunning.load(); }

	/** Il secondo della scena che si sente adesso. Fermo: dove si è fermato. */
	double GetPosition() const;

	/** Il ritardo stimato tra il suono calcolato e quello che si sente. */
	double GetLatency() const { return Latency; }

	/** Il picco del suono uscito dall'ultima lettura (0–1): per le prove, visto che non si sente. */
	float TakePeak();

protected:
	virtual bool Init(int32& SampleRate) override;
	virtual int32 OnGenerateAudio(float* OutAudio, int32 NumSamples) override;

private:
	FCriticalSection MixLock;
	TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Mix;
	std::atomic<bool> bRunning { false };
	std::atomic<int64> NextFrame { 0 };
	std::atomic<float> Peak { 0.f };
	double Latency = 0.0;

	// L'orologio: una retta che segue le letture della scheda audio, smussata (le letture arrivano a scatti).
	mutable FCriticalSection ClockLock;
	double ClockBase = 0.0;
	double ClockTime = 0.0;
	bool bClockStarted = false;
	double StoppedAt = 0.0;
};
