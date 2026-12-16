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
 * Il passaggio dal mixer (scrive, un blocco alla volta) al gioco (legge, una volta per fotogramma), senza lock: il
 * gioco riceve il blocco più forte arrivato dall'ultima lettura, e sa se ne è arrivato almeno uno.
 */
class VOXSHOW_API FVoxSpeechCell
{
public:
	/** Dal mixer: il valore efficace di un blocco nuovo. */
	void Push(float Level);

	/** Dal gioco, da un solo lettore: il blocco più forte arrivato dall'ultima volta; falso se non ne è arrivato nessuno. */
	bool Take(float& OutLevel);

private:
	/** In alto quanti blocchi sono arrivati in tutto, in basso i bit del più forte non ancora letto. */
	std::atomic<uint64> State{0};
	uint32 Taken = 0;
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
