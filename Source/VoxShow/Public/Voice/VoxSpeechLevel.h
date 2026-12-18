#pragma once

#include "CoreMinimal.h"
#include "Sound/SoundEffectSource.h"
#include <atomic>
#include "VoxSpeechLevel.generated.h"

class USoundEffectSourcePresetChain;

/**
 * Quanto forte parla un altro giocatore, per la sua bocca (compito 032). Si misura la voce già decodificata, nel mixer
 * di chi ascolta, togliendo il volume con cui la sente: la bocca si muove uguale da vicino, da lontano o da una porta
 * aperta. La scala è quella di FVoxMouthTrack (compito 007): valore efficace a blocchi di 10 ms, ampiezza lineare
 * (0..1, 1 = fondo scala).
 */
struct VOXSHOW_API FVoxSpeechMeter
{
	/** Un blocco, in secondi: come FVoxMouthTrack. */
	static constexpr float BlockSeconds = 0.01f;
	/** Sotto questo guadagno (-80 dB) un campione non dice più quanto è forte la voce e non conta. */
	static constexpr float MinGain = 1e-4f;

	/** Campioni al secondo e canali di quello che arriva a Process (interlacciato). */
	void Init(float SampleRate, int32 Channels);

	/**
	 * Campioni che il mixer ha già moltiplicato per un guadagno che va in linea retta da StartGain a EndGain lungo il
	 * buffer, come Audio::ArrayFade. Per ogni blocco di 10 ms che si chiude chiama OnBlock con il suo valore efficace
	 * prima del guadagno. Un blocco con tutti i campioni sotto MinGain non dà niente: senza suono non si sa quanto è
	 * forte la voce. I blocchi vanno a cavallo dei buffer.
	 */
	void Process(TConstArrayView<float> Samples, float StartGain, float EndGain, TFunctionRef<void(float)> OnBlock);

	/** Campioni in un blocco, contando tutti i canali. */
	int32 GetBlockSamples() const { return BlockSamples; }

private:
	int32 BlockSamples = 160;
	int32 Filled = 0;
	int32 Counted = 0;
	double Sum = 0.0;
};

/**
 * Il passaggio dal mixer (scrive, un blocco alla volta) al gioco (legge, una volta per fotogramma), senza lock. Ogni
 * blocco porta il momento in cui il mixer l'ha misurato: il gioco riceve il più forte tra quelli arrivati dall'ultima
 * lettura e misurati nell'ultimo decimo di secondo, e il momento del più recente. Così, se il gioco resta fermo per un
 * po' (si blocca, non c'è chi ascolta, si guarda da spettatore), quando riprende un blocco vecchio non torna buono e
 * un picco di prima non copre la voce di adesso (revisione di Astra della #31).
 */
class VOXSHOW_API FVoxSpeechCell
{
public:
	/** Quanto vale un blocco dopo che il mixer l'ha misurato: come MouthLevelHold della bocca (compito 011). */
	static constexpr double FreshSeconds = 0.1;
	/**
	 * I blocchi tenuti per il gioco: 320 ms, più del decimo di secondo anche con due sorgenti della stessa voce insieme.
	 * Quelli più vecchi si riscrivono: sarebbero comunque scaduti.
	 */
	static constexpr uint32 Capacity = 32;

	/**
	 * Dal mixer, anche da più thread insieme (il mixer fa le sorgenti in parallelo): il valore efficace di un blocco
	 * nuovo e quando è stato misurato, in secondi di FPlatformTime::Seconds.
	 */
	void Push(float Level, double Time);

	/**
	 * Dal gioco, da un solo lettore, adesso (Now, stesso orologio di Push): il blocco più forte tra quelli arrivati
	 * dall'ultima lettura e misurati da non più di FreshSeconds, e in OutTime quando è stato misurato il più recente di
	 * questi. Falso se non ce n'è nessuno: i blocchi scaduti si scartano lo stesso.
	 */
	bool Take(double Now, float& OutLevel, double& OutTime);

private:
	/** Un blocco. Seq è il suo numero più uno quando è scritto, zero mentre si scrive: chi legge vede se è intero. */
	struct FSlot
	{
		std::atomic<uint64> Seq{0};
		std::atomic<float> Level{0.f};
		std::atomic<double> Time{0.0};
	};

	FSlot Slots[Capacity];
	/** Quanti blocchi il mixer ha preso in tutto, anche se uno lo sta ancora scrivendo. */
	std::atomic<uint64> Next{0};
	/** Il primo blocco che il gioco non ha ancora letto. */
	uint64 Taken = 0;
};

/** Dove il misuratore di una voce scrive. */
USTRUCT()
struct VOXSHOW_API FVoxSpeechLevelSettings
{
	GENERATED_BODY()

	/** La cella di un giocatore, letta da UVoxVoiceSubsystem. Non si salva. */
	TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe> Cell;
};

/**
 * Il misuratore nella catena degli effetti della voce di un altro giocatore: lascia passare il suono com'è e scrive il
 * livello nella sua cella. Gira nel mixer, dopo il volume e prima del taglio delle alte e dello spazializzatore.
 */
class VOXSHOW_API FVoxSpeechLevel : public FSoundEffectSource
{
public:
	virtual void Init(const FSoundEffectSourceInitData& InInitData) override;
	virtual void OnPresetChanged() override;
	virtual void ProcessAudio(const FSoundEffectSourceInputData& InData, float* OutAudioBufferData) override;

	/** Per i test: la cella senza passare dal preset. */
	void SetCell(const TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe>& InCell) { Cell = InCell; }

private:
	FVoxSpeechMeter Meter;
	TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe> Cell;
	/** Il volume alla fine del buffer prima: il mixer ci fa partire la rampa di questo. Negativo all'inizio. */
	float LastGain = -1.f;
};

UCLASS()
class VOXSHOW_API UVoxSpeechLevelPreset : public USoundEffectSourcePreset
{
	GENERATED_BODY()

public:
	EFFECT_PRESET_METHODS(VoxSpeechLevel)

	/** Un misuratore che scrive in Cell, già nella sua catena: è quella da dare alla voce (FVoiceSettings). */
	static USoundEffectSourcePresetChain* MakeChain(UObject* Outer, const TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe>& Cell);

	UPROPERTY(Transient)
	FVoxSpeechLevelSettings Settings;
};
