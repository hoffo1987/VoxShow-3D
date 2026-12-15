// Vox.Take: registra una battuta di un pack vero davanti a uno schermo, come nella stanza di doppiaggio, e dice com'è
// venuta la take (Tools/take.ps1 la lancia e legge il risultato). Con «finto=<secondi>» il microfono ridice la battuta
// originale con quel ritardo: così si prova senza nessuno davanti, e si sa dove deve finire l'attacco.

#include "Async/Async.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/Paths.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Take/VoxMic.h"
#include "Take/VoxTake.h"
#include "Take/VoxTakeRecording.h"
#include "VoxShow.h"

namespace VoxTakeProbe
{
	// Con il microfono finto: l'attacco della take entro 20 ms da dove deve stare, il ritardo misurato entro 30 ms da
	// quello vero.
	const double OnsetLimit = 0.02;
	const double LagLimit = 0.03;
	// La riga sullo schermo con la battuta da dire (microfono vero).
	const uint64 CaptionKey = 0x766f7874616b65;

	struct FRun
	{
		TWeakObjectPtr<UWorld> World;
		TWeakObjectPtr<AVoxScreen> Screen;
		FVoxDubPack Pack;
		FString ClipId;
		FString Caption;
		double LineAt = 0.0;
		FVoxTakeReference Reference;
		TArray<float> Original;
		bool bFake = false;
		double FakeDelay = 0.0;
		bool bListen = false;
		bool bMute = false;
		bool bQuit = false;
		TSharedPtr<FVoxMic> Mic;
		TSharedPtr<FVoxTakeRecording> Recording;
		FString WavFile;
		FString Verdict;
		double From = 0.0;
		double Length = 0.0;
		double WaitSince = 0.0;
		double ListenStart = -1.0;
		float ListenPeak = 0.f;
		FTSTicker::FDelegateHandle Ticker;
	};
	using FRunRef = TSharedRef<FRun>;

	void End(const FRunRef& Run, const FString& Line)
	{
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: %s"), *Line);
		FTSTicker::GetCoreTicker().RemoveTicker(Run->Ticker);
		if (GEngine)
		{
			GEngine->RemoveOnScreenDebugMessage(CaptionKey);
		}
		if (AVoxScreen* Screen = Run->Screen.Get())
		{
			Screen->StopScene();
		}
		if (Run->Mic.IsValid())
		{
			Run->Mic->Close();
		}
		// La registrazione tiene questa prova nella sua risposta: si lasciano andare a vicenda.
		Run->Recording.Reset();
		if (Run->bQuit && Run->World.IsValid())
		{
			UKismetSystemLibrary::QuitGame(Run->World.Get(), nullptr, EQuitPreference::Quit, false);
		}
	}

	FString Decibels(float Value)
	{
		return FString::Printf(TEXT("%.0f dB"), 20.f * FMath::LogX(10.f, FMath::Max(Value, 1e-6f)));
	}

	// Il microfono finto, come chi sente la scena e dice la battuta originale con FakeDelay di ritardo: dove la mette lo
	// decide l'orologio dello schermo (il punto della scena che si sentiva quando il microfono ha cominciato). Sotto, un
	// fondo a -60 dB e il clic del tasto nel pre-roll, che la take deve azzerare.
	TArray<float> FakeVoice(const FRunRef& Run, double FirstSampleTime, int32 Count)
	{
		const int32 Rate = FVoxTake::Rate;
		TArray<float> Fake;
		Fake.SetNumZeroed(Count);
		FRandomStream Noise(7);
		for (float& Sample : Fake)
		{
			Sample = Noise.FRandRange(-1.f, 1.f) * 0.001f;
		}
		const AVoxScreen* Screen = Run->Screen.Get();
		const double SceneAtStart = Screen ? Screen->GetScenePosition() - (FPlatformTime::Seconds() - FirstSampleTime) : Run->From;
		const double PreRoll = Run->LineAt - SceneAtStart;
		const int32 Click = FMath::RoundToInt32(0.15 * Rate);
		if (PreRoll > FVoxTake::QuietBefore + 0.25 && Count > Click + Rate / 200)
		{
			for (int32 Index = 0; Index < Rate / 200; ++Index)
			{
				Fake[Click + Index] += (Index % 2 ? -0.6f : 0.6f) * (1.f - static_cast<float>(Index) / (Rate / 200));
			}
		}
		const int32 At = FMath::RoundToInt32((PreRoll + Run->FakeDelay) * Rate);
		for (int32 Index = 0; Index < Run->Original.Num(); ++Index)
		{
			if (Fake.IsValidIndex(At + Index))
			{
				Fake[At + Index] += Run->Original[Index];
			}
		}
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: microfono finto, la battuta a %.3f s della registrazione (pre-roll %.3f s, ritardo finto %+.0f ms)"),
			static_cast<double>(At) / Rate, PreRoll, Run->FakeDelay * 1000.0);
		return Fake;
	}

	FString Judge(const FRunRef& Run, const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats, bool bOnAirAfter)
	{
		const double Wanted = Result.ReferenceOnset + (Result.Lag - Result.Fix);
		FVoxPcm Back;
		FString ReadError;
		const bool bRead = FVoxPcm::LoadWav(Run->WavFile, Back, ReadError);
		const FString Numbers = FString::Printf(
			TEXT("%s, battuta %s a %.2f s: take di %.2f s; ritardo %+.0f ms, spostata di %+.0f ms; attacco della take a %.3f s, dove deve stare %.3f s (scarto %+.0f ms; originale: attacco %.3f s, nucleo %.3f s, durata %.2f s); picco %s, alzata %.2f volte%s; pre-roll %.3f s, registrati %.2f s%s; %s a %d Hz, ritardo della scena %.0f ms; ON AIR %s durante, %s dopo; silenzio %s in %.2f s; WAV %s"),
			*Run->Pack.Title, *Run->ClipId, Run->LineAt, Result.Duration, Result.Lag * 1000.0, Result.Fix * 1000.0, Result.Onset, Wanted,
			(Result.Onset - Wanted) * 1000.0, Run->Reference.Attack, Run->Reference.Core, Run->Reference.Duration,
			*Decibels(Result.RawPeak), Result.Gain, Result.Advice.IsEmpty() ? TEXT("") : *(TEXT(" («") + Result.Advice + TEXT("»)")),
			Stats.PreRoll, Stats.Recorded, Stats.bStoppedEarly ? TEXT(" (fermata prima)") : TEXT(""), *Stats.Device, Stats.SampleRate,
			Stats.SceneLatency * 1000.0, Stats.bOnAirThroughout ? TEXT("acceso") : TEXT("spento"), bOnAirAfter ? TEXT("acceso") : TEXT("spento"),
			Stats.bQuiet ? TEXT("arrivato") : TEXT("non arrivato"), Stats.QuietWait,
			bRead ? *FString::Printf(TEXT("%s, %.2f s riletti"), *Run->WavFile, Back.Duration()) : *ReadError);
		TArray<FString> Problems;
		if (!bRead)
		{
			Problems.Add(TEXT("il WAV non si rilegge"));
		}
		if (!Result.bAligned)
		{
			Problems.Add(TEXT("la take non è stata messa sull'originale"));
		}
		if (bOnAirAfter)
		{
			Problems.Add(TEXT("ON AIR è rimasto acceso"));
		}
		if (Run->bFake)
		{
			if (FMath::Abs(Result.Onset - Wanted) > OnsetLimit)
			{
				Problems.Add(FString::Printf(TEXT("attacco a %+.0f ms da dove deve stare"), (Result.Onset - Wanted) * 1000.0));
			}
			if (FMath::Abs(Result.Lag - Run->FakeDelay) > LagLimit)
			{
				Problems.Add(FString::Printf(TEXT("ritardo misurato %+.0f ms invece di %+.0f ms"), Result.Lag * 1000.0, Run->FakeDelay * 1000.0));
			}
			if (!Stats.bOnAirThroughout)
			{
				Problems.Add(TEXT("non era ON AIR durante la take"));
			}
			if (Result.Duration > Run->Reference.Duration + FVoxScene::PlayTail + 0.001)
			{
				Problems.Add(TEXT("la take supera l'originale più 0,25 s"));
			}
		}
		return Problems.Num() > 0 ? FString::Printf(TEXT("FALLITO (%s): "), *FString::Join(Problems, TEXT("; "))) + Numbers : TEXT("FATTO, ") + Numbers;
	}

	bool ListenStep(const FRunRef& Run)
	{
		AVoxScreen* Screen = Run->Screen.Get();
		if (!Screen)
		{
			End(Run, TEXT("FERMO, lo schermo non c'è più"));
			return false;
		}
		Run->ListenPeak = FMath::Max(Run->ListenPeak, Screen->GetSound()->TakePeak());
		if (FPlatformTime::Seconds() - Run->ListenStart < Run->Length)
		{
			return true;
		}
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: riascolto con la take, picco %s"), *Decibels(Run->ListenPeak));
		End(Run, Run->ListenPeak > 0.001f ? Run->Verdict : TEXT("FALLITO, nel riascolto la scena non ha suonato: ") + Run->Verdict);
		return false;
	}

	// Riascolto: la stessa scena con la take al posto dell'originale.
	void Listen(const FRunRef& Run)
	{
		FVoxSceneRequest Request;
		Request.Pack = Run->Pack;
		Request.Takes.Add(Run->ClipId, Run->WavFile);
		FVoxScene::Prepare(Request, [Run](const FVoxSceneAssets& Assets)
		{
			AVoxScreen* Screen = Run->Screen.Get();
			if (!Screen || !Assets.bOk)
			{
				End(Run, TEXT("FALLITO, il riascolto non si prepara: ") + Assets.Error);
				return;
			}
			for (const FString& Warning : Assets.Warnings)
			{
				if (Warning.Contains(Run->ClipId))
				{
					End(Run, TEXT("FALLITO, nel riascolto la take non entra: ") + Warning);
					return;
				}
			}
			Screen->SetMix(Assets.Mix);
			Screen->GetSound()->TakePeak();
			Screen->StartAt(Run->From);
			Run->ListenStart = FPlatformTime::Seconds();
			Run->ListenPeak = 0.f;
			Run->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Run](float) { return ListenStep(Run); }));
		});
	}

	void OnTake(const FRunRef& Run, const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats)
	{
		const APlayerController* Controller = Run->World.IsValid() ? Run->World->GetFirstPlayerController() : nullptr;
		const AVoxPlayerState* Dubber = Controller ? Controller->GetPlayerState<AVoxPlayerState>() : nullptr;
		const bool bOnAirAfter = Dubber && Dubber->IsOnAir();
		Run->From = Stats.From;
		Run->Length = Run->Recording.IsValid() ? Run->Recording->GetLength() : 0.0;
		if (GEngine)
		{
			GEngine->RemoveOnScreenDebugMessage(CaptionKey);
		}
		if (!Result.bOk)
		{
			End(Run, FString::Printf(TEXT("FALLITO, %s (registrati %.2f s da %s)"), *Result.Error, Stats.Recorded, *Stats.Device));
			return;
		}
		const FString Folder = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Take"), FPaths::MakeValidFileName(Run->Pack.Key, TEXT('_')));
		Run->WavFile = FPaths::ConvertRelativePathToFull(FPaths::Combine(Folder, FPaths::MakeValidFileName(Run->ClipId, TEXT('_')) + TEXT(".wav")));
		if (!FVoxTake::SaveWav(Result.Pcm, Run->WavFile))
		{
			End(Run, FString::Printf(TEXT("FALLITO, non riesco a scrivere %s"), *Run->WavFile));
			return;
		}
		Run->Verdict = Judge(Run, Result, Stats, bOnAirAfter);
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: take finita, %s"), *Run->Verdict);
		if (Run->bListen && Run->Verdict.StartsWith(TEXT("FATTO")))
		{
			Listen(Run);
			return;
		}
		End(Run, Run->Verdict);
	}

	bool WaitVideo(const FRunRef& Run)
	{
		AVoxScreen* Screen = Run->Screen.Get();
		if (!Screen)
		{
			End(Run, TEXT("FERMO, lo schermo non c'è più"));
			return false;
		}
		if (!Screen->IsVideoReady())
		{
			if (FPlatformTime::Seconds() - Run->WaitSince > 20.0)
			{
				End(Run, TEXT("FERMO, il video non si apre in 20 s"));
				return false;
			}
			return true;
		}
		FVoxTakeRecordingSetup Setup;
		Setup.Screen = Screen;
		Setup.World = Run->World;
		Setup.LineAt = Run->LineAt;
		Setup.Reference = Run->Reference;
		Setup.Mic = Run->Mic;
		Setup.OnDone = [Run](const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats) { OnTake(Run, Result, Stats); };
		Run->Recording = FVoxTakeRecording::Start(MoveTemp(Setup));
		if (!Run->bFake && GEngine)
		{
			// Chi doppia non sente l'originale: la battuta si legge qui finché si registra.
			GEngine->AddOnScreenDebugMessage(CaptionKey, 60.f, FColor(255, 191, 64), FString::Printf(TEXT("Di': «%s» (comincia a %.1f s dalla ripartenza)"),
				Run->Caption.IsEmpty() ? *Run->ClipId : *Run->Caption, Run->LineAt - Run->From), true, FVector2D(2.f, 2.f));
		}
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: ON AIR, aspetto il silenzio e poi registro la battuta %s"), *Run->ClipId);
		return false;
	}

	void Ready(const FRunRef& Run, const FVoxSceneAssets& Assets)
	{
		UWorld* World = Run->World.Get();
		if (!World)
		{
			return;
		}
		for (const FString& Warning : Assets.Warnings)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("take-prova: %s"), *Warning);
		}
		if (!Assets.bOk)
		{
			End(Run, TEXT("FALLITO, ") + Assets.Error);
			return;
		}
		if (!Run->Reference.bValid)
		{
			End(Run, FString::Printf(TEXT("FALLITO, l'originale della battuta %s non si legge"), *Run->ClipId));
			return;
		}
		if (Run->bFake)
		{
			Run->Mic->OpenFake([WeakRun = TWeakPtr<FRun>(Run)](double FirstSampleTime, int32 Count)
			{
				const TSharedPtr<FRun> Pinned = WeakRun.Pin();
				return Pinned.IsValid() ? FakeVoice(Pinned.ToSharedRef(), FirstSampleTime, Count) : TArray<float>();
			}, FVoxTake::Rate);
		}
		else
		{
			FString Error;
			if (!Run->Mic->Open(Error))
			{
				End(Run, TEXT("FERMO, ") + Error);
				return;
			}
		}
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: scena pronta senza la battuta %s; originale di %.2f s, attacco a %.3f s (nucleo %.3f s)"),
			*Run->ClipId, Run->Reference.Duration, Run->Reference.Attack, Run->Reference.Core);
		// Lo schermo a 4 m davanti a chi doppia, come nella prova della scena.
		FVector Eye = FVector::ZeroVector;
		FRotator View = FRotator::ZeroRotator;
		if (APlayerController* Controller = World->GetFirstPlayerController())
		{
			Controller->GetPlayerViewPoint(Eye, View);
		}
		View.Pitch = 0.f;
		View.Roll = 0.f;
		AVoxScreen* Screen = World->SpawnActor<AVoxScreen>(Eye + View.Vector() * 400.f, FRotator(0.f, View.Yaw + 180.f, 0.f));
		if (!Screen)
		{
			End(Run, TEXT("FERMO, non riesco a mettere lo schermo"));
			return;
		}
		Screen->SetWidth(320.f);
		Screen->SetMix(Assets.Mix);
		if (Run->bMute)
		{
			// Il suono si calcola lo stesso (e fa da orologio), ma non arriva alle casse.
			Screen->GetSound()->SetVolumeMultiplier(0.f);
		}
		Screen->OpenVideo(Assets.VideoFile, FMath::Max(0.0, Run->LineAt - FVoxScene::PreRoll));
		Run->Screen = Screen;
		Run->From = FMath::Max(0.0, Run->LineAt - FVoxScene::PreRoll);
		Run->WaitSince = FPlatformTime::Seconds();
		Run->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Run](float) { return WaitVideo(Run); }));
	}

	void Prepare(const FRunRef& Run, const FVoxPackClip& Clip)
	{
		FVoxSceneRequest Request;
		Request.Pack = Run->Pack;
		Request.Muted.Add(Clip.Id);
		const FString OriginalFile = Clip.AudioPath;
		Async(EAsyncExecution::Thread, [Run, Request, OriginalFile]()
		{
			FVoxSceneAssets Assets = FVoxScene::PrepareNow(Request);
			FVoxPcm Original;
			FString Error;
			FVoxTakeReference Reference;
			TArray<float> Mono;
			if (FVoxAudio::Load(OriginalFile, Original, Error) && Original.Frames() > 0)
			{
				Reference = FVoxTake::Reference(Original);
				Mono.SetNumUninitialized(static_cast<int32>(Original.Frames()));
				for (int32 Frame = 0; Frame < Mono.Num(); ++Frame)
				{
					Mono[Frame] = (Original.Samples[Frame * 2] + Original.Samples[Frame * 2 + 1]) / 65536.f;
				}
			}
			AsyncTask(ENamedThreads::GameThread, [Run, Assets = MoveTemp(Assets), Reference, Mono = MoveTemp(Mono)]() mutable
			{
				Run->Reference = Reference;
				Run->Original = MoveTemp(Mono);
				Ready(Run, Assets);
			});
		});
	}

	void Command(const TArray<FString>& Args, UWorld* World)
	{
		UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
		if (!Packs)
		{
			return;
		}
		if (Packs->IsScanning())
		{
			Packs->WhenReady([WeakWorld = TWeakObjectPtr<UWorld>(World), Args]()
			{
				if (WeakWorld.IsValid())
				{
					Command(Args, WeakWorld.Get());
				}
			});
			return;
		}
		FRunRef Run = MakeShared<FRun>();
		Run->World = World;
		Run->Mic = MakeShared<FVoxMic>();
		FString ClipArg;
		const FVoxDubPack* Pack = nullptr;
		bool bPackNamed = false;
		for (const FString& Arg : Args)
		{
			if (Arg.StartsWith(TEXT("battuta=")))
			{
				ClipArg = Arg.RightChop(8);
			}
			else if (Arg.StartsWith(TEXT("finto=")))
			{
				Run->bFake = true;
				Run->FakeDelay = FCString::Atod(*Arg.RightChop(6));
			}
			else if (Arg == TEXT("ascolta"))
			{
				Run->bListen = true;
			}
			else if (Arg == TEXT("muta"))
			{
				Run->bMute = true;
			}
			else if (Arg == TEXT("esci"))
			{
				Run->bQuit = true;
			}
			else if (!bPackNamed)
			{
				bPackNamed = true;
				const int32 Index = Arg.IsNumeric() ? FCString::Atoi(*Arg) - 1 : INDEX_NONE;
				Pack = Packs->GetPacks().IsValidIndex(Index) ? &Packs->GetPacks()[Index] : Packs->FindPack(Arg);
			}
		}
		if (!bPackNamed)
		{
			// Nessun pack detto: il video più piccolo, che si prepara prima.
			for (const FVoxDubPack& Candidate : Packs->GetPacks())
			{
				if (Candidate.Clips.Num() > 0 && !Candidate.VideoPath.IsEmpty() && (!Pack || Candidate.VideoSize < Pack->VideoSize))
				{
					Pack = &Candidate;
				}
			}
		}
		if (!Pack)
		{
			End(Run, TEXT("FERMO, quale pack? Vox.Take [numero di Vox.Pack o chiave] [battuta=<numero o id>] [finto=<ritardo in s>] [ascolta] [muta] [esci]"));
			return;
		}
		Run->Pack = *Pack;
		// La battuta: quella detta (numero da 1 o id); senza, la prima che ha davanti un pre-roll intero.
		const FVoxPackClip* Clip = nullptr;
		if (!ClipArg.IsEmpty())
		{
			const int32 Index = ClipArg.IsNumeric() ? FCString::Atoi(*ClipArg) - 1 : INDEX_NONE;
			Clip = Pack->Clips.IsValidIndex(Index) ? &Pack->Clips[Index] : Pack->Clips.FindByPredicate([&ClipArg](const FVoxPackClip& C) { return C.Id == ClipArg; });
		}
		else
		{
			for (const FVoxPackClip& Candidate : Pack->Clips)
			{
				if (Candidate.Timestamps.Num() > 0 && Candidate.Timestamps[0] >= FVoxScene::PreRoll
					&& (!Clip || Candidate.Timestamps[0] < Clip->Timestamps[0]))
				{
					Clip = &Candidate;
				}
			}
		}
		if (!Clip || Clip->Timestamps.Num() == 0)
		{
			End(Run, FString::Printf(TEXT("FERMO, nel pack %s non trovo la battuta %s"), *Pack->Title, ClipArg.IsEmpty() ? TEXT("(nessuna con un tempo)") : *ClipArg));
			return;
		}
		Run->ClipId = Clip->Id;
		Run->Caption = Clip->Caption;
		Run->LineAt = Clip->Timestamps[0];
		UE_LOG(LogVoxShow, Display, TEXT("take-prova: preparo %s, battuta %s a %.2f s%s"), *Pack->Title, *Clip->Id, Run->LineAt,
			Run->bFake ? *FString::Printf(TEXT(", microfono finto in ritardo di %+.0f ms"), Run->FakeDelay * 1000.0) : TEXT(", microfono vero"));
		Prepare(Run, *Clip);
	}

	FAutoConsoleCommandWithWorldAndArgs TakeCommand(TEXT("Vox.Take"),
		TEXT("Registra una battuta di un pack davanti a uno schermo, come nella stanza di doppiaggio, e dice com'è venuta la take: ")
		TEXT("Vox.Take [numero di Vox.Pack o chiave] [battuta=<numero o id>] [finto=<ritardo in s>: microfono finto] [ascolta: la riascolta nella scena] [muta: niente alle casse] [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Command));
}
