#include "Net/VoxPieces.h"

#include "Async/MappedFileHandle.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/FileHelper.h"

// ---------------------------------------------------------------- i byte da mandare

namespace VoxPieces
{
	class FOwnedBytes final : public FVoxPieceBytes
	{
	public:
		explicit FOwnedBytes(TArray<uint8>&& InBytes) : Bytes(MoveTemp(InBytes)) {}
		virtual TConstArrayView<uint8> View() const override { return Bytes; }

	private:
		TArray<uint8> Bytes;
	};

	class FMappedBytes final : public FVoxPieceBytes
	{
	public:
		FMappedBytes(TUniquePtr<IMappedFileHandle>&& InHandle, TUniquePtr<IMappedFileRegion>&& InRegion)
			: Handle(MoveTemp(InHandle))
			, Region(MoveTemp(InRegion))
			, Data(Region->GetMappedPtr(), static_cast<int32>(Region->GetMappedSize()))
		{
		}

		virtual ~FMappedBytes() override
		{
			// Prima la regione, poi il file.
			Region.Reset();
			Handle.Reset();
		}

		virtual TConstArrayView<uint8> View() const override { return Data; }

	private:
		TUniquePtr<IMappedFileHandle> Handle;
		TUniquePtr<IMappedFileRegion> Region;
		TConstArrayView<uint8> Data;
	};
}

FVoxPieceBytesRef FVoxPieceBytes::Own(TArray<uint8> Bytes)
{
	return MakeShared<VoxPieces::FOwnedBytes, ESPMode::ThreadSafe>(MoveTemp(Bytes));
}

TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> FVoxPieceBytes::Open(const FString& File)
{
	IPlatformFile& Platform = FPlatformFileManager::Get().GetPlatformFile();
	const int64 Size = Platform.FileSize(*File);
	// Un TArray arriva a 2 GB: un file di una scena non ci va neanche vicino.
	if (Size <= 0 || Size >= MAX_int32)
	{
		return nullptr;
	}
	FOpenMappedResult Mapped = Platform.OpenMappedEx2(*File);
	if (Mapped.HasValue())
	{
		TUniquePtr<IMappedFileHandle> Handle = Mapped.StealValue();
		TUniquePtr<IMappedFileRegion> Region(Handle ? Handle->MapRegion(0, Size) : nullptr);
		if (Region && Region->GetMappedSize() == Size)
		{
			return MakeShared<VoxPieces::FMappedBytes, ESPMode::ThreadSafe>(MoveTemp(Handle), MoveTemp(Region));
		}
	}
	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *File) || Bytes.Num() == 0)
	{
		return nullptr;
	}
	return Own(MoveTemp(Bytes));
}

// ---------------------------------------------------------------- chi manda (takeupload.js, sendTakePieces)

FVoxPieceSender::FVoxPieceSender(FString InUpload, FString InName, TArray<uint8> InBytes, double Now, const FVoxPieceSenderTune& InTune)
	: FVoxPieceSender(MoveTemp(InUpload), MoveTemp(InName), FVoxPieceBytes::Own(MoveTemp(InBytes)), Now, InTune)
{
}

FVoxPieceSender::FVoxPieceSender(FString InUpload, FString InName, FVoxPieceBytesRef InBytes, double Now, const FVoxPieceSenderTune& InTune)
	: Upload(MoveTemp(InUpload))
	, Name(MoveTemp(InName))
	, Bytes(MoveTemp(InBytes))
	, Tune(InTune)
	, T0(Now)
{
}

bool FVoxPieceSender::HasBytesToSend(double Now) const
{
	return State == EVoxSendState::Sending && bLinked && Now >= WaitUntil && !bAsk && AskSeq == 0 && SentUpTo < GetSize()
		&& GetInAir() < Tune.Window;
}

int64 FVoxPieceSender::GetInAir() const
{
	int64 InAir = 0;
	for (const TPair<int32, FFlight>& Flight : InFlight)
	{
		InAir += Flight.Value.Bytes;
	}
	return InAir;
}

void FVoxPieceSender::End(EVoxSendState NewState, double Now)
{
	State = NewState;
	T1 = Now;
	InFlight.Empty();
	AskSeq = 0;
}

void FVoxPieceSender::Rewind(double Now, const FString& Why, bool bInAsk, bool bCount)
{
	// Quello che era in viaggio non conta più (anche la domanda): si riparte dai byte che l'host ha confermato.
	InFlight.Empty();
	AskSeq = 0;
	SentUpTo = Have;
	bAsk = bAsk || bInAsk;
	if (bCount)
	{
		++Fails;
		++FailsInRow;
		LastError = Why;
		WaitUntil = Now + FMath::Min(3.0, Tune.Backoff * (1 + FMath::Min(4, FailsInRow)));
	}
}

void FVoxPieceSender::Update(double Now)
{
	if (State != EVoxSendState::Sending)
	{
		return;
	}
	if (Now - T0 > Tune.Deadline)
	{
		Error = FString::Printf(TEXT("non passa da %d minuti (%s)"), static_cast<int32>(FMath::RoundToInt(Tune.Deadline / 60.0)),
			LastError.IsEmpty() ? TEXT("nessuna risposta") : *LastError);
		End(EVoxSendState::Failed, Now);
		return;
	}
	for (const TPair<int32, FFlight>& Flight : InFlight)
	{
		const double Limit = Tune.ReplyBase + Flight.Value.Bytes / Tune.MinRate;
		if (Now - Flight.Value.SentAt > Limit)
		{
			// Sulla connessione del gioco succede solo se la linea è piantata: si chiede a che punto si è.
			Rewind(Now, TEXT("l'host non ha confermato il pezzo"), true, true);
			return;
		}
	}
}

bool FVoxPieceSender::Next(double Now, int32 MaxBytes, FOut& Out)
{
	Update(Now);
	if (State != EVoxSendState::Sending || !bLinked || Now < WaitUntil)
	{
		return false;
	}
	if (bAsk)
	{
		if (InFlight.Num() > 0)
		{
			return false;
		}
		bAsk = false;
		++Asks;
		Out = FOut{ NextSeq++, Have, 0 };
		InFlight.Add(Out.Seq, FFlight{ Out.Offset, 0, Now });
		AskSeq = Out.Seq;
		return true;
	}
	// Finché la domanda non ha risposta (o non scade, in Update) non si sa da dove ripartire: niente byte.
	if (AskSeq != 0)
	{
		return false;
	}
	const int64 Size = GetSize();
	if (SentUpTo >= Size || MaxBytes <= 0)
	{
		return false;
	}
	const int64 InAir = GetInAir();
	if (InAir >= Tune.Window)
	{
		return false;
	}
	const int32 Count = static_cast<int32>(FMath::Min3<int64>(MaxBytes, Size - SentUpTo, FMath::Max<int64>(1, Tune.Window - InAir)));
	Out = FOut{ NextSeq++, SentUpTo, Count };
	InFlight.Add(Out.Seq, FFlight{ Out.Offset, Count, Now });
	SentUpTo += Count;
	++Pieces;
	BytesSent += Count;
	Largest = FMath::Max(Largest, Count);
	return true;
}

TConstArrayView<uint8> FVoxPieceSender::Slice(const FOut& Piece) const
{
	const TConstArrayView<uint8> All = Bytes->View();
	if (Piece.Bytes <= 0 || Piece.Offset < 0 || Piece.Offset + Piece.Bytes > All.Num())
	{
		return {};
	}
	return All.Slice(static_cast<int32>(Piece.Offset), Piece.Bytes);
}

double FVoxPieceSender::OnReply(int32 Seq, const FVoxPieceReply& Reply, double Now)
{
	if (State != EVoxSendState::Sending)
	{
		return -1.0;
	}
	FFlight Flight;
	const bool bOurs = InFlight.RemoveAndCopyValue(Seq, Flight);
	const double Delay = bOurs && Flight.Bytes > 0 ? FMath::Max(0.0, Now - Flight.SentAt) : -1.0;
	if (bOurs && Seq == AskSeq)
	{
		AskSeq = 0;
	}
	if (Reply.bRefused)
	{
		Error = Reply.Error.IsEmpty() ? TEXT("l'host ha rifiutato il file") : Reply.Error;
		End(EVoxSendState::Refused, Now);
		return Delay;
	}
	if (Reply.bDone)
	{
		Have = GetSize();
		Hash = Reply.Hash;
		End(EVoxSendState::Done, Now);
		return Delay;
	}
	if (!Reply.Error.IsEmpty())
	{
		Rewind(Now, Reply.Error, false, true);
		return -1.0;
	}
	if (!bOurs)
	{
		// Una risposta di un giro vecchio: serve solo se l'host ha più byte di quanti ne sapevamo.
		if (Reply.Have > Have)
		{
			Have = FMath::Min<int64>(Reply.Have, GetSize());
			SentUpTo = FMath::Max(SentUpTo, Have);
		}
		return -1.0;
	}
	FailsInRow = 0;
	Have = FMath::Clamp<int64>(Reply.Have, 0, GetSize());
	if (Flight.Bytes == 0 || Have < Flight.Offset + Flight.Bytes)
	{
		// La risposta alla domanda, o l'host che ha meno di quanto gli è arrivato di fila: ha perso l'invio (o un
		// pezzo prima di questo). Si riparte da quello che ha.
		Rewind(Now, FString(), false, false);
	}
	return Delay;
}

void FVoxPieceSender::SetLink(bool bUp, double Now)
{
	if (bUp == bLinked)
	{
		return;
	}
	bLinked = bUp;
	if (!bUp)
	{
		// Quello che era in viaggio è perso con la connessione: non è un errore della misura, si aspetta.
		Rewind(Now, FString(), false, false);
		LastError = TEXT("nessun collegamento con l'host");
		return;
	}
	if (bEverLinked)
	{
		bAsk = true;
	}
	bEverLinked = true;
}

void FVoxPieceSender::Cancel()
{
	if (State == EVoxSendState::Sending)
	{
		Error = TEXT("annullato");
		State = EVoxSendState::Cancelled;
		InFlight.Empty();
		AskSeq = 0;
	}
}

// ---------------------------------------------------------------- l'host (server.js, takePiece)

namespace VoxPieces
{
	bool ValidUpload(const FString& Upload)
	{
		if (Upload.Len() < 4 || Upload.Len() > 40)
		{
			return false;
		}
		for (const TCHAR C : Upload)
		{
			if (!FChar::IsAlnum(C) && C != TEXT('_') && C != TEXT('-'))
			{
				return false;
			}
		}
		return true;
	}

	/** Aggiunge [From, To) agli intervalli già arrivati, tenuti in ordine e uniti (addRange di server.js). */
	void AddRange(TArray<TPair<int64, int64>>& Ranges, int64 From, int64 To)
	{
		Ranges.Add(TPair<int64, int64>(From, To));
		Ranges.Sort([](const TPair<int64, int64>& A, const TPair<int64, int64>& B) { return A.Key < B.Key; });
		TArray<TPair<int64, int64>> Merged;
		for (const TPair<int64, int64>& R : Ranges)
		{
			if (Merged.Num() > 0 && R.Key <= Merged.Last().Value)
			{
				Merged.Last().Value = FMath::Max(Merged.Last().Value, R.Value);
			}
			else
			{
				Merged.Add(R);
			}
		}
		Ranges = MoveTemp(Merged);
	}
}

int64 FVoxPieceInbox::HaveOf(const FUpload& Up)
{
	return Up.Ranges.Num() > 0 && Up.Ranges[0].Key == 0 ? Up.Ranges[0].Value : 0;
}

FVoxPieceReply FVoxPieceInbox::Refuse(const FString& Error)
{
	FVoxPieceReply Reply;
	Reply.bRefused = true;
	Reply.Error = Error;
	return Reply;
}

int32 FVoxPieceInbox::Count(const TMap<FString, FUpload>& Ups, bool bDone)
{
	int32 Result = 0;
	for (const TPair<FString, FUpload>& Up : Ups)
	{
		Result += Up.Value.bDone == bDone ? 1 : 0;
	}
	return Result;
}

void FVoxPieceInbox::DropOldest(TMap<FString, FUpload>& Ups, bool bDone)
{
	FString Oldest;
	uint64 OldestOrder = TNumericLimits<uint64>::Max();
	for (const TPair<FString, FUpload>& Other : Ups)
	{
		if (Other.Value.bDone == bDone && Other.Value.Order < OldestOrder)
		{
			OldestOrder = Other.Value.Order;
			Oldest = Other.Key;
		}
	}
	Ups.Remove(Oldest);
}

int32 FVoxPieceInbox::NumOpen(const FString& Player) const
{
	const TMap<FString, FUpload>* Ups = Players.Find(Player);
	return Ups ? Count(*Ups, false) : 0;
}

int32 FVoxPieceInbox::NumDone(const FString& Player) const
{
	const TMap<FString, FUpload>* Ups = Players.Find(Player);
	return Ups ? Count(*Ups, true) : 0;
}

FVoxPieceReply FVoxPieceInbox::Receive(const FVoxPieceIn& In, double Now)
{
	const int64 Len = In.Data.Num();
	if (!VoxPieces::ValidUpload(In.Upload) || In.Name.IsEmpty() || In.Name.Len() > 200 || In.Player.IsEmpty())
	{
		return Refuse(TEXT("pezzo non valido"));
	}
	if (In.Size < MinBytes || In.Size > MaxBytes || In.Offset < 0 || In.Offset + Len > In.Size || Len > PieceMax)
	{
		return Refuse(TEXT("pezzo non valido"));
	}
	TMap<FString, FUpload>& Ups = Players.FindOrAdd(In.Player);
	for (auto It = Ups.CreateIterator(); It; ++It)
	{
		if (Now - It.Value().At > KeepSeconds)
		{
			It.RemoveCurrent();
		}
	}
	FUpload* Up = Ups.Find(In.Upload);
	if (Up && (Up->Name != In.Name || Up->Size != In.Size))
	{
		return Refuse(TEXT("pezzo di un altro invio"));
	}
	if (Up && Up->bDone)
	{
		Up->At = Now;
		return Up->Done;
	}
	if (!Up)
	{
		const FString No = Refusal ? Refusal(In.Player, In.Name) : FString();
		if (!No.IsEmpty())
		{
			return Refuse(No);
		}
		// Si lascia andare il più vecchio tra gli aperti: le conferme di quelli finiti non contano qui.
		while (Count(Ups, false) >= OpenPerPlayer)
		{
			DropOldest(Ups, false);
		}
		Up = &Ups.Add(In.Upload);
		Up->Name = In.Name;
		Up->Size = In.Size;
		Up->Buf.SetNumZeroed(In.Size);
		Up->T0 = Now;
		Up->Order = ++Counter;
	}
	Up->At = Now;
	if (Len > 0)
	{
		if (In.Offset < HaveOf(*Up))
		{
			// Byte che c'erano già: la conferma di prima non era arrivata.
			Up->bResumed = true;
		}
		FMemory::Memcpy(Up->Buf.GetData() + In.Offset, In.Data.GetData(), Len);
		VoxPieces::AddRange(Up->Ranges, In.Offset, In.Offset + Len);
		++Up->Pieces;
		if (In.Offset + Len < In.Size)
		{
			Up->Small = FMath::Min(Up->Small, Len);
		}
	}
	const int64 Have = HaveOf(*Up);
	if (Have < Up->Size)
	{
		FVoxPieceReply Reply;
		Reply.Have = Have;
		return Reply;
	}
	const FString How = Up->Pieces == 1 && !Up->bResumed
		? FString(TEXT("in un pezzo solo"))
		: FString::Printf(TEXT("a pezzi: %d, il più piccolo %.1f KB%s, %.0f ms dal primo"), Up->Pieces,
			(Up->Small == TNumericLimits<int64>::Max() ? Up->Size : Up->Small) / 1024.0,
			Up->bResumed ? TEXT(", con pezzi ripetuti") : TEXT(""), (Now - Up->T0) * 1000.0);
	const FString Name = Up->Name;
	const FString Upload = In.Upload;
	FVoxPieceAccepted Accepted;
	if (Accept)
	{
		Accepted = Accept(In.Player, Name, MoveTemp(Up->Buf), How);
	}
	else
	{
		Accepted.Error = TEXT("l'host non sa che farne");
	}
	// Accept non tocca gli invii, ma il puntatore si riprende dalla mappa: non costa niente.
	Up = Players.FindOrAdd(In.Player).Find(Upload);
	if (!Accepted.bOk)
	{
		Players.FindOrAdd(In.Player).Remove(Upload);
		FVoxPieceReply Reply;
		Reply.bRefused = Accepted.bRefused;
		Reply.Error = Accepted.Error.IsEmpty() ? TEXT("l'host non è riuscito a tenerlo") : Accepted.Error;
		return Reply;
	}
	if (Up)
	{
		Up->bDone = true;
		Up->Order = ++Counter;
		Up->Buf.Empty();
		Up->Ranges.Empty();
		Up->Done.bDone = true;
		Up->Done.Have = Up->Size;
		Up->Done.Hash = Accepted.Hash;
		Up->Done.Size = Accepted.Size;
		const FVoxPieceReply Done = Up->Done;
		TMap<FString, FUpload>& Mine = Players.FindOrAdd(In.Player);
		while (Count(Mine, true) > DonePerPlayer)
		{
			DropOldest(Mine, true);
		}
		return Done;
	}
	FVoxPieceReply Reply;
	Reply.bDone = true;
	Reply.Have = In.Size;
	Reply.Hash = Accepted.Hash;
	Reply.Size = Accepted.Size;
	return Reply;
}

// ---------------------------------------------------------------- la velocità della linea (LEDBAT, RFC 6817)

FVoxLineRate::FVoxLineRate(const FTune& InTune)
	: Tune(InTune)
	, Rate(FMath::Clamp(InTune.Start, InTune.Min, InTune.Max))
	, MaxNow(InTune.Max)
{
}

void FVoxLineRate::SetMax(double Max)
{
	MaxNow = FMath::Clamp(Max, Tune.Min, Tune.Max);
	Rate = FMath::Min(Rate, MaxNow);
}

double FVoxLineRate::GetBase() const
{
	double Base = -1.0;
	for (const TPair<int64, double>& Min : Mins)
	{
		Base = Base < 0.0 ? Min.Value : FMath::Min(Base, Min.Value);
	}
	return Base;
}

void FVoxLineRate::OnDelay(double Delay, double Now)
{
	if (Delay < 0.0)
	{
		return;
	}
	// Il minimo di ogni intervallo: quelli più vecchi di un minuto escono, così una linea che cambia (un altro relay di
	// Steam) non resta legata a un minimo di prima.
	const int64 Bucket = static_cast<int64>(FMath::FloorToDouble(Now / Tune.BucketSeconds));
	if (Mins.Num() > 0 && Mins.Last().Key == Bucket)
	{
		Mins.Last().Value = FMath::Min(Mins.Last().Value, Delay);
	}
	else
	{
		Mins.Add(TPair<int64, double>(Bucket, Delay));
	}
	while (Mins.Num() > 0 && Mins[0].Key <= Bucket - Tune.Buckets)
	{
		Mins.RemoveAt(0);
	}
	// Dopo un rallentamento la coda di prima deve ancora svuotarsi: fino ad allora le conferme non dicono niente di nuovo.
	if (Now < HoldUntil)
	{
		return;
	}
	if (RoundStart < 0.0)
	{
		RoundStart = Now;
		RoundMin = Delay;
		return;
	}
	// Del giro si guarda il minimo: un fotogramma lento da una parte o dall'altra non è coda.
	RoundMin = FMath::Min(RoundMin, Delay);
	const double Base = GetBase();
	if (Now - RoundStart < FMath::Max(Tune.Round, Base))
	{
		return;
	}
	LastQueue = FMath::Max(0.0, RoundMin - Base);
	bool bDown = false;
	if (LastQueue > Tune.Target)
	{
		Rate *= Tune.Down;
		++Downs;
		bDown = true;
		bStarting = false;
	}
	else if (bLimited)
	{
		if (bStarting && LastQueue < Tune.Target * 0.5)
		{
			Rate *= Tune.Up;
		}
		else
		{
			// Vicino al limite della linea si sale piano: con i ritardi che arrivano un giro dopo, salire in fretta
			// vorrebbe dire una coda che va e viene (provato: 250 ms in media invece di 50).
			bStarting = false;
			Rate *= 1.0 + Tune.Gain * (Tune.Target - LastQueue) / Tune.Target;
		}
	}
	Rate = FMath::Clamp(Rate, Tune.Min, MaxNow);
	bLimited = false;
	if (bDown)
	{
		HoldUntil = Now + LastQueue;
		RoundStart = -1.0;
		return;
	}
	RoundStart = Now;
	RoundMin = Delay;
}
