#include "Scene/VoxVideoFollow.h"

FVoxVideoDecision FVoxVideoFollow::Decide(const FVoxVideoState& State) const
{
	FVoxVideoDecision Decision;
	const bool bInside = State.Clock >= 0.0 && (State.VideoDuration <= 0.0 || State.Clock < State.VideoDuration - EndMargin);
	if (!bInside)
	{
		if (State.bPlaying)
		{
			Decision.Move = EVoxVideoMove::Pause;
		}
		return Decision;
	}
	if (!State.bPlaying)
	{
		Decision.Move = EVoxVideoMove::Play;
		Decision.Target = State.Clock + PlayLead;
		return Decision;
	}
	if (State.SinceSeek < SettleSeconds)
	{
		return Decision;
	}
	const bool bFar = FMath::Abs(State.MediaTime - State.Clock) > SeekThreshold && State.OverFor >= Persist;
	const bool bSlightlyOff = State.AverageFor >= FineAfter && FMath::Abs(State.AverageDrift) > FineThreshold;
	if (bFar || bSlightlyOff)
	{
		Decision.Move = EVoxVideoMove::Seek;
		Decision.Target = State.Clock + SeekLead;
	}
	return Decision;
}

double FVoxScreenStats::MeanAbsDrift() const
{
	return Samples > 0 ? SumAbsDrift / Samples : 0.0;
}

double FVoxScreenStats::P95AbsDrift() const
{
	if (AbsDrifts.IsEmpty())
	{
		return 0.0;
	}
	TArray<double> Sorted = AbsDrifts;
	Sorted.Sort();
	return Sorted[FMath::Min(Sorted.Num() - 1, static_cast<int32>(Sorted.Num() * 0.95))];
}

FString FVoxScreenStats::Problem(double MeanLimit, double P95Limit, double StartLimit) const
{
	if (!bStartMeasured)
	{
		return TEXT("la partenza non si è potuta misurare");
	}
	if (FMath::Abs(StartDrift) > StartLimit)
	{
		return FString::Printf(TEXT("alla partenza %+.0f ms (al massimo %.0f)"), StartDrift * 1000.0, StartLimit * 1000.0);
	}
	if (MeanAbsDrift() > MeanLimit)
	{
		return FString::Printf(TEXT("scarto medio %.0f ms (al massimo %.0f)"), MeanAbsDrift() * 1000.0, MeanLimit * 1000.0);
	}
	if (P95AbsDrift() > P95Limit)
	{
		return FString::Printf(TEXT("il 95%% sotto %.0f ms (al massimo %.0f)"), P95AbsDrift() * 1000.0, P95Limit * 1000.0);
	}
	return FString();
}

void FVoxDriftMeter::Sample(double Now, double Drift, bool bPlaying, double SinceSeek, FVoxVideoFollow& Follow)
{
	if (FMath::Abs(Drift) <= Follow.SeekThreshold || !bPlaying)
	{
		OverSince = -1.0;
	}
	else if (OverSince < 0.0)
	{
		OverSince = Now;
	}
	if (!bPlaying || SinceSeek < Follow.SettleSeconds)
	{
		return;
	}
	if (SettledSince < 0.0)
	{
		SettledSince = Now;
	}
	SettledSum += Drift;
	++SettledCount;
	// Lo scarto medio del primo mezzo secondo assestato dice quanto il lettore ci ha messo a ripartire: la prossima volta
	// si salta avanti tanto di più (o di meno).
	// In platea un salto può interrompere la misura di Play già al primo quadro assestato.
	// Teniamo metà dello scarto per la replica, senza affidare a un solo quadro l'intero anticipo.
	const bool bEarlyCorrection = MeasureLead == EVoxVideoMove::Play && OverSince >= 0.0 &&
		Now - OverSince >= Follow.Persist && Now - SettledSince < 0.5;
	if (MeasureLead != EVoxVideoMove::Nothing && (Now - SettledSince >= 0.5 || bEarlyCorrection))
	{
		FixStart();
		double& Lead = MeasureLead == EVoxVideoMove::Play ? Follow.PlayLead : Follow.SeekLead;
		const double Correction = (bEarlyCorrection ? 0.5 : 1.0) * SettledSum / SettledCount;
		Lead = FMath::Clamp(Lead - Correction, 0.0, 0.5);
		MeasureLead = EVoxVideoMove::Nothing;
	}
	else if (Stats.bStartMeasured)
	{
		Stats.LastDrift = Drift;
		Stats.MaxAbsDrift = FMath::Max(Stats.MaxAbsDrift, FMath::Abs(Drift));
		Stats.SumAbsDrift += FMath::Abs(Drift);
		Stats.AbsDrifts.Add(FMath::Abs(Drift));
		++Stats.Samples;
	}
}

void FVoxDriftMeter::Fill(FVoxVideoState& State, double Now) const
{
	State.OverFor = OverSince < 0.0 ? 0.0 : Now - OverSince;
	State.AverageDrift = SettledCount > 0 ? SettledSum / SettledCount : 0.0;
	State.AverageFor = SettledSince < 0.0 ? 0.0 : Now - SettledSince;
}

void FVoxDriftMeter::OnMove(EVoxVideoMove Move)
{
	if (Move != EVoxVideoMove::Play && Move != EVoxVideoMove::Seek)
	{
		return;
	}
	// Una correzione che arriva prima della fine della misura: la partenza è quella vista fin qui, non quella corretta.
	FixStart();
	if (Move == EVoxVideoMove::Seek)
	{
		++Stats.Seeks;
	}
	else if (!Stats.bStartMeasured)
	{
		bStartPending = true;
	}
	MeasureLead = Move;
	SettledSince = -1.0;
	SettledSum = 0.0;
	SettledCount = 0;
}

void FVoxDriftMeter::FixStart()
{
	if (bStartPending && SettledCount > 0)
	{
		Stats.bStartMeasured = true;
		Stats.StartDrift = SettledSum / SettledCount;
		bStartPending = false;
	}
}
