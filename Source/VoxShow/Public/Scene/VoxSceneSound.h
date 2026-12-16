#pragma once

#include "Components/SynthComponent.h"
#include "CoreMinimal.h"
#include "Scene/VoxSceneMix.h"

#include <atomic>

#include "VoxSceneSound.generated.h"

/**
 * L'orologio della scena, tra il thread del gioco (che fa ripartire) e quello dell'audio (che calcola i blocchi). Tutto
 * quello che serve a un blocco (punto di partenza, generazione, ritardo) si prende insieme; un blocco cominciato prima
 * di una ripartenza non tocca più l'orologio. Senza motore: lo prova VoxShow.Scena.Orologio.
 */
class VOXSHOW_API FVoxSceneClock
{
public:
	struct FBlock
	{
		uint64 Generation = 0;
		int64 First = 0;
		double Latency = 0.0;
	};

	/** Riparte dal secondo FromScene; Latency è il ritardo tra il suono calcolato e quello che si sente. */
	void Restart(double FromScene, double InLatency, double Now);
	/**
	 * Riparte agganciato a un istante (compito 021): all'istante LocalStart di FPlatformTime si sente lo zero della
	 * scena, prima i secondi negativi, dopo quelli che seguono. Il punto da cui calcolare si decide solo al primo
	 * blocco, quando si sa quando la scheda audio lo chiede: così il ritardo tra la richiesta e il primo blocco non
	 * sposta la scena.
	 */
	void RestartAt(double LocalStart, double InLatency, double Now);
	/** Il thread dell'audio prende il prossimo blocco di Frames fotogrammi; Now serve a una ripartenza agganciata. */
	FBlock BeginBlock(int32 Frames, double Now = -1.0);
	/** Il blocco è calcolato: l'orologio segue. Falso se intanto la scena è ripartita (il blocco va rifatto). */
	bool EndBlock(const FBlock& Block, double Now);
	/** Il secondo della scena che si sente a Now. */
	double GetPosition(double Now) const;
	double GetLatency() const;
	/** Se dall'ultima partenza la scheda audio ha già chiesto un blocco (l'orologio va). */
	bool HasStarted() const;

private:
	mutable FCriticalSection Lock;
	uint64 Generation = 0;
	int64 NextFrame = 0;
	double Latency = 0.0;
	// Una retta che segue le letture della scheda audio, smussata (le letture arrivano a scatti).
	double Base = 0.0;
	double Time = 0.0;
	bool bStarted = false;
	/** Agganciato a un istante e non ancora partito: il primo blocco decide da dove. */
	bool bAnchorPending = false;
	double Anchor = 0.0;
};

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

	/** Parte in modo che all'istante LocalStart (FPlatformTime) si senta lo zero della scena (compito 021). */
	void StartAtTime(double LocalStart);
	void StopScene();
	bool IsRunning() const { return bRunning.load(); }

	/** Il secondo della scena che si sente adesso. Fermo: dove si è fermato. */
	double GetPosition() const;

	/** Il ritardo stimato tra il suono calcolato e quello che si sente. */
	double GetLatency() const { return Clock.GetLatency(); }

	/** Se la scheda audio sta chiedendo il suono (senza scheda, o con -nosound, l'orologio resta fermo). */
	bool IsClockRunning() const { return bRunning.load() && Clock.HasStarted(); }

	/** Il picco del suono uscito dall'ultima lettura (0–1): per le prove, visto che non si sente. */
	float TakePeak();

protected:
	virtual bool Init(int32& SampleRate) override;
	virtual int32 OnGenerateAudio(float* OutAudio, int32 NumSamples) override;

private:
	/** Il ritardo stimato: i buffer della scheda audio, più un blocco del sintetizzatore. */
	double EstimateLatency() const;

	FCriticalSection MixLock;
	TSharedPtr<const FVoxSceneMix, ESPMode::ThreadSafe> Mix;
	std::atomic<bool> bRunning { false };
	std::atomic<float> Peak { 0.f };
	FVoxSceneClock Clock;
	double StoppedAt = 0.0;
};
