#include "Net/VoxHostClock.h"

#include "Engine/GameInstance.h"
#include "Engine/NetConnection.h"
#include "Engine/World.h"
#include "HAL/PlatformTime.h"
#include "Net/VoxFileLink.h"
#include "VoxShow.h"

namespace VoxHostClock
{
	/** Un ping al secondo, come in VoxShow 2D. */
	constexpr double PingEvery = 1.0;
	/** Ogni tanto il registro dice com'è l'orologio. */
	constexpr double ReportEvery = 60.0;
}

// ---------------------------------------------------------------- le regole

bool FVoxClockSync::OnPong(double Sent, double Host, double Received)
{
	const double SampleRtt = Received - Sent;
	if (!(SampleRtt >= 0.0 && SampleRtt < MaxRtt))
	{
		return false;
	}
	FSample& Sample = Samples.AddDefaulted_GetRef();
	Sample.Rtt = SampleRtt;
	// L'host ha letto il suo orologio a metà strada, se andata e ritorno sono durate uguali.
	Sample.Offset = Host - (Sent + Received) * 0.5;
	if (Samples.Num() > MaxSamples)
	{
		Samples.RemoveAt(0);
	}
	// Il ping più veloce dice l'orologio meglio degli altri; a pari velocità il più recente (l'host può correggersi).
	const FSample* Best = &Samples[0];
	for (const FSample& Each : Samples)
	{
		if (Each.Rtt <= Best->Rtt)
		{
			Best = &Each;
		}
	}
	const double Delta = Best->Offset - Offset;
	Offset = Samples.Num() == 1 || FMath::Abs(Delta) > JumpOver ? Best->Offset : Offset + FMath::Clamp(Delta, -MaxStep, MaxStep);
	const int32 Recent = FMath::Min(5, Samples.Num());
	double Sum = 0.0;
	for (int32 Index = Samples.Num() - Recent; Index < Samples.Num(); ++Index)
	{
		Sum += Samples[Index].Rtt;
	}
	Rtt = Sum / Recent;
	return true;
}

double FVoxClockSync::GetBestRtt() const
{
	double Best = 0.0;
	for (int32 Index = 0; Index < Samples.Num(); ++Index)
	{
		Best = Index == 0 ? Samples[Index].Rtt : FMath::Min(Best, Samples[Index].Rtt);
	}
	return Best;
}

void FVoxClockSync::Reset()
{
	Samples.Reset();
	Offset = 0.0;
	Rtt = 0.0;
}

// ---------------------------------------------------------------- il sottosistema

UVoxHostClock* UVoxHostClock::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxHostClock>() : nullptr;
}

void UVoxHostClock::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UVoxHostClock::Tick));
}

void UVoxHostClock::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	Super::Deinitialize();
}

bool UVoxHostClock::IsHostHere() const
{
	// Senza un host remoto, l'host è questo PC (o si è da soli): il suo orologio è il nostro. Un ospite appena entrato
	// non ha ancora la via: l'orologio dell'host non si sa finché non torna il primo ping.
	if (const AVoxFileLink* Via = Link.Get())
	{
		return Via->GetNetMode() != NM_Client;
	}
	const UGameInstance* GameInstance = GetGameInstance();
	const UWorld* World = GameInstance ? GameInstance->GetWorld() : nullptr;
	return !World || World->GetNetMode() != NM_Client;
}

bool UVoxHostClock::IsSynced() const
{
	return IsHostHere() || Sync.IsSynced();
}

double UVoxHostClock::ToLocal(double HostSeconds) const
{
	return IsHostHere() ? HostSeconds : Sync.ToLocal(HostSeconds);
}

double UVoxHostClock::HostNow() const
{
	const double Now = FPlatformTime::Seconds();
	return IsHostHere() ? Now : Sync.ToHost(Now);
}

void UVoxHostClock::LinkUp(AVoxFileLink* InLink)
{
	if (Link.Get() != InLink)
	{
		// Un host nuovo (o lo stesso dopo un rientro): l'orologio si impara di nuovo.
		Sync.Reset();
		LastPing = 0.0;
		LastReport = 0.0;
	}
	Link = InLink;
}

void UVoxHostClock::LinkDown(AVoxFileLink* InLink)
{
	if (Link.Get() == InLink || !Link.IsValid())
	{
		Link = nullptr;
	}
}

void UVoxHostClock::OnPong(double Sent, double Host)
{
	const double Now = FPlatformTime::Seconds();
	const bool bFirst = !Sync.IsSynced();
	if (!Sync.OnPong(Sent, Host, Now))
	{
		return;
	}
	if (bFirst || Now - LastReport >= VoxHostClock::ReportEvery)
	{
		LastReport = Now;
		UE_LOG(LogVoxShow, Display, TEXT("orologio: l'host è %+.1f ms rispetto a questo PC (ping %.0f ms, il più veloce %.0f ms, %d ping)"),
			Sync.GetOffset() * 1000.0, Sync.GetRtt() * 1000.0, Sync.GetBestRtt() * 1000.0, Sync.Num());
	}
}

bool UVoxHostClock::Tick(float DeltaTime)
{
	AVoxFileLink* Via = Link.Get();
	if (!Via || Via->GetNetMode() != NM_Client || !Via->GetNetConnection())
	{
		return true;
	}
	const double Now = FPlatformTime::Seconds();
	if (Now - LastPing >= VoxHostClock::PingEvery)
	{
		LastPing = Now;
		Via->ServerClockPing(Now);
	}
	return true;
}
