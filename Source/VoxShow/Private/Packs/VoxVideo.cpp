#include "Packs/VoxVideo.h"

#include "Async/Async.h"
#include "Dom/JsonObject.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "Hash/Blake3.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VoxShow.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include "Windows/HideWindowsPlatformTypes.h"
// windows.h definisce TRANSPARENT, che nella compilazione unita arriva fino a ERaMaterialName di Resonance Audio.
#undef TRANSPARENT
#endif

namespace
{
	// Il profilo «host» di VoxShow 2D: chi converte è chi gioca, sul suo PC.
	const TCHAR* const Preset = TEXT("veryfast");
	const TCHAR* const Crf = TEXT("18");
	const TCHAR* const ConfigSection = TEXT("VoxShow.Video");
	const double SleepGapSeconds = 20.0;

	FCriticalSection FfmpegLock;
	bool bFfmpegSearched = false;
	FString FfmpegFound;

	FCriticalSection HashLock;
	bool bHashesLoaded = false;
	TMap<FString, FString> Hashes;

	FCriticalSection JobsLock;
	TMap<FString, TWeakPtr<FVoxVideoJob, ESPMode::ThreadSafe>> Jobs;

	// Una conversione alla volta per cartella di cache e ricetta: due copie dello stesso video (in due pack) farebbero
	// lo stesso pezzo e lo stesso indice. Chi arriva secondo aspetta e poi trova il video in cache.
	FCriticalSection SameLocksLock;
	TMap<FString, TSharedPtr<FCriticalSection, ESPMode::ThreadSafe>> SameLocks;

	TSharedPtr<FCriticalSection, ESPMode::ThreadSafe> SameLockFor(const FString& Id)
	{
		FScopeLock Lock(&SameLocksLock);
		TSharedPtr<FCriticalSection, ESPMode::ThreadSafe>& Found = SameLocks.FindOrAdd(Id.ToLower());
		if (!Found.IsValid())
		{
			Found = MakeShared<FCriticalSection, ESPMode::ThreadSafe>();
		}
		return Found;
	}
	std::atomic<int32> Running { 0 };
	std::atomic<bool> bCancelAll { false };

	bool IsFile(const FString& Path)
	{
		return !Path.IsEmpty() && IFileManager::Get().FileExists(*Path);
	}

	FString Env(const TCHAR* Name)
	{
		return FPlatformMisc::GetEnvironmentVariable(Name);
	}

	/** ffmpeg.exe in Dir o sotto, fino a Depth cartelle (es. Download\ffmpeg-7.1-essentials_build\bin\ffmpeg.exe). */
	FString FindBinIn(const FString& Dir, int32 Depth)
	{
		const FString Direct = FPaths::Combine(Dir, TEXT("ffmpeg.exe"));
		if (IsFile(Direct))
		{
			return Direct;
		}
		if (Depth <= 0)
		{
			return FString();
		}
		TArray<FString> Dirs;
		IFileManager::Get().IterateDirectory(*Dir, [&Dirs](const TCHAR* Name, bool bIsDirectory)
		{
			if (bIsDirectory)
			{
				Dirs.Add(Name);
			}
			return true;
		});
		Dirs.Sort();
		for (const FString& Sub : Dirs)
		{
			const FString Hit = FindBinIn(Sub, Depth - 1);
			if (!Hit.IsEmpty())
			{
				return Hit;
			}
		}
		return FString();
	}

	FString PreferredFfmpeg()
	{
		FString Path;
		if (FParse::Value(FCommandLine::Get(), TEXT("VoxFfmpeg="), Path) && IsFile(Path))
		{
			return Path;
		}
		if (GConfig && GConfig->GetString(ConfigSection, TEXT("Ffmpeg"), Path, GGameUserSettingsIni) && IsFile(Path))
		{
			return Path;
		}
		return FString();
	}

	FString SearchFfmpeg()
	{
		const FString Local = Env(TEXT("LOCALAPPDATA"));
		const FString Profile = Env(TEXT("USERPROFILE"));
		const FString ProgramFiles = Env(TEXT("ProgramFiles"));
		const FString ProgramData = Env(TEXT("ProgramData"));
		TArray<FString> Candidates;
		for (const FString& Base : { FString(FPlatformProcess::BaseDir()), FPaths::RootDir() })
		{
			Candidates.Add(FPaths::Combine(Base, TEXT("ffmpeg.exe")));
			Candidates.Add(FPaths::Combine(Base, TEXT("ffmpeg"), TEXT("ffmpeg.exe")));
			Candidates.Add(FPaths::Combine(Base, TEXT("ffmpeg"), TEXT("bin"), TEXT("ffmpeg.exe")));
		}
		if (!Local.IsEmpty()) Candidates.Add(FPaths::Combine(Local, TEXT("Microsoft"), TEXT("WinGet"), TEXT("Links"), TEXT("ffmpeg.exe")));
		Candidates.Add(TEXT("C:/ffmpeg/bin/ffmpeg.exe"));
		Candidates.Add(TEXT("C:/ffmpeg/ffmpeg.exe"));
		if (!ProgramFiles.IsEmpty()) Candidates.Add(FPaths::Combine(ProgramFiles, TEXT("ffmpeg"), TEXT("bin"), TEXT("ffmpeg.exe")));
		if (!ProgramData.IsEmpty()) Candidates.Add(FPaths::Combine(ProgramData, TEXT("chocolatey"), TEXT("bin"), TEXT("ffmpeg.exe")));
		if (!Profile.IsEmpty()) Candidates.Add(FPaths::Combine(Profile, TEXT("scoop"), TEXT("shims"), TEXT("ffmpeg.exe")));
		for (const FString& Candidate : Candidates)
		{
			if (IsFile(Candidate))
			{
				return FPaths::ConvertRelativePathToFull(Candidate);
			}
		}
		// I pacchetti di winget e le cartelle scaricate.
		TArray<FString> Roots;
		if (!Local.IsEmpty()) Roots.Add(FPaths::Combine(Local, TEXT("Microsoft"), TEXT("WinGet"), TEXT("Packages")));
		if (!Profile.IsEmpty())
		{
			Roots.Add(FPaths::Combine(Profile, TEXT("Downloads")));
			Roots.Add(FPaths::Combine(Profile, TEXT("Desktop")));
		}
		Roots.Add(TEXT("C:/"));
		for (const FString& Root : Roots)
		{
			TArray<FString> Dirs;
			IFileManager::Get().IterateDirectory(*Root, [&Dirs](const TCHAR* Name, bool bIsDirectory)
			{
				if (bIsDirectory && FPaths::GetCleanFilename(Name).Contains(TEXT("ffmpeg"), ESearchCase::IgnoreCase))
				{
					Dirs.Add(Name);
				}
				return true;
			});
			Dirs.Sort();
			for (const FString& Dir : Dirs)
			{
				const FString Hit = FindBinIn(Dir, 3);
				if (!Hit.IsEmpty())
				{
					return Hit;
				}
			}
		}
		// Infine il PATH.
		TArray<FString> PathDirs;
		Env(TEXT("PATH")).ParseIntoArray(PathDirs, TEXT(";"));
		for (const FString& Dir : PathDirs)
		{
			const FString Candidate = FPaths::Combine(Dir.TrimStartAndEnd(), TEXT("ffmpeg.exe"));
			if (IsFile(Candidate))
			{
				return Candidate;
			}
		}
		return FString();
	}

	FString Hex(const FBlake3Hash& Hash)
	{
		return LexToString(Hash).ToLower();
	}

	FString HashIndexFile()
	{
		return FPaths::Combine(FVoxVideo::DefaultCacheDir(), TEXT("impronte.json"));
	}

	void LoadHashes()
	{
		if (bHashesLoaded)
		{
			return;
		}
		bHashesLoaded = true;
		FString Text;
		TSharedPtr<FJsonObject> Json;
		if (FFileHelper::LoadFileToString(Text, *HashIndexFile())
			&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) && Json.IsValid())
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : Json->Values)
			{
				FString Value;
				if (Pair.Value.IsValid() && Pair.Value->TryGetString(Value) && Value.Len() == 64)
				{
					Hashes.Add(Pair.Key, Value);
				}
			}
		}
	}

	void SaveHashes()
	{
		TSharedRef<FJsonObject> Json = MakeShared<FJsonObject>();
		for (const TPair<FString, FString>& Pair : Hashes)
		{
			Json->SetStringField(Pair.Key, Pair.Value);
		}
		FString Text;
		FJsonSerializer::Serialize(Json, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text));
		const FString File = HashIndexFile();
		const FString Temp = File + TEXT(".tmp");
		if (FFileHelper::SaveStringToFile(Text, *Temp, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
		{
			IFileManager::Get().Move(*File, *Temp, true, true);
		}
	}

	/** Toglie a un processo il risparmio energetico di Windows 11 (EcoQoS), che lo terrebbe sui core efficienti. */
	bool EcoQoSOff(FProcHandle& Proc)
	{
#if PLATFORM_WINDOWS
		struct FThrottle { ULONG Version; ULONG ControlMask; ULONG StateMask; };
		using FSetInfo = BOOL(WINAPI*)(HANDLE, int, LPVOID, DWORD);
		static const FSetInfo SetInfo = reinterpret_cast<FSetInfo>(
			reinterpret_cast<void*>(::GetProcAddress(::GetModuleHandleW(L"kernel32.dll"), "SetProcessInformation")));
		if (!SetInfo || !Proc.IsValid())
		{
			return false;
		}
		FThrottle State { 1, 1, 0 }; // versione 1, EXECUTION_SPEED controllato e spento
		return SetInfo(Proc.Get(), 4 /* ProcessPowerThrottling */, &State, sizeof(State)) != 0;
#else
		return false;
#endif
	}

	FString Quote(const FString& Path)
	{
		return FString::Printf(TEXT("\"%s\""), *FPaths::ConvertRelativePathToFull(Path).Replace(TEXT("/"), TEXT("\\")));
	}

	/**
	 * Cosa lanciare davvero: ffmpeg.exe così com'è; un .cmd o .bat (l'ffmpeg finto delle prove) con cmd, che altrimenti
	 * Windows non avvierebbe da solo.
	 */
	void Launch(const FString& Ffmpeg, const FString& Params, FString& OutExe, FString& OutParams)
	{
		const FString Extension = FPaths::GetExtension(Ffmpeg).ToLower();
		if (Extension == TEXT("cmd") || Extension == TEXT("bat"))
		{
			const FString Shell = FPlatformMisc::GetEnvironmentVariable(TEXT("COMSPEC"));
			OutExe = Shell.IsEmpty() ? TEXT("cmd.exe") : Shell;
			OutParams = FString::Printf(TEXT("/d /s /c \"%s %s\""), *Quote(Ffmpeg), *Params);
			return;
		}
		OutExe = Ffmpeg;
		OutParams = Params;
	}

	enum class EShortRun : uint8 { Done, TimedOut, Cancelled, NotStarted };

	/** Un ffmpeg breve: aspetta al massimo TimeoutSeconds e si ferma con CancelAll. */
	EShortRun RunShort(const FString& Ffmpeg, const FString& Params, double TimeoutSeconds, FString& OutLog, int32& OutCode)
	{
		OutLog.Reset();
		OutCode = -1;
		void* ErrRead = nullptr;
		void* ErrWrite = nullptr;
		if (!FPlatformProcess::CreatePipe(ErrRead, ErrWrite))
		{
			OutLog = TEXT("non riesco a preparare ffmpeg (pipe)");
			return EShortRun::NotStarted;
		}
		FString Exe;
		FString Line;
		Launch(Ffmpeg, Params, Exe, Line);
		FProcHandle Proc = FPlatformProcess::CreateProc(*Exe, *Line, false, true, true, nullptr, 0, nullptr, nullptr, nullptr, ErrWrite);
		if (!Proc.IsValid())
		{
			FPlatformProcess::ClosePipe(ErrRead, ErrWrite);
			OutLog = FString::Printf(TEXT("non riesco ad avviare ffmpeg (%s)"), *Ffmpeg);
			return EShortRun::NotStarted;
		}
		EcoQoSOff(Proc);
		const double Until = FPlatformTime::Seconds() + TimeoutSeconds;
		EShortRun Outcome = EShortRun::Done;
		while (FPlatformProcess::IsProcRunning(Proc))
		{
			OutLog = (OutLog + FPlatformProcess::ReadPipe(ErrRead)).Right(4000);
			if (bCancelAll.load() || FPlatformTime::Seconds() > Until)
			{
				Outcome = bCancelAll.load() ? EShortRun::Cancelled : EShortRun::TimedOut;
				FPlatformProcess::TerminateProc(Proc, true);
				break;
			}
			FPlatformProcess::Sleep(0.02f);
		}
		FPlatformProcess::WaitForProc(Proc);
		OutLog = (OutLog + FPlatformProcess::ReadPipe(ErrRead)).Right(4000);
		FPlatformProcess::GetProcReturnCode(Proc, &OutCode);
		FPlatformProcess::CloseProc(Proc);
		FPlatformProcess::ClosePipe(ErrRead, ErrWrite);
		return Outcome;
	}

	FString CancelledMessage()
	{
		return TEXT("conversione interrotta: il gioco si chiude");
	}

	bool ParseClock(const FString& Text, double& Out)
	{
		TArray<FString> Parts;
		Text.ParseIntoArray(Parts, TEXT(":"));
		if (Parts.Num() != 3 || !Parts[0].IsNumeric() || !Parts[1].IsNumeric())
		{
			return false;
		}
		Out = FCString::Atod(*Parts[0]) * 3600.0 + FCString::Atod(*Parts[1]) * 60.0 + FCString::Atod(*Parts[2]);
		return true;
	}

	bool ReadIndex(const FString& File, FVoxVideoResult& Out, const FString& CacheDir)
	{
		FString Text;
		TSharedPtr<FJsonObject> Json;
		if (!FFileHelper::LoadFileToString(Text, *File)
			|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Json) || !Json.IsValid())
		{
			return false;
		}
		FString Hash;
		double Size = 0;
		if (!Json->TryGetStringField(TEXT("hash"), Hash) || !Json->TryGetNumberField(TEXT("size"), Size))
		{
			return false;
		}
		const FString Mp4 = FPaths::Combine(CacheDir, Hash + TEXT(".mp4"));
		if (IFileManager::Get().FileSize(*Mp4) != static_cast<int64>(Size))
		{
			return false;
		}
		Out.File = Mp4;
		Out.Hash = Hash;
		Out.Size = static_cast<int64>(Size);
		Json->TryGetNumberField(TEXT("duration"), Out.Duration);
		return true;
	}

	FVoxVideoResult Fail(const FString& Error)
	{
		FVoxVideoResult Result;
		Result.Error = Error;
		return Result;
	}

	/** Gira ffmpeg e lo segue fino alla fine. Vuoto se è andata bene, altrimenti l'errore. */
	FString RunConversion(const FString& Ffmpeg, const FString& Params, double Duration, const FVoxVideoOptions& Options,
		const TFunction<void(float)>& Report, FVoxVideoJob* Job, std::atomic<bool>& bWantNow)
	{
		void* OutRead = nullptr;
		void* OutWrite = nullptr;
		void* ErrRead = nullptr;
		void* ErrWrite = nullptr;
		if (!FPlatformProcess::CreatePipe(OutRead, OutWrite) || !FPlatformProcess::CreatePipe(ErrRead, ErrWrite))
		{
			FPlatformProcess::ClosePipe(OutRead, OutWrite);
			return TEXT("non riesco a preparare ffmpeg (pipe)");
		}
		bool bBackground = Options.bBackground;
		FString Exe;
		FString Line;
		Launch(Ffmpeg, Params, Exe, Line);
		FProcHandle Proc = FPlatformProcess::CreateProc(*Exe, *Line, false, true, true, nullptr, bBackground ? -1 : 0,
			nullptr, OutWrite, nullptr, ErrWrite);
		if (!Proc.IsValid())
		{
			FPlatformProcess::ClosePipe(OutRead, OutWrite);
			FPlatformProcess::ClosePipe(ErrRead, ErrWrite);
			return FString::Printf(TEXT("non riesco ad avviare ffmpeg (%s)"), *Ffmpeg);
		}
		if (!bBackground)
		{
			UE_LOG(LogVoxShow, Log, TEXT("ffmpeg: %s"), EcoQoSOff(Proc)
				? TEXT("risparmio energetico di Windows tolto, tutti i core")
				: TEXT("risparmio energetico di Windows non tolto (va come prima)"));
		}
		FString OutBuffer;
		FString ErrText;
		double LastOut = FPlatformTime::Seconds();
		double LastTick = LastOut;
		bool bStalled = false;
		bool bCancelled = false;
		auto Drain = [&]()
		{
			const FString Out = FPlatformProcess::ReadPipe(OutRead);
			if (!Out.IsEmpty())
			{
				LastOut = FPlatformTime::Seconds();
				OutBuffer += Out;
				int32 Newline;
				while (OutBuffer.FindChar(TEXT('\n'), Newline))
				{
					const FString Line = OutBuffer.Left(Newline).TrimStartAndEnd();
					OutBuffer.RightChopInline(Newline + 1);
					double Time = 0;
					if (Line.StartsWith(TEXT("out_time=")) && Duration > 0 && ParseClock(Line.RightChop(9), Time))
					{
						Report(FMath::Clamp(static_cast<float>(Time / Duration), 0.f, 0.99f));
					}
				}
			}
			const FString Err = FPlatformProcess::ReadPipe(ErrRead);
			if (!Err.IsEmpty())
			{
				ErrText = (ErrText + Err).Right(2000);
			}
		};
		while (FPlatformProcess::IsProcRunning(Proc))
		{
			Drain();
			const double Now = FPlatformTime::Seconds();
			if (Now - LastTick > SleepGapSeconds)
			{
				LastOut = Now; // il PC era in sospensione: non è ffmpeg fermo
			}
			LastTick = Now;
			if (bCancelAll.load())
			{
				bCancelled = true;
				FPlatformProcess::TerminateProc(Proc, true);
				break;
			}
			if (Now - LastOut > Options.StallSeconds)
			{
				bStalled = true;
				FPlatformProcess::TerminateProc(Proc, true);
				break;
			}
			if (bBackground && bWantNow.load())
			{
				// La scena in preparazione serve adesso: priorità normale e tutti i core.
				bBackground = false;
				FPlatformProcess::SetProcPriority(Proc, 0);
				UE_LOG(LogVoxShow, Log, TEXT("ffmpeg: la conversione in sottofondo serve adesso%s"),
					EcoQoSOff(Proc) ? TEXT(": tutti i core") : TEXT(""));
			}
			FPlatformProcess::Sleep(0.1f);
		}
		FPlatformProcess::WaitForProc(Proc);
		Drain();
		int32 Code = -1;
		FPlatformProcess::GetProcReturnCode(Proc, &Code);
		FPlatformProcess::CloseProc(Proc);
		FPlatformProcess::ClosePipe(OutRead, OutWrite);
		FPlatformProcess::ClosePipe(ErrRead, ErrWrite);
		if (bCancelled)
		{
			return CancelledMessage();
		}
		if (bStalled)
		{
			return FString::Printf(TEXT("ffmpeg fermo da %.0f s: conversione interrotta"), Options.StallSeconds);
		}
		if (Code != 0)
		{
			TArray<FString> Lines;
			ErrText.ParseIntoArrayLines(Lines);
			return FString::Printf(TEXT("ffmpeg ha fallito (codice %d): %s"), Code, Lines.Num() ? *Lines.Last().TrimStartAndEnd() : TEXT(""));
		}
		return FString();
	}
}

void FVoxVideoJob::OnDone(TFunction<void(const FVoxVideoResult&)> Callback)
{
	{
		FScopeLock Lock(&Section);
		if (!bDone.load())
		{
			Callbacks.Add(MoveTemp(Callback));
			return;
		}
	}
	if (IsInGameThread())
	{
		Callback(Result);
	}
	else
	{
		AsyncTask(ENamedThreads::GameThread, [Self = AsShared(), Callback = MoveTemp(Callback)]() { Callback(Self->Result); });
	}
}

void FVoxVideoJob::Finish(FVoxVideoResult&& InResult)
{
	TArray<TFunction<void(const FVoxVideoResult&)>> ToCall;
	{
		FScopeLock Lock(&Section);
		Result = MoveTemp(InResult);
		bDone.store(true);
		ToCall = MoveTemp(Callbacks);
	}
	if (ToCall.Num() > 0)
	{
		AsyncTask(ENamedThreads::GameThread, [Self = AsShared(), ToCall = MoveTemp(ToCall)]()
		{
			for (const TFunction<void(const FVoxVideoResult&)>& Callback : ToCall)
			{
				Callback(Self->Result);
			}
		});
	}
}

FString FVoxVideo::FindFfmpeg(bool bRefresh)
{
	const FString Preferred = PreferredFfmpeg();
	if (!Preferred.IsEmpty())
	{
		return Preferred;
	}
	FScopeLock Lock(&FfmpegLock);
	if (bRefresh || !bFfmpegSearched || (!FfmpegFound.IsEmpty() && !IsFile(FfmpegFound)))
	{
		FfmpegFound = SearchFfmpeg();
		bFfmpegSearched = true;
	}
	return FfmpegFound;
}

bool FVoxVideo::SetPreferredFfmpeg(const FString& Path, FString& OutError)
{
	const FString Clean = Path.TrimStartAndEnd().TrimQuotes();
	if (!Clean.IsEmpty() && !IsFile(Clean))
	{
		OutError = FString::Printf(TEXT("non trovo %s"), *Clean);
		return false;
	}
	if (Clean.IsEmpty())
	{
		GConfig->RemoveKey(ConfigSection, TEXT("Ffmpeg"), GGameUserSettingsIni);
	}
	else
	{
		GConfig->SetString(ConfigSection, TEXT("Ffmpeg"), *FPaths::ConvertRelativePathToFull(Clean), GGameUserSettingsIni);
	}
	GConfig->Flush(false, GGameUserSettingsIni);
	FindFfmpeg(true);
	return true;
}

FString FVoxVideo::MissingFfmpegMessage()
{
	return TEXT("ffmpeg non trovato su questo PC: installalo (winget install ffmpeg) oppure scrivi in console "
		"Vox.Ffmpeg seguito dal percorso di ffmpeg.exe");
}

double FVoxVideo::ProbeDuration(const FString& Ffmpeg, const FString& File, FString* OutError, double TimeoutSeconds)
{
	int32 Code = 0;
	FString Err;
	// ffmpeg stesso (stderr «Duration: …»), per non dipendere da ffprobe; finisce con un errore perché manca l'uscita.
	// Con lo stesso limite di tempo della conversione: un ffmpeg che si pianta qui non deve bloccare il gioco.
	const EShortRun Outcome = RunShort(Ffmpeg, FString::Printf(TEXT("-hide_banner -i %s"), *Quote(File)), TimeoutSeconds, Err, Code);
	if (Outcome != EShortRun::Done)
	{
		if (OutError)
		{
			*OutError = Outcome == EShortRun::Cancelled ? CancelledMessage()
				: Outcome == EShortRun::TimedOut ? FString::Printf(TEXT("ffmpeg non dice la durata in %.0f s: conversione interrotta"), TimeoutSeconds)
				: Err;
		}
		return 0.0;
	}
	const int32 At = Err.Find(TEXT("Duration:"));
	if (At == INDEX_NONE)
	{
		return 0.0;
	}
	FString Clock = Err.Mid(At + 9).TrimStart();
	int32 Comma;
	if (Clock.FindChar(TEXT(','), Comma))
	{
		Clock.LeftInline(Comma);
	}
	double Seconds = 0;
	return ParseClock(Clock.TrimStartAndEnd(), Seconds) ? Seconds : 0.0;
}

FString FVoxVideo::HashFile(const FString& File)
{
	const FFileStatData Stat = IFileManager::Get().GetStatData(*File);
	if (!Stat.bIsValid || Stat.bIsDirectory)
	{
		return FString();
	}
	const FString Key = FString::Printf(TEXT("%s|%lld|%lld"), *FPaths::ConvertRelativePathToFull(File).ToLower(), Stat.FileSize,
		Stat.ModificationTime.GetTicks());
	{
		FScopeLock Lock(&HashLock);
		LoadHashes();
		if (const FString* Known = Hashes.Find(Key))
		{
			return *Known;
		}
	}
	TUniquePtr<FArchive> Reader(IFileManager::Get().CreateFileReader(*File, FILEREAD_Silent));
	if (!Reader)
	{
		return FString();
	}
	FBlake3 Hasher;
	TArray<uint8> Buffer;
	Buffer.SetNumUninitialized(1 << 20);
	int64 Left = Reader->TotalSize();
	while (Left > 0)
	{
		const int64 Chunk = FMath::Min<int64>(Left, Buffer.Num());
		Reader->Serialize(Buffer.GetData(), Chunk);
		if (Reader->IsError())
		{
			return FString();
		}
		Hasher.Update(Buffer.GetData(), Chunk);
		Left -= Chunk;
	}
	const FString Hash = Hex(Hasher.Finalize());
	FScopeLock Lock(&HashLock);
	Hashes.Add(Key, Hash);
	SaveHashes();
	return Hash;
}

FString FVoxVideo::DefaultCacheDir()
{
	return FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Cache"), TEXT("Video")));
}

FVoxVideoResult FVoxVideo::Convert(const FString& Source, const FVoxVideoOptions& Options, TFunction<void(float)> OnProgress,
	FVoxVideoJob* Job)
{
	const double Start = FPlatformTime::Seconds();
	std::atomic<bool> NoWish { false };
	std::atomic<bool>& bWantNow = Job ? Job->bWantNow : NoWish;
	auto Report = [&OnProgress, Job](float Value)
	{
		if (Job)
		{
			Job->Progress.store(Value);
		}
		if (OnProgress)
		{
			OnProgress(Value);
		}
	};
	if (!IsFile(Source))
	{
		return Fail(FString::Printf(TEXT("video del pack non trovato: %s"), *Source));
	}
	const FString CacheDir = Options.CacheDir.IsEmpty() ? DefaultCacheDir() : FPaths::ConvertRelativePathToFull(Options.CacheDir);
	IFileManager::Get().MakeDirectory(*CacheDir, true);

	// La cache vale per il contenuto del video, non per percorso e data: il gioco originale può riscrivere i pack.
	const FString SourceHash = HashFile(Source);
	if (SourceHash.IsEmpty())
	{
		return Fail(FString::Printf(TEXT("non riesco a leggere %s"), *Source));
	}
	const FString Recipe = FString::Printf(TEXT("voxshow3d|%s|%s|crf%s|1080|g48|a192|%s"), *SourceHash, Preset, Crf,
		Options.bKeepAudio ? TEXT("a") : TEXT("na"));
	const FTCHARToUTF8 RecipeUtf8(*Recipe);
	const FString Key = Hex(FBlake3::HashBuffer(RecipeUtf8.Get(), RecipeUtf8.Length())).Left(20);
	const FString IndexFile = FPaths::Combine(CacheDir, FString::Printf(TEXT("video_%s.json"), *Key));
	FVoxVideoResult Result;
	auto FromCache = [&]()
	{
		if (!ReadIndex(IndexFile, Result, CacheDir))
		{
			return false;
		}
		Result.bOk = true;
		Result.bFromCache = true;
		Result.Seconds = FPlatformTime::Seconds() - Start;
		Report(1.f);
		return true;
	};
	if (FromCache())
	{
		return Result;
	}
	// Lo stesso video, con la stessa ricetta, si converte una volta sola anche se lo chiedono due pack insieme: chi
	// aspetta qui rilegge l'indice e lo trova pronto.
	const TSharedPtr<FCriticalSection, ESPMode::ThreadSafe> Same = SameLockFor(IndexFile);
	FScopeLock SameLock(Same.Get());
	if (FromCache())
	{
		return Result;
	}
	if (bCancelAll.load())
	{
		return Fail(CancelledMessage());
	}

	const FString Ffmpeg = Options.Ffmpeg.IsEmpty() ? FindFfmpeg() : Options.Ffmpeg;
	if (!IsFile(Ffmpeg))
	{
		return Fail(MissingFfmpegMessage());
	}
	FString ProbeError;
	const double Duration = ProbeDuration(Ffmpeg, Source, &ProbeError, Options.StallSeconds);
	if (!ProbeError.IsEmpty())
	{
		return Fail(ProbeError);
	}
	// Il pezzo porta il numero del processo: host e ospite sullo stesso PC (le prove) non si pestano i piedi.
	const FString Part = FPaths::Combine(CacheDir, FString::Printf(TEXT("video_%s.%u.part.mp4"), *Key, FPlatformProcess::GetCurrentProcessId()));
	FString Params = FString::Printf(TEXT("-y -hide_banner -loglevel error -nostats -progress pipe:1 -i %s "
		"-vf \"scale=-2:'ceil(min(1080,ih)/2)*2':flags=lanczos\" -c:v libx264 -preset %s -crf %s -g 48 -pix_fmt yuv420p -movflags +faststart %s %s"),
		*Quote(Source), Preset, Crf, Options.bKeepAudio ? TEXT("-c:a aac -b:a 192k") : TEXT("-an"), *Quote(Part));
	UE_LOG(LogVoxShow, Log, TEXT("ffmpeg: converto %s (%d s, %s CRF %s%s%s)"), *FPaths::GetCleanFilename(FPaths::GetPath(Source)),
		static_cast<int32>(FMath::RoundToInt(Duration)), Preset, Crf, Options.bKeepAudio ? TEXT(", con l'audio") : TEXT(""),
		Options.bBackground ? TEXT(", in sottofondo") : TEXT(""));
	const double ConvertStart = FPlatformTime::Seconds();
	const FString Error = RunConversion(Ffmpeg, Params, Duration, Options, Report, Job, bWantNow);
	if (!Error.IsEmpty())
	{
		IFileManager::Get().Delete(*Part, false, true, true);
		return Fail(Error);
	}
	const double Took = FPlatformTime::Seconds() - ConvertStart;
	UE_LOG(LogVoxShow, Log, TEXT("ffmpeg: convertito in %.1f s (%s)"), Took,
		Duration > 0 ? *FString::Printf(TEXT("%.1fx il tempo reale"), Duration / FMath::Max(Took, 0.001)) : TEXT("durata ignota"));

	const FString Hash = HashFile(Part);
	const FString Final = FPaths::Combine(CacheDir, Hash + TEXT(".mp4"));
	if (Hash.IsEmpty() || !IFileManager::Get().Move(*Final, *Part, true, true))
	{
		IFileManager::Get().Delete(*Part, false, true, true);
		return Fail(FString::Printf(TEXT("non riesco a salvare il video convertito in %s"), *CacheDir));
	}
	Result.bOk = true;
	Result.File = Final;
	Result.Hash = Hash;
	Result.Size = IFileManager::Get().FileSize(*Final);
	Result.Duration = Duration;
	TSharedRef<FJsonObject> Index = MakeShared<FJsonObject>();
	Index->SetStringField(TEXT("hash"), Hash);
	Index->SetNumberField(TEXT("size"), static_cast<double>(Result.Size));
	Index->SetNumberField(TEXT("duration"), Duration);
	Index->SetStringField(TEXT("source"), FPaths::ConvertRelativePathToFull(Source));
	FString IndexText;
	FJsonSerializer::Serialize(Index, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&IndexText));
	FFileHelper::SaveStringToFile(IndexText, *IndexFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	Result.Seconds = FPlatformTime::Seconds() - Start;
	Report(1.f);
	return Result;
}

TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> FVoxVideo::ConvertAsync(const FString& Source, const FVoxVideoOptions& Options)
{
	const FString JobKey = FString::Printf(TEXT("%s|%d|%s"), *FPaths::ConvertRelativePathToFull(Source).ToLower(),
		Options.bKeepAudio ? 1 : 0, *Options.CacheDir);
	FScopeLock Lock(&JobsLock);
	if (const TWeakPtr<FVoxVideoJob, ESPMode::ThreadSafe>* Known = Jobs.Find(JobKey))
	{
		if (TSharedPtr<FVoxVideoJob, ESPMode::ThreadSafe> Job = Known->Pin(); Job.IsValid() && !Job->IsDone())
		{
			if (!Options.bBackground)
			{
				Job->bWantNow.store(true);
			}
			return Job.ToSharedRef();
		}
	}
	TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Job = MakeShared<FVoxVideoJob, ESPMode::ThreadSafe>();
	Jobs.Add(JobKey, Job);
	++Running;
	Async(EAsyncExecution::Thread, [Job, Source, Options]()
	{
		FVoxVideoResult Result = FVoxVideo::Convert(Source, Options, nullptr, &Job.Get());
		if (!Result.bOk)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("video: %s"), *Result.Error);
		}
		Job->Finish(MoveTemp(Result));
		--Running;
	});
	return Job;
}

TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> FVoxVideo::Ready(const FString& Mp4)
{
	TSharedRef<FVoxVideoJob, ESPMode::ThreadSafe> Job = MakeShared<FVoxVideoJob, ESPMode::ThreadSafe>();
	++Running;
	Async(EAsyncExecution::ThreadPool, [Job, Mp4]()
	{
		const double Start = FPlatformTime::Seconds();
		FVoxVideoResult Result;
		Result.File = Mp4;
		Result.bFromCache = true;
		Result.Size = IFileManager::Get().FileSize(*Mp4);
		if (Result.Size <= 0)
		{
			Result.Error = FString::Printf(TEXT("il video della scena non c'è più (%s)"), *Mp4);
		}
		else
		{
			Result.Hash = HashFile(Mp4);
			// La durata serve allo schermo; senza ffmpeg resta 0, come per una conversione che non l'ha detta.
			const FString Ffmpeg = FindFfmpeg();
			Result.Duration = Ffmpeg.IsEmpty() ? 0.0 : ProbeDuration(Ffmpeg, Mp4, nullptr, 30.0);
			Result.bOk = !Result.Hash.IsEmpty();
			if (!Result.bOk)
			{
				Result.Error = FString::Printf(TEXT("il video della scena non si legge (%s)"), *Mp4);
			}
		}
		Result.Seconds = FPlatformTime::Seconds() - Start;
		Job->Progress.store(1.f);
		Job->Finish(MoveTemp(Result));
		--Running;
	});
	return Job;
}

int32 FVoxVideo::CleanCache(const FString& InCacheDir)
{
	const FString CacheDir = InCacheDir.IsEmpty() ? DefaultCacheDir() : InCacheDir;
	TArray<FString> Parts;
	IFileManager::Get().FindFiles(Parts, *FPaths::Combine(CacheDir, TEXT("*.part.mp4")), true, false);
	int32 Removed = 0;
	const FDateTime Old = FDateTime::UtcNow() - FTimespan::FromHours(6);
	for (const FString& Name : Parts)
	{
		const FString File = FPaths::Combine(CacheDir, Name);
		if (IFileManager::Get().GetTimeStamp(*File) < Old && IFileManager::Get().Delete(*File, false, true, true))
		{
			++Removed;
		}
	}
	return Removed;
}

FString FVoxVideo::QuotePath(const FString& Path)
{
	return Quote(Path);
}

FString FVoxVideo::RunFfmpeg(const FString& Ffmpeg, const FString& Params, double TimeoutSeconds, FString* OutLog)
{
	FString Log;
	int32 Code = -1;
	const EShortRun Outcome = RunShort(Ffmpeg, Params, TimeoutSeconds, Log, Code);
	if (OutLog)
	{
		*OutLog = Log;
	}
	switch (Outcome)
	{
	case EShortRun::NotStarted:
		return Log;
	case EShortRun::Cancelled:
		return CancelledMessage();
	case EShortRun::TimedOut:
		return FString::Printf(TEXT("ffmpeg non ha finito in %.0f s"), TimeoutSeconds);
	default:
		break;
	}
	if (Code != 0)
	{
		TArray<FString> Lines;
		Log.ParseIntoArrayLines(Lines);
		return FString::Printf(TEXT("ffmpeg ha fallito (codice %d): %s"), Code, Lines.Num() ? *Lines.Last().TrimStartAndEnd() : TEXT(""));
	}
	return FString();
}

void FVoxVideo::CancelAll()
{
	bCancelAll.store(true);
	const double Until = FPlatformTime::Seconds() + 5.0;
	while (Running.load() > 0 && FPlatformTime::Seconds() < Until)
	{
		FPlatformProcess::Sleep(0.05f);
	}
	bCancelAll.store(false);
}
