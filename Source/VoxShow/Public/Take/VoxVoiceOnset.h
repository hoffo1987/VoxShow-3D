#pragma once

#include "CoreMinimal.h"

/**
 * Dove comincia la voce in un suono: il rilevatore di VoxShow 2D (`analysis.js`, 0.9.6: analyze, voiceOnset,
 * voiceStart), portato riga per riga per dare gli stessi tempi. Serve a mettere l'attacco della take dove attacca
 * l'originale (compito 010). Lavora a 16 kHz mono, a fotogrammi di 10 ms.
 *
 * Senza motore: lo provano VoxShow.Take.Attacco (gli stessi segnali di test/onset-check.mjs, con i tempi che dà
 * VoxShow 2D) e VoxShow.Take.Rifinitura.
 */
struct VOXSHOW_API FVoxVoiceAnalysis
{
	static constexpr int32 Rate = 16000;
	static constexpr int32 Window = 512;
	static constexpr int32 Hop = 160;
	/** Un fotogramma: 10 ms. */
	static constexpr double Frame = static_cast<double>(Hop) / Rate;
	/** Il fotogramma f descrive l'istante f * Frame + 16 ms. */
	static constexpr double FrameCenter = static_cast<double>(Window) / 2.0 / Rate;

	int32 Frames = 0;
	/** Il volume di ogni fotogramma (RMS senza la media). */
	TArray<float> Env;
	/** L'intonazione di ogni fotogramma in Hz, 0 dove non c'è voce intonata (mediana a 5). */
	TArray<float> Pitch;
	double MaxEnv = 1e-6;
	/** Il primo fotogramma sopra -20 dB dal picco. */
	int32 On = 0;
	double Duration = 0.0;
	/** L'istante del fotogramma On. */
	double OnsetSec = 0.0;
	/** L'intonazione tipica (mediana dei fotogrammi intonati), 0 se non ce ne sono. */
	float Median = 0.f;

	/** Samples: mono a 16 kHz. */
	static FVoxVoiceAnalysis Analyze(TConstArrayView<float> Samples);

	/** Mono a Rate, dalla media di blocchi: resampleLinear di VoxShow 2D. */
	static TArray<float> Resample(TConstArrayView<float> Samples, int32 FromRate, int32 ToRate = Rate);

	/** L'istante (secondi) del fotogramma Index. */
	static double FrameSeconds(int32 Index);

	/** L'ancora intonata (secondi), o l'attacco semplice se non c'è: voiceOnset. */
	double VoiceOnset() const;

	/**
	 * Dove comincia davvero la voce (secondi): voiceStart. MaxBack: quanto si torna indietro al massimo dall'ancora
	 * (la take: 0,8 s; un respiro staccato non entra). bPhrases (solo l'originale): scavalca anche una pausa fino a
	 * 0,6 s verso una frase forte che la precede.
	 */
	double VoiceStart(double MaxBack = TNumericLimits<double>::Max(), bool bPhrases = false) const;

private:
	int32 VoicedAnchor() const;
};
