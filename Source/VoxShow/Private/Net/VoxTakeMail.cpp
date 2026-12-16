#include "Net/VoxTakeMail.h"

#include "Async/Async.h"
#include "Engine/GameInstance.h"
#include "Engine/NetConnection.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Hash/Blake3.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Net/VoxFileLink.h"
#include "Take/VoxTake.h"
#include "VoxShow.h"

// Tutte le righe del registro cominciano con «take-rete:».

namespace VoxTakeMail
{
	/** Sull'host il proprio PC non passa dalla rete: pezzi grandi quanto li accetta l'inbox. */
	constexpr int32 LocalPiece = static_cast<int32>(FVoxPieceInbox::PieceMax);

	FString Kb(int64 Bytes)
	{
		return Bytes >= 10240 ? FString::Printf(TEXT("%.0f KB"), Bytes / 1024.0) : FString::Printf(TEXT("%.1f KB"), Bytes / 1024.0);
	}

	FString Short(const FString& Evening)
	{
		return Evening.IsEmpty() ? FString(TEXT("nessuna")) : Evening.Left(8);
	}

	FString NameOf(const APlayerState* Player)
	{
		return Player ? Player->GetPlayerName() : FString(TEXT("?"));
	}
}

UVoxTakeMail* UVoxTakeMail::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxTakeMail>() : nullptr;
}

void UVoxTakeMail::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Inbox.Refusal = [this](const FString&, const FString& Clip)
	{
		return Policy ? Policy(Receiving.Get(), Clip) : FString();
	};
	Inbox.Accept = [this](const FString& Player, const FString& Clip, TArray<uint8>&& Bytes, const FString& How)
	{
		return Keep(Player, Clip, MoveTemp(Bytes), How);
	};
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UVoxTakeMail::Tick));
}

void UVoxTakeMail::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	for (const FOutgoing& Out : Outbox)
	{
		Out.Sender->Cancel();
	}
	Outbox.Empty();
	Super::Deinitialize();
}

FString UVoxTakeMail::TakeDir()
{
	// Le prove in rete mettono due PC sulla stessa cartella del progetto: ognuno ha la sua (-VoxTakeDir=).
	FString Dir;
	if (FParse::Value(FCommandLine::Get(), TEXT("VoxTakeDir="), Dir) && !Dir.IsEmpty())
	{
		return Dir;
	}
	return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Serata"), TEXT("Take"));
}

FString UVoxTakeMail::TakeHash(const TArray<uint8>& Wav)
{
	return LexToString(FBlake3::HashBuffer(Wav.GetData(), Wav.Num())).Left(40);
}

FString UVoxTakeMail::TakeFile(const FString& Hash)
{
	return FPaths::Combine(TakeDir(), Hash + TEXT(".wav"));
}

bool UVoxTakeMail::IsTakeStored(const FString& Hash)
{
	TArray<uint8> Bytes;
	return FFileHelper::LoadFileToArray(Bytes, *TakeFile(Hash), FILEREAD_Silent) && TakeHash(Bytes) == Hash;
}

bool UVoxTakeMail::StoreTake(const TArray<uint8>& Wav, const FString& Hash)
{
	if (TakeHash(Wav) != Hash)
	{
		return false;
	}
	if (IsTakeStored(Hash))
	{
		return true;
	}
	// Prima in un file a parte, poi al suo posto: un file a metà non ha mai il nome giusto, e uno sbagliato si sostituisce.
	const FString Final = TakeFile(Hash);
	const FString Part = Final + TEXT(".") + FGuid::NewGuid().ToString(EGuidFormats::Digits) + TEXT(".part");
	if (FFileHelper::SaveArrayToFile(Wav, *Part))
	{
		IFileManager::Get().Move(*Final, *Part, true, true, false, true);
	}
	IFileManager::Get().Delete(*Part, false, true, true);
	// Spostato o no (un altro l'ha scritto nello stesso momento, il file è aperto): conta cosa c'è dentro.
	return IsTakeStored(Hash);
}

void UVoxTakeMail::KeepCopy(const TArray<uint8>& Wav)
{
	// Una copia della take su questo PC, con il nome della sua impronta come sull'host: al cinema non si riscarica
	// (compito 021).
	Async(EAsyncExecution::ThreadPool, [Bytes = Wav]()
	{
		const FString Hash = TakeHash(Bytes);
		if (!StoreTake(Bytes, Hash))
		{
			UE_LOG(LogVoxShow, Warning, TEXT("take-rete: non riesco a tenere la copia della take %s"), *Hash.Left(12));
		}
	});
}

FString UVoxTakeMail::PlayerKey(const APlayerState* Player)
{
	if (!Player)
	{
		return FString();
	}
	const FUniqueNetIdRepl& Id = Player->GetUniqueId();
	return Id.IsValid() ? Id.ToString() : FString::Printf(TEXT("nome:%s"), *Player->GetPlayerName());
}

// ---------------------------------------------------------------- chi manda

bool UVoxTakeMail::HasLink() const
{
	return Link.IsValid();
}

FString UVoxTakeMail::GetLinkHost() const
{
	const AVoxFileLink* Via = Link.Get();
	if (!Via)
	{
		return FString();
	}
	UNetConnection* Connection = Via->GetNetConnection();
	return Via->GetNetMode() == NM_Client && Connection ? Connection->LowLevelGetRemoteAddress(true) : FString(TEXT("locale"));
}

bool UVoxTakeMail::IsSendingTo(const FString& Evening) const
{
	return !Evening.IsEmpty() && Outbox.ContainsByPredicate([&Evening](const FOutgoing& Out) { return Out.Evening == Evening; });
}

void UVoxTakeMail::Send(const FString& Clip, TArray<uint8> Wav)
{
	const double Now = FPlatformTime::Seconds();
	for (int32 Index = Outbox.Num() - 1; Index >= 0; --Index)
	{
		if (Outbox[Index].Sender->GetName() == Clip)
		{
			Outbox[Index].Sender->Cancel();
			Outbox.RemoveAt(Index);
			UE_LOG(LogVoxShow, Display, TEXT("take-rete: c'è una take nuova della battuta %s, quella di prima non parte più"), *Clip);
		}
	}
	const int64 Bytes = Wav.Num();
	FVoxTakeSent& Entry = Sent.FindOrAdd(Clip);
	Entry = FVoxTakeSent();
	Entry.Clip = Clip;
	Entry.Bytes = Bytes;
	// La take appartiene alla serata in cui si è, anche se la via è appena caduta: lì andrà, e solo lì.
	const FString Evening = LastEvening;
	if (Evening.IsEmpty())
	{
		Entry.State = EVoxSendState::Failed;
		Entry.Error = TEXT("nessuna serata: la take resta su questo PC");
		UE_LOG(LogVoxShow, Warning, TEXT("take-rete: la battuta %s non parte, non si è mai stati in una serata"), *Clip);
		OnSent.Broadcast(Entry);
		return;
	}
	KeepCopy(Wav);
	TSharedRef<FVoxPieceSender> Sender = MakeShared<FVoxPieceSender>(FGuid::NewGuid().ToString(EGuidFormats::Digits), Clip, MoveTemp(Wav), Now);
	Sender->SetLink(Link.IsValid() && LinkEvening == Evening, Now);
	Outbox.Add(FOutgoing{ Sender, Evening });
	UE_LOG(LogVoxShow, Display, TEXT("take-rete: mando la battuta %s all'host (%s, serata %s)%s"), *Clip, *VoxTakeMail::Kb(Bytes),
		*VoxTakeMail::Short(Evening), HasLink() ? TEXT("") : TEXT(", appena si rientra"));
	Pump(Now);
}

const FVoxPieceSender* UVoxTakeMail::FindSending(const FString& Clip) const
{
	for (const FOutgoing& Out : Outbox)
	{
		if (Out.Sender->GetName() == Clip)
		{
			return &Out.Sender.Get();
		}
	}
	return nullptr;
}

const FVoxTakeSent* UVoxTakeMail::FindSent(const FString& Clip) const
{
	return Sent.Find(Clip);
}

void UVoxTakeMail::SimulateLinkLost()
{
	if (AVoxFileLink* Via = Link.Get())
	{
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: prova, faccio come se la via fosse caduta"));
		LinkDown(Via);
	}
}

void UVoxTakeMail::LinkUp(AVoxFileLink* InLink)
{
	Link = InLink;
	// Un'altra connessione (o un altro host): la velocità e il ritardo di base si imparano di nuovo.
	Line = FVoxLine();
	LinkEvening = InLink ? InLink->GetEvening() : FString();
	LastEvening = LinkEvening;
	const FString Host = GetLinkHost();
	int32 Resuming = 0;
	int32 Waiting = 0;
	for (const FOutgoing& Out : Outbox)
	{
		(Out.Evening == LinkEvening ? Resuming : Waiting) += 1;
	}
	FString Extra;
	if (Resuming > 0)
	{
		Extra += FString::Printf(TEXT(", %d take riprendono"), Resuming);
	}
	if (Waiting > 0)
	{
		Extra += FString::Printf(TEXT(", %d take aspettano la loro serata"), Waiting);
	}
	UE_LOG(LogVoxShow, Display, TEXT("take-rete: via con l'host pronta (%s, serata %s)%s"), Host == TEXT("locale") ? TEXT("questo PC") : TEXT("in rete"),
		*VoxTakeMail::Short(LinkEvening), *Extra);
}

void UVoxTakeMail::LinkDown(AVoxFileLink* InLink)
{
	if (Link.Get() != InLink && Link.IsValid())
	{
		return;
	}
	// LastEvening resta: una take che parte adesso è di questa serata.
	Link = nullptr;
	LinkEvening.Reset();
	const double Now = FPlatformTime::Seconds();
	for (const FOutgoing& Out : Outbox)
	{
		Out.Sender->SetLink(false, Now);
	}
	if (Outbox.Num() > 0)
	{
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: via con l'host persa, %d take aspettano di rientrare"), Outbox.Num());
	}
}

bool UVoxTakeMail::Tick(float DeltaTime)
{
	Pump(FPlatformTime::Seconds());
	return true;
}

void UVoxTakeMail::Pump(double Now)
{
	AVoxFileLink* Via = Link.Get();
	UNetConnection* Connection = Via ? Via->GetNetConnection() : nullptr;
	const bool bRemote = Via && Connection && Via->GetNetMode() == NM_Client;
	if (bRemote)
	{
		Line.Refill(*Connection, Now);
	}
	for (int32 Index = 0; Index < Outbox.Num();)
	{
		FOutgoing& Out = Outbox[Index];
		const TSharedRef<FVoxPieceSender> Sender = Out.Sender;
		// Solo verso la sua serata: da un'altra (da soli, o un'altra serata allo stesso indirizzo) aspetta di rientrare.
		const bool bOurs = Via && Out.Evening == LinkEvening;
		Sender->SetLink(bOurs, Now);
		while (bOurs && Sender->IsSending())
		{
			int32 MaxBytes = VoxTakeMail::LocalPiece;
			if (bRemote)
			{
				// Una domanda «a che punto sei?» parte anche con MaxBytes a zero.
				Sender->SetWindow(Line.Window());
				MaxBytes = Sender->HasBytesToSend(Now) ? Line.Room(*Connection, Sender->GetSize() - Sender->GetSentUpTo()) : 0;
			}
			FVoxPieceSender::FOut Piece;
			if (!Sender->Next(Now, MaxBytes, Piece))
			{
				break;
			}
			const TArray<uint8> Data(Sender->Slice(Piece));
			if (bRemote)
			{
				Line.Spend(Piece.Bytes);
			}
			// Sull'host la RPC verso sé stessi gira subito, e anche la risposta.
			Via->ServerTakePiece(Sender->GetUpload(), Sender->GetName(), Sender->GetSize(), Piece.Seq, Piece.Offset, Data);
			if (!Link.IsValid())
			{
				break;
			}
		}
		Sender->Update(Now);
		if (!Sender->IsSending())
		{
			Outbox.RemoveAt(Index);
			Finish(Sender, Now);
			continue;
		}
		++Index;
	}
}

void UVoxTakeMail::ClientReply(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply)
{
	const double Now = FPlatformTime::Seconds();
	for (const FOutgoing& Out : Outbox)
	{
		if (Out.Sender->GetUpload() == Upload)
		{
			const double Delay = Out.Sender->OnReply(Seq, Reply, Now);
			// Sull'host la via è il PC stesso: il ritardo non dice niente della linea.
			if (GetLinkHost() != TEXT("locale"))
			{
				Line.Rate.OnDelay(Delay, Now);
			}
			return;
		}
	}
}

void UVoxTakeMail::Finish(const TSharedRef<FVoxPieceSender>& Sender, double Now)
{
	FVoxTakeSent& Result = Sent.FindOrAdd(Sender->GetName());
	Result.Clip = Sender->GetName();
	Result.State = Sender->GetState();
	Result.Hash = Sender->GetHash();
	Result.Error = Sender->GetError();
	Result.Bytes = Sender->GetSize();
	Result.Seconds = FMath::Max(0.0, Sender->GetFinished() - Sender->GetStarted());
	Result.Pieces = Sender->GetPieces();
	Result.Asks = Sender->GetAsks();
	Result.BytesSent = Sender->GetBytesSent();
	switch (Result.State)
	{
	case EVoxSendState::Done:
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: la battuta %s è arrivata all'host, %s in %.1f s (%.0f KB/s): %d pezzi fino a %s, %s rimandati, %d domande"),
			*Result.Clip, *VoxTakeMail::Kb(Result.Bytes), Result.Seconds, Result.Seconds > 0.0 ? Result.Bytes / 1024.0 / Result.Seconds : 0.0,
			Result.Pieces, *VoxTakeMail::Kb(Sender->GetLargest()), *VoxTakeMail::Kb(FMath::Max<int64>(0, Result.BytesSent - Result.Bytes)), Result.Asks);
		break;
	case EVoxSendState::Refused:
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: l'host ha rifiutato la battuta %s: %s"), *Result.Clip, *Result.Error);
		break;
	case EVoxSendState::Failed:
		UE_LOG(LogVoxShow, Warning, TEXT("take-rete: la battuta %s non è arrivata all'host: %s"), *Result.Clip, *Result.Error);
		break;
	default:
		break;
	}
	OnSent.Broadcast(Result);
}

// ---------------------------------------------------------------- l'host

void UVoxTakeMail::HostPiece(AVoxFileLink* Via, const FString& Upload, const FString& Clip, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data)
{
	const APlayerController* Owner = Via ? Cast<APlayerController>(Via->GetOwner()) : nullptr;
	APlayerState* Player = Owner ? Owner->PlayerState.Get() : nullptr;
	FVoxPieceReply Reply;
	if (!Player)
	{
		// Succede solo mentre entra: si riprova.
		Reply.Error = TEXT("l'host non ti conosce ancora");
	}
	else
	{
		FVoxPieceIn In;
		In.Player = PlayerKey(Player);
		In.Upload = Upload;
		In.Name = Clip;
		In.Size = Size;
		In.Offset = Offset;
		In.Data = Data;
		Receiving = Player;
		Reply = Inbox.Receive(In, FPlatformTime::Seconds());
		Receiving = nullptr;
		if (Reply.bRefused)
		{
			UE_LOG(LogVoxShow, Display, TEXT("take-rete: rifiutata la battuta %s di %s: %s"), *Clip, *VoxTakeMail::NameOf(Player), *Reply.Error);
		}
	}
	if (Via)
	{
		Via->ClientTakeReply(Upload, Seq, Reply);
	}
}

FVoxPieceAccepted UVoxTakeMail::Keep(const FString& PlayerId, const FString& Clip, TArray<uint8>&& Bytes, const FString& How)
{
	FVoxPieceAccepted Result;
	APlayerState* Player = Receiving.Get();
	// Prima di salvare e di confermare: un WAV vero, con i campioni che dice di avere.
	FString Why;
	if (!FVoxTake::CheckWav(Bytes, Why))
	{
		Result.bRefused = true;
		Result.Error = FString::Printf(TEXT("WAV non valido (%s)"), *Why);
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: rifiutata la battuta %s di %s: %s"), *Clip, *VoxTakeMail::NameOf(Player), *Result.Error);
		return Result;
	}
	const FString Hash = TakeHash(Bytes);
	const FString File = TakeFile(Hash);
	// Si conferma solo con la take giusta nel file: uno con lo stesso nome ma troncato o diverso si sostituisce. Sull'host
	// anche la copia della propria take (KeepCopy) può arrivare in quel momento: stesso contenuto, va bene.
	if (!StoreTake(Bytes, Hash))
	{
		Result.Error = TEXT("l'host non riesce a salvare la take");
		UE_LOG(LogVoxShow, Warning, TEXT("take-rete: non riesco a salvare %s"), *File);
		return Result;
	}
	// Mentre arrivava la serata può essere andata avanti (come in 2D, si guarda di nuovo).
	const FString No = Policy ? Policy(Player, Clip) : FString();
	if (!No.IsEmpty())
	{
		Result.bRefused = true;
		Result.Error = No;
		return Result;
	}
	FVoxTakeArrived Take;
	Take.Clip = Clip;
	Take.Hash = Hash;
	Take.Bytes = Bytes.Num();
	Arrived.FindOrAdd(PlayerId).Add(Clip, Take);
	if (AVoxPlayerState* VoxPlayer = Cast<AVoxPlayerState>(Player))
	{
		VoxPlayer->SetTake(Take);
	}
	UE_LOG(LogVoxShow, Display, TEXT("take-rete: arrivata la battuta %s di %s, %s, impronta %s (%s)"), *Clip, *VoxTakeMail::NameOf(Player),
		*VoxTakeMail::Kb(Take.Bytes), *Hash.Left(12), *How);
	OnArrived.Broadcast(Player, Take);
	Result.bOk = true;
	Result.Hash = Hash;
	Result.Size = Take.Bytes;
	return Result;
}

void UVoxTakeMail::NewEvening()
{
	int32 Count = 0;
	for (const TPair<FString, TMap<FString, FVoxTakeArrived>>& Player : Arrived)
	{
		Count += Player.Value.Num();
	}
	EveningId = FGuid::NewGuid().ToString(EGuidFormats::Digits);
	UE_LOG(LogVoxShow, Display, TEXT("take-rete: serata nuova %s%s"), *VoxTakeMail::Short(EveningId), Count > 0
		? *FString::Printf(TEXT(", l'host dimentica le %d take di quella di prima (i file restano in %s)"), Count, *TakeDir()) : TEXT(""));
	Arrived.Empty();
	Inbox.Clear();
}

void UVoxTakeMail::ForgetTakes()
{
	int32 Count = 0;
	for (const TPair<FString, TMap<FString, FVoxTakeArrived>>& Player : Arrived)
	{
		Count += Player.Value.Num();
	}
	if (Count > 0)
	{
		UE_LOG(LogVoxShow, Display, TEXT("take-rete: si ricomincia, l'host dimentica le %d take di prima (i file restano in %s)"), Count, *TakeDir());
	}
	Arrived.Empty();
	Inbox.Clear();
}

void UVoxTakeMail::RestoreTakes(APlayerState* Player)
{
	AVoxPlayerState* VoxPlayer = Cast<AVoxPlayerState>(Player);
	const TMap<FString, FVoxTakeArrived>* Known = VoxPlayer ? Arrived.Find(PlayerKey(VoxPlayer)) : nullptr;
	if (!Known || Known->Num() == 0)
	{
		return;
	}
	TArray<FVoxTakeArrived> Takes;
	Known->GenerateValueArray(Takes);
	VoxPlayer->SetTakes(MoveTemp(Takes));
	UE_LOG(LogVoxShow, Display, TEXT("take-rete: %s è rientrato, l'host ha ancora le sue take (%d)"), *VoxTakeMail::NameOf(VoxPlayer), Known->Num());
}
