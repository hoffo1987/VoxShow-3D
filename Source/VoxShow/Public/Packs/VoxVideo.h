#pragma once

#include "CoreMinimal.h"

#include <atomic>

/** Come è andata una conversione. */
struct FVoxVideoResult
{
	bool bOk = false;
	/** Il video era già in cache: niente ffmpeg. */
	bool bFromCache = false;
	/** Il file MP4, che si chiama come la sua impronta. */
	FString File;
	/** Impronta (BLAKE3) del file MP4. */
	FString Hash;
	int64 Size = 0;
	/** Secondi; 0 se ffmpeg non l'ha detta. */
	double Duration = 0.0;
	double Seconds = 0.0;
	/** In italiano, da mostrare così com'è. */
	FString Error;
};

/** Le scelte di una conversione. */
struct FVoxVideoOptions
{
	/** Con l'audio del video: solo se il pack non ha la musica di sottofondo. */
	bool bKeepAudio = false;
	/** La scena dopo, mentre si gioca: priorità bassa e il risparmio energetico di Windows resta. */
	bool bBackground = false;
	/** Vuoto: Saved/Cache/Video. */
	FString CacheDir;
	/** Vuoto: quello che trova FVoxVideo::FindFfmpeg. Un .cmd lo lancia cmd: serve alle prove con un ffmpeg finto. */
	FString Ffmpeg;
	/** Quanto ffmpeg può restare zitto (anche mentre legge la durata) prima di essere fermato. Le prove lo accorciano. */
	double StallSeconds = 90.0;
};

/** Una conversione in corso o finita; la si guarda da qualunque thread. */
class VOXSHOW_API FVoxVideoJob : public TSharedFromThis<FVoxVideoJob, ESPMode::ThreadSafe>
{
public:
	float GetProgress() const { return Progress.load(); }
	bool IsDone() const { return bDone.load(); }
	/** Valido quando IsDone(). */
	const FVoxVideoResult& GetResult() const { return Result; }
	/** Chiamata sul thread del gioco alla fine (subito, se è già finita). */
	void OnDone(TFunction<void(const FVoxVideoResult&)> Callback);

private:
	friend struct FVoxVideo;
	std::atomic<float> Progress { 0.f };
	std::atomic<bool> bDone { false };
	/** Qualcuno la vuole adesso: se andava in sottofondo, si spinge (priorità normale, tutti i core). */
	std::atomic<bool> bWantNow { false };
	FVoxVideoResult Result;
	FCriticalSection Section;
	TArray<TFunction<void(const FVoxVideoResult&)>> Callbacks;
	void Finish(FVoxVideoResult&& InResult);
};

/**
 * Il video del pack per Unreal: `dub_video.ogv` (Theora, che UE5 non riproduce) diventa un MP4 H.264 fino a 1080p,
 * con i fotogrammi chiave fitti per saltare subito alle battute. È transcodeVideo di src/main/media.js di VoxShow 2D
 * (profilo «host»: veryfast, CRF 18). Il risultato resta in cache, riconosciuto dall'impronta del video di partenza:
 * se il gioco originale riscrive i pack, non si riconverte niente.
 */
struct VOXSHOW_API FVoxVideo
{
	/**
	 * ffmpeg.exe, cercato come findFfmpeg di VoxShow 2D: quello scelto (Vox.Ffmpeg o -VoxFfmpeg=), accanto al gioco,
	 * winget, C:\ffmpeg, Program Files, chocolatey, scoop, le cartelle «ffmpeg*» scaricate, il PATH. Vuoto se non c'è.
	 * bRefresh rifà la ricerca.
	 */
	static FString FindFfmpeg(bool bRefresh = false);

	/** Sceglie ffmpeg.exe (vuoto: di nuovo quello che si trova da solo); resta in GameUserSettings.ini. */
	static bool SetPreferredFfmpeg(const FString& Path, FString& OutError);

	/** Cosa dire quando ffmpeg non c'è. */
	static FString MissingFfmpegMessage();

	/**
	 * La durata in secondi, letta da ffmpeg; 0 se non la sa. Come la conversione, si ferma dopo TimeoutSeconds e quando
	 * il gioco si chiude (CancelAll): allora OutError dice perché.
	 */
	static double ProbeDuration(const FString& Ffmpeg, const FString& File, FString* OutError = nullptr,
		double TimeoutSeconds = 90.0);

	/** L'impronta BLAKE3 di un file, in esadecimale; ricordata su disco per percorso, dimensione e data. */
	static FString HashFile(const FString& File);

	static FString DefaultCacheDir();

	/** Converte (o trova in cache) e aspetta: da non chiamare sul thread del gioco. */
	static FVoxVideoResult Convert(const FString& Source, const FVoxVideoOptions& Options,
		TFunction<void(float)> OnProgress = nullptr, FVoxVideoJob* Job = nullptr);

	/**
	 * Un MP4 già pronto per Unreal (una scena ricevuta dall'host, compito 016): niente conversione, solo impronta,
	 * misura e durata, lette in un thread suo.
	 */
	static TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Ready(const FString& Mp4);

	/** Converte in un thread suo. La stessa conversione chiesta due volte è lo stesso lavoro. */
	static TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> ConvertAsync(const FString& Source, const FVoxVideoOptions& Options);

	/**
	 * Lancia ffmpeg per un lavoro breve (la durata, l'audio di una clip, una prova) e aspetta al massimo TimeoutSeconds;
	 * si ferma anche con CancelAll. Vuoto se è andata bene; altrimenti l'errore in italiano, con l'ultima riga di
	 * ffmpeg. OutLog ha quello che ffmpeg ha scritto.
	 */
	static FString RunFfmpeg(const FString& Ffmpeg, const FString& Params, double TimeoutSeconds = 120.0, FString* OutLog = nullptr);

	/** Un percorso tra virgolette, con le barre di Windows, per la riga di comando di ffmpeg. */
	static FString QuotePath(const FString& Path);

	/** Toglie i pezzi lasciati da conversioni interrotte (un gioco chiuso a metà) più vecchi di sei ore. */
	static int32 CleanCache(const FString& CacheDir = FString());

	/** Il gioco si chiude: ferma ffmpeg e aspetta (al massimo qualche secondo) che le conversioni lascino stare i file. */
	static void CancelAll();
};
