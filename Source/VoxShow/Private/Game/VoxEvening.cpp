#include "Game/VoxEvening.h"

#include "HAL/PlatformTime.h"
#include "Hash/Blake3.h"
#include "Packs/VoxPacks.h"

// ---------------------------------------------------------------- la scena

const FVoxEveningClip* FVoxEveningScene::FindClip(const FString& Id) const
{
	return Clips.FindByPredicate([&Id](const FVoxEveningClip& Clip) { return Clip.Id == Id; });
}

bool FVoxEveningScene::HasCharacter(const FString& Name) const
{
	return Characters.ContainsByPredicate([&Name](const FVoxEveningCharacter& Character) { return Character.Name == Name; });
}

FVoxEveningScene FVoxEveningScene::FromPack(const FVoxDubPack& Pack)
{
	FVoxEveningScene Scene;
	Scene.Key = Pack.Key;
	Scene.Title = Pack.Title;
	for (const FVoxPackCharacter& Character : Pack.Characters)
	{
		FVoxEveningCharacter& Out = Scene.Characters.AddDefaulted_GetRef();
		Out.Name = Character.Name;
		Out.Lines = Character.Lines;
		Out.bPreselected = Character.bPreselected;
	}
	// L'impronta: battute, tempi al millesimo e personaggi. Non il titolo né la cartella, che cambiano da un PC all'altro.
	FString Canon;
	for (const FVoxPackClip& Clip : Pack.Clips)
	{
		FVoxEveningClip& Out = Scene.Clips.AddDefaulted_GetRef();
		Out.Id = Clip.Id;
		Out.Characters = Clip.Characters;
		Out.At = Clip.Timestamps.Num() > 0 ? Clip.Timestamps[0] : 0.0;
		Canon += Clip.Id;
		Canon += TEXT('\t');
		for (const double Time : Clip.Timestamps)
		{
			Canon += FString::Printf(TEXT("%lld,"), static_cast<long long>(FMath::RoundToDouble(Time * 1000.0)));
		}
		Canon += TEXT('\t');
		Canon += FString::Join(Clip.Characters, TEXT("\x1f"));
		Canon += TEXT('\n');
	}
	if (Scene.Clips.Num() > 0)
	{
		const FTCHARToUTF8 Utf8(*Canon);
		Scene.Print = LexToString(FBlake3::HashBuffer(Utf8.Get(), Utf8.Length())).Left(32);
	}
	return Scene;
}

// ---------------------------------------------------------------- lo stato

const FVoxEveningPlayer* FVoxEveningView::FindPlayer(const FString& Key) const
{
	return Players.FindByPredicate([&Key](const FVoxEveningPlayer& Player) { return Player.Key == Key; });
}

FString FVoxEveningView::ClaimOf(const FString& Character) const
{
	const FVoxEveningPair* Pair = Claims.FindByPredicate([&Character](const FVoxEveningPair& P) { return P.A == Character; });
	return Pair ? Pair->B : FString();
}

FString FVoxEveningView::OwnerOf(const FString& Clip) const
{
	const FVoxEveningPair* Pair = Assign.FindByPredicate([&Clip](const FVoxEveningPair& P) { return P.A == Clip; });
	return Pair ? Pair->B : FString();
}

TArray<FString> FVoxEveningView::LinesOf(const FString& Key) const
{
	TArray<FString> Lines;
	for (const FVoxEveningClip& Clip : Scene.Clips)
	{
		if (!Key.IsEmpty() && OwnerOf(Clip.Id) == Key)
		{
			Lines.Add(Clip.Id);
		}
	}
	return Lines;
}

FString FVoxEveningView::NameOf(const FString& Key) const
{
	const FVoxEveningPlayer* Player = FindPlayer(Key);
	return Player ? Player->Name : Key;
}

const FVoxEveningPlayer* FVoxEveningView::RoomOwner(const FString& Room) const
{
	if (Room.IsEmpty())
	{
		return nullptr;
	}
	return Players.FindByPredicate([&Room](const FVoxEveningPlayer& Player) { return Player.bHere && Player.Room == Room; });
}

void FVoxDoneIntent::Request(const FString& InEvening, int32 InRound)
{
	if (bWant && Evening == InEvening && Round == InRound)
	{
		return;
	}
	Evening = InEvening;
	Round = InRound;
	bWant = true;
	LastSent = -1000.0;
}

bool FVoxDoneIntent::Poll(const FString& InEvening, int32 InRound, bool bConfirmed, bool bSending, double Now)
{
	if (!bWant)
	{
		return false;
	}
	// Di un'altra serata o di un altro giro: non vale più. Confermato dall'host: fatto.
	if (InEvening != Evening || InRound != Round || bConfirmed)
	{
		bWant = false;
		return false;
	}
	if (bSending || Now - LastSent < ResendSeconds)
	{
		return false;
	}
	LastSent = Now;
	return true;
}

const TCHAR* FVoxEveningView::PhaseName(EVoxEveningPhase Phase)
{
	switch (Phase)
	{
	case EVoxEveningPhase::Attesa: return TEXT("attesa");
	case EVoxEveningPhase::Doppiaggio: return TEXT("doppiaggio");
	case EVoxEveningPhase::Montaggio: return TEXT("montaggio");
	case EVoxEveningPhase::Rullo: return TEXT("rullo");
	case EVoxEveningPhase::Proiezione: return TEXT("proiezione");
	}
	return TEXT("?");
}

// ---------------------------------------------------------------- le regole

FVoxEveningPlayer* FVoxEvening::Find(const FString& Key)
{
	return State.Players.FindByPredicate([&Key](const FVoxEveningPlayer& Player) { return Player.Key == Key; });
}

bool FVoxEvening::IsHost(const FString& Key) const
{
	const FVoxEveningPlayer* Player = State.FindPlayer(Key);
	return Player && Player->bHost;
}

void FVoxEvening::Changed()
{
	++State.Rev;
}

void FVoxEvening::Say(const FString& Text) const
{
	if (Log)
	{
		Log(Text);
	}
}

FString FVoxEvening::CleanNickname(const FString& Text)
{
	// Come nickname di app.js. Il nome compare su una sola riga, anche se incollato.
	FString Name = Text.TrimStartAndEnd().Left(24);
	for (TCHAR& C : Name)
	{
		if (C < TEXT(' ') || C == 0x7f || C == 0x2028 || C == 0x2029) { C = TEXT(' '); }
	}
	// Su Windows il limite può cadere fra le due unità UTF-16 di un carattere.
	if (!Name.IsEmpty() && Name[Name.Len()-1] >= 0xd800 && Name[Name.Len()-1] <= 0xdbff)
	{
		Name.LeftChopInline(1);
	}
	return Name.TrimEnd();
}

namespace
{
	// uniqueNick di server.js. Si tengono anche i nomi di chi può rientrare.
	FString UniqueNickname(const FVoxEveningView& View, const FString& Key, const FString& Requested)
	{
		FString Base = FVoxEvening::CleanNickname(Requested);
		if (Base.IsEmpty()) { Base = TEXT("Giocatore"); }
		FString Result = Base;
		int32 Number = 2;
		while (View.Players.ContainsByPredicate([&](const FVoxEveningPlayer& Player)
		{
			return Player.Key != Key && Player.Name.Equals(Result, ESearchCase::IgnoreCase);
		}))
		{
			Result = FString::Printf(TEXT("%s %d"), *Base, Number++);
		}
		return Result;
	}
}

void FVoxEvening::Rename(const FString& Key, const FString& Requested)
{
	FVoxEveningPlayer* Player = Find(Key);
	if (!Player || !Player->bHere) { return; }
	const FString Name = UniqueNickname(State, Key, Requested);
	if (Player->Name != Name)
	{
		Player->Name = Name;
		Changed();
	}
}

void FVoxEvening::Join(const FString& Key, const FString& Requested, bool bHost, double Now)
{
	if (Key.IsEmpty())
	{
		return;
	}
	const FString Name = UniqueNickname(State, Key, Requested);
	if (FVoxEveningPlayer* Known = Find(Key))
	{
		Known->bHere = true;
		Known->Name = Name;
		Known->bHost = Known->bHost || bHost;
		LeftAt.Remove(Key);
		Say(Known->Lines > 0 && State.Phase != EVoxEveningPhase::Attesa
			? FString::Printf(TEXT("%s è rientrato e ritrova le sue %d battute (%d take)"), *Name, Known->Lines, Known->Takes)
			: FString::Printf(TEXT("%s è rientrato"), *Name));
	}
	else
	{
		FVoxEveningPlayer& Player = State.Players.AddDefaulted_GetRef();
		Player.Key = Key;
		Player.Name = Name;
		Player.bHost = bHost;
		// Chi entra a doppiaggio cominciato guarda fino alla scena dopo (brief, «La serata», punto 1).
		Player.bDone = State.Phase != EVoxEveningPhase::Attesa;
		Say(State.Phase == EVoxEveningPhase::Attesa
			? FString::Printf(TEXT("%s è entrato%s"), *Name, bHost ? TEXT(" (host)") : TEXT(""))
			: FString::Printf(TEXT("%s è entrato a %s cominciato: guarda fino alla scena dopo"), *Name, FVoxEveningView::PhaseName(State.Phase)));
	}
	Changed();
}

void FVoxEvening::Leave(const FString& Key, double Now)
{
	FVoxEveningPlayer* Player = Find(Key);
	if (!Player || !Player->bHere)
	{
		return;
	}
	Player->bHere = false;
	Player->bHasScene = false;
	// I pezzi restano sul PC dell'ospite. Al rientro sarà lui a comunicare il progresso effettivo.
	Player->SceneLoad = -1;
	// Al rientro il suo PC dice di nuovo a che punto è il rullo.
	Player->ReelLoad = -1;
	LeftAt.Add(Key, Now);
	const bool bWaited = (State.Phase == EVoxEveningPhase::Doppiaggio || State.Phase == EVoxEveningPhase::Montaggio) && Player->Lines > 0 && !Player->bDone;
	Say(bWaited
		? FString::Printf(TEXT("%s è uscito: lo aspetto al massimo %.0f s, poi le sue battute senza take restano originali"), *Player->Name, AwaySeconds)
		: FString::Printf(TEXT("%s è uscito"), *Player->Name));
	Changed();
}

void FVoxEvening::SetHasScene(const FString& Key, const FString& Print, int32 Load)
{
	FVoxEveningPlayer* Player = Find(Key);
	if (!Player)
	{
		return;
	}
	const bool bHas = State.Scene.IsSet() && Print == State.Scene.Print;
	const int32 NewLoad = bHas || !State.Scene.IsSet() ? -1 : FMath::Clamp(Load, -1, 100);
	if (Player->bHasScene != bHas)
	{
		Player->bHasScene = bHas;
		Player->SceneLoad = NewLoad;
		Say(FString::Printf(TEXT("%s %s la scena"), *Player->Name, bHas ? TEXT("ha") : TEXT("non ha")));
		Changed();
	}
	else if (Player->SceneLoad != NewLoad)
	{
		// Solo a che punto è: niente nel registro.
		Player->SceneLoad = NewLoad;
		Changed();
	}
}

FString FVoxEvening::SelectScene(const FString& By, const FVoxEveningScene& Scene)
{
	if (!IsHost(By))
	{
		return TEXT("La scena la sceglie l'host.");
	}
	if (State.Phase != EVoxEveningPhase::Attesa)
	{
		return TEXT("La scena si sceglie in attesa.");
	}
	if (!Scene.IsSet())
	{
		return TEXT("Questa scena non ha battute.");
	}
	State.Scene = Scene;
	// Nessuna assegnazione automatica: ognuno sceglie i suoi personaggi (come in 2D).
	State.Claims.Reset();
	for (FVoxEveningPlayer& Player : State.Players)
	{
		Player.bHasScene = false;
		Player.SceneLoad = -1;
	}
	Say(FString::Printf(TEXT("l'host ha scelto «%s»: %d battute, %d personaggi"), *Scene.Title, Scene.Clips.Num(), Scene.Characters.Num()));
	Changed();
	return FString();
}

FString FVoxEvening::Claim(const FString& By, const FString& Character, const FString& To, bool bRelease)
{
	if (State.Phase != EVoxEveningPhase::Attesa || !State.Scene.IsSet())
	{
		return TEXT("I personaggi si scelgono in attesa.");
	}
	if (!State.Scene.HasCharacter(Character))
	{
		return FString::Printf(TEXT("Nella scena non c'è «%s»."), *Character);
	}
	const FVoxEveningPlayer* Asker = State.FindPlayer(By);
	if (!Asker)
	{
		return TEXT("L'host non ti conosce ancora.");
	}
	const FString Current = State.ClaimOf(Character);
	auto Set = [this, &Character](const FString& Key)
	{
		State.Claims.RemoveAll([&Character](const FVoxEveningPair& Pair) { return Pair.A == Character; });
		if (!Key.IsEmpty())
		{
			State.Claims.Add(FVoxEveningPair{ Character, Key });
		}
		Changed();
	};
	if (Asker->bHost)
	{
		if (bRelease)
		{
			if (!Current.IsEmpty())
			{
				Set(FString());
				Say(FString::Printf(TEXT("l'host toglie %s a %s"), *Character, *State.NameOf(Current)));
			}
			return FString();
		}
		const FString Target = To.IsEmpty() ? By : To;
		const FVoxEveningPlayer* Who = State.FindPlayer(Target);
		if (!Who || !Who->bHere)
		{
			return TEXT("Quel giocatore non è nella serata.");
		}
		Set(Target);
		Say(Target == By ? FString::Printf(TEXT("%s prende %s"), *Asker->Name, *Character)
			: FString::Printf(TEXT("l'host dà %s a %s"), *Character, *Who->Name));
		return FString();
	}
	if (!To.IsEmpty() && To != By)
	{
		return TEXT("Solo l'host dà i personaggi agli altri.");
	}
	if (bRelease)
	{
		if (Current == By)
		{
			Set(FString());
			Say(FString::Printf(TEXT("%s lascia %s"), *Asker->Name, *Character));
		}
		return FString();
	}
	const FVoxEveningPlayer* Holder = State.FindPlayer(Current);
	if (!Current.IsEmpty() && Current != By && Holder && Holder->bHere)
	{
		return FString::Printf(TEXT("%s l'ha già preso %s."), *Character, *Holder->Name);
	}
	Set(By);
	Say(FString::Printf(TEXT("%s prende %s"), *Asker->Name, *Character));
	return FString();
}

FString FVoxEvening::Start(const FString& By, int32 Minutes, double Now)
{
	if (!IsHost(By))
	{
		return TEXT("Il via lo dà l'host.");
	}
	if (State.Phase != EVoxEveningPhase::Attesa)
	{
		return TEXT("Si comincia dall'attesa.");
	}
	if (!State.Scene.IsSet())
	{
		return TEXT("Prima si sceglie la scena.");
	}
	if (Minutes < 0 || Minutes > MaxMinutes)
	{
		return FString::Printf(TEXT("Il timer va da 0 (nessuno) a %d minuti."), MaxMinutes);
	}
	TArray<FString> Missing;
	for (const FVoxEveningPlayer& Player : State.Players)
	{
		if (Player.bHere && !Player.bHasScene)
		{
			Missing.Add(Player.Name);
		}
	}
	if (Missing.Num() > 0)
	{
		return FString::Printf(TEXT("Non hanno ancora la scena: %s."), *FString::Join(Missing, TEXT(", ")));
	}
	// Ogni battuta va a chi ha il primo dei suoi personaggi, se è nella serata (startDubbing di 2D). Chi è uscito non
	// blocca: la sua battuta resta originale.
	TArray<FVoxEveningPair> Assign;
	for (const FVoxEveningClip& Clip : State.Scene.Clips)
	{
		for (const FString& Character : Clip.Characters)
		{
			const FString Who = State.ClaimOf(Character);
			const FVoxEveningPlayer* Player = State.FindPlayer(Who);
			if (Player && Player->bHere)
			{
				Assign.Add(FVoxEveningPair{ Clip.Id, Who });
				break;
			}
		}
	}
	if (Assign.Num() == 0)
	{
		return TEXT("Nessuno ha preso un personaggio: sceglietene almeno uno.");
	}
	State.Assign = MoveTemp(Assign);
	State.Reel.Reset();
	State.Timer.Duration = Minutes * 60;
	State.Timer.EndSeconds = Minutes > 0 ? Now + State.Timer.Duration : 0.0;
	++State.Round;
	Takes.Reset();
	int32 Dubbers = 0;
	for (FVoxEveningPlayer& Player : State.Players)
	{
		Player.Lines = State.LinesOf(Player.Key).Num();
		Player.Takes = 0;
		Player.bDone = Player.Lines == 0;
		Dubbers += Player.Lines > 0 ? 1 : 0;
	}
	State.Phase = EVoxEveningPhase::Doppiaggio;
	Say(FString::Printf(TEXT("si comincia «%s» (giro %d): %d battute da doppiare su %d, a %d giocatori%s"), *State.Scene.Title, State.Round,
		State.Assign.Num(), State.Scene.Clips.Num(), Dubbers,
		Minutes > 0 ? *FString::Printf(TEXT(", timer di %d minuti"), Minutes) : TEXT("")));
	Changed();
	return FString();
}

FString FVoxEvening::Done(const FString& By, bool bDone, double Now)
{
	FVoxEveningPlayer* Player = Find(By);
	if (!Player)
	{
		return TEXT("L'host non ti conosce ancora.");
	}
	const bool bDubbing = State.Phase == EVoxEveningPhase::Doppiaggio;
	if (!bDubbing && !(State.Phase == EVoxEveningPhase::Montaggio && bDone))
	{
		return bDone ? TEXT("Il doppiaggio non è in corso.") : TEXT("Il doppiaggio è terminato.");
	}
	if (Player->Lines == 0 || Player->bDone == bDone)
	{
		return FString();
	}
	Player->bDone = bDone;
	Say(bDone ? FString::Printf(TEXT("%s ha finito: %d take su %d battute"), *Player->Name, Player->Takes, Player->Lines)
		: FString::Printf(TEXT("%s torna a doppiare"), *Player->Name));
	Changed();
	Update(Now);
	return FString();
}

FString FVoxEvening::EndDubbing(const FString& By, double Now)
{
	if (!IsHost(By))
	{
		return TEXT("Il doppiaggio lo chiude l'host.");
	}
	if (State.Phase == EVoxEveningPhase::Doppiaggio)
	{
		EnterMontage(TEXT("l'ha chiuso l'host"), Now);
		Update(Now);
		return FString();
	}
	if (State.Phase == EVoxEveningPhase::Montaggio)
	{
		Say(TEXT("l'host non aspetta più"));
		EnterReel();
		return FString();
	}
	return TEXT("Il doppiaggio non è in corso.");
}

FString FVoxEvening::BackToWaiting(const FString& By)
{
	if (!IsHost(By))
	{
		return TEXT("In attesa si torna quando lo dice l'host.");
	}
	if (State.Phase == EVoxEveningPhase::Attesa)
	{
		return FString();
	}
	State.Phase = EVoxEveningPhase::Attesa;
	State.Assign.Reset();
	State.Reel.Reset();
	State.ReelPrint.Reset();
	State.Timer = FVoxRoundTimer();
	ClearShow();
	Takes.Reset();
	for (FVoxEveningPlayer& Player : State.Players)
	{
		Player.Lines = 0;
		Player.Takes = 0;
		Player.bDone = false;
		Player.ReelLoad = -1;
	}
	Say(FString::Printf(TEXT("si torna in attesa con «%s»: il cast resta, si può cambiare"), *State.Scene.Title));
	Changed();
	return FString();
}

FString FVoxEvening::TakeRefusal(const FString& Key, const FString& Clip) const
{
	switch (State.Phase)
	{
	case EVoxEveningPhase::Attesa:
		return TEXT("il doppiaggio non è cominciato");
	case EVoxEveningPhase::Rullo:
	case EVoxEveningPhase::Proiezione:
		return TEXT("il doppiaggio è terminato");
	default:
		break;
	}
	if (Key.IsEmpty() || State.OwnerOf(Clip) != Key)
	{
		return TEXT("questa battuta non è tua");
	}
	const FVoxEveningPlayer* Player = State.FindPlayer(Key);
	if (State.Phase == EVoxEveningPhase::Montaggio && Player && Player->bDone)
	{
		return TEXT("il doppiaggio è terminato");
	}
	return FString();
}

void FVoxEvening::TakeArrived(const FString& Key, const FString& Clip, const FString& Hash, double Now)
{
	if (!TakeRefusal(Key, Clip).IsEmpty())
	{
		return;
	}
	Takes.Add(Clip, TPair<FString, FString>(Key, Hash));
	RecountTakes();
	Changed();
}

void FVoxEvening::RecountTakes()
{
	for (FVoxEveningPlayer& Player : State.Players)
	{
		Player.Takes = 0;
	}
	for (const TPair<FString, TPair<FString, FString>>& Take : Takes)
	{
		if (FVoxEveningPlayer* Player = Find(Take.Value.Key))
		{
			++Player->Takes;
		}
	}
}

void FVoxEvening::Update(double Now)
{
	// Il rullo montato parte quando tutti i PC presenti sono pronti; chi non lo è dopo ShowWaitSeconds entra in corsa.
	if (State.Phase == EVoxEveningPhase::Proiezione && State.bShowWaiting)
	{
		TArray<FString> NotReady;
		for (const FVoxEveningPlayer& Player : State.Players)
		{
			if (Player.bHere && Player.ReelLoad < 100)
			{
				NotReady.Add(Player.Name);
			}
		}
		if (NotReady.Num() == 0)
		{
			StartShow(TEXT("tutti sono pronti"));
		}
		else if (Now - MountedAt >= ShowWaitSeconds)
		{
			StartShow(FString::Printf(TEXT("dopo %.0f s non aspetto più %s, entra in corsa"), ShowWaitSeconds, *FString::Join(NotReady, TEXT(", "))));
		}
	}
	// Chi ha battute ha finito se l'ha detto, o se è uscito da più di AwaySeconds.
	auto Settled = [this, Now](const FVoxEveningPlayer& Player)
	{
		if (Player.Lines == 0 || Player.bDone)
		{
			return true;
		}
		const double* Left = LeftAt.Find(Player.Key);
		return !Player.bHere && Left && Now - *Left >= AwaySeconds;
	};
	if (State.Phase == EVoxEveningPhase::Doppiaggio)
	{
		if (State.Timer.EndSeconds > 0.0 && Now >= State.Timer.EndSeconds)
		{
			EnterMontage(TEXT("tempo scaduto"), Now);
		}
		else if (State.Players.FilterByPredicate(Settled).Num() == State.Players.Num())
		{
			EnterMontage(TEXT("tutti hanno finito"), Now);
		}
	}
	if (State.Phase == EVoxEveningPhase::Montaggio)
	{
		if (State.Players.FilterByPredicate(Settled).Num() == State.Players.Num())
		{
			EnterReel();
		}
		else if (Now - MontageStart >= LateTakesSeconds)
		{
			TArray<FString> Late;
			for (const FVoxEveningPlayer& Player : State.Players)
			{
				if (!Settled(Player))
				{
					Late.Add(Player.Name);
				}
			}
			Say(FString::Printf(TEXT("dopo %.0f s non aspetto più %s"), LateTakesSeconds, *FString::Join(Late, TEXT(", "))));
			EnterReel();
		}
	}
}

void FVoxEvening::EnterMontage(const FString& Why, double Now)
{
	State.Phase = EVoxEveningPhase::Montaggio;
	State.Timer = FVoxRoundTimer();
	MontageStart = Now;
	Say(FString::Printf(TEXT("fine del doppiaggio (%s): %d take su %d battute, aspetto le ultime"), *Why, Takes.Num(), State.Assign.Num()));
	Changed();
}

void FVoxEvening::EnterReel()
{
	State.Phase = EVoxEveningPhase::Rullo;
	State.Reel.Reset();
	ClearShow();
	int32 WithTake = 0;
	// L'impronta del rullo: il giro, la scena e la take di ogni battuta. Chi dice «ho il rullo» dice quale.
	FString Canon = FString::Printf(TEXT("%d\n%s\n"), State.Round, *State.Scene.Print);
	for (const FVoxEveningClip& Clip : State.Scene.Clips)
	{
		const TPair<FString, FString>* Take = Takes.Find(Clip.Id);
		State.Reel.Add(FVoxEveningPair{ Clip.Id, Take ? Take->Value : FString() });
		WithTake += Take ? 1 : 0;
		Canon += FString::Printf(TEXT("%s=%s\n"), *Clip.Id, Take ? *Take->Value : TEXT(""));
	}
	const FTCHARToUTF8 Utf8(*Canon);
	State.ReelPrint = LexToString(FBlake3::HashBuffer(Utf8.Get(), Utf8.Length())).Left(24);
	for (FVoxEveningPlayer& Player : State.Players)
	{
		Player.ReelLoad = -1;
	}
	Say(FString::Printf(TEXT("il rullo è pronto: %d take, %d battute originali"), WithTake, State.Reel.Num() - WithTake));
	Changed();
}

// ---------------------------------------------------------------- la proiezione (compito 021)

double FVoxEvening::ClockNow() const
{
	return ShowClock ? ShowClock() : FPlatformTime::Seconds();
}

void FVoxEvening::ClearShow()
{
	State.bReelHeld = false;
	State.ShowStart = 0.0;
	State.bShowWaiting = false;
	MountedAt = 0.0;
}

void FVoxEvening::StartShow(const FString& Why)
{
	State.bShowWaiting = false;
	State.ShowStart = ClockNow() + ShowLead;
	++State.ShowPlay;
	Say(FString::Printf(TEXT("la proiezione di «%s» parte tra %.1f s (%s)"), *State.Scene.Title, ShowLead, *Why));
	Changed();
}

FString FVoxEvening::PickUpReel(const FString& By)
{
	if (!IsHost(By))
	{
		return TEXT("Il rullo lo prende l'host.");
	}
	if (State.Phase != EVoxEveningPhase::Rullo || State.bReelHeld)
	{
		return TEXT("Sul banco non c'è un rullo da prendere.");
	}
	State.bReelHeld = true;
	Changed();
	return FString();
}

FString FVoxEvening::MountReel(const FString& By, double Now)
{
	if (!IsHost(By))
	{
		return TEXT("Il rullo lo monta l'host.");
	}
	if (State.Phase == EVoxEveningPhase::Proiezione)
	{
		return TEXT("Il rullo è già sul proiettore.");
	}
	if (State.Phase != EVoxEveningPhase::Rullo)
	{
		return TEXT("Il rullo non è ancora pronto.");
	}
	if (!State.bReelHeld)
	{
		return TEXT("Prima prendi il rullo dal banco in cabina.");
	}
	State.bReelHeld = false;
	State.Phase = EVoxEveningPhase::Proiezione;
	State.bShowWaiting = true;
	State.ShowStart = 0.0;
	MountedAt = Now;
	Say(TEXT("l'host ha montato il rullo: si parte quando tutti sono pronti"));
	Changed();
	Update(Now);
	return FString();
}

FString FVoxEvening::ReplayShow(const FString& By)
{
	if (!IsHost(By))
	{
		return TEXT("Si rivede quando lo dice l'host.");
	}
	if (State.Phase != EVoxEveningPhase::Proiezione)
	{
		return TEXT("Il rullo non è sul proiettore.");
	}
	if (State.bShowWaiting)
	{
		// La prima partenza aspetta ancora i PC (o il minuto): rivedere non la anticipa (compito 021, revisione di Astra).
		return TEXT("La proiezione parte quando tutti hanno il rullo.");
	}
	StartShow(TEXT("l'host rivede da capo"));
	return FString();
}

FString FVoxEvening::StopShow(const FString& By)
{
	if (!IsHost(By))
	{
		return TEXT("La proiezione la ferma l'host.");
	}
	if (State.Phase != EVoxEveningPhase::Proiezione)
	{
		return TEXT("Il rullo non è sul proiettore.");
	}
	if (State.bShowWaiting)
	{
		// Non si può saltare il caricamento iniziale con Ferma seguito da Riguarda.
		return TEXT("La proiezione parte quando tutti hanno il rullo.");
	}
	if (State.ShowStart <= 0.0)
	{
		return FString();
	}
	ClearShow();
	++State.ShowPlay;
	Say(TEXT("l'host ha fermato la proiezione"));
	Changed();
	return FString();
}

FString FVoxEvening::TakeRoom(const FString& By, const FString& Room)
{
	FVoxEveningPlayer* Player = Find(By);
	if (!Player)
	{
		return TEXT("non sei nella serata");
	}
	if (Player->Room == Room)
	{
		return FString();
	}
	if (const FVoxEveningPlayer* Owner = State.RoomOwner(Room))
	{
		return FString::Printf(TEXT("la stanza %s è di %s"), *Room, *Owner->Name);
	}
	for (FVoxEveningPlayer& Other : State.Players)
	{
		if (!Room.IsEmpty() && Other.Key != By && Other.Room == Room)
		{
			// Chi è uscito la perde: al rientro ne prende un'altra.
			Say(FString::Printf(TEXT("%s non c'è: la sua stanza %s passa a %s"), *Other.Name, *Room, *Player->Name));
			Other.Room.Reset();
		}
	}
	Say(Room.IsEmpty() ? FString::Printf(TEXT("%s lascia la stanza %s"), *Player->Name, *Player->Room)
		: FString::Printf(TEXT("%s prende la stanza %s"), *Player->Name, *Room));
	Player->Room = Room;
	Changed();
	return FString();
}

void FVoxEvening::SetReelLoad(const FString& Key, const FString& Print, int32 Load)
{
	FVoxEveningPlayer* Player = Find(Key);
	if (!Player || State.ReelPrint.IsEmpty() || Print != State.ReelPrint)
	{
		return;
	}
	const int32 NewLoad = FMath::Clamp(Load, -1, 100);
	if (Player->ReelLoad == NewLoad)
	{
		return;
	}
	if (NewLoad == 100)
	{
		Say(FString::Printf(TEXT("%s ha il rullo pronto"), *Player->Name));
	}
	Player->ReelLoad = NewLoad;
	Changed();
}
