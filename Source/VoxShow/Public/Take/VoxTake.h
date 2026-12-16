#pragma once

#include "CoreMinimal.h"

struct FVoxPcm;

/** Dove attacca la voce dell'originale di una battuta: refStarts di VoxShow 2D. */
struct FVoxTakeReference
{
	bool bValid = false;
	double Duration = 0.0;
	/** Dove attaccano la linea e il conto alla rovescia (anche oltre una breve pausa verso la prima frase). */
	double Attack = 0.0;
	/** Lo stesso senza scavalcare pause, come si misura la take. Il ritardo si conta dal più vicino dei due. */
	double Core = 0.0;
};

/** Una registrazione da rifinire. */
struct FVoxTakeInput
{
	/** La registrazione grezza, mono. */
	TArray<float> Samples;
	int32 SampleRate = 48000;
	/** Secondi registrati prima che cominciasse la battuta (il pre-roll; meno se la battuta è all'inizio della scena). */
	double PreRoll = 1.0;
	/** Di quanto la voce arriva al microfono dopo il punto della scena che si sentiva (stima, secondi). */
	double Latency = 0.0;
	/** Soglia del taglio dei silenzi: noiseGate di VoxShow 2D. */
	float Gate = 0.02f;
	FVoxTakeReference Reference;
};

/** La take rifinita. */
struct FVoxTakeResult
{
	bool bOk = false;
	FString Error;
	/** Mono a 48 kHz, con il picco verso -1 dBFS; comincia dove comincia la battuta. */
	TArray<float> Pcm;
	double Duration = 0.0;
	/** Il picco della voce prima di alzarla, e di quanto si è alzata (al massimo 3 volte). */
	float RawPeak = 0.f;
	float Gain = 1.f;
	/** Da dove parte la voce nella registrazione grezza (secondi). */
	double TrimStart = 0.0;
	/** Con l'originale: la take è messa sul suo attacco. */
	bool bAligned = false;
	/** Di quanto chi doppia era in ritardo (+) o in anticipo (-) sull'attacco dell'originale. */
	double Lag = 0.0;
	/** Di quanto si è spostata la take (Lag, al massimo 0,75 s). */
	double Fix = 0.0;
	/** L'attacco dell'originale da cui si è misurato (secondi dall'inizio della battuta). */
	double ReferenceOnset = 0.0;
	/** Dove attacca la voce nella take finita, misurato di nuovo (secondi dall'inizio della battuta). */
	double Onset = 0.0;
	/** «Troppo forte» o «Troppo basso», o vuoto. */
	FString Advice;
};

/**
 * La take di VoxShow 2D (`mic.js` finalizeTake, `app.js` recStop, 0.9.6), a 48 kHz e fuori dalla chat vocale
 * (decisione 22): il pre-roll si azzera fino a 0,35 s prima della battuta, si tolgono i silenzi, l'attacco va dove
 * attacca l'originale (correzione fino a 0,75 s), la take non supera l'originale più 0,25 s e il picco va verso -1 dBFS.
 *
 * Senza motore: lo prova VoxShow.Take.Rifinitura; la registrazione vera è UVoxTakeRecorder.
 */
struct VOXSHOW_API FVoxTake
{
	static constexpr int32 Rate = 48000;
	/** La scena riparte un secondo prima della battuta. */
	static constexpr double PreRoll = 1.0;
	/** Si registra fino alla fine dell'originale più mezzo secondo. */
	static constexpr double RecordTail = 0.5;
	/** Senza l'originale (non si legge): fino a 8 s dopo l'inizio della battuta. */
	static constexpr double RecordWithoutReference = 8.0;
	/** Mai più di un minuto di registrazione. */
	static constexpr double MaxSeconds = 60.0;
	/** Il pre-roll si azzera fino a tanto prima della battuta: lì ci sono il clic del tasto e i respiri. */
	static constexpr double QuietBefore = 0.35;
	/** Quanto si torna indietro al massimo, nella take, dall'ancora della voce. */
	static constexpr double MaxBack = 0.8;
	/** La correzione più grande: oltre, è un errore vero e si corregge solo in parte. */
	static constexpr double MaxFix = 0.75;
	static constexpr float DefaultGate = 0.02f;

	/** L'attacco dell'originale. Mono a qualunque frequenza. */
	static FVoxTakeReference Reference(TConstArrayView<float> Mono, int32 SampleRate);
	/** L'attacco dell'originale, dal suono della scena (stereo a 48 kHz). */
	static FVoxTakeReference Reference(const FVoxPcm& Pcm);

	/** Quanti secondi registrare in tutto: il pre-roll, l'originale e RecordTail, entro MaxSeconds. */
	static double RecordSeconds(const FVoxTakeReference& Reference, double PreRollSeconds);

	/** Rifinisce una registrazione. Senza voce: bOk falso e un errore da far leggere. */
	static FVoxTakeResult Finish(FVoxTakeInput Input);

	/** Il tratto con la voce (60 ms prima e 150 ms dopo), o falso se è tutto silenzio: trimSilence. */
	static bool TrimSilence(TConstArrayView<float> Samples, int32 SampleRate, float Gate, int32& OutStart, int32& OutEnd);

	/** Dissolvenza a coseno su Count campioni da From: in entrata (bIn) o in uscita. */
	static void FadeEdge(TArrayView<float> Samples, int32 From, int32 Count, bool bIn);

	/** Cambia frequenza: interpolazione sotto, media dei blocchi sopra (la voce non ha niente oltre gli 8 kHz). */
	static TArray<float> ToRate(TConstArrayView<float> Samples, int32 FromRate, int32 ToRate);

	/** WAV mono a 16 bit e 48 kHz. */
	static bool SaveWav(TConstArrayView<float> Pcm, const FString& File);

	/** Lo stesso WAV in memoria: è quello che va all'host (compito 012). */
	static TArray<uint8> EncodeWav(TConstArrayView<float> Pcm);

	/**
	 * Se dei byte sono una take che si può suonare: RIFF/WAVE con le misure giuste, PCM a 16 bit, mono o stereo, da
	 * 8 a 192 kHz, e almeno 10 ms di campioni tutti presenti. Falso con il motivo, per esempio per un WAV vuoto o
	 * troncato. L'host lo guarda prima di salvare e confermare una take.
	 */
	static bool CheckWav(TConstArrayView<uint8> Bytes, FString& OutWhy);
};
