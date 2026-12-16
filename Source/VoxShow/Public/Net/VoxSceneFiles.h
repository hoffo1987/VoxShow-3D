#pragma once

#include "CoreMinimal.h"
#include "VoxSceneFiles.generated.h"

/** Un file della scena che l'host manda (compito 016). */
USTRUCT()
struct VOXSHOW_API FVoxSceneFile
{
	GENERATED_BODY()

	/** Il nome nella cartella del pack, senza cartelle: `01.ogg`, `_pack_info.ini`, `dub_video.mp4`. */
	UPROPERTY()
	FString Name;

	UPROPERTY()
	int64 Size = 0;

	/** BLAKE3, 64 cifre (FVoxVideo::HashFile). */
	UPROPERTY()
	FString Hash;
};

/** L'elenco dei file di una scena, dall'host a chi non ce l'ha. */
USTRUCT()
struct VOXSHOW_API FVoxSceneManifest
{
	GENERATED_BODY()

	/** L'impronta della scena (FVoxEveningScene::Print): è anche il nome della cartella sull'ospite. */
	UPROPERTY()
	FString Print;

	UPROPERTY()
	FString Title;

	/** Falso finché l'host la prepara (Progress) o se non ci riesce (Error). */
	UPROPERTY()
	bool bReady = false;

	UPROPERTY()
	float Progress = 0.f;

	UPROPERTY()
	FString Error;

	/** I file del pack, più `dub_video.mp4` (già convertito, muto) e `dub_video.m4a` (il suono, se il pack non ha la musica). */
	UPROPERTY()
	TArray<FVoxSceneFile> Files;

	/** Il video del pack sull'host (`dub_video.ogv`): chi ha lo stesso lo converte da sé invece di scaricarlo. */
	UPROPERTY()
	FString SourceHash;

	UPROPERTY()
	int64 SourceSize = 0;

	const FVoxSceneFile* Find(const FString& Name) const
	{
		return Files.FindByPredicate([&Name](const FVoxSceneFile& File) { return File.Name == Name; });
	}

	/**
	 * Quanti byte occupa al massimo nel messaggio del motore (ClientSceneManifest): ogni testo come lo scrive FArchive
	 * (4 byte di misura, poi un byte a lettera, o due se c'è una lettera fuori dall'ASCII), più i numeri. Un messaggio
	 * più grosso di 64 KB il motore lo butta (DataChannel.cpp): sopra MaxWireBytes l'host manda solo l'errore.
	 */
	int32 WireBytes() const;

	/** Il massimo per WireBytes: 48 KB, con margine per le intestazioni del motore. */
	static constexpr int32 MaxWireBytes = 48 * 1024;
};
