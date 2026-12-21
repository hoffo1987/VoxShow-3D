#include "Scene/VoxComputerPage.h"

namespace
{
	FVoxComputerButton AskButton(const FString& Id, const FString& Label, EVoxEveningAsk Ask, const FString& A = FString(),
		const FString& B = FString(), int32 N = 0)
	{
		FVoxComputerButton Button;
		Button.Id = Id;
		Button.Label = Label;
		Button.Do = EVoxComputerDo::Ask;
		Button.Ask = Ask;
		Button.A = A;
		Button.B = B;
		Button.N = N;
		return Button;
	}

	FString Percent(int32 Load)
	{
		return FString::Printf(TEXT("%d%%"), Load);
	}

	FString CountLines(int32 N)
	{
		return N == 1 ? FString(TEXT("1 battuta")) : FString::Printf(TEXT("%d battute"), N);
	}

	FString CountCharacters(int32 N)
	{
		return N == 1 ? FString(TEXT("1 personaggio")) : FString::Printf(TEXT("%d personaggi"), N);
	}

	/** Chi ha il personaggio, se è nella serata. */
	const FVoxEveningPlayer* Holder(const FVoxEveningView& View, const FString& Character)
	{
		const FVoxEveningPlayer* Who = View.FindPlayer(View.ClaimOf(Character));
		return Who && Who->bHere ? Who : nullptr;
	}

	/** Quante battute si doppierebbero dando il via adesso (come FVoxEvening::Start). */
	int32 DubbedLines(const FVoxEveningView& View, const FString& Me, int32& Mine)
	{
		int32 Count = 0;
		Mine = 0;
		for (const FVoxEveningClip& Clip : View.Scene.Clips)
		{
			for (const FString& Character : Clip.Characters)
			{
				if (const FVoxEveningPlayer* Who = Holder(View, Character))
				{
					++Count;
					Mine += Who->Key == Me ? 1 : 0;
					break;
				}
			}
		}
		return Count;
	}

	void AddPlayers(FVoxComputerPage& Page, const FVoxEveningView& View, const FString& Me)
	{
		for (const FVoxEveningPlayer& Player : View.Players)
		{
			if (!Player.bHere)
			{
				continue;
			}
			FVoxComputerChip& Chip = Page.Players.AddDefaulted_GetRef();
			Chip.Name = Player.Name;
			Chip.bHost = Player.bHost;
			Chip.bMe = Player.Key == Me;
			switch (View.Phase)
			{
			case EVoxEveningPhase::Attesa:
				if (!View.Scene.IsSet())
				{
					break;
				}
				if (Player.bHasScene)
				{
					Chip.State = TEXT("ha la scena");
					Chip.Tone = EVoxComputerTone::Ready;
				}
				else if (Player.SceneLoad >= 0)
				{
					Chip.State = FString::Printf(TEXT("scena al %s"), *Percent(Player.SceneLoad));
				}
				else
				{
					Chip.State = TEXT("senza scena");
					Chip.Tone = EVoxComputerTone::Missing;
				}
				break;
			case EVoxEveningPhase::Doppiaggio:
			case EVoxEveningPhase::Montaggio:
				if (Player.Lines == 0)
				{
					Chip.State = TEXT("guarda");
				}
				else if (Player.bDone)
				{
					Chip.State = TEXT("finito");
					Chip.Tone = EVoxComputerTone::Ready;
				}
				else
				{
					Chip.State = FString::Printf(TEXT("%d/%d take"), Player.Takes, Player.Lines);
				}
				break;
			default:
				if (Player.ReelLoad >= 100)
				{
					Chip.State = TEXT("rullo pronto");
					Chip.Tone = EVoxComputerTone::Ready;
				}
				else if (Player.ReelLoad >= 0)
				{
					Chip.State = FString::Printf(TEXT("rullo al %s"), *Percent(Player.ReelLoad));
				}
				break;
			}
		}
	}

	FVoxComputerRow SceneRow(const FVoxEveningView& View)
	{
		FVoxComputerRow Row;
		Row.Name = View.Scene.Title;
		Row.Detail = CountLines(View.Scene.Clips.Num()) + TEXT(" · ") + CountCharacters(View.Scene.Characters.Num());
		return Row;
	}

	void Waiting(FVoxComputerPage& Page, const FVoxComputerInput& In, const FVoxEveningView& View, const FVoxEveningPlayer& Me)
	{
		const bool bScene = View.Scene.IsSet();
		if (Me.bHost)
		{
			Page.Left.Title = TEXT("Scene su questo PC");
			Page.Left.Empty = TEXT("Nessun pack su questo PC.");
			const int32 Present = Page.Players.Num();
			const bool bFilter = Present >= 3 && In.bFitRoom;
			if (Present >= 3)
			{
				FVoxComputerButton& Fit = Page.Left.Tools.AddDefaulted_GetRef();
				Fit.Id = TEXT("persala");
				Fit.Label = FString::Printf(TEXT("Per %d in sala"), Present);
				Fit.Do = EVoxComputerDo::FitRoom;
				Fit.bOn = bFilter;
				if (bFilter)
				{
					Page.Left.Empty = FString::Printf(TEXT("Nessuna scena con almeno %d voci."), Present);
				}
			}
			for (const FVoxComputerInput::FPack& Pack : In.Packs)
			{
				if (bFilter && Pack.Voices < Present && Pack.Key != In.ScenePackKey)
				{
					continue;
				}
				FVoxComputerRow& Row = Page.Left.Rows.AddDefaulted_GetRef();
				Row.Name = Pack.Title;
				Row.Detail = CountLines(Pack.Lines) + TEXT(" · ") + CountCharacters(Pack.Characters);
				Row.bOn = bScene && Pack.Key == In.ScenePackKey;
				if (Row.bOn)
				{
					Row.State = TEXT("scelta");
					Row.Tone = EVoxComputerTone::Ready;
				}
				// Una seconda scelta dello stesso pack cancellerebbe il cast già deciso dall'host.
				Row.Click = AskButton(TEXT("scena:") + Pack.Key, Pack.Title, EVoxEveningAsk::Scena, Pack.Key);
				Row.Click.bOn = Row.bOn;
				Row.Click.bEnabled = !Row.bOn;
			}
			// La scena scelta in cima, così si vede senza scorrere; le altre restano nell'ordine dei pack.
			Page.Left.Rows.StableSort([](const FVoxComputerRow& A, const FVoxComputerRow& B) { return A.bOn && !B.bOn; });
		}
		else
		{
			Page.Left.Title = TEXT("La scena");
			Page.Left.Empty = TEXT("L'host non l'ha ancora scelta.");
			if (bScene)
			{
				FVoxComputerRow Row = SceneRow(View);
				if (Me.bHasScene)
				{
					Row.State = TEXT("ce l'hai");
					Row.Tone = EVoxComputerTone::Ready;
				}
				else
				{
					Row.State = Me.SceneLoad >= 0 ? FString::Printf(TEXT("arriva: %s"), *Percent(Me.SceneLoad)) : FString(TEXT("non ce l'hai"));
					Row.Tone = Me.SceneLoad >= 0 ? EVoxComputerTone::Normal : EVoxComputerTone::Missing;
				}
				Page.Left.Rows.Add(Row);
			}
		}

		int32 Mine = 0;
		const int32 Dubbed = DubbedLines(View, In.Me, Mine);
		Page.Right.Title = bScene ? TEXT("Personaggi   ·   Per te ") + CountLines(Mine) : FString(TEXT("Personaggi"));
		Page.Right.Empty = bScene ? TEXT("La scena non ha personaggi.") : TEXT("Prima si sceglie la scena.");
		const bool bPickMenu = Me.bHost && Page.Players.Num() > 1;
		TArray<FString> MyVoices;
		bool bFree = false;
		for (const FVoxEveningCharacter& Character : View.Scene.Characters)
		{
			FVoxComputerRow& Row = Page.Right.Rows.AddDefaulted_GetRef();
			const FVoxEveningPlayer* Who = Holder(View, Character.Name);
			const bool bMine = Who && Who->Key == In.Me;
			Row.Name = Character.Name;
			Row.Detail = CountLines(Character.Lines);
			if (Character.bPreselected)
			{
				Row.Detail += TEXT(" · principale");
			}
			bFree |= !Who;
			if (bMine) { MyVoices.Add(Character.Name); }
			Row.State = !Who ? FString(TEXT("Originale")) : Who->Name;
			Row.Tone = bMine ? EVoxComputerTone::Ready : EVoxComputerTone::Normal;
			Row.bOn = bMine;
			if (bPickMenu)
			{
				// L'host apre il personaggio e sceglie a chi darlo, sé compreso.
				Row.Click.Id = TEXT("personaggio:") + Character.Name;
				Row.Click.Label = Character.Name;
				Row.Click.Do = EVoxComputerDo::Select;
				Row.Click.A = Character.Name;
				Row.Click.bOn = In.Selected == Character.Name;
				if (Row.Click.bOn)
				{
					Row.bOn = true;
					for (const FVoxEveningPlayer& Player : View.Players)
					{
						if (Player.bHere)
						{
							FVoxComputerButton& Choice = Row.Choices.Add_GetRef(AskButton(FString::Printf(TEXT("dai:%s:%s"), *Character.Name, *Player.Key),
								Player.Key == In.Me ? FString(TEXT("A me")) : Player.Name, EVoxEveningAsk::Assegna, Character.Name, Player.Key));
							Choice.bOn = Who == &Player;
						}
					}
					FVoxComputerButton& Nobody = Row.Choices.Add_GetRef(AskButton(FString::Printf(TEXT("dai:%s:"), *Character.Name), TEXT("Originale"),
						EVoxEveningAsk::Assegna, Character.Name));
					Nobody.bOn = Who == nullptr;
				}
			}
			else if (bMine)
			{
				Row.Buttons.Add(AskButton(TEXT("lascio:") + Character.Name, TEXT("Lascia"), EVoxEveningAsk::Lascio, Character.Name));
			}
			else if (!Who)
			{
				Row.Buttons.Add(AskButton(TEXT("prendo:") + Character.Name, TEXT("Prendo"), EVoxEveningAsk::Prendo, Character.Name));
			}
		}

		if (!View.Scene.Characters.IsEmpty())
		{
			// Come la scheda del cast di app.js. L'host da solo sceglie le voci con un clic.
			Page.Right.Summary = MyVoices.IsEmpty() ? FString(TEXT("Scegli le voci che doppi. Le altre restano originali."))
				: MyVoices.Num() > 1 && MyVoices.Num() == View.Scene.Characters.Num() ? FString(TEXT("Doppi tutte le voci."))
				: TEXT("Doppi ") + FString::Join(MyVoices, TEXT(", "));
			auto Tool = [&](const TCHAR* Id, const TCHAR* Label, EVoxComputerDo Action, bool bEnabled = true)
			{
				FVoxComputerButton& Button = Page.Right.Tools.AddDefaulted_GetRef();
				Button.Id = Id;
				Button.Label = Label;
				Button.Do = Action;
				Button.bEnabled = bEnabled;
			};
			if (bPickMenu)
			{
				Tool(TEXT("distribuisci"), TEXT("Distribuisci"), EVoxComputerDo::Distribute, bFree);
				Tool(TEXT("azzera"), TEXT("Azzera"), EVoxComputerDo::ClearCast, !View.Claims.IsEmpty());
			}
			else if (bFree)
			{
				Tool(TEXT("prendotutti"), MyVoices.IsEmpty() ? TEXT("Prendo tutti") : TEXT("Prendo le altre"), EVoxComputerDo::TakeAll);
			}
			else if (!MyVoices.IsEmpty())
			{
				Tool(TEXT("lasciatutti"), TEXT("Lascia tutti"), EVoxComputerDo::LeaveAll);
			}
		}
		if (!Me.bHost)
		{
			Page.Lead = !bScene ? TEXT("L'host sta scegliendo la scena.")
				: !Me.bHasScene ? TEXT("La scena sta arrivando dall'host.")
				: TEXT("Prendi i personaggi che vuoi doppiare.");
			Page.Note = TEXT("Il via lo dà l'host.");
			return;
		}
		Page.Lead = !bScene ? TEXT("Scegli la scena.")
			: Dubbed == 0 ? (bPickMenu ? TEXT("Apri un personaggio e scegli chi lo doppia.") : TEXT("Prendi uno o più personaggi."))
			: TEXT("Scegli il timer e dai il via.");
		Page.OptionsTitle = TEXT("Timer");
		for (const int32 Minutes : VoxComputer::TimerChoices)
		{
			FVoxComputerButton& Option = Page.Options.AddDefaulted_GetRef();
			Option.Id = FString::Printf(TEXT("timer:%d"), Minutes);
			Option.Label = Minutes == 0 ? FString(TEXT("Senza")) : FString::Printf(TEXT("%d min"), Minutes);
			Option.Do = EVoxComputerDo::Timer;
			Option.N = Minutes;
			Option.bOn = In.Minutes == Minutes;
		}
		TArray<FString> Missing;
		for (const FVoxEveningPlayer& Player : View.Players)
		{
			if (Player.bHere && !Player.bHasScene)
			{
				Missing.Add(Player.SceneLoad >= 0 ? FString::Printf(TEXT("%s (%s)"), *Player.Name, *Percent(Player.SceneLoad)) : Player.Name);
			}
		}
		Page.NoteTone = EVoxComputerTone::Missing;
		if (!bScene)
		{
			Page.Note = TEXT("Manca la scena.");
		}
		else if (Missing.Num() > 0)
		{
			Page.Note = FString::Printf(TEXT("Non hanno ancora la scena: %s."), *FString::Join(Missing, TEXT(", ")));
		}
		else if (Dubbed == 0)
		{
			Page.Note = TEXT("Nessuno ha un personaggio.");
		}
		FVoxComputerButton& Go = Page.Actions.Add_GetRef(AskButton(TEXT("via"), TEXT("Via!"), EVoxEveningAsk::Via, FString(), FString(), In.Minutes));
		Go.bPrimary = true;
		Go.bEnabled = Page.Note.IsEmpty();
		if (Go.bEnabled)
		{
			Page.Note = Dubbed == 1 ? FString::Printf(TEXT("Si doppia una battuta su %d."), View.Scene.Clips.Num())
				: FString::Printf(TEXT("Si doppiano %d battute su %d."), Dubbed, View.Scene.Clips.Num());
			Page.NoteTone = EVoxComputerTone::Ready;
		}
	}

	void Dubbing(FVoxComputerPage& Page, const FVoxComputerInput& In, const FVoxEveningView& View, const FVoxEveningPlayer& Me)
	{
		const bool bMontage = View.Phase == EVoxEveningPhase::Montaggio;
		Page.Timer = bMontage ? FVoxRoundTimer() : View.Timer;
		Page.Left.Title = TEXT("I tuoi personaggi");
		Page.Left.Empty = TEXT("Nessuno: in questo giro guardi.");
		for (const FVoxEveningCharacter& Character : View.Scene.Characters)
		{
			if (View.ClaimOf(Character.Name) == In.Me)
			{
				FVoxComputerRow& Row = Page.Left.Rows.AddDefaulted_GetRef();
				Row.Name = Character.Name;
				Row.Detail = CountLines(Character.Lines);
			}
		}
		Page.Right.Title = TEXT("A che punto sono");
		int32 NotDone = 0;
		for (const FVoxEveningPlayer& Player : View.Players)
		{
			if (!Player.bHere)
			{
				continue;
			}
			FVoxComputerRow& Row = Page.Right.Rows.AddDefaulted_GetRef();
			Row.Name = Player.Name;
			Row.bOn = Player.Key == In.Me;
			if (Player.Lines == 0)
			{
				Row.Detail = TEXT("guarda");
				continue;
			}
			Row.Detail = FString::Printf(TEXT("%d take su %s"), Player.Takes, *CountLines(Player.Lines));
			Row.State = Player.bDone ? TEXT("finito") : bMontage ? TEXT("in attesa") : TEXT("doppia");
			Row.Tone = Player.bDone ? EVoxComputerTone::Ready : EVoxComputerTone::Normal;
			NotDone += Player.bDone ? 0 : 1;
		}
		if (Me.Lines == 0)
		{
			Page.Lead = bMontage ? TEXT("Il doppiaggio è chiuso: si aspettano le ultime take.") : TEXT("Non hai battute in questo giro: guarda gli altri.");
		}
		else if (Me.bDone)
		{
			Page.Lead = bMontage ? TEXT("Hai finito: si aspettano gli altri.") : TEXT("Hai finito. Per rifare una battuta, torna a doppiare.");
		}
		else
		{
			Page.Lead = bMontage ? TEXT("Le ultime take partono da sole. Aspetta la conferma dell'host.")
				: TEXT("Al microfono: R registra, O fa sentire l'originale, Invio manda la take.");
		}
		if (NotDone > 0)
		{
			Page.Note = NotDone == 1 ? FString(TEXT("Manca 1 giocatore.")) : FString::Printf(TEXT("Mancano %d giocatori."), NotDone);
		}
		if (Me.bHost)
		{
			Page.Actions.Add(AskButton(TEXT("chiudi"), bMontage ? TEXT("Non aspettare più") : TEXT("Chiudi il doppiaggio"), EVoxEveningAsk::Chiudi));
		}
		if (!bMontage && Me.Lines > 0 && !Me.bDone)
		{
			FVoxComputerButton& Done = Page.Actions.Add_GetRef(AskButton(TEXT("finito"), TEXT("Ho finito"), EVoxEveningAsk::Finito));
			Done.bPrimary = true;
			if (!In.WaitForTake.IsEmpty())
			{
				Done.bEnabled = false;
				Page.Note = In.WaitForTake;
				Page.NoteTone = EVoxComputerTone::Missing;
			}
		}
		else if (Me.Lines > 0 && !bMontage)
		{
			Page.Actions.Add(AskButton(TEXT("nonfinito"), TEXT("Torno a doppiare"), EVoxEveningAsk::NonFinito));
		}
	}

	void Reel(FVoxComputerPage& Page, const FVoxComputerInput& In, const FVoxEveningView& View, const FVoxEveningPlayer& Me)
	{
		Page.Left.Title = TEXT("La scena");
		Page.Left.Rows.Add(SceneRow(View));
		int32 Ready = 0;
		for (const FVoxEveningPlayer& Player : View.Players)
		{
			if (!Player.bHere)
			{
				continue;
			}
			FVoxComputerRow& Row = Page.Right.Rows.AddDefaulted_GetRef();
			Row.Name = Player.Name;
			Row.bOn = Player.Key == In.Me;
			Row.bPilot = true;
			Ready += Player.ReelLoad >= 100;
			Row.State = Player.ReelLoad >= 100 ? FString(TEXT("pronto")) : Player.ReelLoad >= 0 ? Percent(Player.ReelLoad) : FString(TEXT("in arrivo"));
			Row.Tone = Player.ReelLoad >= 100 ? EVoxComputerTone::Ready : EVoxComputerTone::Normal;
		}
		Page.Right.Title = FString::Printf(TEXT("Pronti per la proiezione   %d / %d"), Ready, Page.Right.Rows.Num());
		if (View.Phase == EVoxEveningPhase::Rullo)
		{
			Page.Lead = TEXT("Scendi in platea. L'host monta il rullo in cabina.");
			if (Me.bHost)
			{
				Page.Lead = View.bReelHeld ? TEXT("Guarda il perno superiore del proiettore e premi E per montare il rullo.")
					: TEXT("Vai in cabina. Premi E sul rullo al banco e poi sul perno superiore del proiettore.");
				Page.Actions.Add(AskButton(TEXT("inattesa"), TEXT("Un altro giro"), EVoxEveningAsk::InAttesa));
			}
			return;
		}
		const bool bStopped = !View.bShowWaiting && View.ShowStart <= 0.0;
		Page.Lead = bStopped ? TEXT("Proiezione ferma. Il rullo è ancora sul proiettore.")
			: View.bShowWaiting ? TEXT("Rullo montato. Si parte appena tutti sono pronti, entro un minuto.")
			: In.bFilmEnded ? TEXT("Fine della scena. Il rullo è ancora sul proiettore.") : TEXT("Proiezione in corso. Tutti in platea!");
		if (Me.bHost)
		{
			Page.Actions.Add(AskButton(TEXT("inattesa"), TEXT("Un altro giro"), EVoxEveningAsk::InAttesa));
			if (!View.bShowWaiting && !bStopped && !In.bFilmEnded)
			{
				Page.Actions.Add(AskButton(TEXT("ferma"), TEXT("Ferma"), EVoxEveningAsk::Ferma));
			}
			FVoxComputerButton& Replay = Page.Actions.Add_GetRef(AskButton(TEXT("rivedi"), TEXT("Riguarda"), EVoxEveningAsk::Rivedi));
			Replay.bEnabled = !View.bShowWaiting;
			Replay.bPrimary = Replay.bEnabled;
		}
	}
}

TArray<FString> VoxComputer::CastTargets(const FVoxEveningView& View, const FString& Me, EVoxComputerDo Action)
{
	TArray<FString> Names;
	const auto* Player = View.FindPlayer(Me);
	if (!Player || !Player->bHere || View.Phase != EVoxEveningPhase::Attesa || !View.Scene.IsSet())
	{
		return Names;
	}
	for (const auto& Role : View.Scene.Characters)
	{
		const FString Owner = View.ClaimOf(Role.Name);
		if ((Action == EVoxComputerDo::TakeAll && !Holder(View, Role.Name))
			|| (Action == EVoxComputerDo::LeaveAll && Owner == Me)
			|| (Action == EVoxComputerDo::ClearCast && Player->bHost && !Owner.IsEmpty()))
		{
			Names.Add(Role.Name);
		}
	}
	return Names;
}

TArray<FVoxEveningPair> VoxComputer::Distribute(const FVoxEveningView& View)
{
	// autoDistribute del 2D (app.js). A parità di carico conta l'ordine d'ingresso.
	TArray<FVoxEveningPair> Result;
	if (View.Phase != EVoxEveningPhase::Attesa || !View.Scene.IsSet())
	{
		return Result;
	}
	TArray<TPair<FString, int32>> Load;
	for (const FVoxEveningPlayer& Player : View.Players)
	{
		if (Player.bHere)
		{
			Load.Emplace(Player.Key, 0);
		}
	}
	if (Load.IsEmpty())
	{
		return Result;
	}
	TArray<const FVoxEveningCharacter*> Free;
	bool bMain = false;
	for (const FVoxEveningCharacter& Character : View.Scene.Characters)
	{
		const FString Owner = View.ClaimOf(Character.Name);
		if (auto* Player = Load.FindByPredicate([&Owner](const auto& Entry) { return Entry.Key == Owner; }))
		{
			Player->Value += Character.Lines;
		}
		else
		{
			Free.Add(&Character);
			bMain |= Character.bPreselected;
		}
	}
	Free.StableSort([](const FVoxEveningCharacter& A, const FVoxEveningCharacter& B) { return A.Lines > B.Lines; });
	for (const FVoxEveningCharacter* Character : Free)
	{
		// Finché restano voci principali si distribuiscono solo quelle. Un altro clic assegna le altre.
		if (bMain && !Character->bPreselected)
		{
			continue;
		}
		auto* Best = &Load[0];
		for (auto& Entry : Load)
		{
			if (Entry.Value < Best->Value)
			{
				Best = &Entry;
			}
		}
		Best->Value += Character->Lines;
		Result.Add({ Character->Name, Best->Key });
	}
	return Result;
}

FString VoxComputer::RoomName(const FString& RoomId)
{
	FString Name = RoomId.Replace(TEXT("_"), TEXT(" ")).TrimStartAndEnd();
	if (Name.IsEmpty())
	{
		return TEXT("Stanza");
	}
	Name[0] = FChar::ToUpper(Name[0]);
	return Name;
}

FVoxComputerPage VoxComputer::MakePage(const FVoxComputerInput& In)
{
	FVoxComputerPage Page;
	Page.Heading = RoomName(In.Room);
	if (!In.View)
	{
		Page.Lead = TEXT("Nessuna serata: aprila dal menu (Esc).");
		return Page;
	}
	const FVoxEveningView& View = *In.View;
	Page.SceneKey = View.Scene.Key;
	Page.SceneTitle = View.Scene.Title;
	Page.bInUse = In.bInUse;
	switch (View.Phase)
	{
	case EVoxEveningPhase::Attesa:
		Page.Phase = TEXT("In attesa");
		break;
	case EVoxEveningPhase::Doppiaggio:
		Page.Phase = TEXT("Doppiaggio");
		Page.PhaseTone = EVoxComputerTone::Missing;
		break;
	case EVoxEveningPhase::Montaggio:
		Page.Phase = TEXT("Montaggio");
		break;
	case EVoxEveningPhase::Rullo:
		Page.Phase = View.bReelHeld ? TEXT("Rullo in mano") : TEXT("Rullo pronto");
		Page.PhaseTone = EVoxComputerTone::Ready;
		break;
	case EVoxEveningPhase::Proiezione:
		Page.Phase = View.bShowWaiting ? TEXT("Caricamento") : TEXT("Al cinema");
		Page.PhaseTone = View.bShowWaiting ? EVoxComputerTone::Normal : EVoxComputerTone::Ready;
		break;
	}
	AddPlayers(Page, View, In.Me);
	const FVoxEveningPlayer* Me = View.FindPlayer(In.Me);
	if (!Me)
	{
		Page.Lead = TEXT("L'host non ti conosce ancora: aspetta un momento.");
		return Page;
	}
	const FVoxEveningPlayer* Owner = View.RoomOwner(In.Room);
	if (Owner && Owner->Key != In.Me)
	{
		Page.Lead = FString::Printf(TEXT("È la stanza di %s."), *Owner->Name);
		if (View.Scene.IsSet())
		{
			Page.Left.Title = TEXT("La scena");
			Page.Left.Rows.Add(SceneRow(View));
		}
		return Page;
	}
	Page.bUsable = true;
	if (!Owner)
	{
		Page.Lead = TEXT("Questa stanza è libera.");
		if (!Me->Room.IsEmpty())
		{
			Page.Note = FString::Printf(TEXT("Se la prendi, lasci la %s."), *RoomName(Me->Room).ToLower());
		}
		FVoxComputerButton& Take = Page.Actions.Add_GetRef(AskButton(TEXT("stanza"), TEXT("Prendi questa stanza"), EVoxEveningAsk::Stanza, In.Room));
		Take.bPrimary = true;
		return Page;
	}
	switch (View.Phase)
	{
	case EVoxEveningPhase::Attesa:
		Waiting(Page, In, View, *Me);
		break;
	case EVoxEveningPhase::Doppiaggio:
	case EVoxEveningPhase::Montaggio:
		Dubbing(Page, In, View, *Me);
		break;
	default:
		Reel(Page, In, View, *Me);
		break;
	}
	return Page;
}

TArray<const FVoxComputerButton*> FVoxComputerPage::AllButtons() const
{
	TArray<const FVoxComputerButton*> Buttons;
	for (const FVoxComputerList* List : { &Left, &Right })
	{
		for (const FVoxComputerButton& Tool : List->Tools)
		{
			Buttons.Add(&Tool);
		}
		for (const FVoxComputerRow& Row : List->Rows)
		{
			if (!Row.Click.Id.IsEmpty())
			{
				Buttons.Add(&Row.Click);
			}
			for (const FVoxComputerButton& Button : Row.Buttons)
			{
				Buttons.Add(&Button);
			}
			for (const FVoxComputerButton& Button : Row.Choices)
			{
				Buttons.Add(&Button);
			}
		}
	}
	for (const FVoxComputerButton& Button : Options)
	{
		Buttons.Add(&Button);
	}
	for (const FVoxComputerButton& Button : Actions)
	{
		Buttons.Add(&Button);
	}
	return Buttons;
}

const FVoxComputerButton* FVoxComputerPage::FindButton(const FString& Id) const
{
	for (const FVoxComputerButton* Button : AllButtons())
	{
		if (Button->Id == Id)
		{
			return Button;
		}
	}
	return nullptr;
}

int32 FVoxComputerPage::CountPrimary() const
{
	int32 Count = 0;
	for (const FVoxComputerButton* Button : AllButtons())
	{
		Count += Button->bPrimary ? 1 : 0;
	}
	return Count;
}

FString FVoxComputerPage::Describe() const
{
	auto Button = [](const FVoxComputerButton& B)
	{
		return FString::Printf(TEXT("[%s|%s|%d%d%d]"), *B.Id, *B.Label, B.bPrimary, B.bOn, B.bEnabled);
	};
	auto List = [&Button](const FVoxComputerList& L)
	{
		FString Text = L.Title + TEXT("/") + L.Summary + TEXT("/") + L.Empty + TEXT(":");
		for (const FVoxComputerButton& Tool : L.Tools)
		{
			Text += Button(Tool);
		}
		for (const FVoxComputerRow& Row : L.Rows)
		{
			Text += FString::Printf(TEXT("{%s|%s|%s|%d|%d|%d"), *Row.Name, *Row.Detail, *Row.State, static_cast<int32>(Row.Tone), Row.bOn, Row.bPilot);
			Text += Row.Click.Id.IsEmpty() ? FString() : Button(Row.Click);
			for (const FVoxComputerButton& B : Row.Buttons)
			{
				Text += Button(B);
			}
			for (const FVoxComputerButton& B : Row.Choices)
			{
				Text += Button(B);
			}
			Text += TEXT("}");
		}
		return Text;
	};
	FString Text = FString::Printf(TEXT("%s|%s|%d|%.3f|%d|%s|%d\n"), *Heading, *Phase, static_cast<int32>(PhaseTone),
		Timer.EndSeconds, Timer.Duration, *Lead, bUsable);
	Text += FString::Printf(TEXT("%s|%s|%d\n"), *SceneTitle, *SceneKey, bInUse);
	for (const FVoxComputerChip& Chip : Players)
	{
		Text += FString::Printf(TEXT("(%s|%s|%d|%d%d)"), *Chip.Name, *Chip.State, static_cast<int32>(Chip.Tone), Chip.bHost, Chip.bMe);
	}
	Text += TEXT("\n") + List(Left) + TEXT("\n") + List(Right) + TEXT("\n") + OptionsTitle + TEXT(":");
	for (const FVoxComputerButton& B : Options)
	{
		Text += Button(B);
	}
	Text += FString::Printf(TEXT("\n%s|%d:"), *Note, static_cast<int32>(NoteTone));
	for (const FVoxComputerButton& B : Actions)
	{
		Text += Button(B);
	}
	return Text;
}
