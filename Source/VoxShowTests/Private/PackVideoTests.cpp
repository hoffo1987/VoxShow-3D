#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Packs/VoxVideo.h"

// Il video dei pack per Unreal (FVoxVideo): un OGV Theora finto, fatto qui con ffmpeg, diventa un MP4 H.264 fino a
// 1080p; la seconda volta viene dalla cache, anche da un'altra cartella (la cache guarda il contenuto). Senza ffmpeg
// sul PC il test non si fa e lo dice.

namespace
{
	FString Q(const FString& Path)
	{
		return FString::Printf(TEXT("\"%s\""), *FPaths::ConvertRelativePathToFull(Path));
	}

	/** Quello che ffmpeg dice di un file (gli stream, la durata). */
	FString Describe(const FString& Ffmpeg, const FString& File)
	{
		int32 Code = 0;
		FString Out;
		FString Err;
		FPlatformProcess::ExecProcess(*Ffmpeg, *FString::Printf(TEXT("-hide_banner -i %s"), *Q(File)), &Code, &Out, &Err);
		return Err;
	}

	/** Aspetta che il lavoro finisca, al massimo Seconds. */
	bool WaitJob(const TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe>& Job, double Seconds)
	{
		const double Until = FPlatformTime::Seconds() + Seconds;
		while (!Job->IsDone() && FPlatformTime::Seconds() < Until)
		{
			FPlatformProcess::Sleep(0.02f);
		}
		return Job->IsDone();
	}

	int32 CountParts(const FString& Dir)
	{
		TArray<FString> Parts;
		IFileManager::Get().FindFiles(Parts, *FPaths::Combine(Dir, TEXT("*.part.mp4")), true, false);
		return Parts.Num();
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPackVideoTest, "VoxShow.Pack.Video.Conversione",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPackVideoTest::RunTest(const FString& Parameters)
{
	const FString Ffmpeg = FVoxVideo::FindFfmpeg(true);
	if (Ffmpeg.IsEmpty())
	{
		AddInfo(TEXT("ffmpeg non c'è su questo PC: conversione non provata"));
		return true;
	}
	AddInfo(FString::Printf(TEXT("ffmpeg: %s"), *Ffmpeg));
	const FString Dir = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Temp/video-prova")));
	const FString Cache = FPaths::Combine(Dir, TEXT("cache"));
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	IFileManager::Get().MakeDirectory(*FPaths::Combine(Dir, TEXT("altro")), true);

	// Due secondi di Theora 1600x1200 con un La: più alto di 1080, per vedere che si rimpicciolisce.
	const FString Source = FPaths::Combine(Dir, TEXT("dub_video.ogv"));
	int32 Code = -1;
	FString Out;
	FString Err;
	FPlatformProcess::ExecProcess(*Ffmpeg, *FString::Printf(TEXT("-y -hide_banner -loglevel error -f lavfi -i testsrc=size=1600x1200:rate=24 "
		"-f lavfi -i sine=frequency=440:sample_rate=48000 -t 2 -c:v libtheora -q:v 5 -c:a libvorbis %s"), *Q(Source)), &Code, &Out, &Err);
	if (Code != 0 || !IFileManager::Get().FileExists(*Source))
	{
		AddError(FString::Printf(TEXT("non riesco a fare il video di prova (codice %d): %s"), Code, *Err));
		return false;
	}

	FVoxVideoOptions Options;
	Options.CacheDir = Cache;
	int32 Reports = 0;
	float Last = -1.f;
	bool bBackwards = false;
	const FVoxVideoResult First = FVoxVideo::Convert(Source, Options, [&](float Value)
	{
		bBackwards |= Value < Last;
		Last = Value;
		++Reports;
	});
	if (!TestTrue(FString::Printf(TEXT("convertito (%s)"), *First.Error), First.bOk))
	{
		return false;
	}
	TestFalse(TEXT("la prima volta non viene dalla cache"), First.bFromCache);
	TestTrue(TEXT("il file c'è"), IFileManager::Get().FileSize(*First.File) == First.Size && First.Size > 0);
	TestEqual(TEXT("si chiama come la sua impronta"), FPaths::GetBaseFilename(First.File), First.Hash);
	TestTrue(FString::Printf(TEXT("durata %.2f s"), First.Duration), FMath::IsNearlyEqual(First.Duration, 2.0, 0.2));
	TestEqual(TEXT("avanzamento fino in fondo"), Last, 1.f);
	TestFalse(TEXT("l'avanzamento non torna indietro"), bBackwards);
	const FString Info = Describe(Ffmpeg, First.File);
	TestTrue(TEXT("H.264"), Info.Contains(TEXT("Video: h264")));
	TestTrue(TEXT("1440x1080 (fino a 1080p, proporzioni giuste)"), Info.Contains(TEXT("1440x1080")));
	TestFalse(TEXT("senza audio (il pack ha la musica)"), Info.Contains(TEXT("Audio:")));
	TestEqual(TEXT("niente pezzi lasciati"), CountParts(Cache), 0);
	AddInfo(FString::Printf(TEXT("2 s di video convertiti in %.2f s, %d avanzamenti"), First.Seconds, Reports));

	// Di nuovo: dalla cache. E lo stesso video in un'altra cartella, con un'altra data: dalla cache anche lui.
	const FVoxVideoResult Again = FVoxVideo::Convert(Source, Options);
	TestTrue(TEXT("la seconda volta dalla cache"), Again.bOk && Again.bFromCache && Again.File == First.File);
	const FString Copy = FPaths::Combine(Dir, TEXT("altro"), TEXT("dub_video.ogv"));
	IFileManager::Get().Copy(*Copy, *Source);
	IFileManager::Get().SetTimeStamp(*Copy, FDateTime::UtcNow() - FTimespan::FromDays(3));
	const FVoxVideoResult Moved = FVoxVideo::Convert(Copy, Options);
	TestTrue(TEXT("lo stesso video altrove: dalla cache"), Moved.bOk && Moved.bFromCache && Moved.File == First.File);

	// Con l'audio (il pack non ha la musica): un altro file, con AAC.
	FVoxVideoOptions WithAudio = Options;
	WithAudio.bKeepAudio = true;
	const FVoxVideoResult Audio = FVoxVideo::Convert(Source, WithAudio);
	TestTrue(FString::Printf(TEXT("con l'audio (%s)"), *Audio.Error), Audio.bOk && !Audio.bFromCache && Audio.File != First.File);
	TestTrue(TEXT("audio AAC"), Describe(Ffmpeg, Audio.File).Contains(TEXT("Audio: aac")));

	// In un thread suo: si aspetta che finisca (dalla cache, subito).
	TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Job = FVoxVideo::ConvertAsync(Source, Options);
	const double Until = FPlatformTime::Seconds() + 30.0;
	while (!Job->IsDone() && FPlatformTime::Seconds() < Until)
	{
		FPlatformProcess::Sleep(0.02f);
	}
	TestTrue(TEXT("in un thread suo, dalla cache"), Job->IsDone() && Job->GetResult().bOk && Job->GetResult().bFromCache);

	// Due pack con lo stesso video, convertiti insieme a cache vuota: una conversione sola, lo stesso MP4 per tutti e
	// due, nessun pezzo lasciato (revisione di Astra: prima i due ffmpeg scrivevano sullo stesso pezzo).
	{
		FVoxVideoOptions Together = Options;
		Together.CacheDir = FPaths::Combine(Dir, TEXT("cache-insieme"));
		TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> A = FVoxVideo::ConvertAsync(Source, Together);
		TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> B = FVoxVideo::ConvertAsync(Copy, Together);
		const bool bBoth = WaitJob(A, 60.0) && WaitJob(B, 60.0);
		const FVoxVideoResult& RA = A->GetResult();
		const FVoxVideoResult& RB = B->GetResult();
		TestTrue(FString::Printf(TEXT("tutti e due convertiti (%s | %s)"), *RA.Error, *RB.Error), bBoth && RA.bOk && RB.bOk);
		TestTrue(TEXT("lo stesso MP4"), RA.File == RB.File && RA.Hash == First.Hash);
		TestTrue(TEXT("una conversione sola: l'altro dalla cache"), RA.bFromCache != RB.bFromCache);
		TestEqual(TEXT("niente pezzi lasciati dalle due insieme"), CountParts(Together.CacheDir), 0);
	}

	// Un'altezza dispari (640x359): libx264 vuole misure pari, la conversione la arrotonda.
	{
		const FString Odd = FPaths::Combine(Dir, TEXT("dispari.ogv"));
		FPlatformProcess::ExecProcess(*Ffmpeg, *FString::Printf(TEXT("-y -hide_banner -loglevel error -f lavfi -i testsrc=size=640x359:rate=24 "
			"-t 1 -c:v libtheora -q:v 5 %s"), *Q(Odd)), &Code, &Out, &Err);
		if (TestTrue(FString::Printf(TEXT("video dispari di prova (%s)"), *Err), Code == 0 && IFileManager::Get().FileExists(*Odd)))
		{
			TestTrue(TEXT("la sorgente è davvero alta 359"), Describe(Ffmpeg, Odd).Contains(TEXT("640x359")));
			const FVoxVideoResult OddResult = FVoxVideo::Convert(Odd, Options);
			TestTrue(FString::Printf(TEXT("altezza dispari convertita (%s)"), *OddResult.Error), OddResult.bOk);
			TestTrue(TEXT("alta 360"), OddResult.bOk && Describe(Ffmpeg, OddResult.File).Contains(TEXT("x360")));
		}
	}

	// Un ffmpeg che non risponde già alla prima chiamata (la durata): si ferma al limite di tempo, e subito quando il
	// gioco si chiude (revisione di Astra: prima la lettura della durata poteva bloccare tutto).
	{
		const FString Stuck = FPaths::Combine(Dir, TEXT("ffmpeg-fermo.cmd"));
		FFileHelper::SaveStringToFile(TEXT("@echo off\r\nrem ffmpeg finto: non risponde mai\r\nping -n 120 127.0.0.1 >nul\r\n"), *Stuck);
		FVoxVideoOptions Hung = Options;
		Hung.Ffmpeg = Stuck;
		Hung.CacheDir = FPaths::Combine(Dir, TEXT("cache-ferma"));
		Hung.StallSeconds = 2.0;
		const double Begin = FPlatformTime::Seconds();
		const FVoxVideoResult Late = FVoxVideo::Convert(Source, Hung);
		const double Took = FPlatformTime::Seconds() - Begin;
		TestTrue(FString::Printf(TEXT("fermo al limite: «%s»"), *Late.Error), !Late.bOk && Late.Error.Contains(TEXT("durata")));
		TestTrue(FString::Printf(TEXT("in poco più di 2 s (%.1f s)"), Took), Took < 8.0);

		Hung.StallSeconds = 60.0;
		TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Waiting = FVoxVideo::ConvertAsync(Source, Hung);
		FPlatformProcess::Sleep(0.5f);
		const double CancelBegin = FPlatformTime::Seconds();
		FVoxVideo::CancelAll();
		const double CancelTook = FPlatformTime::Seconds() - CancelBegin;
		TestTrue(TEXT("chiudendo il gioco si ferma"), WaitJob(Waiting, 5.0) && !Waiting->GetResult().bOk
			&& Waiting->GetResult().Error.Contains(TEXT("interrotta")));
		TestTrue(FString::Printf(TEXT("senza aspettare i 5 s di CancelAll (%.2f s)"), CancelTook), CancelTook < 2.0);
	}

	// Gli errori, in italiano: ffmpeg che non c'è, un video rotto.
	FVoxVideoOptions NoFfmpeg = Options;
	NoFfmpeg.Ffmpeg = FPaths::Combine(Dir, TEXT("manca"), TEXT("ffmpeg.exe"));
	FVoxVideoOptions Fresh = NoFfmpeg;
	Fresh.CacheDir = FPaths::Combine(Dir, TEXT("vuota"));
	TestEqual(TEXT("ffmpeg che manca"), FVoxVideo::Convert(Source, Fresh).Error, FVoxVideo::MissingFfmpegMessage());
	const FString Broken = FPaths::Combine(Dir, TEXT("rotto.ogv"));
	FFileHelper::SaveStringToFile(TEXT("questo non è un video"), *Broken);
	const FVoxVideoResult Bad = FVoxVideo::Convert(Broken, Options);
	TestTrue(FString::Printf(TEXT("video rotto: «%s»"), *Bad.Error), !Bad.bOk && Bad.Error.StartsWith(TEXT("ffmpeg ha fallito")));
	TestEqual(TEXT("niente pezzi lasciati dal video rotto"), CountParts(Cache), 0);
	TestTrue(TEXT("il video che manca"), FVoxVideo::Convert(FPaths::Combine(Dir, TEXT("nessuno.ogv")), Options).Error.StartsWith(TEXT("video del pack non trovato")));

	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	return !HasAnyErrors();
}
