#pragma once

#include "CoreMinimal.h"

/** Un suono in memoria: 48 kHz, stereo, 16 bit, i campioni dei due canali alternati. */
struct VOXSHOW_API FVoxPcm
{
	static constexpr int32 Rate = 48000;
	static constexpr int32 Channels = 2;

	TArray<int16> Samples;

	int64 Frames() const { return Samples.Num() / Channels; }
	double Duration() const { return static_cast<double>(Frames()) / Rate; }

	/** Legge un WAV PCM a 16 bit e 48 kHz, stereo (quelli che scrive FVoxAudio) o mono (le take, raddoppiate). */
	static bool LoadWav(const FString& File, FVoxPcm& Out, FString& OutError);

	/** Per le prove: un WAV così, scritto da qui. */
	bool SaveWav(const FString& File) const;
};

/** Com'è andata la preparazione di un suono. */
struct FVoxAudioResult
{
	bool bOk = false;
	/** Il file non ha audio (un video muto): non è un errore. */
	bool bNoAudio = false;
	bool bFromCache = false;
	/** Il WAV in cache. */
	FString File;
	FString Error;
};

/**
 * I suoni dei pack per Unreal: le clip (WAV, MP3, OGG), la musica di sottofondo e l'audio del video diventano WAV a
 * 48 kHz stereo con ffmpeg, una volta sola: restano in Saved/Cache/Audio, riconosciuti dall'impronta del file di
 * partenza. Così suonano tutti sullo stesso orologio, come i buffer di Web Audio in VoxShow 2D (watch.js).
 */
struct VOXSHOW_API FVoxAudio
{
	static FString DefaultCacheDir();

	/** Prepara il WAV (o lo trova in cache) e aspetta: da non chiamare sul thread del gioco. */
	static FVoxAudioResult Decode(const FString& Source, const FString& CacheDir = FString(), const FString& Ffmpeg = FString());

	/** Prepara e carica in memoria. Un WAV già a 48 kHz e 16 bit si legge direttamente. */
	static bool Load(const FString& Source, FVoxPcm& Out, FString& OutError, bool* bOutNoAudio = nullptr,
		const FString& CacheDir = FString());
};
