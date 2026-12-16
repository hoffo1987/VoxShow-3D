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
	// Lasciata andare a metà: niente risposta, ma il microfono, la scena e ON AIR non restano accesi.
	if (State == EState::WaitingQuiet || State == EState::Recording)
	{
		StopDevices();
	}
}

void FVoxTakeRecording::StopDevices()
{
	if (Setup.Mic.IsValid() && Setup.Mic->IsRecording())
	{
		double Ignored = 0.0;
		Setup.Mic->Stop(Ignored);
	}
	if (Stats.bSceneStarted)
	{
		if (AVoxScreen* Screen = Setup.Screen.Get())
		{
			Screen->StopScene();
		}
	}
	SetOnAir(false);
}

void FVoxTakeRecording::Conclude(const FVoxTakeResult& Result)
{
	if (State == EState::Done)
	{
		return;
	}
	// In rifinitura microfono, scena e ON AIR sono già spenti (Finish).
	if (State != EState::Finishing)
	{
		StopDevices();
	}
	State = EState::Done;
	// Chi aspetta la risposta spesso tiene questa registrazione: lasciandola andare si rompe il giro.
	TFunction<void(const FVoxTakeResult&, const FVoxTakeRecordingStats&)> Done = MoveTemp(Setup.OnDone);
	Setup.OnDone = nullptr;
	if (Done)
	{
		const TSharedRef<FVoxTakeRecording> Keep = AsShared();
		Done(Result, Stats);
	}
}

void FVoxTakeRecording::Fail(const FString& Error)
{
	UE_LOG(LogVoxShow, Warning, TEXT("take: niente take, %s"), *Error);
	FVoxTakeResult Result;
	Result.Error = Error;
	Conclude(Result);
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
			Fail(TEXT("La scena si è chiusa: niente take."));
		}
		return false;
	}
	const double Now = FPlatformTime::Seconds();
	if (State == EState::WaitingQuiet)
	{
		bool bQuiet = false;
		if (Setup.IsQuiet)
		{
			bQuiet = Setup.IsQuiet();
		}
		else if (const UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(Setup.World.Get()))
		{
			bQuiet = Voice->IsQuietForTake();
		}
		Stats.QuietWait = Now - WaitSince;
		if (bQuiet)
		{
			Stats.bQuiet = true;
			Begin();
		}
		else if (Stats.QuietWait >= Setup.QuietTimeout)
		{
			// ON AIR vuol dire che chi doppia non sente nessuno: se una voce suona ancora non si registra.
			Fail(FString::Printf(TEXT("Nella stanza si sentono ancora delle voci dopo %.1f s: riprova tra poco."), Stats.QuietWait));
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
	Stats.bSceneStarted = true;
	Stats.From = From;
	Stats.SceneLatency = Screen->GetSound()->GetLatency();
	Stats.Device = Setup.Mic->GetDeviceName();
	Stats.SampleRate = Setup.Mic->GetSampleRate();
	if (!Setup.Mic->Start())
	{
		Fail(TEXT("Il microfono non parte: controlla che sia collegato e riprova."));
		return;
	}
	Stats.bMicStarted = true;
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
	UE_LOG(LogVoxShow, Display, TEXT("take: annullata%s"), State == EState::Finishing ? TEXT(" mentre si rifiniva: il risultato si scarta") : TEXT(""));
	Stats.bCancelled = true;
	FVoxTakeResult Result;
	Result.Error = TEXT("Take annullata.");
	Conclude(Result);
}

void FVoxTakeRecording::Finish(bool bEarly)
{
	AVoxScreen* Screen = Setup.Screen.Get();
	if (!Screen || !Setup.Mic.IsValid())
	{
		Fail(TEXT("La scena si è chiusa durante la registrazione: niente take."));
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
			// Annullata (o lasciata andare) mentre si rifiniva: questo risultato non vale più.
			if (Pinned.IsValid() && Pinned->State == EState::Finishing)
			{
				Pinned->Conclude(Result);
			}
		});
	});
}
