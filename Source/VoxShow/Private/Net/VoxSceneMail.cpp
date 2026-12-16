#include "Net/VoxSceneMail.h"

#include "Async/Async.h"
#include "Engine/GameInstance.h"
#include "Engine/NetConnection.h"
#include "Engine/World.h"
#include "Game/VoxEvening.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Hash/Blake3.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Net/VoxFileLink.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxPackSubsystem.h"
#include "VoxShow.h"

// Tutte le righe del registro cominciano con «scena-rete:».

namespace VoxSceneMail
{
	/** Il video e il suono, con i nomi che hanno nella cartella della scena sull'ospite. */
	const TCHAR* const VideoName = TEXT("dub_video.mp4");
	const TCHAR* const SoundName = TEXT("dub_video.m4a");
	/** Un elenco più lungo non sta in un messaggio del motore (64 KB). */
	constexpr int32 MaxFiles = 400;
	constexpr int64 MaxFile = 1024ll * 1024 * 1024;
	constexpr double AskEvery = 3.0;
	/** Dopo un «non posso» dell'host si richiede di rado. */
	constexpr double AskAfterError = 30.0;
	/** Se non arriva niente per tanto, si rimanda la lista di quello che manca. */
	constexpr double WantAgain = 20.0;
	/** Un file che arriva sbagliato si richiede, ma non all'infinito. */
	constexpr int32 MaxRetries = 3;
	/** Quanto l'host si ricorda di un ospite uscito (i suoi invii riprendono se rientra). */
	constexpr double GuestKeep = 15.0 * 60.0;

	FString Mb(int64 Bytes)
	{
		return FString::Printf(TEXT("%.1f MB"), Bytes / (1024.0 * 1024.0));
	}

	FString Short(const FString& Print)
	{
		return Print.Left(8);
	}

	FString HashOf(TConstArrayView<uint8> Bytes)
	{
		return LexToString(FBlake3::HashBuffer(Bytes.GetData(), Bytes.Num())).ToLower();
	}

	bool IsHash(const FString& Hash)
	{
		if (Hash.Len() != 64)
		{
			return false;
		}
		for (const TCHAR C : Hash)
		{
			if (!FChar::IsHexDigit(C))
			{
				return false;
			}
		}
		return true;
	}

	/** Un file com'è nell'elenco dell'host: stessa misura, e la stessa impronta se non è vuoto. */
	bool SameFile(const FString& Path, int64 Size, const FString& Hash)
	{
		if (FMath::Max<int64>(0, IFileManager::Get().FileSize(*Path)) != Size)
		{
			return false;
		}
		return Size == 0 || FVoxVideo::HashFile(Path).ToLower() == Hash;
	}
}

bool UVoxSceneMail::SameAsHost(const FVoxSceneManifest& Manifest, const FVoxDubPack& Pack)
{
	using namespace VoxSceneMail;
	auto IsVideo = [](const FString& Lower)
	{
		return Lower == TEXT("dub_video.ogv") || Lower == VideoName || Lower == SoundName;
	};
	TSet<FString> Mine;
	for (const FString& Name : Pack.Files)
	{
		const FString Lower = Name.ToLower();
		if (!IsVideo(Lower))
		{
			Mine.Add(Lower);
		}
	}
	int32 Theirs = 0;
	for (const FVoxSceneFile& File : Manifest.Files)
	{
		if (IsVideo(File.Name.ToLower()))
		{
			continue;
		}
		++Theirs;
		if (!Mine.Contains(File.Name.ToLower()) || !SameFile(FPaths::Combine(Pack.Dir, File.Name), File.Size, File.Hash))
		{
			return false;
		}
	}
	if (Theirs != Mine.Num())
	{
		return false;
	}
	if (!Pack.bVideoReady)
	{
		// Un pack con il suo video di partenza: lo stesso dell'host (il suono del video viene da lì).
		return IsHash(Manifest.SourceHash) && SameFile(Pack.VideoPath, Manifest.SourceSize, Manifest.SourceHash);
	}
	// Una scena ricevuta: il video già convertito, e il suo suono, come quelli dell'host.
	const FVoxSceneFile* Video = Manifest.Find(VideoName);
	const FVoxSceneFile* Sound = Manifest.Find(SoundName);
	if (!Video || !SameFile(Pack.VideoPath, Video->Size, Video->Hash))
	{
		return false;
	}
	return Sound ? !Pack.VideoSoundPath.IsEmpty() && SameFile(Pack.VideoSoundPath, Sound->Size, Sound->Hash) : Pack.VideoSoundPath.IsEmpty();
}

namespace VoxSceneMail
{
	/** «<impronta>/<file>»: il nome di un invio della scena. */
	bool Split(const FString& Name, FString& OutPrint, FString& OutFile)
	{
		return Name.Split(TEXT("/"), &OutPrint, &OutFile) && !OutPrint.IsEmpty() && UVoxSceneMail::IsSafeName(OutFile);
	}

	/**
	 * Il suono del video a parte, per chi riceve la scena (il video che riceve è muto): AAC, nella cache dei suoni, con
	 * il nome dall'impronta del video di partenza. Vuoto senza errore se il video non ha audio.
	 */
	FString ExtractSound(const FString& Video, const FString& SourceHash, FString& OutError)
	{
		const FString Dir = FVoxAudio::DefaultCacheDir();
		const FString Out = FPaths::Combine(Dir, FString::Printf(TEXT("suono_%s.m4a"), *SourceHash.Left(40)));
		if (IFileManager::Get().FileSize(*Out) > 0)
		{
			return Out;
		}
		const FString Ffmpeg = FVoxVideo::FindFfmpeg();
		if (Ffmpeg.IsEmpty())
		{
			OutError = FVoxVideo::MissingFfmpegMessage();
			return FString();
		}
		IFileManager::Get().MakeDirectory(*Dir, true);
		const FString Part = FPaths::Combine(Dir, FString::Printf(TEXT("suono_%s.%s.part.m4a"), *SourceHash.Left(40),
			*FGuid::NewGuid().ToString(EGuidFormats::Digits).Left(8)));
		FString Log;
		const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, FString::Printf(
			TEXT("-y -hide_banner -nostdin -i %s -vn -sn -dn -map 0:a:0 -c:a aac -b:a 192k -ar 48000 -ac 2 %s"),
			*FVoxVideo::QuotePath(Video), *FVoxVideo::QuotePath(Part)), 600.0, &Log);
		if (!Error.IsEmpty())
		{
			IFileManager::Get().Delete(*Part, false, true, true);
			if (Error.Contains(TEXT("matches no streams")) || Log.Contains(TEXT("matches no streams")))
			{
				return FString();
			}
			OutError = FString::Printf(TEXT("il suono del video non si prepara: %s"), *Error);
			return FString();
		}
		if (!IFileManager::Get().Move(*Out, *Part, true, true, false, true))
		{
			IFileManager::Get().Delete(*Part, false, true, true);
			if (IFileManager::Get().FileSize(*Out) > 0)
			{
				return Out;
			}
			OutError = FString::Printf(TEXT("non riesco a scrivere %s"), *Out);
			return FString();
		}
		return Out;
	}
}

int32 FVoxSceneManifest::WireBytes() const
{
	auto Text = [](const FString& S)
	{
		// FArchive << FString: la misura, poi le lettere col terminatore; UTF-16 se una lettera non è ASCII.
		return 4 + (S.Len() + 1) * (FCString::IsPureAnsi(*S) ? 1 : 2);
	};
	int64 Bytes = 64 + Text(Print) + Text(Title) + Text(Error) + Text(SourceHash);
	for (const FVoxSceneFile& File : Files)
	{
		Bytes += 16 + Text(File.Name) + Text(File.Hash);
	}
	return static_cast<int32>(FMath::Min<int64>(Bytes, MAX_int32));
}

FString UVoxSceneMail::ManifestProblem(const FVoxSceneManifest& Manifest)
{
	if (Manifest.Files.Num() > VoxSceneMail::MaxFiles)
	{
		return FString::Printf(TEXT("la scena ha %d file, troppi da mandare (al massimo %d)"), Manifest.Files.Num(), VoxSceneMail::MaxFiles);
	}
	const int32 Bytes = Manifest.WireBytes();
	if (Bytes > FVoxSceneManifest::MaxWireBytes)
	{
		return FString::Printf(TEXT("l'elenco dei file della scena è troppo lungo da mandare (%d file, %d KB; al massimo %d KB)"),
			Manifest.Files.Num(), (Bytes + 1023) / 1024, FVoxSceneManifest::MaxWireBytes / 1024);
	}
	return FString();
}

UVoxSceneMail* UVoxSceneMail::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxSceneMail>() : nullptr;
}

bool UVoxSceneMail::IsSafeName(const FString& Name)
{
	if (Name.IsEmpty() || Name.Len() > 120 || Name == TEXT(".") || Name == TEXT("..") || Name.EndsWith(TEXT(".")) || Name.EndsWith(TEXT(" ")))
	{
		return false;
	}
	for (const TCHAR C : Name)
	{
		if (C < 32 || C == TEXT('/') || C == TEXT('\\') || C == TEXT(':') || C == TEXT('*') || C == TEXT('?') || C == TEXT('"')
			|| C == TEXT('<') || C == TEXT('>') || C == TEXT('|'))
		{
			return false;
		}
	}
	return true;
}

void UVoxSceneMail::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	// I file di una scena: anche di pochi byte (un testo) e grandi quanto un video.
	Inbox.MinBytes = 1;
	Inbox.MaxBytes = VoxSceneMail::MaxFile;
	Inbox.Refusal = [this](const FString&, const FString& Name)
	{
		FString Print;
		FString File;
		if (VoxSceneMail::Split(Name, Print, File) && !Reel.Print.IsEmpty() && Print == Reel.Print)
		{
			// Una take del rullo (compito 021).
			return Reel.State == EVoxSceneFetch::Receiving && Reel.Missing.Contains(File) && !Reel.Saving.Contains(File)
				? FString() : FString(TEXT("non serve più"));
		}
		const bool bOpen = Fetch.State == EVoxSceneFetch::Asking || Fetch.State == EVoxSceneFetch::Checking
			|| Fetch.State == EVoxSceneFetch::Receiving;
		if (!VoxSceneMail::Split(Name, Print, File) || !bOpen || Print != Fetch.Print || !Fetch.Missing.Contains(File)
			|| Fetch.Saving.Contains(File))
		{
			return FString(TEXT("non serve più"));
		}
		return FString();
	};
	Inbox.Accept = [this](const FString&, const FString& Name, TArray<uint8>&& Bytes, const FString&)
	{
		return KeepPiece(Name, MoveTemp(Bytes));
	};
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UVoxSceneMail::Tick));
}

void UVoxSceneMail::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	if (UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>())
	{
		Packs->OnPacksChanged.Remove(PacksChanged);
	}
	CancelGuests();
	Guests.Empty();
	Share.Reset();
	ReelShare.Reset();
	OpenFiles.Empty();
	++FetchSerial;
	++Reel.Serial;
	Super::Deinitialize();
}

bool UVoxSceneMail::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	PumpHost(Now);

	// L'ospite: si chiede l'elenco finché non arriva; mentre arrivano i file, se tutto tace si rimanda cosa manca.
	AVoxFileLink* Via = Link.Get();
	const bool bRemote = Via && Via->GetNetMode() == NM_Client && Via->GetNetConnection();
	if (bRemote && Fetch.State == EVoxSceneFetch::Asking && Now >= Fetch.LastAsk + VoxSceneMail::AskEvery)
	{
		Fetch.LastAsk = Now;
		Via->ServerSceneAsk(Fetch.Print);
	}
	if (bRemote && Fetch.State == EVoxSceneFetch::Receiving && Fetch.Missing.Num() > Fetch.Saving.Num()
		&& Now - FMath::Max(Fetch.LastPiece, Fetch.LastWant) > VoxSceneMail::WantAgain)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: dall'host non arriva niente da %.0f s, gli ridico cosa manca"), VoxSceneMail::WantAgain);
		SendWant();
	}
	if (bRemote && Reel.State == EVoxSceneFetch::Receiving && Reel.Missing.Num() > Reel.Saving.Num()
		&& Now - FMath::Max(Reel.LastPiece, Reel.LastWant) > VoxSceneMail::WantAgain)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: del rullo non arriva niente da %.0f s, ridico all'host quali take mancano"), VoxSceneMail::WantAgain);
		SendReelWant();
	}
	return true;
}

// ---------------------------------------------------------------- l'host

void UVoxSceneMail::CancelGuests()
{
	for (TPair<FString, FGuest>& Pair : Guests)
	{
		for (const TSharedRef<FVoxPieceSender>& Sender : Pair.Value.Queue)
		{
			Sender->Cancel();
		}
		Pair.Value.Queue.Empty();
		Pair.Value.Jobs.Empty();
	}
}

void UVoxSceneMail::CancelPrint(const FString& Print)
{
	if (Print.IsEmpty())
	{
		return;
	}
	for (TPair<FString, FGuest>& Pair : Guests)
	{
		FGuest& Guest = Pair.Value;
		for (int32 Index = Guest.Queue.Num() - 1; Index >= 0; --Index)
		{
			FString SenderPrint;
			FString File;
			VoxSceneMail::Split(Guest.Queue[Index]->GetName(), SenderPrint, File);
			if (SenderPrint == Print)
			{
				Guest.Queue[Index]->Cancel();
				Guest.Queue.RemoveAt(Index);
			}
		}
		Guest.Jobs.Remove(Print);
	}
	for (auto It = OpenFiles.CreateIterator(); It; ++It)
	{
		if (It.Key().StartsWith(Print + TEXT("/")))
		{
			It.RemoveCurrent();
		}
	}
}

void UVoxSceneMail::NewEvening()
{
	if (Share.IsValid() || Guests.Num() > 0)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: serata nuova, l'host dimentica la scena preparata e gli invii"));
	}
	CancelGuests();
	Guests.Empty();
	Share.Reset();
	ReelShare.Reset();
	OpenFiles.Empty();
}

const FVoxSceneManifest* UVoxSceneMail::GetHostManifest() const
{
	return Share.IsValid() ? &Share->Manifest : nullptr;
}

const FVoxLine* UVoxSceneMail::FindGuestLine(const FString& PlayerKey) const
{
	const FGuest* Guest = Guests.Find(PlayerKey);
	return Guest ? &Guest->Line : nullptr;
}

void UVoxSceneMail::HostScene(const FVoxDubPack* Pack)
{
	const FString Print = Pack ? FVoxEveningScene::FromPack(*Pack).Print : FString();
	if (Share.IsValid() && Share->Print == Print)
	{
		return;
	}
	if (Share.IsValid())
	{
		CancelPrint(Share->Print);
	}
	Share.Reset();
	if (!Pack || Print.IsEmpty())
	{
		return;
	}
	const TSharedRef<FShare> New = MakeShared<FShare>();
	New->Print = Print;
	New->Pack = *Pack;
	New->Manifest.Print = Print;
	New->Manifest.Title = Pack->Title;
	New->T0 = FPlatformTime::Seconds();
	Share = New;
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: preparo «%s» (%s) per chi non ce l'ha"), *Pack->Title, *VoxSceneMail::Short(Print));

	// Il video: lo stesso MP4 muto della scena dell'host (stesso lavoro, se la scena lo sta già convertendo).
	if (!Pack->bVideoReady)
	{
		UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>();
		if (Packs)
		{
			New->Video = Packs->PrepareVideo(*Pack).ToSharedPtr();
			TWeakObjectPtr<UVoxSceneMail> Weak(this);
			New->Video->OnDone([Weak, New](const FVoxVideoResult& Result)
			{
				UVoxSceneMail* Self = Weak.Get();
				if (!Self || Self->Share != New)
				{
					return;
				}
				New->bVideoDone = true;
				if (Result.bOk)
				{
					FVoxSceneFile& File = New->Manifest.Files.AddDefaulted_GetRef();
					File.Name = VoxSceneMail::VideoName;
					File.Size = Result.Size;
					File.Hash = Result.Hash.ToLower();
					New->Paths.Add(File.Name, Result.File);
				}
				else
				{
					New->VideoError = Result.Error;
				}
				Self->TryReady(New);
			});
		}
		else
		{
			New->bVideoDone = true;
			New->VideoError = TEXT("i pack non sono pronti");
		}
	}
	else
	{
		New->bVideoDone = true;
	}

	// L'elenco, le impronte e il suono del video: in un altro thread (leggono i file).
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const FVoxDubPack Copy = *Pack;
	Async(EAsyncExecution::ThreadPool, [Weak, New, Copy]()
	{
		TArray<FVoxSceneFile> Files;
		TMap<FString, FString> Paths;
		FString Error;
		FString SourceHash;
		int64 SourceSize = 0;
		// Solo i file che il pack usa (FVoxDubPack::Files): appunti, copie e tutto il resto della cartella restano a casa.
		TArray<FString> Names = Copy.Files;
		Names.Sort();
		auto Add = [&Files, &Paths](const FString& Name, const FString& Path)
		{
			FVoxSceneFile& File = Files.AddDefaulted_GetRef();
			File.Name = Name;
			File.Size = FMath::Max<int64>(0, IFileManager::Get().FileSize(*Path));
			File.Hash = File.Size > 0 ? FVoxVideo::HashFile(Path).ToLower() : FString();
			Paths.Add(Name, Path);
			return File.Size == 0 || !File.Hash.IsEmpty();
		};
		for (const FString& Name : Names)
		{
			const FString Lower = Name.ToLower();
			// Il video si manda già convertito.
			if (Lower == TEXT("dub_video.ogv") || Lower == VoxSceneMail::VideoName || Lower == VoxSceneMail::SoundName)
			{
				continue;
			}
			// Un file che serve con un nome che non passa: l'ospite non rileggerebbe lo stesso pack.
			if (!IsSafeName(Name))
			{
				Error = FString::Printf(TEXT("il file «%s» ha un nome che non si può mandare"), *Name.Left(40));
				break;
			}
			if (!Add(Name, FPaths::Combine(Copy.Dir, Name)))
			{
				Error = FString::Printf(TEXT("non riesco a leggere %s"), *Name);
				break;
			}
		}
		if (Error.IsEmpty() && Copy.bVideoReady)
		{
			// L'host ha ricevuto questa scena da un altro: la manda com'è.
			if (!Add(VoxSceneMail::VideoName, Copy.VideoPath))
			{
				Error = TEXT("non riesco a leggere il video");
			}
			if (!Copy.VideoSoundPath.IsEmpty() && !Add(VoxSceneMail::SoundName, Copy.VideoSoundPath))
			{
				Error = TEXT("non riesco a leggere il suono del video");
			}
		}
		else if (Error.IsEmpty())
		{
			SourceHash = FVoxVideo::HashFile(Copy.VideoPath).ToLower();
			SourceSize = IFileManager::Get().FileSize(*Copy.VideoPath);
			if (Copy.BackingPath.IsEmpty() && !SourceHash.IsEmpty())
			{
				const FString Sound = VoxSceneMail::ExtractSound(Copy.VideoPath, SourceHash, Error);
				if (!Sound.IsEmpty() && !Add(VoxSceneMail::SoundName, Sound))
				{
					Error = TEXT("non riesco a leggere il suono del video");
				}
			}
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, New, Files = MoveTemp(Files), Paths = MoveTemp(Paths), Error, SourceHash, SourceSize]() mutable
		{
			UVoxSceneMail* Self = Weak.Get();
			if (!Self || Self->Share != New)
			{
				return;
			}
			New->Manifest.Files.Insert(MoveTemp(Files), 0);
			New->Paths.Append(MoveTemp(Paths));
			New->Manifest.SourceHash = SourceHash;
			New->Manifest.SourceSize = SourceSize;
			New->ListError = Error;
			New->bListed = true;
			Self->TryReady(New);
		});
	});
}

void UVoxSceneMail::TryReady(const TSharedRef<FShare>& Ready)
{
	if (!Ready->bListed || !Ready->bVideoDone)
	{
		return;
	}
	FVoxSceneManifest& Manifest = Ready->Manifest;
	FString Error = !Ready->ListError.IsEmpty() ? Ready->ListError : Ready->VideoError;
	if (Error.IsEmpty() && !Manifest.Find(VoxSceneMail::VideoName))
	{
		Error = TEXT("il video non c'è");
	}
	if (Error.IsEmpty())
	{
		Error = ManifestProblem(Manifest);
	}
	int64 Total = 0;
	for (const FVoxSceneFile& File : Manifest.Files)
	{
		Total += File.Size;
	}
	if (Error.IsEmpty())
	{
		Manifest.bReady = true;
		Manifest.Progress = 1.f;
		const FVoxSceneFile* Video = Manifest.Find(VoxSceneMail::VideoName);
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: «%s» pronta per gli ospiti in %.1f s: %d file, %s (il video %s%s)"), *Manifest.Title,
			FPlatformTime::Seconds() - Ready->T0, Manifest.Files.Num(), *VoxSceneMail::Mb(Total), *VoxSceneMail::Mb(Video ? Video->Size : 0),
			Manifest.Find(VoxSceneMail::SoundName) ? TEXT(", il suono a parte") : TEXT(""));
	}
	else
	{
		// All'ospite arriva solo il perché: l'elenco potrebbe non stare nel messaggio.
		Manifest.Error = Error;
		Manifest.Files.Reset();
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: non riesco a preparare «%s» per gli ospiti: %s"), *Manifest.Title, *Error);
	}
	for (const TWeakObjectPtr<AVoxFileLink>& Via : Ready->Waiting)
	{
		SendManifest(Via.Get());
	}
	Ready->Waiting.Empty();
}

void UVoxSceneMail::SendManifest(AVoxFileLink* Via) const
{
	if (!Via)
	{
		return;
	}
	if (!Share.IsValid())
	{
		FVoxSceneManifest None;
		None.Error = TEXT("l'host non ha una scena");
		Via->ClientSceneManifest(None);
		return;
	}
	if (Share->Manifest.bReady || !Share->Manifest.Error.IsEmpty())
	{
		Via->ClientSceneManifest(Share->Manifest);
		return;
	}
	// Ancora in preparazione: solo a che punto è.
	FVoxSceneManifest Wait;
	Wait.Print = Share->Print;
	Wait.Title = Share->Manifest.Title;
	Wait.Progress = Share->Video.IsValid() ? Share->Video->GetProgress() : 0.f;
	Via->ClientSceneManifest(Wait);
}

UVoxSceneMail::FGuest* UVoxSceneMail::GuestOf(AVoxFileLink* Via, bool bCreate)
{
	const APlayerController* Owner = Via ? Cast<APlayerController>(Via->GetOwner()) : nullptr;
	const APlayerState* Player = Owner ? Owner->PlayerState.Get() : nullptr;
	const FString Key = UVoxTakeMail::PlayerKey(Player);
	if (Key.IsEmpty())
	{
		return nullptr;
	}
	FGuest* Guest = Guests.Find(Key);
	if (!Guest && !bCreate)
	{
		return nullptr;
	}
	if (!Guest)
	{
		Guest = &Guests.Add(Key);
	}
	Guest->Name = Player->GetPlayerName();
	Guest->LastSeen = FPlatformTime::Seconds();
	if (Guest->Via.Get() != Via)
	{
		// Una connessione nuova: la velocità e il ritardo di base si imparano di nuovo, e gli invii a metà aspettano che
		// l'ospite dica cosa gli manca ancora (HostWant).
		Guest->Via = Via;
		Guest->Line = FVoxLine();
		Guest->bHold = true;
	}
	return Guest;
}

void UVoxSceneMail::HostAsk(AVoxFileLink* Via, const FString& Print)
{
	FGuest* Guest = GuestOf(Via, true);
	if (!Guest)
	{
		return;
	}
	if (!Guest->bAsked || !Share.IsValid() || Share->Print != Print)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: %s chiede la scena %s"), *Guest->Name, *VoxSceneMail::Short(Print));
		Guest->bAsked = true;
	}
	if (!Share.IsValid() || Share->Print != Print)
	{
		FVoxSceneManifest Other;
		Other.Print = Print;
		Other.Error = TEXT("l'host non ha questa scena");
		Via->ClientSceneManifest(Other);
		return;
	}
	if (!Share->Manifest.bReady && Share->Manifest.Error.IsEmpty())
	{
		Share->Waiting.AddUnique(Via);
	}
	SendManifest(Via);
}

UVoxSceneMail::FShare* UVoxSceneMail::FindShare(const FString& Print) const
{
	for (const TSharedPtr<FShare>& Each : { Share, ReelShare })
	{
		if (Each.IsValid() && Each->Print == Print && Each->Manifest.bReady)
		{
			return Each.Get();
		}
	}
	return nullptr;
}

TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> UVoxSceneMail::OpenBytes(const FShare& From, const FString& Name)
{
	const FString Key = From.Print + TEXT("/") + Name;
	if (const TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe>* Known = OpenFiles.Find(Key))
	{
		return *Known;
	}
	const FString* Path = From.Paths.Find(Name);
	TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> Bytes = Path ? FVoxPieceBytes::Open(*Path) : nullptr;
	if (Bytes.IsValid())
	{
		OpenFiles.Add(Key, Bytes);
	}
	return Bytes;
}

void UVoxSceneMail::HostReel(const FString& Print, const TArray<FString>& TakeHashes)
{
	if (ReelShare.IsValid() && ReelShare->Print == Print)
	{
		return;
	}
	if (ReelShare.IsValid())
	{
		CancelPrint(ReelShare->Print);
	}
	ReelShare.Reset();
	if (Print.IsEmpty())
	{
		return;
	}
	// Le take sono già sull'host, con il nome della loro impronta: niente da preparare, basta sapere quanto pesano.
	const TSharedRef<FShare> New = MakeShared<FShare>();
	New->Print = Print;
	New->Manifest.Print = Print;
	New->Manifest.Title = TEXT("rullo");
	New->T0 = FPlatformTime::Seconds();
	int64 Total = 0;
	for (const FString& Hash : TakeHashes)
	{
		const FString Name = Hash + TEXT(".wav");
		const FString Path = UVoxTakeMail::TakeFile(Hash);
		const int64 Size = IFileManager::Get().FileSize(*Path);
		if (!IsSafeName(Name) || Size <= 0)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: la take %s del rullo non è su questo PC"), *Hash.Left(12));
			continue;
		}
		FVoxSceneFile& File = New->Manifest.Files.AddDefaulted_GetRef();
		File.Name = Name;
		File.Size = Size;
		New->Paths.Add(Name, Path);
		Total += Size;
	}
	New->bListed = true;
	New->bVideoDone = true;
	New->Manifest.bReady = true;
	New->Manifest.Progress = 1.f;
	ReelShare = New;
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: il rullo %s è pronto per gli altri PC: %d take, %s"), *VoxSceneMail::Short(Print),
		New->Manifest.Files.Num(), *VoxSceneMail::Mb(Total));
}

void UVoxSceneMail::HostWant(AVoxFileLink* Via, const FString& Print, const TArray<FString>& Names)
{
	FGuest* Guest = GuestOf(Via, true);
	if (!Guest)
	{
		return;
	}
	FShare* From = FindShare(Print);
	if (!From)
	{
		// L'host non ha più quella scena (o non è pronta): l'ospite lo sa dall'elenco e richiede. Un rullo che l'host non
		// ha più non serve dirlo: il rullo nuovo arriva a tutti con la serata.
		HostAsk(Via, Print);
		return;
	}
	const bool bReel = From == ReelShare.Get();
	const double Now = FPlatformTime::Seconds();
	TSet<FString> Wanted;
	for (const FString& Name : Names)
	{
		if (From->Manifest.Find(Name))
		{
			Wanted.Add(Name);
		}
	}
	// Gli invii di questa scena (o di questo rullo) che vanno ancora restano e riprendono da dove erano; gli altri non
	// servono più. Quelli di altro (la scena mentre arriva il rullo) non si toccano.
	TSet<FString> Going;
	for (int32 Index = Guest->Queue.Num() - 1; Index >= 0; --Index)
	{
		const TSharedRef<FVoxPieceSender>& Sender = Guest->Queue[Index];
		FString SenderPrint;
		FString File;
		VoxSceneMail::Split(Sender->GetName(), SenderPrint, File);
		const bool bThis = SenderPrint == Print;
		if (!bThis && (SenderPrint == (Share.IsValid() ? Share->Print : FString()) || SenderPrint == (ReelShare.IsValid() ? ReelShare->Print : FString())))
		{
			continue;
		}
		if (Sender->IsSending() && bThis && Wanted.Contains(File))
		{
			Going.Add(File);
			continue;
		}
		Sender->Cancel();
		Guest->Queue.RemoveAt(Index);
	}
	int64 Bytes = 0;
	for (const FVoxSceneFile& File : From->Manifest.Files)
	{
		if (!Wanted.Contains(File.Name))
		{
			continue;
		}
		Bytes += File.Size;
		if (Going.Contains(File.Name))
		{
			continue;
		}
		const TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> Data = OpenBytes(*From, File.Name);
		if (!Data.IsValid() || Data->View().Num() != File.Size)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: non riesco ad aprire %s per %s"), *File.Name, *Guest->Name);
			continue;
		}
		// Un video grande su una linea lenta ci mette anche delle ore: il limite è largo, e chi esce per davvero lo
		// toglie PumpHost dopo GuestKeep.
		FVoxPieceSenderTune Tune;
		Tune.Deadline = 240.0 + File.Size / 4096.0;
		Guest->Queue.Add(MakeShared<FVoxPieceSender>(FGuid::NewGuid().ToString(EGuidFormats::Digits), Print + TEXT("/") + File.Name,
			Data.ToSharedRef(), Now, Tune));
	}
	FJob& Job = Guest->Jobs.FindOrAdd(Print);
	if (Going.Num() == 0)
	{
		Job.T0 = Now;
	}
	Guest->bHold = false;
	Job.bReel = bReel;
	Job.DoneFiles = 0;
	Job.FailedFiles = 0;
	Job.Files = Wanted.Num();
	Job.Bytes = Bytes;
	Job.bReported = Wanted.Num() == 0;
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: a %s mancano %d %s, %s%s"), *Guest->Name, Wanted.Num(),
		bReel ? TEXT("take del rullo") : TEXT("file della scena"), *VoxSceneMail::Mb(Bytes),
		Going.Num() > 0 ? *FString::Printf(TEXT(" (%d riprendono)"), Going.Num()) : TEXT(""));
}

void UVoxSceneMail::HostReply(AVoxFileLink* Via, const FString& Upload, int32 Seq, const FVoxPieceReply& Reply)
{
	FGuest* Guest = GuestOf(Via, false);
	if (!Guest)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	for (const TSharedRef<FVoxPieceSender>& Sender : Guest->Queue)
	{
		if (Sender->GetUpload() == Upload)
		{
			Guest->Line.Rate.OnDelay(Sender->OnReply(Seq, Reply, Now), Now);
			return;
		}
	}
}

void UVoxSceneMail::PumpHost(double Now)
{
	for (auto It = Guests.CreateIterator(); It; ++It)
	{
		FGuest& Guest = It.Value();
		AVoxFileLink* Via = Guest.Via.Get();
		UNetConnection* Connection = Via ? Via->GetNetConnection() : nullptr;
		// Sull'host la via di un ospite ha la sua connessione; senza, è uscito (o sta rientrando).
		const bool bUp = Connection && Via->GetNetMode() != NM_Client && !Guest.bHold;
		if (!bUp && Now - Guest.LastSeen > VoxSceneMail::GuestKeep)
		{
			// Uscito e non più tornato: quello che gli si mandava non serve più.
			if (Guest.Queue.Num() > 0)
			{
				UE_LOG(LogVoxShow, Display, TEXT("scena-rete: %s non è tornato da %.0f minuti, smetto di mandargli la scena"), *Guest.Name,
					VoxSceneMail::GuestKeep / 60.0);
			}
			for (const TSharedRef<FVoxPieceSender>& Sender : Guest.Queue)
			{
				Sender->Cancel();
			}
			It.RemoveCurrent();
			continue;
		}
		if (bUp)
		{
			Guest.LastSeen = Now;
			Guest.Line.Refill(*Connection, Now);
		}
		int32 Active = 0;
		for (const TSharedRef<FVoxPieceSender>& Sender : Guest.Queue)
		{
			Active += Sender->IsSending() && Active < FVoxPieceInbox::OpenPerPlayer ? 1 : 0;
		}
		// Tutti insieme non più della finestra della linea: i pacchetti affidabili di un canale sono contati.
		const int64 Window = FMath::Max<int64>(FVoxLine::PieceMax, Guest.Line.Window() / FMath::Max(1, Active));
		int32 Seen = 0;
		for (const TSharedRef<FVoxPieceSender>& Sender : Guest.Queue)
		{
			if (!Sender->IsSending())
			{
				continue;
			}
			if (Seen++ >= FVoxPieceInbox::OpenPerPlayer)
			{
				break;
			}
			Sender->SetLink(bUp, Now);
			Sender->SetWindow(Window);
			while (bUp && Sender->IsSending())
			{
				const int32 MaxBytes = Sender->HasBytesToSend(Now) ? Guest.Line.Room(*Connection, Sender->GetSize() - Sender->GetSentUpTo()) : 0;
				FVoxPieceSender::FOut Piece;
				if (!Sender->Next(Now, MaxBytes, Piece))
				{
					break;
				}
				const TArray<uint8> Data(Sender->Slice(Piece));
				Guest.Line.Spend(Piece.Bytes);
				Via->ClientScenePiece(Sender->GetUpload(), Sender->GetName(), Sender->GetSize(), Piece.Seq, Piece.Offset, Data);
			}
			Sender->Update(Now);
		}
		// I file finiti escono dalla coda.
		TSet<FString> Pending;
		for (int32 Index = Guest.Queue.Num() - 1; Index >= 0; --Index)
		{
			const TSharedRef<FVoxPieceSender>& Sender = Guest.Queue[Index];
			FString SenderPrint;
			FString File;
			VoxSceneMail::Split(Sender->GetName(), SenderPrint, File);
			if (Sender->IsSending())
			{
				Pending.Add(SenderPrint);
				continue;
			}
			FJob* Job = Guest.Jobs.Find(SenderPrint);
			if (Sender->GetState() == EVoxSendState::Done)
			{
				if (Job)
				{
					++Job->DoneFiles;
				}
			}
			else if (Sender->GetState() != EVoxSendState::Cancelled)
			{
				if (Job)
				{
					++Job->FailedFiles;
				}
				UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: %s a %s non è arrivato: %s"), *Sender->GetName(), *Guest.Name, *Sender->GetError());
			}
			Guest.Queue.RemoveAt(Index);
		}
		for (TPair<FString, FJob>& Pair : Guest.Jobs)
		{
			FJob& Job = Pair.Value;
			if (Job.bReported || Pending.Contains(Pair.Key))
			{
				continue;
			}
			Job.bReported = true;
			const double Seconds = FMath::Max(0.001, Now - Job.T0);
			const FVoxLineRate& Rate = Guest.Line.Rate;
			const TCHAR* What = Job.bReel
				? (Job.FailedFiles == 0 ? TEXT("sono arrivate tutte le take del rullo") : TEXT("le take del rullo non sono arrivate tutte"))
				: (Job.FailedFiles == 0 ? TEXT("è arrivata tutta la scena") : TEXT("la scena non è arrivata tutta"));
			UE_LOG(LogVoxShow, Display, TEXT("scena-rete: a %s %s: %d file su %d, %s in %.1f s (%.0f KB/s); linea: velocità %.0f KB/s, ritardo di base %.0f ms, coda %.0f ms, %d rallentamenti"),
				*Guest.Name, What, Job.DoneFiles, Job.Files, *VoxSceneMail::Mb(Job.Bytes), Seconds, Job.Bytes / 1024.0 / Seconds, Rate.Get() / 1024.0,
				Rate.GetBase() * 1000.0, Rate.GetQueue() * 1000.0, Rate.GetDowns());
		}
	}
}

// ---------------------------------------------------------------- l'ospite

void UVoxSceneMail::Note(const FString& Text, double Every)
{
	const double Now = FPlatformTime::Seconds();
	if (Text != Fetch.LastNoteText || Now - Fetch.LastNote >= Every)
	{
		Fetch.LastNote = Now;
		Fetch.LastNoteText = Text;
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: %s"), *Text);
	}
}

float UVoxSceneMail::GetFetchProgress() const
{
	switch (Fetch.State)
	{
	case EVoxSceneFetch::None:
	case EVoxSceneFetch::Failed:
		return -1.f;
	case EVoxSceneFetch::Finishing:
	case EVoxSceneFetch::Done:
		return 1.f;
	default:
		return Fetch.BytesWanted > 0 ? static_cast<float>(FMath::Min<int64>(Fetch.BytesIn, Fetch.BytesWanted)) / Fetch.BytesWanted : 0.f;
	}
}

void UVoxSceneMail::LinkUp(AVoxFileLink* InLink)
{
	Link = InLink;
	if (Fetch.State == EVoxSceneFetch::Asking)
	{
		Fetch.LastAsk = 0.0;
	}
	else if (Fetch.State == EVoxSceneFetch::Receiving && InLink && InLink->GetNetMode() == NM_Client)
	{
		// Si è rientrati: l'host riprende i file a metà da dove erano.
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: di nuovo collegato, la scena riprende (%d file mancano)"), Fetch.Missing.Num() - Fetch.Saving.Num());
		SendWant();
	}
	if (Reel.State == EVoxSceneFetch::Receiving && InLink && InLink->GetNetMode() == NM_Client)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: di nuovo collegato, il rullo riprende (%d take mancano)"), Reel.Missing.Num() - Reel.Saving.Num());
		SendReelWant();
	}
}

void UVoxSceneMail::LinkDown(AVoxFileLink* InLink)
{
	if (Link.Get() == InLink || !Link.IsValid())
	{
		Link = nullptr;
	}
}

void UVoxSceneMail::Want(const FString& Print, const FString& Title)
{
	if (Print.IsEmpty())
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	if (Fetch.Print == Print && Fetch.State == EVoxSceneFetch::Done)
	{
		// Arrivata e riletta, ma la serata non la trova: i file ci sono, il pack non si legge.
		FailFetch(TEXT("la scena arrivata non si legge nei pack"));
		return;
	}
	if (Fetch.Print == Print && Fetch.State != EVoxSceneFetch::None)
	{
		// Dopo un errore si riprova, ma non di continuo.
		if (Fetch.State != EVoxSceneFetch::Failed || Now - Fetch.T0 < VoxSceneMail::AskAfterError)
		{
			return;
		}
	}
	StartFetch(Print, Title);
}

void UVoxSceneMail::NotNeeded(const FString& Print)
{
	if (Fetch.Print != Print || Fetch.State == EVoxSceneFetch::None || Fetch.State == EVoxSceneFetch::Done
		|| Fetch.State == EVoxSceneFetch::Finishing)
	{
		return;
	}
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: «%s» non serve più"), *Fetch.Title);
	Fetch.Missing.Reset();
	SendWant();
	++FetchSerial;
	Fetch = FFetch();
}

void UVoxSceneMail::StartFetch(const FString& Print, const FString& Title)
{
	if (Fetch.State == EVoxSceneFetch::Receiving && Fetch.Print != Print)
	{
		// Un'altra scena: l'host smette di mandare questa. Quello che è arrivato resta e servirà se torna.
		Fetch.Missing.Reset();
		SendWant();
	}
	Fetch = FFetch();
	Fetch.Serial = ++FetchSerial;
	Fetch.State = EVoxSceneFetch::Asking;
	Fetch.Print = Print;
	Fetch.Title = Title;
	Fetch.T0 = FPlatformTime::Seconds();
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: chiedo all'host i file della scena «%s» (%s)"), *Title, *VoxSceneMail::Short(Print));
}

FString UVoxSceneMail::GetFetchPackKey() const
{
	if (Fetch.State != EVoxSceneFetch::Done)
	{
		return FString();
	}
	return Fetch.LocalKey.IsEmpty() ? FVoxPacks::ReceivedKey(Fetch.Print) : Fetch.LocalKey;
}

void UVoxSceneMail::FailFetch(const FString& Error)
{
	UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: la scena «%s» non arriva: %s"), *Fetch.Title, *Error);
	Fetch.State = EVoxSceneFetch::Failed;
	Fetch.Error = Error;
	Fetch.T0 = FPlatformTime::Seconds();
	++FetchSerial;
	Fetch.Serial = FetchSerial;
}

void UVoxSceneMail::GuestManifest(const FVoxSceneManifest& Manifest)
{
	if (Manifest.Print != Fetch.Print)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	if (Fetch.State == EVoxSceneFetch::Receiving && (!Manifest.bReady || !Manifest.Error.IsEmpty()))
	{
		// L'host non manda più (un host nuovo, o la scena è cambiata e poi tornata): si ricomincia a chiedere.
		Fetch.State = EVoxSceneFetch::Asking;
		Fetch.LastAsk = Now;
	}
	if (Fetch.State != EVoxSceneFetch::Asking)
	{
		return;
	}
	Fetch.HostError = Manifest.Error;
	if (!Manifest.Error.IsEmpty())
	{
		Note(FString::Printf(TEXT("l'host non può mandare «%s»: %s"), *Fetch.Title, *Manifest.Error), 60.0);
		Fetch.LastAsk = Now + VoxSceneMail::AskAfterError - VoxSceneMail::AskEvery;
		return;
	}
	if (!Manifest.bReady)
	{
		Note(FString::Printf(TEXT("l'host prepara «%s» (%.0f%%)"), *Fetch.Title, Manifest.Progress * 100.f), 10.0);
		return;
	}
	// Quello che arriva da un altro PC si controlla prima di scrivere qualcosa su disco.
	FString Bad;
	TSet<FString> Names;
	if (Manifest.Files.Num() > VoxSceneMail::MaxFiles)
	{
		Bad = TEXT("troppi file");
	}
	for (const FVoxSceneFile& File : Manifest.Files)
	{
		if (!Bad.IsEmpty())
		{
			break;
		}
		bool bDuplicate = false;
		Names.Add(File.Name.ToLower(), &bDuplicate);
		if (!IsSafeName(File.Name) || bDuplicate || File.Size < 0 || File.Size > VoxSceneMail::MaxFile
			|| (File.Size > 0 && !VoxSceneMail::IsHash(File.Hash)))
		{
			Bad = FString::Printf(TEXT("file non valido «%s»"), *File.Name.Left(40));
		}
	}
	if (Bad.IsEmpty() && !Manifest.Find(VoxSceneMail::VideoName))
	{
		Bad = TEXT("manca il video");
	}
	if (!Bad.IsEmpty())
	{
		FailFetch(FString::Printf(TEXT("elenco dell'host non valido (%s)"), *Bad));
		return;
	}
	Fetch.Manifest = Manifest;
	Fetch.Title = Manifest.Title;
	Fetch.State = EVoxSceneFetch::Checking;
	CheckLocal();
}

void UVoxSceneMail::CheckLocal()
{
	// I pack di questo PC dove cercare file uguali: prima quelli con lo stesso titolo (localpack.js di VoxShow 2D).
	TArray<FString> Dirs;
	TArray<FString> Sources;
	// E quelli con le stesse battute: se uno ha anche gli stessi file dell'host, la scena è già qui così com'è.
	TArray<FVoxDubPack> Twins;
	if (const UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>())
	{
		TArray<FString> Others;
		for (const FVoxDubPack& Pack : Packs->GetPacks())
		{
			if (FVoxEveningScene::FromPack(Pack).Print == Fetch.Manifest.Print)
			{
				Twins.Add(Pack);
			}
			(Pack.Title == Fetch.Manifest.Title ? Dirs : Others).Add(Pack.Dir);
			if (!Pack.bVideoReady && Fetch.Manifest.SourceSize > 0 && Pack.VideoSize == Fetch.Manifest.SourceSize)
			{
				Sources.Add(Pack.VideoPath);
			}
		}
		Dirs.Append(MoveTemp(Others));
	}
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const int32 Serial = Fetch.Serial;
	const FVoxSceneManifest Manifest = Fetch.Manifest;
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, Manifest, Dirs = MoveTemp(Dirs), Sources = MoveTemp(Sources), Twins = MoveTemp(Twins)]()
	{
		for (const FVoxDubPack& Local : Twins)
		{
			if (SameAsHost(Manifest, Local))
			{
				AsyncTask(ENamedThreads::GameThread, [Weak, Serial, Key = Local.Key]()
				{
					if (UVoxSceneMail* Self = Weak.Get())
					{
						Self->OnChecked(Serial, TSet<FString>(), 0, FString(), Key);
					}
				});
				return;
			}
		}
		const FString Final = FPaths::Combine(FVoxPacks::ReceivedDir(), Manifest.Print);
		const FString Arriving = FPaths::Combine(FVoxPacks::ArrivingDir(), Manifest.Print);
		IFileManager::Get().MakeDirectory(*Arriving, true);
		// Lo stesso video di partenza in un pack di qui: si converte qui, non si scarica.
		FString LocalSource;
		if (VoxSceneMail::IsHash(Manifest.SourceHash))
		{
			for (const FString& Source : Sources)
			{
				if (FVoxVideo::HashFile(Source).ToLower() == Manifest.SourceHash)
				{
					LocalSource = Source;
					break;
				}
			}
		}
		TSet<FString> Missing;
		int32 Reused = 0;
		for (const FVoxSceneFile& File : Manifest.Files)
		{
			const FString Dest = FPaths::Combine(Arriving, File.Name);
			if (File.Size == 0)
			{
				// Vuoto vuol dire vuoto: un file con lo stesso nome rimasto da prima si svuota.
				if (IFileManager::Get().FileSize(*Dest) != 0)
				{
					FFileHelper::SaveArrayToFile(TArray<uint8>(), *Dest);
				}
				continue;
			}
			auto Same = [&File](const FString& Path)
			{
				return IFileManager::Get().FileSize(*Path) == File.Size && FVoxVideo::HashFile(Path).ToLower() == File.Hash;
			};
			if (Same(Dest))
			{
				continue;
			}
			// Arrivato in un'altra serata (la cartella finita, magari con dei file in meno).
			const FString Before = FPaths::Combine(Final, File.Name);
			if (Same(Before) && IFileManager::Get().Copy(*Dest, *Before) == COPY_OK)
			{
				continue;
			}
			if (File.Name == VoxSceneMail::VideoName && !LocalSource.IsEmpty())
			{
				continue;
			}
			bool bFound = false;
			for (const FString& Dir : Dirs)
			{
				const FString Candidate = FPaths::Combine(Dir, File.Name);
				if (Same(Candidate) && IFileManager::Get().Copy(*Dest, *Candidate) == COPY_OK)
				{
					++Reused;
					bFound = true;
					break;
				}
			}
			if (!bFound)
			{
				Missing.Add(File.Name);
			}
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, Missing = MoveTemp(Missing), Reused, LocalSource]() mutable
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnChecked(Serial, MoveTemp(Missing), Reused, LocalSource, FString());
			}
		});
	});
}

void UVoxSceneMail::OnChecked(int32 Serial, TSet<FString> Missing, int32 Reused, FString LocalSource, FString SameKey)
{
	if (Serial != Fetch.Serial || Fetch.State != EVoxSceneFetch::Checking)
	{
		return;
	}
	if (!SameKey.IsEmpty())
	{
		Fetch.LocalKey = SameKey;
		Fetch.State = EVoxSceneFetch::Done;
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: «%s» c'è già su questo PC, uguale a quella dell'host file per file (%s)"), *Fetch.Title, *SameKey);
		return;
	}
	const double Now = FPlatformTime::Seconds();
	Fetch.Missing = MoveTemp(Missing);
	Fetch.Reused = Reused;
	Fetch.BytesWanted = 0;
	for (const FString& Name : Fetch.Missing)
	{
		if (const FVoxSceneFile* File = Fetch.Manifest.Find(Name))
		{
			Fetch.BytesWanted += File->Size;
		}
	}
	Fetch.State = EVoxSceneFetch::Receiving;
	Fetch.ReceiveStart = Now;
	Fetch.LastPiece = Now;
	if (!LocalSource.IsEmpty())
	{
		FVoxVideoOptions Options;
		Options.bKeepAudio = false;
		Fetch.LocalVideo = FVoxVideo::ConvertAsync(LocalSource, Options).ToSharedPtr();
		Fetch.bVideoPending = true;
		TWeakObjectPtr<UVoxSceneMail> Weak(this);
		Fetch.LocalVideo->OnDone([Weak, Serial](const FVoxVideoResult& Result)
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnLocalVideo(Serial, Result);
			}
		});
	}
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: di «%s» mancano %d file su %d (%s), %d presi dai pack di questo PC%s"), *Fetch.Title,
		Fetch.Missing.Num(), Fetch.Manifest.Files.Num(), *VoxSceneMail::Mb(Fetch.BytesWanted), Reused,
		LocalSource.IsEmpty() ? TEXT("") : TEXT("; il video c'è già in un pack di qui e lo converto qui"));
	SendWant();
	MaybeFinish();
}

void UVoxSceneMail::OnLocalVideo(int32 Serial, const FVoxVideoResult& Result)
{
	if (Serial != Fetch.Serial || !Fetch.bVideoPending)
	{
		return;
	}
	if (!Result.bOk)
	{
		// Non si converte qui: lo manda l'host.
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: il video non si converte su questo PC (%s), lo chiedo all'host"), *Result.Error);
		Fetch.bVideoPending = false;
		Fetch.Missing.Add(VoxSceneMail::VideoName);
		if (const FVoxSceneFile* File = Fetch.Manifest.Find(VoxSceneMail::VideoName))
		{
			Fetch.BytesWanted += File->Size;
		}
		SendWant();
		return;
	}
	const FString Dest = FPaths::Combine(FVoxPacks::ArrivingDir(), Fetch.Print, VoxSceneMail::VideoName);
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const FString From = Result.File;
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, From, Dest]()
	{
		const bool bOk = IFileManager::Get().Copy(*Dest, *From) == COPY_OK;
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, bOk, Dest]()
		{
			UVoxSceneMail* Self = Weak.Get();
			if (!Self || Serial != Self->Fetch.Serial)
			{
				return;
			}
			Self->Fetch.bVideoPending = false;
			if (!bOk)
			{
				Self->FailFetch(FString::Printf(TEXT("non riesco a scrivere %s"), *Dest));
				return;
			}
			Self->MaybeFinish();
		});
	});
}

void UVoxSceneMail::SendWant()
{
	AVoxFileLink* Via = Link.Get();
	if (!Via || Via->GetNetMode() != NM_Client || Fetch.Print.IsEmpty())
	{
		return;
	}
	TArray<FString> Names;
	for (const FVoxSceneFile& File : Fetch.Manifest.Files)
	{
		if (Fetch.Missing.Contains(File.Name) && !Fetch.Saving.Contains(File.Name))
		{
			Names.Add(File.Name);
		}
	}
	Fetch.LastWant = FPlatformTime::Seconds();
	Via->ServerSceneWant(Fetch.Print, Names);
}

void UVoxSceneMail::GuestPiece(AVoxFileLink* Via, const FString& Upload, const FString& Name, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data)
{
	const double Now = FPlatformTime::Seconds();
	FVoxPieceIn In;
	In.Player = TEXT("host");
	In.Upload = Upload;
	In.Name = Name;
	In.Size = Size;
	In.Offset = Offset;
	In.Data = Data;
	const FVoxPieceReply Reply = Inbox.Receive(In, Now);
	if (!Reply.bRefused && Data.Num() > 0)
	{
		FString Print;
		FString File;
		if (VoxSceneMail::Split(Name, Print, File) && !Reel.Print.IsEmpty() && Print == Reel.Print)
		{
			Reel.BytesIn += Data.Num();
			Reel.LastPiece = Now;
		}
		else
		{
			Fetch.BytesIn += Data.Num();
			Fetch.LastPiece = Now;
		}
	}
	if (Via)
	{
		Via->ServerSceneReply(Upload, Seq, Reply);
	}
}

FVoxPieceAccepted UVoxSceneMail::KeepPiece(const FString& Name, TArray<uint8>&& Bytes)
{
	FVoxPieceAccepted Result;
	FString Print;
	FString File;
	if (VoxSceneMail::Split(Name, Print, File) && !Reel.Print.IsEmpty() && Print == Reel.Print)
	{
		return KeepReelPiece(File, MoveTemp(Bytes));
	}
	const FVoxSceneFile* Entry = VoxSceneMail::Split(Name, Print, File) && Print == Fetch.Print ? Fetch.Manifest.Find(File) : nullptr;
	if (!Entry || Bytes.Num() != Entry->Size)
	{
		Result.bRefused = true;
		Result.Error = TEXT("file non atteso");
		return Result;
	}
	// L'impronta si controlla e il file si scrive in un altro thread: un video da 40 MB non ferma il gioco. Se non
	// torna, il file si richiede.
	Result.bOk = true;
	Result.Hash = Entry->Hash;
	Result.Size = Entry->Size;
	Fetch.Saving.Add(File);
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const int32 Serial = Fetch.Serial;
	const FString Expected = Entry->Hash;
	const FString Dest = FPaths::Combine(FVoxPacks::ArrivingDir(), Print, File);
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, File, Expected, Dest, Bytes = MoveTemp(Bytes)]()
	{
		FString Error;
		if (VoxSceneMail::HashOf(Bytes) != Expected)
		{
			Error = TEXT("impronta sbagliata");
		}
		else if (!FFileHelper::SaveArrayToFile(Bytes, *Dest))
		{
			Error = FString::Printf(TEXT("non riesco a scrivere %s"), *Dest);
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, File, Error]()
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnSaved(Serial, File, Error);
			}
		});
	});
	return Result;
}

void UVoxSceneMail::OnSaved(int32 Serial, const FString& Name, const FString& Error)
{
	if (Serial != Fetch.Serial)
	{
		return;
	}
	Fetch.Saving.Remove(Name);
	if (!Error.IsEmpty())
	{
		if (++Fetch.Retries > VoxSceneMail::MaxRetries)
		{
			FailFetch(FString::Printf(TEXT("%s: %s"), *Name, *Error));
			return;
		}
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: %s: %s, lo richiedo"), *Name, *Error);
		SendWant();
		return;
	}
	Fetch.Missing.Remove(Name);
	++Fetch.FilesFromHost;
	if (const FVoxSceneFile* File = Fetch.Manifest.Find(Name))
	{
		Fetch.BytesDone += File->Size;
	}
	MaybeFinish();
}

void UVoxSceneMail::MaybeFinish()
{
	if (Fetch.State != EVoxSceneFetch::Receiving || Fetch.Missing.Num() > 0 || Fetch.Saving.Num() > 0 || Fetch.bVideoPending || Fetch.bVerifying)
	{
		return;
	}
	// Prima di passare tra le scene ricevute, nella cartella resta solo l'elenco di adesso, e ogni file si rilegge con
	// la sua impronta: un file rimasto da un altro giro (una musica vecchia, un .part) o cambiato intanto non entra
	// nella scena.
	Fetch.bVerifying = true;
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const int32 Serial = Fetch.Serial;
	const FVoxSceneManifest Manifest = Fetch.Manifest;
	const bool bLocalVideo = Fetch.LocalVideo.IsValid() && !Fetch.Missing.Contains(VoxSceneMail::VideoName);
	const FString Arriving = FPaths::Combine(FVoxPacks::ArrivingDir(), Fetch.Print);
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, Manifest, bLocalVideo, Arriving]()
	{
		IFileManager& Files = IFileManager::Get();
		TSet<FString> Wanted;
		for (const FVoxSceneFile& File : Manifest.Files)
		{
			Wanted.Add(File.Name.ToLower());
		}
		TArray<FString> Strays;
		Files.IterateDirectory(*Arriving, [&Strays, &Wanted](const TCHAR* Path, bool bIsDirectory)
		{
			if (bIsDirectory || !Wanted.Contains(FPaths::GetCleanFilename(Path).ToLower()))
			{
				Strays.Add(Path);
			}
			return true;
		});
		int32 Removed = 0;
		for (const FString& Stray : Strays)
		{
			const bool bGone = Files.DirectoryExists(*Stray) ? Files.DeleteDirectory(*Stray, false, true) : Files.Delete(*Stray, false, true, true);
			Removed += bGone ? 1 : 0;
		}
		TArray<FString> Bad;
		for (const FVoxSceneFile& File : Manifest.Files)
		{
			const FString Path = FPaths::Combine(Arriving, File.Name);
			const int64 Size = Files.FileSize(*Path);
			bool bOk;
			if (File.Size == 0)
			{
				bOk = Size == 0 || FFileHelper::SaveArrayToFile(TArray<uint8>(), *Path);
			}
			else if (bLocalVideo && File.Name == VoxSceneMail::VideoName)
			{
				// Convertito qui: uguale a quello dell'host solo con lo stesso ffmpeg, basta che ci sia.
				bOk = Size > 0;
			}
			else
			{
				bOk = Size == File.Size && FVoxVideo::HashFile(Path).ToLower() == File.Hash;
			}
			if (!bOk)
			{
				Files.Delete(*Path, false, true, true);
				Bad.Add(File.Name);
			}
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, Bad = MoveTemp(Bad), Removed]() mutable
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnVerified(Serial, MoveTemp(Bad), Removed);
			}
		});
	});
}

void UVoxSceneMail::OnVerified(int32 Serial, TArray<FString> Bad, int32 Removed)
{
	if (Serial != Fetch.Serial || !Fetch.bVerifying)
	{
		return;
	}
	Fetch.bVerifying = false;
	if (Removed > 0)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: tolti %d file rimasti da prima che non sono di «%s»"), Removed, *Fetch.Title);
	}
	if (Bad.Num() > 0)
	{
		if (++Fetch.Retries > VoxSceneMail::MaxRetries)
		{
			FailFetch(FString::Printf(TEXT("%s non torna con l'elenco dell'host"), *Bad[0]));
			return;
		}
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: %d file di «%s» non tornano con l'elenco (%s), li richiedo"), Bad.Num(), *Fetch.Title,
			*FString::Join(Bad, TEXT(", ")).Left(200));
		for (const FString& Name : Bad)
		{
			Fetch.Missing.Add(Name);
			if (const FVoxSceneFile* File = Fetch.Manifest.Find(Name))
			{
				Fetch.BytesWanted += File->Size;
			}
		}
		SendWant();
		return;
	}
	Promote();
}

void UVoxSceneMail::Promote()
{
	// Tutto qui: la cartella passa tra le scene ricevute (una vecchia con la stessa impronta lascia il posto).
	const FString Arriving = FPaths::Combine(FVoxPacks::ArrivingDir(), Fetch.Print);
	const FString Final = FPaths::Combine(FVoxPacks::ReceivedDir(), Fetch.Print);
	IFileManager& Files = IFileManager::Get();
	if (Files.DirectoryExists(*Final))
	{
		Files.DeleteDirectory(*Final, false, true);
	}
	Files.MakeDirectory(*FVoxPacks::ReceivedDir(), true);
	if (!Files.Move(*Final, *Arriving, true, true, false, true))
	{
		FailFetch(FString::Printf(TEXT("non riesco a spostare la scena in %s"), *Final));
		return;
	}
	const double Seconds = FMath::Max(0.001, FPlatformTime::Seconds() - Fetch.ReceiveStart);
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: «%s» è arrivata: %d file dall'host, %s in %.1f s (%.0f KB/s), %d presi da qui%s"), *Fetch.Title,
		Fetch.FilesFromHost, *VoxSceneMail::Mb(Fetch.BytesDone), Seconds, Fetch.BytesDone / 1024.0 / Seconds, Fetch.Reused,
		Fetch.LocalVideo.IsValid() ? TEXT(", il video convertito qui") : TEXT(""));
	Fetch.State = EVoxSceneFetch::Finishing;
	UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>();
	if (!Packs)
	{
		Fetch.State = EVoxSceneFetch::Done;
		return;
	}
	if (!PacksChanged.IsValid())
	{
		PacksChanged = Packs->OnPacksChanged.AddWeakLambda(this, [this]()
		{
			if (Fetch.State == EVoxSceneFetch::Finishing)
			{
				Fetch.State = EVoxSceneFetch::Done;
				UE_LOG(LogVoxShow, Display, TEXT("scena-rete: pack riletti, «%s» è su questo PC"), *Fetch.Title);
			}
		});
	}
	Packs->Rescan();
}

// ---------------------------------------------------------------- il rullo su questo PC (compito 021)

float UVoxSceneMail::GetReelProgress() const
{
	if (Reel.State == EVoxSceneFetch::None || Reel.State == EVoxSceneFetch::Failed)
	{
		return -1.f;
	}
	if (Reel.State == EVoxSceneFetch::Done || Reel.Hashes.Num() == 0)
	{
		return 1.f;
	}
	if (Reel.State == EVoxSceneFetch::Checking)
	{
		return 0.f;
	}
	return static_cast<float>(Reel.Hashes.Num() - Reel.Missing.Num()) / Reel.Hashes.Num();
}

void UVoxSceneMail::WantReel(const FString& Print, const TArray<FString>& TakeHashes)
{
	if (Print.IsEmpty())
	{
		NotNeededReel();
		return;
	}
	const double Now = FPlatformTime::Seconds();
	if (Reel.Print == Print && Reel.State != EVoxSceneFetch::None)
	{
		// Dopo un errore si riprova, ma non di continuo.
		if (Reel.State != EVoxSceneFetch::Failed || Now - Reel.T0 < VoxSceneMail::AskAfterError)
		{
			return;
		}
	}
	if (Reel.State == EVoxSceneFetch::Receiving && Reel.Print != Print)
	{
		NotNeededReel();
	}
	Reel = FReelFetch();
	Reel.Serial = ++FetchSerial;
	Reel.State = EVoxSceneFetch::Checking;
	Reel.Print = Print;
	Reel.T0 = Now;
	for (const FString& Hash : TakeHashes)
	{
		// Un'impronta di take è fatta di cifre esadecimali: niente altro finisce in un nome di file.
		bool bHex = Hash.Len() == 40;
		for (const TCHAR C : Hash)
		{
			bHex &= FChar::IsHexDigit(C);
		}
		if (bHex)
		{
			Reel.Hashes.AddUnique(Hash);
		}
	}
	// Quello che c'è già (le proprie take, un rullo visto prima) si controlla in un altro thread: l'impronta di ogni file.
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const int32 Serial = Reel.Serial;
	const TArray<FString> Wanted = Reel.Hashes;
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, Wanted]()
	{
		TSet<FString> Missing;
		for (const FString& Hash : Wanted)
		{
			const FString Path = UVoxTakeMail::TakeFile(Hash);
			TArray<uint8> Bytes;
			if (!FFileHelper::LoadFileToArray(Bytes, *Path, FILEREAD_Silent) || UVoxTakeMail::TakeHash(Bytes) != Hash)
			{
				Missing.Add(Hash + TEXT(".wav"));
			}
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, Missing = MoveTemp(Missing)]() mutable
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnReelChecked(Serial, MoveTemp(Missing));
			}
		});
	});
}

void UVoxSceneMail::OnReelChecked(int32 Serial, TSet<FString> Missing)
{
	if (Serial != Reel.Serial || Reel.State != EVoxSceneFetch::Checking)
	{
		return;
	}
	const int32 Here = Reel.Hashes.Num() - Missing.Num();
	Reel.Missing = MoveTemp(Missing);
	if (Reel.Missing.Num() == 0)
	{
		Reel.State = EVoxSceneFetch::Done;
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: il rullo %s è tutto su questo PC (%d take)"), *VoxSceneMail::Short(Reel.Print), Here);
		return;
	}
	// Host o ospite lo dice la partita, non il collegamento dei file: appena entrati il rullo può arrivare prima di lui
	// (compito 021, revisione di Astra). Allora la richiesta parte quando si collega (LinkUp).
	const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || World->GetNetMode() != NM_Client)
	{
		// Qui c'è l'host: se una take non c'è, non c'è da nessuna parte.
		Reel.State = EVoxSceneFetch::Failed;
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: del rullo %s mancano %d take anche sull'host"), *VoxSceneMail::Short(Reel.Print), Reel.Missing.Num());
		return;
	}
	Reel.State = EVoxSceneFetch::Receiving;
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: del rullo %s ho %d take, le altre %d le chiedo all'host%s"), *VoxSceneMail::Short(Reel.Print), Here,
		Reel.Missing.Num(), Link.IsValid() ? TEXT("") : TEXT(" appena si collega"));
	SendReelWant();
}

void UVoxSceneMail::SendReelWant()
{
	AVoxFileLink* Via = Link.Get();
	if (!Via || Via->GetNetMode() != NM_Client || Reel.Print.IsEmpty())
	{
		return;
	}
	TArray<FString> Names;
	for (const FString& Name : Reel.Missing)
	{
		if (!Reel.Saving.Contains(Name))
		{
			Names.Add(Name);
		}
	}
	Names.Sort();
	Reel.LastWant = FPlatformTime::Seconds();
	Via->ServerSceneWant(Reel.Print, Names);
}

void UVoxSceneMail::NotNeededReel()
{
	if (Reel.State == EVoxSceneFetch::None)
	{
		return;
	}
	if (Reel.State == EVoxSceneFetch::Receiving)
	{
		UE_LOG(LogVoxShow, Display, TEXT("scena-rete: il rullo %s non serve più"), *VoxSceneMail::Short(Reel.Print));
		Reel.Missing.Reset();
		Reel.Saving.Reset();
		SendReelWant();
	}
	Reel = FReelFetch();
	Reel.Serial = ++FetchSerial;
}

FVoxPieceAccepted UVoxSceneMail::KeepReelPiece(const FString& File, TArray<uint8>&& Bytes)
{
	FVoxPieceAccepted Result;
	if (Reel.State != EVoxSceneFetch::Receiving || !Reel.Missing.Contains(File))
	{
		Result.bRefused = true;
		Result.Error = TEXT("file non atteso");
		return Result;
	}
	// Il nome è l'impronta: si controlla e si scrive in un altro thread. Se non torna, la take si richiede.
	Result.bOk = true;
	Result.Hash = FPaths::GetBaseFilename(File);
	Result.Size = Bytes.Num();
	Reel.Saving.Add(File);
	TWeakObjectPtr<UVoxSceneMail> Weak(this);
	const int32 Serial = Reel.Serial;
	const FString Hash = FPaths::GetBaseFilename(File);
	Async(EAsyncExecution::ThreadPool, [Weak, Serial, File, Hash, Bytes = MoveTemp(Bytes)]()
	{
		FString Error;
		if (UVoxTakeMail::TakeHash(Bytes) != Hash)
		{
			Error = TEXT("impronta sbagliata");
		}
		else if (!UVoxTakeMail::StoreTake(Bytes, Hash))
		{
			// Il file con quel nome resta sbagliato (aperto da un altro programma...): la stessa lunghezza non basta.
			Error = FString::Printf(TEXT("non riesco a scrivere %s"), *UVoxTakeMail::TakeFile(Hash));
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, File, Error]()
		{
			if (UVoxSceneMail* Self = Weak.Get())
			{
				Self->OnReelSaved(Serial, File, Error);
			}
		});
	});
	return Result;
}

void UVoxSceneMail::OnReelSaved(int32 Serial, const FString& File, const FString& Error)
{
	if (Serial != Reel.Serial)
	{
		return;
	}
	Reel.Saving.Remove(File);
	if (!Error.IsEmpty())
	{
		if (++Reel.Retries > VoxSceneMail::MaxRetries)
		{
			Reel.State = EVoxSceneFetch::Failed;
			Reel.T0 = FPlatformTime::Seconds();
			UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: il rullo non arriva: %s: %s"), *File, *Error);
			return;
		}
		UE_LOG(LogVoxShow, Warning, TEXT("scena-rete: take del rullo %s: %s, la richiedo"), *File, *Error);
		SendReelWant();
		return;
	}
	Reel.Missing.Remove(File);
	++Reel.FromHost;
	FinishReel();
}

void UVoxSceneMail::FinishReel()
{
	if (Reel.State != EVoxSceneFetch::Receiving || Reel.Missing.Num() > 0 || Reel.Saving.Num() > 0)
	{
		return;
	}
	Reel.State = EVoxSceneFetch::Done;
	const double Seconds = FMath::Max(0.001, FPlatformTime::Seconds() - Reel.T0);
	UE_LOG(LogVoxShow, Display, TEXT("scena-rete: il rullo %s è arrivato: %d take dall'host, %s in %.1f s (%.0f KB/s)"), *VoxSceneMail::Short(Reel.Print),
		Reel.FromHost, *VoxSceneMail::Mb(Reel.BytesIn), Seconds, Reel.BytesIn / 1024.0 / Seconds);
}
