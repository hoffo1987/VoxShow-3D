#pragma once

#include "CoreMinimal.h"
#include "Packs/VoxPacks.h"
#include "Packs/VoxVideo.h"
#include "Subsystems/GameInstanceSubsystem.h"

#include "VoxPackSubsystem.generated.h"

/**
 * I dub pack di questo PC: li legge all'avvio, in un thread suo (73 pack: un secondo), dalle cartelle di
 * FVoxPacks::DefaultRoots, e prepara il loro video per Unreal (FVoxVideo). Comandi di console: Vox.Pack (l'elenco),
 * Vox.PackConverti <numero o chiave> [esci], Vox.Ffmpeg [percorso].
 */
UCLASS()
class VOXSHOW_API UVoxPackSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVoxPackSubsystem* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Rilegge le cartelle dei pack; alla fine OnPacksChanged. */
	void Rescan();
	bool IsScanning() const { return bScanning; }

	/** Fa Then subito se i pack sono già letti, se no appena finisce la lettura (sul thread del gioco). */
	void WhenReady(TFunction<void()> Then);

	/** In ordine di titolo. */
	const TArray<FVoxDubPack>& GetPacks() const { return Packs; }
	const FVoxDubPack* FindPack(const FString& Key) const;

	/** Il video del pack per Unreal, in cache se c'è già; con l'audio solo se il pack non ha la musica di sottofondo. */
	TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> PrepareVideo(const FVoxDubPack& Pack, bool bBackground = false) const;

	FSimpleMulticastDelegate OnPacksChanged;

private:
	TArray<FVoxDubPack> Packs;
	bool bScanning = false;
	int32 ScanNumber = 0;
	TArray<TFunction<void()>> Waiting;
};
