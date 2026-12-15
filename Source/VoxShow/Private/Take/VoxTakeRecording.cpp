#include "Take/VoxTakeRecording.h"

#include "Async/Async.h"
#include "Engine/World.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Take/VoxMic.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"

namespace
{
	AVoxPlayerState* LocalDubber(UWorld* World)
	{
		APlayerController* Controller = World ? World->GetFirstPlayerController() : nullptr;
		return Controller ? Controller->GetPlayerState<AVoxPlayerState>() : nullptr;
	}
}

TSharedRef<FVoxTakeRecording> FVoxTakeRecording::Start(FVoxTakeRecordingSetup InSetup)
{
	TSharedRef<FVoxTakeRecording> Recording = MakeShareable(new FVoxTakeRecording());
	Recording->Setup = MoveTemp(InSetup);
	Recording->WaitSince = FPlatformTime::Seconds();
	Recording->Stats.bOnAirThroughout = LocalDubber(Recording->Setup.World.Get()) != nullptr;
	if (Recording->Setup.Mic.IsValid())
	{
		Recording->Stats.Device = Recording->Setup.Mic->GetDeviceName();
		Recording->Stats.SampleRate = Recording->Setup.Mic->GetSampleRate();
	}
	// Chi doppia va ON AIR: le voci degli altri tacciono subito sul suo PC, e la take aspetta che il mixer abbia finito.
	Recording->SetOnAir(true);
	TWeakPtr<FVoxTakeRecording> Weak = Recording;
	Recording->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Weak](float DeltaTime)
	{
		const TSharedPtr<FVoxTakeRecording> Pinned = Weak.Pin();
		return Pinned.IsValid() && Pinned->Tick(DeltaTime);
	}));
	return Recording;
}

FVoxTakeRecording::~FVoxTakeRecording()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
}

void FVoxTakeRecording::SetOnAir(bool bOnAir) const
{
	if (AVoxPlayerState* Dubber = LocalDubber(Setup.World.Get()))
	{
		Dubber->RequestOnAir(bOnAir);
	}
}

bool FVoxTakeRecording::IsOnAir() const
{
	const AVoxPlayerState* Dubber = LocalDubber(Setup.World.Get());
	return Dubber && Dubber->IsOnAir();
}

double FVoxTakeRecording::GetElapsed() const
{
	return State == EState::Recording ? FPlatformTime::Seconds() - RecordStart : 0.0;
}

bool FVoxTakeRecording::Tick(float)
{
	AVoxScreen* Screen = Setup.Screen.Get();
	if (!Screen || !Setup.Mic.IsValid())
	{
		if (State == EState::WaitingQuiet || State == EState::Recording)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("take: lo schermo o il microfono non ci sono più, niente take"));
			Cancel();
		}
		return false;
	}
	const double Now = FPlatformTime::Seconds();
	if (State == EState::WaitingQuiet)
	{
		const UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(Setup.World.Get());
		const bool bQuiet = Voice && Voice->IsQuietForTake();
		if (bQuiet || Now - WaitSince >= Setup.QuietTimeout)
		{
			Stats.bQuiet = bQuiet;
			Stats.QuietWait = Now - WaitSince;
			if (!bQuiet)
			{
				UE_LOG(LogVoxShow, Warning, TEXT("take: dopo %.1f s qualche voce suona ancora nella stanza, registro lo stesso"), Stats.QuietWait);
			}
			Begin();
		}
		return State != EState::Done;
	}
	if (State == EState::Recording)
	{
		Stats.bOnAirThroughout &= IsOnAir();
		if (Now - RecordStart >= Length || Setup.Mic->GetRecordedSeconds() >= Length)
		{
			Finish(false);
		}
		return State != EState::Done;
	}
	return State != EState::Done;
}

void FVoxTakeRecording::Begin()
{
	AVoxScreen* Screen = Setup.Screen.Get();
	// La scena riparte un secondo prima della battuta (meno, se la battuta è all'inizio).
	const double From = FMath::Max(0.0, Setup.LineAt - FVoxScene::PreRoll);
	Screen->StartAt(From);
	Stats.From = From;
	Stats.SceneLatency = Screen->GetSound()->GetLatency();
	Stats.Device = Setup.Mic->GetDeviceName();
	Stats.SampleRate = Setup.Mic->GetSampleRate();
	if (!Setup.Mic->Start())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("take: il microfono non parte"));
		Cancel();
		return;
	}
	Length = FVoxTake::RecordSeconds(Setup.Reference, Setup.LineAt - From);
	RecordStart = FPlatformTime::Seconds();
	State = EState::Recording;
	UE_LOG(LogVoxShow, Display, TEXT("take: registro %.2f s da %.2f s della scena (battuta a %.2f s), %s a %d Hz"),
		Length, From, Setup.LineAt, *Stats.Device, Stats.SampleRate);
}

void FVoxTakeRecording::Stop()
{
	if (State == EState::Recording)
	{
		Finish(true);
	}
	else if (State == EState::WaitingQuiet)
	{
		Cancel();
	}
}

void FVoxTakeRecording::Cancel()
{
	if (State == EState::Done)
	{
		return;
	}
	if (Setup.Mic.IsValid() && Setup.Mic->IsRecording())
	{
		double Ignored = 0.0;
		Setup.Mic->Stop(Ignored);
	}
	if (AVoxScreen* Screen = Setup.Screen.Get())
	{
		Screen->StopScene();
	}
	SetOnAir(false);
	State = EState::Done;
}

void FVoxTakeRecording::Finish(bool bEarly)
{
	AVoxScreen* Screen = Setup.Screen.Get();
	if (!Screen || !Setup.Mic.IsValid())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("take: lo schermo o il microfono non ci sono più, niente take"));
		Cancel();
		if (Setup.OnDone)
		{
			FVoxTakeResult Result;
			Result.Error = TEXT("La scena si è chiusa durante la registrazione: niente take.");
			const TSharedRef<FVoxTakeRecording> Keep = AsShared();
			Setup.OnDone(Result, Stats);
		}
		return;
	}
	double FirstSample = 0.0;
	FVoxTakeInput Input;
	Input.Samples = Setup.Mic->Stop(FirstSample);
	Input.SampleRate = Setup.Mic->GetSampleRate();
	Input.Gate = Setup.Gate;
	Input.Reference = Setup.Reference;
	// Il primo campione del microfono, sull'orologio della scena: il punto che si sentiva in quel momento. L'orologio
	// va dritto con il tempo, quindi basta tornare indietro da adesso.
	const double Now = FPlatformTime::Seconds();
	const double SceneAtFirstSample = Screen->GetScenePosition() - (Now - FirstSample);
	Input.PreRoll = Setup.LineAt - SceneAtFirstSample;
	Input.Latency = 0.0;
	Screen->StopScene();
	SetOnAir(false);
	Stats.PreRoll = Input.PreRoll;
	Stats.Recorded = Input.SampleRate > 0 ? static_cast<double>(Input.Samples.Num()) / Input.SampleRate : 0.0;
	Stats.bStoppedEarly = bEarly;
	State = EState::Finishing;
	TWeakPtr<FVoxTakeRecording> Weak = AsShared();
	Async(EAsyncExecution::ThreadPool, [Weak, Input = MoveTemp(Input)]() mutable
	{
		FVoxTakeResult Result = FVoxTake::Finish(MoveTemp(Input));
		AsyncTask(ENamedThreads::GameThread, [Weak, Result = MoveTemp(Result)]()
		{
			const TSharedPtr<FVoxTakeRecording> Pinned = Weak.Pin();
			if (!Pinned.IsValid())
			{
				return;
			}
			Pinned->State = EState::Done;
			if (Pinned->Setup.OnDone)
			{
				Pinned->Setup.OnDone(Result, Pinned->Stats);
			}
		});
	});
}
