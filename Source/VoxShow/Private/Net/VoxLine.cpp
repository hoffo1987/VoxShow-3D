#include "Net/VoxLine.h"

#include "Engine/NetConnection.h"

void FVoxLine::Refill(const UNetConnection& Connection, double Now)
{
	const double Dt = LastPump > 0.0 ? FMath::Clamp(Now - LastPump, 0.0, 1.0) : 0.0;
	LastPump = Now;
	Rate.SetMax(Share * FMath::Max(Connection.CurrentNetSpeed, 1000));
	const double Speed = Rate.Get();
	Budget = FMath::Min(Budget + Speed * Dt, BudgetFor(Speed));
}

int32 FVoxLine::Room(const UNetConnection& Connection, int64 Remaining)
{
	// Il pezzo prende al massimo metà di quello che la connessione può ancora mandare in questo giro.
	const int64 Queued = static_cast<int64>(Connection.QueuedBits) + Connection.SendBuffer.GetNumBits();
	const int64 Free = FMath::Max<int64>(0, -Queued / 8) / 2;
	const int64 Want = FMath::Min<int64>(PieceFor(Rate.Get()), Remaining);
	if (Budget < Want && Budget < Free)
	{
		// A frenare è la velocità della linea, non il motore: se le conferme restano svelte, si può accelerare.
		Rate.MarkLimited();
	}
	int32 Bytes = static_cast<int32>(FMath::Max<int64>(0, FMath::Min3<int64>(Want, Free, static_cast<int64>(Budget))));
	if (Bytes < PieceFloor && Remaining > Bytes)
	{
		Bytes = 0;
	}
	return Bytes;
}

int64 FVoxLine::Window() const
{
	const double Base = Rate.GetBase();
	if (Base < 0.0)
	{
		return WindowMin;
	}
	const double Bytes = Rate.Get() * (Base + Rate.GetTune().Target) * 2.0;
	return FMath::Clamp(static_cast<int64>(Bytes), WindowMin, WindowMax);
}
