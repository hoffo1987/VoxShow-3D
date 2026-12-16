#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"

/** Una clip di un dub pack: una battuta, con l'audio originale e i tempi in cui si dice nel video. */
struct FVoxPackClip
{
	/** Il nome del file senza estensione: «01_Sue Storm». */
	FString Id;
	FString AudioPath;
	/** Vuota se il pack non ha nessuna immagine. */
	FString ImagePath;
	FString Caption;
	/** Secondi del video in cui la battuta comincia, in ordine; almeno uno. */
	TArray<double> Timestamps;
	/** Chi la dice; «(senza nome)» se il pack non lo scrive. */
	TArray<FString> Characters;
};

/** Un personaggio del pack, nell'ordine in cui parla la prima volta. */
struct FVoxPackCharacter
{
	FString Name;
	int32 Lines = 0;
	/** Nel pack è tra i personaggi scelti di partenza. */
	bool bPreselected = false;
};

/** Una cartella dove cercare i pack, e da dove vengono: «originale» (The Choicer Voicer) o «voxshow». */
struct FVoxPackRoot
{
	FString Dir;
	FString Source;
};

/** Un dub pack letto dal disco: è `loadDubPack` di src/main/packs.js di VoxShow 2D. */
struct VOXSHOW_API FVoxDubPack
{
	/** «<origine>:<cartella relativa>», con le barre in avanti: unico tra tutte le cartelle lette. */
	FString Key;
	FString Source;
	FString Dir;
	FString Title;
	TArray<FString> Authors;
	FString Subtitle;
	FString Readme;
	FString IconPath;
	FString VideoPath;
	int64 VideoSize = 0;
	FDateTime VideoTime;
	/**
	 * Una scena ricevuta dall'host (compito 016): al posto di `dub_video.ogv` c'è `dub_video.mp4`, già convertito e muto,
	 * che non si converte più. Il suono del video, se il pack non ha la musica, è a parte in `dub_video.m4a`.
	 */
	bool bVideoReady = false;
	FString VideoSoundPath;
	/** La musica di sottofondo (_backing_track): se c'è, il video si converte senza audio. */
	FString BackingPath;
	TArray<FVoxPackClip> Clips;
	TArray<FVoxPackCharacter> Characters;
	/**
	 * I file della cartella che il pack usa davvero, oltre al video: le info, l'autore e il sottotitolo se si leggono da
	 * lì, l'icona, la musica, e di ogni battuta tenuta l'audio, il testo e l'immagine. È quello che l'host manda a chi non
	 * ha la scena (compito 016): con questi file l'ospite rilegge lo stesso pack, e il resto della cartella resta a casa.
	 */
	TArray<FString> Files;

	/** Per i confronti con VoxShow 2D (Tools/vettori_packs.js): i percorsi relativi alla cartella del pack. */
	TSharedRef<FJsonObject> ToJson() const;
};

/**
 * La scansione dei dub pack compatibili con The Choicer Voicer: src/main/packs.js di VoxShow 2D portato in C++, regola
 * per regola. Un pack è una cartella con `dub_video.ogv`, le clip (`<nome>.wav|mp3|ogg` con il loro `<nome>.txt` in
 * formato ConfigFile di Godot: caption, image, dub_timestamps, dub_characters) e `_pack_info.ini` (title, icon, authors,
 * readme, subtitle, preselected_dub_characters). Una clip senza dub_timestamps non serve al doppiaggio e si salta; un
 * pack senza clip buone si salta. Si cerca fino a tre cartelle sotto quella di partenza.
 */
struct VOXSHOW_API FVoxPacks
{
	/** Le cartelle di sempre: i pack di VoxShow 2D, quelli del gioco originale e le scene ricevute, se ci sono. */
	static TArray<FVoxPackRoot> DefaultRoots();

	/**
	 * Le scene ricevute dagli host (compito 016): Saved/Serata/Scene, una cartella per scena (la sua impronta). Per le
	 * prove la si cambia con -VoxSceneDir=<cartella>.
	 */
	static FString ReceivedDir();

	/** La chiave del pack di una scena ricevuta (la cartella ReceivedDir/<impronta>). */
	static FString ReceivedKey(const FString& Print) { return TEXT("serata:") + Print; }

	/** Dove si mette insieme una scena che sta arrivando: accanto a ReceivedDir, fuori dalle cartelle dei pack. */
	static FString ArrivingDir();

	/** Legge una cartella. Vuoto se non è un dub pack. Gli avvisi (in italiano) finiscono in OutLog, se c'è. */
	static TOptional<FVoxDubPack> LoadDubPack(const FString& Dir, const FString& Source, const FString& RootDir,
		TArray<FString>* OutLog = nullptr);

	/** Tutti i pack delle cartelle date, in ordine di titolo (come localeCompare in italiano, senza maiuscole e accenti). */
	static TArray<FVoxDubPack> Scan(const TArray<FVoxPackRoot>& Roots, TArray<FString>* OutLog = nullptr);

	/** Come Number(valore) in JavaScript, per i tempi scritti in modo strano. */
	static double JsNumber(const TSharedPtr<FJsonValue>& Value);

	/** Come Number(testo) in JavaScript: spazi intorno, vuoto = 0, Infinity, 0x/0o/0b; il resto NaN. */
	static double JsStringToNumber(const FString& Text);
};
