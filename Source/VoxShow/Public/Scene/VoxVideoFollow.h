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

/** Come sta andando il video rispetto all'audio: per le prove e per il registro. */
struct VOXSHOW_API FVoxScreenStats
{
	int32 Seeks = 0;
	/** Scarto video − audio (secondi; positivo: il video è avanti), solo a video assestato. */
	double LastDrift = 0.0;
	/**
	 * Lo scarto alla partenza: la media dei primi istanti assestati dopo Play, presa prima di qualunque correzione
	 * (non entra nella media).
	 */
	double StartDrift = 0.0;
	bool bStartMeasured = false;
	double MaxAbsDrift = 0.0;
	double SumAbsDrift = 0.0;
	int32 Samples = 0;
	TArray<double> AbsDrifts;
	/** Dalla partenza al primo istante in cui il video va davvero; negativo finché non va. */
	double FirstMotion = -1.0;

	double MeanAbsDrift() const;
	/** Il 95%: un fotogramma lungo del video (succede, nei video a fotogrammi irregolari) non conta. */
	double P95AbsDrift() const;
	/** Vuoto se il video sta a tempo secondo le soglie (secondi), altrimenti cosa non va, in italiano. */
	FString Problem(double MeanLimit, double P95Limit, double StartLimit) const;
};

/**
 * Misura lo scarto mentre il video insegue l'audio, senza motore (lo prova VoxShow.Scena.Inseguimento):
 * - da quanto è oltre la soglia e la media da quando si è assestato, per FVoxVideoFollow::Decide;
 * - dopo ogni mossa, lo scarto medio del primo mezzo secondo assestato, che regola l'anticipo di quella mossa;
 * - la partenza, fissata prima della prima correzione (un salto subito dopo Play non la nasconde), e i numeri della prova.
 */
struct VOXSHOW_API FVoxDriftMeter
{
	/** Un fotogramma: lo scarto video − audio adesso. Può cambiare l'anticipo in Follow. */
	void Sample(double Now, double Drift, bool bPlaying, double SinceSeek, FVoxVideoFollow& Follow);
	/** Le misure che servono a Decide. */
	void Fill(FVoxVideoState& State, double Now) const;
	/** Lo schermo fa una mossa: Play o Seek ricominciano la misura dello scarto. */
	void OnMove(EVoxVideoMove Move);

	FVoxScreenStats Stats;

private:
	void FixStart();

	EVoxVideoMove MeasureLead = EVoxVideoMove::Nothing;
	double SettledSince = -1.0;
	double SettledSum = 0.0;
	int32 SettledCount = 0;
	double OverSince = -1.0;
	/** Dopo Play, finché la partenza non è misurata. */
	bool bStartPending = false;
};
