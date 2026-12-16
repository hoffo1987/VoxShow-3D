#include "Scene/VoxScene.h"

#include "Async/Async.h"
#include "Async/ParallelFor.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxVideo.h"
#include "VoxShow.h"

namespace
{
	using FPcmRef = TSharedPtr<const FVoxPcm, ESPMode::ThreadSafe>;

	FPcmRef LoadPcm(const FString& File, FString& OutError)
	{
		TSharedRef<FVoxPcm, ESPMode::ThreadSafe> Pcm = MakeShared<FVoxPcm, ESPMode::ThreadSafe>();
		if (!FVoxAudio::Load(File, *Pcm, OutError))
		{
			return nullptr;
		}
		return Pcm;
	}
}

FVoxSceneAssets FVoxScene::PrepareNow(const FVoxSceneRequest& Request)
{
	const double Start = FPlatformTime::Seconds();
	FVoxSceneAssets Assets;
	const FVoxDubPack& Pack = Request.Pack;

	// Il video si converte intanto, muto: l'audio della scena suona tutto sullo stesso orologio.
	FVoxVideoOptions VideoOptions;
	VideoOptions.bKeepAudio = false;
	// Una scena ricevuta dall'host ha il video già pronto (compito 016).
	TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Video = Pack.bVideoReady ? FVoxVideo::Ready(Pack.VideoPath)
		: FVoxVideo::ConvertAsync(Pack.VideoPath, VideoOptions);

	TSharedRef<FVoxSceneMix, ESPMode::ThreadSafe> Mix = MakeShared<FVoxSceneMix, ESPMode::ThreadSafe>();
	// La musica; senza, l'audio del video (che allora fa da musica, come vtrack in watch.js). In una scena ricevuta il
	// video è muto e il suo audio è a parte; se non c'è, il video non ne aveva.
	{
		FString Error;
		const FString Music = !Pack.BackingPath.IsEmpty() ? Pack.BackingPath : Pack.bVideoReady ? Pack.VideoSoundPath : Pack.VideoPath;
		if (Music.IsEmpty())
		{
		}
		else if (FPcmRef Pcm = LoadPcm(Music, Error))
		{
			Mix->Add({ Pcm, 0.0, BackingGain, 0.0 });
		}
		else
		{
			Assets.Warnings.Add(FString::Printf(TEXT("musica: %s"), *Error));
		}
	}

	// Le battute, insieme: ognuna è un ffmpeg breve la prima volta, poi un file in cache.
	struct FLine
	{
		const FVoxPackClip* Clip = nullptr;
		FPcmRef Pcm;
		double MaxDuration = 0.0;
		bool bTake = false;
		FString Error;
		/** Per una take: perché l'originale non si legge (allora il limite viene dalla battuta dopo). */
		FString OriginalError;
	};
	TArray<FLine> Lines;
	for (const FVoxPackClip& Clip : Pack.Clips)
	{
		if (!Request.Muted.Contains(Clip.Id))
		{
			FLine& Line = Lines.AddDefaulted_GetRef();
			Line.Clip = &Clip;
			Line.bTake = Request.Takes.Contains(Clip.Id);
		}
	}
	ParallelFor(Lines.Num(), [&Lines, &Request](int32 Index)
	{
		FLine& Line = Lines[Index];
		if (Line.bTake)
		{
			Line.Pcm = LoadPcm(Request.Takes[Line.Clip->Id], Line.Error);
			// La take non sborda nella battuta dopo: al massimo l'originale più un respiro.
			if (FPcmRef Original = LoadPcm(Line.Clip->AudioPath, Line.OriginalError))
			{
				Line.MaxDuration = Original->Duration() + PlayTail;
				Line.OriginalError.Reset();
			}
			else if (Line.OriginalError.IsEmpty())
			{
				Line.OriginalError = TEXT("vuoto");
			}
		}
		else
		{
			Line.Pcm = LoadPcm(Line.Clip->AudioPath, Line.Error);
		}
	});
	// Dove comincia ogni battuta del pack (anche quelle mute): il limite di una take il cui originale non si legge.
	TArray<double> Starts;
	for (const FVoxPackClip& Clip : Pack.Clips)
	{
		Starts.Append(Clip.Timestamps);
	}
	Starts.Sort();
	auto NextStart = [&Starts](double At)
	{
		for (const double Start : Starts)
		{
			if (Start > At + 0.01)
			{
				return Start;
			}
		}
		return -1.0;
	};
	for (const FLine& Line : Lines)
	{
		if (!Line.Pcm.IsValid())
		{
			Assets.Warnings.Add(FString::Printf(TEXT("battuta %s: %s"), *Line.Clip->Id, *Line.Error));
			continue;
		}
		const bool bOrphan = Line.bTake && !Line.OriginalError.IsEmpty();
		if (bOrphan)
		{
			Assets.Warnings.Add(FString::Printf(TEXT("battuta %s: l'originale non si legge (%s), la take si ferma dove comincia la battuta dopo"),
				*Line.Clip->Id, *Line.OriginalError));
		}
		for (const double At : Line.Clip->Timestamps)
		{
			double MaxDuration = Line.MaxDuration;
			if (bOrphan)
			{
				const double Next = NextStart(At);
				MaxDuration = Next > At ? Next - At : OrphanTakeLimit;
			}
			Mix->Add({ Line.Pcm, At, Line.bTake ? TakeGain : OriginalGain, MaxDuration });
			++Assets.Lines;
		}
	}

	while (!Video->IsDone())
	{
		FPlatformProcess::Sleep(0.05f);
	}
	const FVoxVideoResult& Result = Video->GetResult();
	if (!Result.bOk)
	{
		Assets.Error = Result.Error;
		return Assets;
	}
	Assets.VideoFile = Result.File;
	Assets.VideoDuration = Result.Duration;
	Assets.Mix = Mix;
	Assets.bOk = true;
	Assets.Seconds = FPlatformTime::Seconds() - Start;
	return Assets;
}

void FVoxScene::Prepare(const FVoxSceneRequest& Request, TFunction<void(const FVoxSceneAssets&)> OnDone)
{
	Async(EAsyncExecution::Thread, [Request, OnDone = MoveTemp(OnDone)]() mutable
	{
		FVoxSceneAssets Assets = PrepareNow(Request);
		AsyncTask(ENamedThreads::GameThread, [Assets = MoveTemp(Assets), OnDone = MoveTemp(OnDone)]()
		{
			OnDone(Assets);
		});
	});
}
