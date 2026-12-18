#pragma once

#include "CoreMinimal.h"

/** A che punto è la take di una battuta, sul PC di chi doppia: gli stati del registratore di VoxShow 2D (app.js, Dub). */
enum class EVoxDubTake : uint8
{
	/** Nessuna take: alla fine resta l'originale. */
	None,
	/** Si registra (o si aspetta il silenzio nella stanza). */
	Recording,
	/** La take si rifinisce. */
	Finishing,
	/** Fatta, da riascoltare e mandare. */
	Pending,
	/** In viaggio verso l'host. */
	Sending,
	/** L'host ce l'ha. */
	Sent,
	/** L'invio non è andato: si rimanda con Invio. */
	Failed,
};

/** Una battuta di chi doppia e la sua take. */
struct FVoxDubLine
{
	FString Clip;
	EVoxDubTake State = EVoxDubTake::None;
	/** Lo stato prima di registrare: se la take nuova non si fa, si torna lì (la take di prima resta). */
	EVoxDubTake Before = EVoxDubTake::None;
	/** L'ultima take mandata, che Backspace deve ritrovare anche dopo più rifacimenti. */
	EVoxDubTake Submitted = EVoxDubTake::None;
	FString SubmittedHash;
	/** Quanto ne è arrivato all'host, da 0 a 100, durante l'invio. */
	int32 Percent = 0;
	/** L'impronta della take mandata (UVoxTakeMail::TakeHash). */
	FString Hash;
	/** L'ultima cosa da dire su questa take: un avviso della rifinitura o perché non è andata. */
	FString Note;
};

/** Cosa fa Invio (goNext di VoxShow 2D). */
enum class EVoxDubEnter : uint8
{
	/** Niente: la take si sta ancora facendo. */
	Wait,
	/** Alla battuta dopo. */
	Next,
	/** All'ultima si è saltata una take da inviare o riprovare. Ritorna a quella battuta. */
	Review,
	/** Era l'ultima: «ho finito». */
	Done,
};

/**
 * Il registratore della stanza di doppiaggio (compito 025), senza mondo e senza rete: le battute di chi doppia
 * nell'ordine della scena, quella di adesso, lo stato di ogni take e «ho finito». Lo usa UVoxDubbing, che registra,
 * fa riascoltare e manda; le regole sono quelle di VoxShow 2D 0.9.6 (app.js: recStart, recStop, goNext, goPrev, dropTake).
 */
class VOXSHOW_API FVoxDubDesk
{
public:
	/**
	 * Le battute, nell'ordine della scena. Quelle che c'erano già tengono la loro take; si resta sulla stessa battuta se
	 * c'è ancora, altrimenti si torna alla prima. Battute diverse da prima tolgono «ho finito».
	 */
	void SetLines(const TArray<FString>& Clips);
	void Clear();

	int32 Num() const { return Lines.Num(); }
	int32 GetIndex() const { return Index; }
	const TArray<FVoxDubLine>& GetLines() const { return Lines; }
	const FVoxDubLine* Current() const { return Lines.IsValidIndex(Index) ? &Lines[Index] : nullptr; }
	const FVoxDubLine* Find(const FString& Clip) const;
	bool IsLast() const { return Lines.Num() > 0 && Index == Lines.Num() - 1; }
	bool IsBusy() const;

	/** Le frecce: falso se non si muove (alla fine, all'inizio, o con una take che si sta facendo). Indietro ritira «ho finito». */
	bool Next();
	bool Prev();

	/** R: comincia una take della battuta di adesso (anche al posto di una già fatta). Ritira «ho finito». */
	bool StartRecording();
	/** La registrazione è finita e la take si rifinisce. */
	void Finishing(const FString& Clip);
	/** La take è pronta. Note: l'avviso della rifinitura («Troppo basso…»), o vuoto. */
	void Recorded(const FString& Clip, const FString& Note);
	/** La take non si è fatta: la battuta torna com'era, con il perché. */
	void RecordFailed(const FString& Clip, const FString& Why);
	/** Backspace: via la take fatta e non mandata. Falso se non ce n'è una. */
	bool Drop();

	/**
	 * Invio: bOutSend dice se mandare la take di adesso, poi si passa alla battuta dopo.
	 * All'ultima, prima di «ho finito», si torna alle take saltate con le frecce.
	 */
	EVoxDubEnter Enter(bool& bOutSend);
	/** La take di Clip parte (Invio, o Riprova dopo un invio fallito). */
	void Sending(const FString& Clip, const FString& Hash);

	// Come va l'invio, da UVoxTakeMail. Contano solo per una take in viaggio (una nuova, non ancora mandata, resta com'è).
	void SetProgress(const FString& Clip, int32 Percent);
	void SetSent(const FString& Clip, const FString& Hash);
	void SetSendFailed(const FString& Clip, const FString& Why);
	/** L'host ha già una take di questa battuta (si è rientrati): vale solo per una battuta che qui non ha una take. */
	void SetKnownAtHost(const FString& Clip, const FString& Hash);

	bool IsDone() const { return bDone; }
	void SetDone(bool bInDone) { bDone = bInDone; }

	int32 CountSent() const;
	/** Una take fatta e non ancora all'host (da mandare, in viaggio o fallita). */
	bool HasUnsent() const;

	/** Le parole del registratore di VoxShow 2D per una take. */
	static FString StateText(const FVoxDubLine& Line);

private:
	FVoxDubLine* FindMutable(const FString& Clip);

	TArray<FVoxDubLine> Lines;
	int32 Index = 0;
	bool bDone = false;
};
