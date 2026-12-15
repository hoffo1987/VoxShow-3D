#pragma once

#include "CoreMinimal.h"
#include "Packs/VoxPacks.h"
#include "Scene/VoxSceneMix.h"

/** Che scena preparare: un pack, con quali battute e quali take. */
struct FVoxSceneRequest
{
	FVoxDubPack Pack;
	/** Le battute da non far sentire (id delle clip): quelle di chi doppia, nella sua stanza. */
	TSet<FString> Muted;
	/** Al posto dell'originale: id della clip → file della take. */
	TMap<FString, FString> Takes;
};

/** La scena pronta per uno schermo: il suono messo a tempo e il video muto. */
struct FVoxSceneAssets
{
	bool bOk = false;
	FString Error;
	TSharedPtr<FVoxSceneMix, ESPMode::ThreadSafe> Mix;
	FString VideoFile;
	double VideoDuration = 0.0;
	/** Quante battute suonano (originali e take, ogni tempo conta una volta). */
	int32 Lines = 0;
	/** Avvisi in italiano: una clip che non si legge non ferma la scena. */
	TArray<FString> Warnings;
	double Seconds = 0.0;
};

/**
 * Prepara una scena come WatchPlayer.load di VoxShow 2D: la musica (o l'audio del video, se il pack non ha la musica),
 * le battute originali e le take ai loro tempi, il video convertito e muto. Volumi di partenza di VoxShow 2D: musica
 * 0,8, originali 0,9, take 1. Una take non dura più del suo originale più 0,25 s; se l'originale non si legge, si
 * ferma dove comincia la battuta dopo (con un avviso).
 */
struct VOXSHOW_API FVoxScene
{
	static constexpr float BackingGain = 0.8f;
	static constexpr float OriginalGain = 0.9f;
	static constexpr float TakeGain = 1.f;
	static constexpr double PlayTail = 0.25;
	/** Una take senza originale e senza battute dopo: al massimo tanto. */
	static constexpr double OrphanTakeLimit = 30.0;
	/** Il quadro riparte un secondo prima della battuta (PRE_ROLL di VoxShow 2D). */
	static constexpr double PreRoll = 1.0;

	/** Prepara in un thread suo; OnDone arriva sul thread del gioco. */
	static void Prepare(const FVoxSceneRequest& Request, TFunction<void(const FVoxSceneAssets&)> OnDone);

	/** Lo stesso, aspettando: da non chiamare sul thread del gioco. */
	static FVoxSceneAssets PrepareNow(const FVoxSceneRequest& Request);
};
