#pragma once

#include "CoreMinimal.h"

/** Cosa fare con il video, guardato l'orologio della scena. */
enum class EVoxVideoMove : uint8
{
	Nothing,
	/** Fermo: la scena non è ancora cominciata o il video è finito. */
	Pause,
	/** Fermo e deve partire: salta a Target e parte. */
	Play,
	/** Va, ma è fuori tempo: salta a Target. */
	Seek,
};

struct FVoxVideoDecision
{
	EVoxVideoMove Move = EVoxVideoMove::Nothing;
	double Target = 0.0;
};

/** Com'è messo il video adesso. */
struct FVoxVideoState
{
	/** Dove è la scena, in secondi (negativo prima della partenza). */
	double Clock = 0.0;
	/** Dove è il video. */
	double MediaTime = 0.0;
	bool bPlaying = false;
	/** Quanto dura il video (0 se ancora non si sa). */
	double VideoDuration = 0.0;
	/** Secondi dall'ultimo salto (o dalla partenza). */
	double SinceSeek = 1000.0;
	/** Da quanti secondi lo scarto è oltre SeekThreshold (0 se adesso non lo è). */
	double OverFor = 0.0;
	/** Lo scarto medio da quando il video si è assestato, e da quanti secondi lo si misura. */
	double AverageDrift = 0.0;
	double AverageFor = 0.0;
};

/**
 * Il video insegue l'orologio dell'audio, come WatchPlayer.tick di VoxShow 2D (watch.js). In 2D il video poteva
 * correre del 4% per riprendersi; il lettore di Unreal va solo a velocità 1, quindi qui si salta e basta:
 * - uno scarto grande (oltre un decimo di secondo, per almeno un quarto di secondo) si corregge subito;
 * - uno scarto piccolo ma fisso (oltre 40 ms di media per 2 s) si corregge con un salto solo.
 * Il lettore ci mette un po' a ripartire dal punto nuovo, più da fermo che mentre va: per questo si salta un filo
 * avanti, di quanto lo schermo ha misurato l'ultima volta.
 */
struct VOXSHOW_API FVoxVideoFollow
{
	double SeekThreshold = 0.1;
	double Persist = 0.25;
	double FineThreshold = 0.04;
	double FineAfter = 2.0;
	/** Dopo un salto si aspetta tanto prima di giudicare di nuovo. */
	double SettleSeconds = 1.0;
	/** Gli ultimi istanti del video non si inseguono (come in 2D). */
	double EndMargin = 0.05;
	/**
	 * Quanto avanti saltare, da fermo e mentre va. Lo schermo li misura a ogni salto; si parte da quelli misurati con
	 * Electra Protron su un PC di casa (compito 009).
	 */
	double PlayLead = 0.22;
	double SeekLead = 0.14;

	FVoxVideoDecision Decide(const FVoxVideoState& State) const;
};
