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
