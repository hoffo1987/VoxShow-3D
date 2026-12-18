#include "Scene/VoxScriptPage.h"
#include "Packs/VoxPacks.h"

FVoxScriptPage::FCue FVoxScriptPage::Split(const FString& Caption, const TArray<FString>& Characters, double At)
{
	// splitCaption e timecode di VoxShow 2D (app.js). Il nome scritto nel testo
	// può essere diverso dal personaggio usato per assegnare la battuta.
	FCue Cue;
	Cue.Words = Caption.TrimStartAndEnd();
	int32 Close = INDEX_NONE;
	if (Cue.Words.StartsWith(TEXT("[")) && Cue.Words.FindChar(TEXT(']'), Close) && Close > 1)
	{
		Cue.Name = Cue.Words.Mid(1, Close - 1).TrimStartAndEnd();
		Cue.Words = Cue.Words.Mid(Close + 1).TrimStart();
	}
	if (Cue.Name.IsEmpty()) { Cue.Name = FString::Join(Characters, TEXT(" + ")); }
	if (Cue.Words.IsEmpty()) { Cue.Words = TEXT("Nessuna didascalia"); }
	const double Time = FMath::IsFinite(At) ? FMath::Clamp(At, 0., double(MAX_int32)) : 0.;
	const int32 Seconds = int32(Time);
	Cue.Time = FString::Printf(TEXT("%02d:%02d:%02d:%02d"), Seconds / 3600, Seconds / 60 % 60,
		Seconds % 60, int32((Time - Seconds) * 25.));
	return Cue;
}

FVoxScriptPage FVoxScriptPage::Read(const FVoxDubDesk& Desk, const FVoxDubPack& Pack, const FString& PlayerName)
{
	FVoxScriptPage Page;
	auto Find = [&](int32 Index) -> const FVoxPackClip*
	{
		if (!Desk.GetLines().IsValidIndex(Index)) { return nullptr; }
		const FString& Id = Desk.GetLines()[Index].Clip;
		return Pack.Clips.FindByPredicate([&](const FVoxPackClip& Item) { return Item.Id == Id; });
	};
	auto Cue = [](const FVoxPackClip& Item)
	{
		return Split(Item.Caption, Item.Characters, Item.Timestamps.IsEmpty() ? 0. : Item.Timestamps[0]);
	};
	const FVoxPackClip* Here = Find(Desk.GetIndex());
	if (!Here) { return Page; }
	Page.Title = Pack.Title;
	Page.Player = PlayerName;
	Page.Clip = Here->Id;
	Page.Number = Desk.GetIndex() + 1;
	Page.Total = Desk.Num();
	Page.State = Desk.Current()->State;
	Page.Current = Cue(*Here);
	if (const FVoxPackClip* Later = Find(Desk.GetIndex() + 1)) { Page.Next = Cue(*Later); }
	return Page;
}
