#include "Packs/VoxPackSubsystem.h"

#include "Async/Async.h"
#include "Containers/Ticker.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "VoxShow.h"

namespace
{
	FString Megabytes(int64 Bytes)
	{
		return FString::Printf(TEXT("%.0f MB"), Bytes / (1024.0 * 1024.0));
	}

	/** «3» (il terzo dell'elenco di Vox.Pack) o una chiave «originale:Cartella». */
	const FVoxDubPack* PickPack(const UVoxPackSubsystem& Packs, const FString& Which)
	{
		if (Which.IsNumeric())
		{
			const int32 Index = FCString::Atoi(*Which) - 1;
			return Packs.GetPacks().IsValidIndex(Index) ? &Packs.GetPacks()[Index] : nullptr;
		}
		return Packs.FindPack(Which);
	}

	/** Se le cartelle si stanno ancora leggendo (il gioco è appena partito), rifà il comando quando hanno finito. */
	bool WaitForScan(UWorld* World, TFunction<void(UWorld*)> Again)
	{
		UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
		if (!Packs || !Packs->IsScanning())
		{
			return false;
		}
		UE_LOG(LogVoxShow, Display, TEXT("pack: aspetto che finisca la lettura delle cartelle"));
		Packs->WhenReady([WeakWorld = TWeakObjectPtr<UWorld>(World), Again = MoveTemp(Again)]()
		{
			if (WeakWorld.IsValid())
			{
				Again(WeakWorld.Get());
			}
		});
		return true;
	}

	void ListPacks(UWorld* World)
	{
		const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
		if (!Packs || WaitForScan(World, &ListPacks))
		{
			return;
		}
		int32 Number = 0;
		for (const FVoxDubPack& Pack : Packs->GetPacks())
		{
			UE_LOG(LogVoxShow, Display, TEXT("pack %d: %s (%s) - %d clip, %d personaggi, video %s%s"), ++Number, *Pack.Title, *Pack.Key,
				Pack.Clips.Num(), Pack.Characters.Num(), *Megabytes(Pack.VideoSize), Pack.BackingPath.IsEmpty() ? TEXT("") : TEXT(", con la musica"));
		}
		const FString Ffmpeg = FVoxVideo::FindFfmpeg();
		UE_LOG(LogVoxShow, Display, TEXT("pack: %d in tutto; %s"), Number,
			Ffmpeg.IsEmpty() ? *FVoxVideo::MissingFfmpegMessage() : *FString::Printf(TEXT("ffmpeg: %s"), *Ffmpeg));
	}

	void ConvertPack(const TArray<FString>& Args, UWorld* World)
	{
		const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
		if (!Packs || WaitForScan(World, [Args](UWorld* Again) { ConvertPack(Args, Again); }))
		{
			return;
		}
		const bool bQuit = Args.Contains(TEXT("esci"));
		auto Done = [World = TWeakObjectPtr<UWorld>(World), bQuit]()
		{
			if (bQuit && World.IsValid())
			{
				UKismetSystemLibrary::QuitGame(World.Get(), nullptr, EQuitPreference::Quit, false);
			}
		};
		const FVoxDubPack* Pack = Args.Num() > 0 ? PickPack(*Packs, Args[0]) : nullptr;
		if (!Pack)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("video: quale pack? Vox.PackConverti <numero di Vox.Pack o chiave>"));
			Done();
			return;
		}
		UE_LOG(LogVoxShow, Display, TEXT("video: preparo %s"), *Pack->Title);
		TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Job = Packs->PrepareVideo(*Pack);
		// L'avanzamento a passi del 10%.
		TSharedRef<int32> Shown = MakeShared<int32>(0);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Job, Shown](float)
		{
			const int32 Step = FMath::FloorToInt(Job->GetProgress() * 10.f);
			if (!Job->IsDone() && Step > *Shown)
			{
				*Shown = Step;
				UE_LOG(LogVoxShow, Display, TEXT("video: %d%%"), Step * 10);
			}
			return !Job->IsDone();
		}), 0.5f);
		const FString Title = Pack->Title;
		Job->OnDone([Title, Done](const FVoxVideoResult& Result)
		{
			if (Result.bOk)
			{
				UE_LOG(LogVoxShow, Display, TEXT("video: pronto %s, %s, %.0f s%s, in %.1f s: %s"), *Title, *Megabytes(Result.Size),
					Result.Duration, Result.bFromCache ? TEXT(", dalla cache") : TEXT(""), Result.Seconds, *Result.File);
			}
			else
			{
				UE_LOG(LogVoxShow, Warning, TEXT("video: %s non pronto: %s"), *Title, *Result.Error);
			}
			Done();
		});
	}

	FAutoConsoleCommandWithWorldAndArgs PackCommand(TEXT("Vox.Pack"),
		TEXT("Elenca i dub pack di questo PC (numero, titolo, chiave, clip, personaggi) e dice dove sta ffmpeg."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World) { ListPacks(World); }));

	FAutoConsoleCommandWithWorldAndArgs ConvertCommand(TEXT("Vox.PackConverti"),
		TEXT("Prepara il video di un pack per Unreal: Vox.PackConverti <numero di Vox.Pack o chiave> [esci]. Con «esci» chiude il gioco alla fine."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&ConvertPack));

	FAutoConsoleCommand FfmpegCommand(TEXT("Vox.Ffmpeg"),
		TEXT("Dice quale ffmpeg.exe si usa; Vox.Ffmpeg <percorso> lo sceglie, Vox.Ffmpeg auto torna a cercarlo da solo."),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			if (Args.Num() > 0)
			{
				const FString Path = Args[0] == TEXT("auto") ? FString() : FString::Join(Args, TEXT(" "));
				FString Error;
				if (!FVoxVideo::SetPreferredFfmpeg(Path, Error))
				{
					UE_LOG(LogVoxShow, Warning, TEXT("ffmpeg: %s"), *Error);
					return;
				}
			}
			const FString Ffmpeg = FVoxVideo::FindFfmpeg();
			UE_LOG(LogVoxShow, Display, TEXT("%s"), Ffmpeg.IsEmpty() ? *FVoxVideo::MissingFfmpegMessage() : *FString::Printf(TEXT("ffmpeg: %s"), *Ffmpeg));
		}));
}

UVoxPackSubsystem* UVoxPackSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxPackSubsystem>() : nullptr;
}

void UVoxPackSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Rescan();
}

void UVoxPackSubsystem::Deinitialize()
{
	++ScanNumber; // una lettura ancora in corso non scrive più qui
	FVoxVideo::CancelAll();
	Super::Deinitialize();
}

void UVoxPackSubsystem::Rescan()
{
	bScanning = true;
	const int32 Number = ++ScanNumber;
	Async(EAsyncExecution::Thread, [Self = TWeakObjectPtr<UVoxPackSubsystem>(this), Number]()
	{
		const double Start = FPlatformTime::Seconds();
		const TArray<FVoxPackRoot> Roots = FVoxPacks::DefaultRoots();
		TArray<FString> Log;
		TArray<FVoxDubPack> Found = FVoxPacks::Scan(Roots, &Log);
		const int32 Cleaned = FVoxVideo::CleanCache();
		const double Seconds = FPlatformTime::Seconds() - Start;
		AsyncTask(ENamedThreads::GameThread, [Self, Number, Found = MoveTemp(Found), Log = MoveTemp(Log), Seconds, Cleaned]() mutable
		{
			UVoxPackSubsystem* Packs = Self.Get();
			if (!Packs || Packs->ScanNumber != Number)
			{
				return;
			}
			for (const FString& Line : Log)
			{
				UE_LOG(LogVoxShow, Warning, TEXT("%s"), *Line);
			}
			int32 Clips = 0;
			for (const FVoxDubPack& Pack : Found)
			{
				Clips += Pack.Clips.Num();
			}
			UE_LOG(LogVoxShow, Log, TEXT("pack: %d dub pack (%d clip) in %.2f s%s"), Found.Num(), Clips, Seconds,
				Cleaned > 0 ? *FString::Printf(TEXT("; tolti %d pezzi di conversioni interrotte"), Cleaned) : TEXT(""));
			Packs->Packs = MoveTemp(Found);
			Packs->bScanning = false;
			Packs->OnPacksChanged.Broadcast();
			// Si prende la lista prima: chi aspetta può chiedere un'altra lettura.
			TArray<TFunction<void()>> Ready = MoveTemp(Packs->Waiting);
			for (TFunction<void()>& Then : Ready)
			{
				Then();
			}
		});
	});
}

void UVoxPackSubsystem::WhenReady(TFunction<void()> Then)
{
	if (bScanning)
	{
		Waiting.Add(MoveTemp(Then));
	}
	else
	{
		Then();
	}
}

const FVoxDubPack* UVoxPackSubsystem::FindPack(const FString& Key) const
{
	return Packs.FindByPredicate([&Key](const FVoxDubPack& Pack) { return Pack.Key == Key; });
}

TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> UVoxPackSubsystem::PrepareVideo(const FVoxDubPack& Pack, bool bBackground) const
{
	// Muto: il suono della scena (anche l'audio del video, se il pack non ha la musica) suona a parte, sull'orologio
	// dello schermo (compito 009).
	if (Pack.bVideoReady)
	{
		return FVoxVideo::Ready(Pack.VideoPath);
	}
	FVoxVideoOptions Options;
	Options.bKeepAudio = false;
	Options.bBackground = bBackground;
	return FVoxVideo::ConvertAsync(Pack.VideoPath, Options);
}
