#include "Game/VoxDubDesk.h"

void FVoxDubDesk::SetLines(const TArray<FString>& Clips)
{
	bool bSame = Clips.Num() == Lines.Num();
	for (int32 Line = 0; bSame && Line < Clips.Num(); ++Line)
	{
		bSame = Clips[Line] == Lines[Line].Clip;
	}
	if (bSame)
	{
		return;
	}
	const FString Was = Lines.IsValidIndex(Index) ? Lines[Index].Clip : FString();
	TArray<FVoxDubLine> Old = MoveTemp(Lines);
	Lines.Reset(Clips.Num());
	Index = 0;
	for (const FString& Clip : Clips)
	{
		const FVoxDubLine* Known = Old.FindByPredicate([&Clip](const FVoxDubLine& Line) { return Line.Clip == Clip; });
		if (Known)
		{
			Lines.Add(*Known);
		}
		else
		{
			Lines.AddDefaulted_GetRef().Clip = Clip;
		}
		if (Clip == Was)
		{
			Index = Lines.Num() - 1;
		}
	}
	bDone = false;
}

void FVoxDubDesk::Clear()
{
	Lines.Reset();
	Index = 0;
	bDone = false;
}

const FVoxDubLine* FVoxDubDesk::Find(const FString& Clip) const
{
	return Lines.FindByPredicate([&Clip](const FVoxDubLine& Line) { return Line.Clip == Clip; });
}

FVoxDubLine* FVoxDubDesk::FindMutable(const FString& Clip)
{
	return Lines.FindByPredicate([&Clip](const FVoxDubLine& Line) { return Line.Clip == Clip; });
}

bool FVoxDubDesk::IsBusy() const
{
	return Lines.ContainsByPredicate([](const FVoxDubLine& Line)
	{
		return Line.State == EVoxDubTake::Recording || Line.State == EVoxDubTake::Finishing;
	});
}

bool FVoxDubDesk::Next()
{
	if (IsBusy() || Index + 1 >= Lines.Num())
	{
		return false;
	}
	++Index;
	return true;
}

bool FVoxDubDesk::Prev()
{
	if (IsBusy() || Index <= 0)
	{
		return false;
	}
	--Index;
	bDone = false;
	return true;
}

bool FVoxDubDesk::StartRecording()
{
	if (IsBusy() || !Lines.IsValidIndex(Index))
	{
		return false;
	}
	FVoxDubLine& Line = Lines[Index];
	Line.Before = Line.State;
	Line.BeforeHash = Line.Hash;
	Line.State = EVoxDubTake::Recording;
	Line.Note.Reset();
	bDone = false;
	return true;
}

void FVoxDubDesk::Finishing(const FString& Clip)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && Line->State == EVoxDubTake::Recording)
	{
		Line->State = EVoxDubTake::Finishing;
	}
}

void FVoxDubDesk::Recorded(const FString& Clip, const FString& Note)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && (Line->State == EVoxDubTake::Recording || Line->State == EVoxDubTake::Finishing))
	{
		Line->State = EVoxDubTake::Pending;
		Line->Percent = 0;
		Line->Hash.Reset();
		Line->Note = Note;
	}
}

void FVoxDubDesk::RecordFailed(const FString& Clip, const FString& Why)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && (Line->State == EVoxDubTake::Recording || Line->State == EVoxDubTake::Finishing))
	{
		Line->State = Line->Before;
		Line->Hash = Line->BeforeHash;
		Line->Note = Why;
	}
}

bool FVoxDubDesk::Drop()
{
	if (!Lines.IsValidIndex(Index) || Lines[Index].State != EVoxDubTake::Pending)
	{
		return false;
	}
	FVoxDubLine& Line = Lines[Index];
	// Torna quello che c'era prima: una take già mandata resta (VoxShow 2D: dropTake non tocca quella inviata).
	const bool bKeep = Line.Before == EVoxDubTake::Sent || Line.Before == EVoxDubTake::Sending;
	Line.State = bKeep ? Line.Before : EVoxDubTake::None;
	Line.Hash = bKeep ? Line.BeforeHash : FString();
	Line.Note.Reset();
	return true;
}

EVoxDubEnter FVoxDubDesk::Enter(bool& bOutSend)
{
	bOutSend = false;
	if (IsBusy() || !Lines.IsValidIndex(Index))
	{
		return EVoxDubEnter::Wait;
	}
	const EVoxDubTake State = Lines[Index].State;
	bOutSend = State == EVoxDubTake::Pending || State == EVoxDubTake::Failed;
	if (Index + 1 < Lines.Num())
	{
		++Index;
		return EVoxDubEnter::Next;
	}
	bDone = true;
	return EVoxDubEnter::Done;
}

void FVoxDubDesk::Sending(const FString& Clip, const FString& Hash)
{
	if (FVoxDubLine* Line = FindMutable(Clip))
	{
		Line->State = EVoxDubTake::Sending;
		Line->Percent = 0;
		Line->Hash = Hash;
		Line->Note.Reset();
	}
}

void FVoxDubDesk::SetProgress(const FString& Clip, int32 Percent)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && Line->State == EVoxDubTake::Sending)
	{
		Line->Percent = FMath::Clamp(Percent, 0, 100);
	}
}

void FVoxDubDesk::SetSent(const FString& Clip, const FString& Hash)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && Line->State == EVoxDubTake::Sending && (Line->Hash.IsEmpty() || Line->Hash == Hash))
	{
		Line->State = EVoxDubTake::Sent;
		Line->Percent = 100;
		Line->Hash = Hash;
	}
}

void FVoxDubDesk::SetSendFailed(const FString& Clip, const FString& Why)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && Line->State == EVoxDubTake::Sending)
	{
		Line->State = EVoxDubTake::Failed;
		Line->Note = Why;
	}
}

void FVoxDubDesk::SetKnownAtHost(const FString& Clip, const FString& Hash)
{
	FVoxDubLine* Line = FindMutable(Clip);
	if (Line && Line->State == EVoxDubTake::None)
	{
		Line->State = EVoxDubTake::Sent;
		Line->Percent = 100;
		Line->Hash = Hash;
	}
}

int32 FVoxDubDesk::CountSent() const
{
	int32 Count = 0;
	for (const FVoxDubLine& Line : Lines)
	{
		Count += Line.State == EVoxDubTake::Sent ? 1 : 0;
	}
	return Count;
}

bool FVoxDubDesk::HasUnsent() const
{
	return Lines.ContainsByPredicate([](const FVoxDubLine& Line)
	{
		return Line.State == EVoxDubTake::Pending || Line.State == EVoxDubTake::Sending || Line.State == EVoxDubTake::Failed;
	});
}

FString FVoxDubDesk::StateText(const FVoxDubLine& Line)
{
	switch (Line.State)
	{
	case EVoxDubTake::Recording:
		return TEXT("Registro...");
	case EVoxDubTake::Finishing:
		return TEXT("Elaboro...");
	case EVoxDubTake::Pending:
		return TEXT("Da inviare");
	case EVoxDubTake::Sending:
		return FString::Printf(TEXT("Invio %d%%"), Line.Percent);
	case EVoxDubTake::Sent:
		return TEXT("Inviata");
	case EVoxDubTake::Failed:
		return TEXT("Invio fallito: Invio per riprovare");
	default:
		return TEXT("Nessuna take");
	}
}
