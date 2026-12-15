#include "Voice/VoxAcoustics.h"

namespace
{
	// Un colpo alla porta parte poco davanti all'anta, dal lato di chi bussa e da quello di chi è dentro.
	constexpr float KnockOffset = 12.f;
	// Sotto questo taglio la voce non si capisce più: oltre non si scende.
	constexpr float MinLowpassHz = 200.f;
}

FString FVoxHearing::Describe() const
{
	switch (Reason)
	{
	case EVoxHearingReason::SameSpace:
		return TEXT("stessa stanza");
	case EVoxHearingReason::Unknown:
		return TEXT("fuori dalle stanze");
	case EVoxHearingReason::ThroughPortals:
		if (Portals == 1)
		{
			return Doors == 1 ? TEXT("da una porta aperta") : TEXT("da un passaggio aperto");
		}
		return Doors > 0 ? FString::Printf(TEXT("da %d passaggi, %d con la porta aperta"), Portals, Doors)
			: FString::Printf(TEXT("da %d passaggi aperti"), Portals);
	case EVoxHearingReason::DoorClosed:
		return TEXT("porta chiusa");
	case EVoxHearingReason::OnAir:
		return TEXT("chi ascolta è ON AIR");
	}
	return FString();
}

void FVoxAcoustics::Reset()
{
	Spaces.Reset();
	Portals.Reset();
}

void FVoxAcoustics::AddSpace(const FVoxSpace& Space)
{
	Spaces.Add(Space);
}

void FVoxAcoustics::AddPortal(const FVoxPortal& Portal)
{
	Portals.Add(Portal);
}

bool FVoxAcoustics::SetDoorState(FName PortalId, EVoxDoorState State)
{
	for (FVoxPortal& Portal : Portals)
	{
		if (Portal.Id == PortalId)
		{
			Portal.State = State;
			return true;
		}
	}
	return false;
}

const FVoxSpace* FVoxAcoustics::FindSpace(FName Id) const
{
	return Spaces.FindByPredicate([Id](const FVoxSpace& Space) { return Space.Id == Id; });
}

const FVoxPortal* FVoxAcoustics::FindPortal(FName Id) const
{
	return Portals.FindByPredicate([Id](const FVoxPortal& Portal) { return Portal.Id == Id; });
}

FName FVoxAcoustics::SpaceAt(const FVector& Point, float Tolerance) const
{
	// Dentro: il luogo più piccolo che lo contiene (un domani una stanza dentro un'altra).
	const FVoxSpace* Best = nullptr;
	double BestVolume = TNumericLimits<double>::Max();
	for (const FVoxSpace& Space : Spaces)
	{
		if (Space.Bounds.IsInsideOrOn(Point) && Space.Bounds.GetVolume() < BestVolume)
		{
			Best = &Space;
			BestVolume = Space.Bounds.GetVolume();
		}
	}
	if (Best)
	{
		return Best->Id;
	}
	// Sulla soglia: il più vicino, se è abbastanza vicino.
	double BestDistance = FMath::Square(static_cast<double>(Tolerance));
	for (const FVoxSpace& Space : Spaces)
	{
		const double Distance = Space.Bounds.ComputeSquaredDistanceToPoint(Point);
		if (Distance <= BestDistance)
		{
			Best = &Space;
			BestDistance = Distance;
		}
	}
	return Best ? Best->Id : NAME_None;
}

float FVoxAcoustics::DistanceGain(float Distance) const
{
	if (Distance >= Tuning.MaxDistance)
	{
		return 0.f;
	}
	float Gain = Distance <= Tuning.RefDistance ? 1.f : FMath::Pow(Tuning.RefDistance / Distance, Tuning.Rolloff);
	if (Distance > Tuning.FadeStart)
	{
		Gain *= (Tuning.MaxDistance - Distance) / FMath::Max(1.f, Tuning.MaxDistance - Tuning.FadeStart);
	}
	return FMath::Clamp(Gain, 0.f, 1.f);
}

float FVoxAcoustics::PortalGain(const FVoxPortal& Portal) const
{
	return Portal.bHasDoor ? Tuning.DoorGain : Tuning.OpeningGain;
}

float FVoxAcoustics::PathLowpass(float LowestCutoff, int32 Count) const
{
	// Ogni passaggio in più toglie ancora un po' di alte.
	return FMath::Max(MinLowpassHz, LowestCutoff / (1.f + 0.5f * FMath::Max(0, Count - 1)));
}

FVoxHearing FVoxAcoustics::Hear(const FVoxEar& Listener, const FVoxEar& Source) const
{
	if (Listener.bOnAir)
	{
		FVoxHearing Hearing;
		Hearing.Reason = EVoxHearingReason::OnAir;
		Hearing.Apparent = Source.Position;
		return Hearing;
	}
	const FName ListenerSpace = Listener.Space.IsNone() ? SpaceAt(Listener.Position) : Listener.Space;
	const FName SourceSpace = Source.Space.IsNone() ? SpaceAt(Source.Position) : Source.Space;
	return HearFrom(Listener, ListenerSpace, Source.Position, SourceSpace);
}

FVoxHearing FVoxAcoustics::HearKnock(const FVoxEar& Listener, FName PortalId) const
{
	FVoxHearing Best;
	const FVoxPortal* Portal = FindPortal(PortalId);
	if (!Portal || !Portal->bHasDoor || Portal->State == EVoxDoorState::Locked)
	{
		return Best;
	}
	const FName ListenerSpace = Listener.Space.IsNone() ? SpaceAt(Listener.Position) : Listener.Space;
	const FVector Sides[] = { Portal->Center - Portal->Normal * KnockOffset, Portal->Center + Portal->Normal * KnockOffset };
	const FName SideSpaces[] = { Portal->SpaceA, Portal->SpaceB };
	for (int32 Side = 0; Side < 2; ++Side)
	{
		const FVoxHearing Hearing = HearFrom(Listener, ListenerSpace, Sides[Side], SideSpaces[Side]);
		if (!Hearing.bBlocked && (Best.bBlocked || Hearing.Gain > Best.Gain))
		{
			Best = Hearing;
		}
	}
	return Best;
}

FVoxHearing FVoxAcoustics::HearFrom(const FVoxEar& Listener, FName ListenerSpace, const FVector& Source,
	FName SourceSpace) const
{
	FVoxHearing Hearing;
	Hearing.Apparent = Source;

	if (ListenerSpace.IsNone() || SourceSpace.IsNone() || ListenerSpace == SourceSpace)
	{
		Hearing.bBlocked = false;
		Hearing.PathLength = FVector::Dist(Listener.Position, Source);
		Hearing.Gain = DistanceGain(Hearing.PathLength);
		Hearing.LowpassHz = Tuning.MaxLowpassHz;
		Hearing.Reason = ListenerSpace == SourceSpace && !ListenerSpace.IsNone() ? EVoxHearingReason::SameSpace
			: EVoxHearingReason::Unknown;
		return Hearing;
	}

	// La strada più corta tra le due stanze, passando solo da porte aperte e aperture. Un nodo è «ho attraversato il
	// passaggio P e sono nel luogo dall'altra parte»: i luoghi sono una dozzina, basta la ricerca più semplice.
	const int32 NumNodes = Portals.Num() * 2;
	TArray<double> Cost;
	TArray<int32> Previous;
	TArray<int32> Hops;
	TArray<bool> Done;
	Cost.Init(TNumericLimits<double>::Max(), NumNodes);
	Previous.Init(INDEX_NONE, NumNodes);
	Hops.Init(0, NumNodes);
	Done.Init(false, NumNodes);
	auto NodeOf = [this](int32 PortalIndex, FName Space) { return PortalIndex * 2 + (Space == Portals[PortalIndex].SpaceB ? 1 : 0); };
	auto SpaceOf = [this](int32 Node) { return Node % 2 ? Portals[Node / 2].SpaceB : Portals[Node / 2].SpaceA; };

	for (int32 Index = 0; Index < Portals.Num(); ++Index)
	{
		const FVoxPortal& Portal = Portals[Index];
		if (Portal.IsOpen() && Portal.Connects(SourceSpace))
		{
			const int32 Node = NodeOf(Index, Portal.Other(SourceSpace));
			Cost[Node] = FVector::Dist(Source, Portal.Center);
			Hops[Node] = 1;
		}
	}

	int32 BestNode = INDEX_NONE;
	double BestTotal = TNumericLimits<double>::Max();
	for (;;)
	{
		int32 Current = INDEX_NONE;
		for (int32 Node = 0; Node < NumNodes; ++Node)
		{
			if (!Done[Node] && Cost[Node] < TNumericLimits<double>::Max() && (Current == INDEX_NONE || Cost[Node] < Cost[Current]))
			{
				Current = Node;
			}
		}
		if (Current == INDEX_NONE)
		{
			break;
		}
		Done[Current] = true;
		const FVoxPortal& Through = Portals[Current / 2];
		const FName Here = SpaceOf(Current);
		if (Here == ListenerSpace)
		{
			const double Total = Cost[Current] + FVector::Dist(Through.Center, Listener.Position);
			if (Total < BestTotal)
			{
				BestTotal = Total;
				BestNode = Current;
			}
			continue;
		}
		if (Hops[Current] >= Tuning.MaxPortals)
		{
			continue;
		}
		for (int32 Index = 0; Index < Portals.Num(); ++Index)
		{
			const FVoxPortal& Next = Portals[Index];
			if (Index == Current / 2 || !Next.IsOpen() || !Next.Connects(Here))
			{
				continue;
			}
			const int32 Node = NodeOf(Index, Next.Other(Here));
			const double NewCost = Cost[Current] + FVector::Dist(Through.Center, Next.Center);
			if (!Done[Node] && NewCost < Cost[Node])
			{
				Cost[Node] = NewCost;
				Previous[Node] = Current;
				Hops[Node] = Hops[Current] + 1;
			}
		}
	}

	if (BestNode == INDEX_NONE)
	{
		Hearing.Reason = EVoxHearingReason::DoorClosed;
		return Hearing;
	}

	float Gain = 1.f;
	float Lowest = Tuning.MaxLowpassHz;
	for (int32 Node = BestNode; Node != INDEX_NONE; Node = Previous[Node])
	{
		const FVoxPortal& Portal = Portals[Node / 2];
		Gain *= PortalGain(Portal);
		Lowest = FMath::Min(Lowest, Portal.bHasDoor ? Tuning.DoorLowpassHz : Tuning.OpeningLowpassHz);
		++Hearing.Portals;
		Hearing.Doors += Portal.bHasDoor ? 1 : 0;
	}
	Hearing.bBlocked = false;
	Hearing.Reason = EVoxHearingReason::ThroughPortals;
	Hearing.PathLength = static_cast<float>(BestTotal);
	Hearing.Gain = FMath::Clamp(Gain * DistanceGain(Hearing.PathLength), 0.f, 1.f);
	Hearing.LowpassHz = PathLowpass(Lowest, Hearing.Portals);
	// La voce entra dal passaggio dalla parte di chi ascolta: è da lì che la si sente arrivare.
	Hearing.Apparent = Portals[BestNode / 2].Center;
	return Hearing;
}
