// Vox.ProvaScena: uno schermo davanti al giocatore suona una scena di un pack vero, e il registro dice quanto il video
// resta a tempo con l'audio (Tools/scena.ps1 la lancia e legge il risultato). È la prova del rischio 2 del brief,
// «il video a tempo»: lo schermo deve restare entro un decimo di secondo dal suono.

#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "MediaPlayer.h"
#include "Misc/Paths.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "UnrealClient.h"
#include "VoxShow.h"

namespace
{
	// Promosso se, a video assestato, lo scarto medio sta sotto i 40 ms e il 95% delle misure sotto i 100 ms; alla
	// partenza, prima del primo aggiustamento, sotto i 150 ms.
	const double MeanLimit = 0.04;
	const double MaxLimit = 0.1;
	const double StartLimit = 0.15;

	struct FProbe
	{
		TWeakObjectPtr<UWorld> World;
		TWeakObjectPtr<AVoxScreen> Screen;
		FString Title;
		double From = 0.0;
		double Length = 20.0;
		bool bQuit = false;
		bool bMute = false;
		double Started = -1.0;
		double WaitSince = 0.0;
		double NextLog = 0.0;
		bool bShot = false;
		float AudioPeak = 0.f;
		FString Result;
		FTSTicker::FDelegateHandle Ticker;
	};

	void Finish(const TSharedRef<FProbe>& Probe, const FString& Line)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-prova: %s"), *Line);
		FTSTicker::GetCoreTicker().RemoveTicker(Probe->Ticker);
		if (AVoxScreen* Screen = Probe->Screen.Get())
		{
			Screen->StopScene();
		}
		if (Probe->bQuit && Probe->World.IsValid())
		{
			UKismetSystemLibrary::QuitGame(Probe->World.Get(), nullptr, EQuitPreference::Quit, false);
		}
	}

	FString Verdict(const TSharedRef<FProbe>& Probe, AVoxScreen& Screen)
	{
		const FVoxScreenStats& Stats = Screen.GetStats();
		const double Mean = Stats.Samples > 0 ? Stats.SumAbsDrift / Stats.Samples : 0.0;
		// Il 95%: un fotogramma lungo del video (succede, nei video a fotogrammi irregolari) non boccia la prova.
		TArray<double> Sorted = Stats.AbsDrifts;
		Sorted.Sort();
		const double P95 = Sorted.Num() > 0 ? Sorted[FMath::Min(Sorted.Num() - 1, static_cast<int32>(Sorted.Num() * 0.95))] : 0.0;
		const FString Numbers = FString::Printf(TEXT("%s, %.0f s: scarto medio %.0f ms, 95%% sotto %.0f ms, massimo %.0f ms, salti %d; alla partenza %+.0f ms, il video si muove dopo %.2f s; anticipo %.0f ms da fermo e %.0f ms nei salti, ritardo audio stimato %.0f ms, picco audio %.0f dB"),
			*Probe->Title, Probe->Length, Mean * 1000.0, P95 * 1000.0, Stats.MaxAbsDrift * 1000.0, Stats.Seeks, Stats.StartDrift * 1000.0,
			Stats.FirstMotion, Screen.Follow.PlayLead * 1000.0, Screen.Follow.SeekLead * 1000.0, Screen.GetSound()->GetLatency() * 1000.0,
			20.f * FMath::LogX(10.f, FMath::Max(Probe->AudioPeak, 1e-6f)));
		if (Stats.FirstMotion < 0.0 || Stats.Samples == 0)
		{
			return TEXT("FALLITO, il video non si è mosso: ") + Numbers;
		}
		if (Probe->AudioPeak < 0.001f)
		{
			return TEXT("FALLITO, la scena non ha suonato: ") + Numbers;
		}
		if (Mean > MeanLimit || P95 > MaxLimit || FMath::Abs(Stats.StartDrift) > StartLimit)
		{
			return TEXT("FALLITO, il video non sta a tempo: ") + Numbers;
		}
		return TEXT("FATTO, ") + Numbers;
	}

	bool Step(const TSharedRef<FProbe>& Probe)
	{
		AVoxScreen* Screen = Probe->Screen.Get();
		if (!Screen)
		{
			Finish(Probe, TEXT("FERMO, lo schermo non c'è più"));
			return false;
		}
		const double Now = FPlatformTime::Seconds();
		if (Probe->Started < 0.0)
		{
			// Si parte quando il video è aperto, per misurare l'inseguimento e non il caricamento.
			if (Screen->IsVideoReady())
			{
				UE_LOG(LogVoxShow, Display, TEXT("scena-prova: video aperto con %s in %.2f s, parto da %.2f s"),
					*Screen->GetPlayer()->GetPlayerName().ToString(), Now - Probe->WaitSince, Probe->From);
				Screen->StartAt(Probe->From);
				Probe->Started = Now;
				Probe->NextLog = Now + 0.5;
			}
			else if (Now - Probe->WaitSince > 20.0)
			{
				Finish(Probe, TEXT("FERMO, il video non si apre in 20 s"));
				return false;
			}
			return true;
		}
		const double Elapsed = Now - Probe->Started;
		if (Now >= Probe->NextLog)
		{
			Probe->NextLog += 0.5;
			const float Peak = Screen->GetSound()->TakePeak();
			Probe->AudioPeak = FMath::Max(Probe->AudioPeak, Peak);
			UE_LOG(LogVoxShow, Display, TEXT("scena-prova: %.1f s - orologio %.3f, video %.3f (lettore %.3f), scarto %+.0f ms, salti %d, anticipo %.0f ms, audio %.0f dB"),
				Elapsed, Screen->GetScenePosition(), Screen->GetVideoTime(), Screen->GetPlayerTime(),
				(Screen->GetVideoTime() - Screen->GetScenePosition()) * 1000.0, Screen->GetStats().Seeks, Screen->Follow.SeekLead * 1000.0,
				20.f * FMath::LogX(10.f, FMath::Max(Peak, 1e-6f)));
		}
		if (Elapsed < Probe->Length)
		{
			return true;
		}
		if (!Probe->bShot)
		{
			// La misura è finita: la fotografia adesso, perché ferma il gioco per un attimo e falserebbe lo scarto.
			Probe->bShot = true;
			Probe->Result = Verdict(Probe, *Screen);
			const FString Shot = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("scena-prova.png")));
			FScreenshotRequest::RequestScreenshot(Shot, false, false);
			UE_LOG(LogVoxShow, Display, TEXT("scena-prova: fotografia in %s"), *Shot);
			return true;
		}
		if (Elapsed < Probe->Length + 1.0)
		{
			return true;
		}
		Finish(Probe, Probe->Result);
		return false;
	}

	void Run(const FVoxDubPack& Pack, UWorld* World, double Length, double From, bool bQuit, bool bMute)
	{
		TSharedRef<FProbe> Probe = MakeShared<FProbe>();
		Probe->World = World;
		Probe->Title = Pack.Title;
		Probe->Length = Length;
		Probe->bQuit = bQuit;
		Probe->bMute = bMute;
		// Senza un punto detto: un secondo prima della prima battuta, come la stanza quando riparte una clip.
		double FirstLine = 0.0;
		bool bAny = false;
		for (const FVoxPackClip& Clip : Pack.Clips)
		{
			for (const double At : Clip.Timestamps)
			{
				FirstLine = bAny ? FMath::Min(FirstLine, At) : At;
				bAny = true;
			}
		}
		Probe->From = From >= 0.0 ? From : FMath::Max(0.0, FirstLine - FVoxScene::PreRoll);
		UE_LOG(LogVoxShow, Display, TEXT("scena-prova: preparo %s (%d clip)"), *Pack.Title, Pack.Clips.Num());
		FVoxSceneRequest Request;
		Request.Pack = Pack;
		FVoxScene::Prepare(Request, [Probe](const FVoxSceneAssets& Assets)
		{
			UWorld* World = Probe->World.Get();
			if (!World)
			{
				return;
			}
			for (const FString& Warning : Assets.Warnings)
			{
				UE_LOG(LogVoxShow, Warning, TEXT("scena-prova: %s"), *Warning);
			}
			if (!Assets.bOk)
			{
				Finish(Probe, TEXT("FALLITO, ") + Assets.Error);
				return;
			}
			// Non oltre la fine del video.
			if (Assets.VideoDuration > 0.0)
			{
				Probe->From = FMath::Min(Probe->From, FMath::Max(0.0, Assets.VideoDuration - 6.0));
				Probe->Length = FMath::Max(3.0, FMath::Min(Probe->Length, Assets.VideoDuration - Probe->From - 0.5));
			}
			UE_LOG(LogVoxShow, Display, TEXT("scena-prova: pronta in %.1f s, %d battute, %.0f s di suono, video %s di %.1f s; provo %.0f s da %.2f s%s"),
				Assets.Seconds, Assets.Lines, Assets.Mix->Duration(), *FPaths::GetCleanFilename(Assets.VideoFile), Assets.VideoDuration,
				Probe->Length, Probe->From, Probe->bMute ? TEXT(", muta") : TEXT(""));
			// Lo schermo a 4 m davanti a chi guarda, dritto, rivolto verso di lui.
			FVector Eye = FVector::ZeroVector;
			FRotator View = FRotator::ZeroRotator;
			if (APlayerController* PC = World->GetFirstPlayerController())
			{
				PC->GetPlayerViewPoint(Eye, View);
			}
			View.Pitch = 0.f;
			View.Roll = 0.f;
			const FVector At = Eye + View.Vector() * 400.f;
			AVoxScreen* Screen = World->SpawnActor<AVoxScreen>(At, FRotator(0.f, View.Yaw + 180.f, 0.f));
			if (!Screen)
			{
				Finish(Probe, TEXT("FERMO, non riesco a mettere lo schermo"));
				return;
			}
			Screen->SetWidth(320.f);
			Screen->SetMix(Assets.Mix);
			if (Probe->bMute)
			{
				// Il suono si calcola lo stesso (e fa da orologio), ma non arriva alle casse.
				Screen->GetSound()->SetVolumeMultiplier(0.f);
			}
			Screen->OpenVideo(Assets.VideoFile, Probe->From);
			Probe->Screen = Screen;
			Probe->WaitSince = FPlatformTime::Seconds();
			Probe->Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float) { return Step(Probe); }));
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
		const bool bQuit = Args.Contains(TEXT("esci"));
		const bool bMute = Args.Contains(TEXT("muta"));
		double Length = 20.0;
		double From = -1.0;
		const FVoxDubPack* Pack = nullptr;
		for (const FString& Arg : Args)
		{
			if (Arg.StartsWith(TEXT("secondi=")))
			{
				Length = FMath::Max(3.0, FCString::Atod(*Arg.RightChop(8)));
			}
			else if (Arg.StartsWith(TEXT("da=")))
			{
				From = FMath::Max(0.0, FCString::Atod(*Arg.RightChop(3)));
			}
			else if (Arg != TEXT("esci") && Arg != TEXT("muta") && !Pack)
			{
				const int32 Index = Arg.IsNumeric() ? FCString::Atoi(*Arg) - 1 : INDEX_NONE;
				Pack = Packs->GetPacks().IsValidIndex(Index) ? &Packs->GetPacks()[Index] : Packs->FindPack(Arg);
			}
		}
		if (!Pack && !Args.ContainsByPredicate([](const FString& Arg) { return !Arg.Contains(TEXT("=")) && Arg != TEXT("esci") && Arg != TEXT("muta"); }))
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
			UE_LOG(LogVoxShow, Display, TEXT("scena-prova: FERMO, quale pack? Vox.ProvaScena [numero di Vox.Pack o chiave] [secondi=20] [da=<s>] [muta] [esci]"));
			if (bQuit)
			{
				UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
			}
			return;
		}
		Run(*Pack, World, Length, From, bQuit, bMute);
	}

	FAutoConsoleCommandWithWorldAndArgs ProbeCommand(TEXT("Vox.ProvaScena"),
		TEXT("Uno schermo davanti a te suona un pack e misura quanto il video resta a tempo con l'audio: ")
		TEXT("Vox.ProvaScena [numero di Vox.Pack o chiave; senza, il video più piccolo] [secondi=20] [da=<secondo della scena>] [muta] [esci]."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Command));
}
