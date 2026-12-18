#pragma once

#include "CoreMinimal.h"
#include "VoxEvening.generated.h"

struct FVoxDubPack;

/**
 * Le regole della serata (compito 015), che tiene l'host. Vengono dalla sala di VoxShow 2D (server.js 0.9.6:
 * selectPack, claim, startDubbing, done, maybeAllDone, toLobby), ma si doppia tutti insieme, ognuno nella sua stanza
 * (brief, «La serata»). Qui non c'è rete: AVoxGameMode le usa e AVoxGameState le fa vedere a tutti.
 */
UENUM()
enum class EVoxEveningPhase : uint8
{
	/** Si sceglie la scena e il cast. */
	Attesa,
	/** Tutti doppiano le loro battute. */
	Doppiaggio,
	/** Il doppiaggio è finito: si aspettano le ultime take in viaggio e chi è uscito. */
	Montaggio,
	/** L'host ha tutte le take che arriveranno: il rullo è pronto per il proiettore. */
	Rullo,
	/** L'host ha montato il rullo: al cinema, tutti insieme (compito 021). */
	Proiezione,
};

/** Le richieste dei giocatori all'host (AVoxPlayerController::ServerEvening). */
UENUM()
enum class EVoxEveningAsk : uint8
{
	/** A: la chiave del pack sul PC dell'host. Solo l'host. */
	Scena,
	/** A: il personaggio. */
	Prendo,
	Lascio,
	/** A: il personaggio, B: la chiave del giocatore. Solo l'host. */
	Assegna,
	/** N: minuti del timer, 0 nessuno. Solo l'host. */
	Via,
	Finito,
	NonFinito,
	/** Chiude il doppiaggio, o il montaggio. Solo l'host. */
	Chiudi,
	/** Solo l'host. */
	InAttesa,
	/** A: l'impronta della scena che c'è su questo PC, vuota se non c'è. N: quanto ne è arrivato (0–100), -1 se non arriva. */
	HoLaScena,
	/** L'host monta il rullo sul proiettore: la proiezione parte quando tutti i PC sono pronti. Solo l'host. */
	Proietta,
	/** Si rivede da capo, tutti insieme. Solo l'host. */
	Rivedi,
	/** Si ferma la proiezione. Solo l'host. */
	Ferma,
	/** A: l'impronta del rullo. N: quanto è pronto su questo PC (0–100; 100: take e scena pronte per il cinema). */
	HoIlRullo,
	/** A: l'id di una stanza di doppiaggio (AVoxRoom::RoomId), vuoto per lasciare la propria (compito 025). */
	Stanza,
	/** L'host prende il rullo dal banco in cabina. A: l'impronta di questo giro. */
	PrendiRullo,
	/** A: il proprio nome pubblico. La chiave di rete resta quella di chi invia la richiesta. */
	Nome,
};

USTRUCT()
struct VOXSHOW_API FVoxEveningCharacter
{
	GENERATED_BODY()

	UPROPERTY()
	FString Name;

	/** Quante battute ha nella scena. */
	UPROPERTY()
	int32 Lines = 0;

	UPROPERTY()
	bool bPreselected = false;
};

USTRUCT()
struct VOXSHOW_API FVoxEveningClip
{
	GENERATED_BODY()

	UPROPERTY()
	FString Id;

	UPROPERTY()
	TArray<FString> Characters;

	/** Quando si dice la prima volta, in secondi del video. */
	UPROPERTY()
	double At = 0.0;
};

/** La scena scelta dall'host, come la vedono tutti. */
USTRUCT()
struct VOXSHOW_API FVoxEveningScene
{
	GENERATED_BODY()

	/** La chiave del pack sul PC dell'host: sugli altri PC può essere diversa. */
	UPROPERTY()
	FString Key;

	UPROPERTY()
	FString Title;

	/**
	 * L'impronta della scena: battute, tempi e personaggi, non la cartella né il titolo. Due PC hanno la stessa scena
	 * se l'impronta è la stessa.
	 */
	UPROPERTY()
	FString Print;

	UPROPERTY()
	TArray<FVoxEveningCharacter> Characters;

	/** Nell'ordine della scena. */
	UPROPERTY()
	TArray<FVoxEveningClip> Clips;

	bool IsSet() const { return !Print.IsEmpty(); }
	const FVoxEveningClip* FindClip(const FString& Id) const;
	bool HasCharacter(const FString& Name) const;

	/** La scena di un pack di questo PC. */
	static FVoxEveningScene FromPack(const FVoxDubPack& Pack);
};

/** Una coppia: personaggio → giocatore, battuta → giocatore, battuta → impronta della take. */
USTRUCT()
struct VOXSHOW_API FVoxEveningPair
{
	GENERATED_BODY()

	UPROPERTY()
	FString A;

	UPROPERTY()
	FString B;
};

/** Un giocatore della serata come lo vedono tutti. */
USTRUCT()
struct VOXSHOW_API FVoxEveningPlayer
{
	GENERATED_BODY()

	/** UVoxTakeMail::PlayerKey: l'id unico, uguale anche dopo essere usciti e rientrati. */
	UPROPERTY()
	FString Key;

	UPROPERTY()
	FString Name;

	UPROPERTY()
	bool bHost = false;

	UPROPERTY()
	bool bHere = true;

	/** Ha la scena sul suo PC (stessa impronta). */
	UPROPERTY()
	bool bHasScene = false;

	/** Quanto della scena gli è arrivato dall'host, da 0 a 100; -1 se non la sta prendendo (compito 016). */
	UPROPERTY()
	int32 SceneLoad = -1;

	/** Le sue battute in questo giro; zero: guarda. */
	UPROPERTY()
	int32 Lines = 0;

	/** Quante delle sue battute hanno la take all'host. */
	UPROPERTY()
	int32 Takes = 0;

	/** Ha detto di aver finito, con le take già tutte all'host. */
	UPROPERTY()
	bool bDone = false;

	/** Quanto è pronto il rullo sul suo PC, da 0 a 100 (100: si può proiettare); -1 se non si sa (compito 021). */
	UPROPERTY()
	int32 ReelLoad = -1;

	/** La sua stanza di doppiaggio (AVoxRoom::RoomId), vuota se non ne ha una (compito 025). */
	UPROPERTY()
	FString Room;
};

/** Il conto alla rovescia sul computer e sul telo usa lo stesso orologio dell'host. */
USTRUCT()
struct VOXSHOW_API FVoxRoundTimer
{
	GENERATED_BODY()

	UPROPERTY()
	double EndSeconds = 0.0;

	UPROPERTY()
	int32 Duration = 0;

	int32 SecondsLeft(double ServerTime) const
	{
		// Subito dopo il via la stima dell'ora sul client può essere ancora indietro.
		return FMath::CeilToInt32(FMath::Clamp(EndSeconds - ServerTime, 0.0, static_cast<double>(Duration)));
	}
};

/** Tutto lo stato della serata: AVoxGameState lo replica così com'è. */
USTRUCT()
struct VOXSHOW_API FVoxEveningView
{
	GENERATED_BODY()

	UPROPERTY()
	EVoxEveningPhase Phase = EVoxEveningPhase::Attesa;

	UPROPERTY()
	FVoxEveningScene Scene;

	UPROPERTY()
	TArray<FVoxEveningPlayer> Players;

	/** Personaggio → chiave del giocatore. */
	UPROPERTY()
	TArray<FVoxEveningPair> Claims;

	/** Battuta → chiave del giocatore che la doppia (solo le battute assegnate), fissato al via. */
	UPROPERTY()
	TArray<FVoxEveningPair> Assign;

	/** Il rullo, nell'ordine della scena: battuta → impronta della take, vuota se resta l'originale. */
	UPROPERTY()
	TArray<FVoxEveningPair> Reel;

	/** L'impronta del rullo (giro, battute e take), vuota se non c'è: chi dice «ho il rullo» dice quale. */
	UPROPERTY()
	FString ReelPrint;

	/** Durante Rullo, false sul banco e true nella mano dell'host. In Proiezione è sul perno. */
	UPROPERTY()
	bool bReelHeld = false;

	/**
	 * Quando si sente lo zero della scena al cinema, sull'orologio dell'host (FPlatformTime dell'host, UVoxHostClock);
	 * zero se la proiezione non va (compito 021).
	 */
	UPROPERTY()
	double ShowStart = 0.0;

	/** Cresce a ogni partenza e a ogni fermata della proiezione: chi la vede cambiare riparte o si ferma. */
	UPROPERTY()
	int32 ShowPlay = 0;

	/** Il rullo è montato e si aspetta che tutti i PC siano pronti. */
	UPROPERTY()
	bool bShowWaiting = false;

	/** Fine del timer, in secondi del server (GetServerWorldTimeSeconds); zero se non c'è. */
	UPROPERTY()
	FVoxRoundTimer Timer;

	/** Quante volte si è dato il via in questa serata. */
	UPROPERTY()
	int32 Round = 0;

	/** Cresce a ogni cambiamento. */
	UPROPERTY()
	int32 Rev = 0;

	const FVoxEveningPlayer* FindPlayer(const FString& Key) const;
	FString ClaimOf(const FString& Character) const;
	FString OwnerOf(const FString& Clip) const;
	/** Le battute di un giocatore in questo giro, nell'ordine della scena. */
	TArray<FString> LinesOf(const FString& Key) const;
	FString NameOf(const FString& Key) const;
	/** Chi ha questa stanza di doppiaggio ed è nella partita; nullo se è libera. */
	const FVoxEveningPlayer* RoomOwner(const FString& Room) const;

	static const TCHAR* PhaseName(EVoxEveningPhase Phase);
};

/**
 * «Ho finito» sul PC di chi doppia (UVoxEveningClient): vale per una serata (UVoxTakeMail::GetSendEvening) e un giro,
 * parte quando le take di quella serata sono tutte all'host, si rimanda ogni ResendSeconds finché l'host non lo
 * conferma, e si consuma alla conferma o con «non ho finito». Una serata o un giro diversi la buttano via.
 */
struct VOXSHOW_API FVoxDoneIntent
{
	static constexpr double ResendSeconds = 2.0;

	void Request(const FString& InEvening, int32 InRound);
	void Cancel() { bWant = false; }
	bool IsWanted() const { return bWant; }

	/**
	 * Se mandare «ho finito» adesso. bConfirmed: per l'host questo PC ha già finito (o non c'è niente da finire).
	 * bSending: ci sono take di questa serata ancora in viaggio.
	 */
	bool Poll(const FString& InEvening, int32 InRound, bool bConfirmed, bool bSending, double Now);

private:
	FString Evening;
	int32 Round = -1;
	bool bWant = false;
	double LastSent = -1000.0;
};

/** Le regole, sull'host. Ogni richiesta risponde vuoto se va bene, altrimenti il perché (in italiano). */
class VOXSHOW_API FVoxEvening
{
public:
	/** Dopo la fine del doppiaggio: quanto si aspettano le take ancora in viaggio. */
	static constexpr double LateTakesSeconds = 90.0;
	/** Con il rullo montato: quanto si aspetta chi non è ancora pronto, prima di partire senza (entra in corsa). */
	static constexpr double ShowWaitSeconds = 60.0;
	/** Dal via allo zero della scena: i tre bip, come in VoxShow 2D (startAt = adesso + 3,5 s). */
	static constexpr double ShowLead = 3.5;
	/** Quanto si aspetta chi è uscito con delle battute, prima di andare avanti senza di lui. */
	static constexpr double AwaySeconds = 60.0;
	static constexpr int32 MaxMinutes = 120;

	/** Le righe del registro, senza «serata:» davanti. */
	TFunction<void(const FString&)> Log;

	/** L'orologio dell'host per la proiezione (FPlatformTime::Seconds se non c'è): le prove ne mettono uno finto. */
	TFunction<double()> ShowClock;

	const FVoxEveningView& View() const { return State; }

	// Chi c'è. Now è in secondi del server.
	static FString CleanNickname(const FString& Text);
	void Join(const FString& Key, const FString& Name, bool bHost, double Now);
	void Rename(const FString& Key, const FString& Requested);
	void Leave(const FString& Key, double Now);
	void SetHasScene(const FString& Key, const FString& Print, int32 Load = -1);

	// Le richieste. By è la chiave di chi chiede.
	FString SelectScene(const FString& By, const FVoxEveningScene& Scene);
	/** To vuoto: per sé. bRelease: lo lascia (o l'host lo toglie). Solo l'host dà un personaggio a un altro. */
	FString Claim(const FString& By, const FString& Character, const FString& To, bool bRelease);
	FString Start(const FString& By, int32 Minutes, double Now);
	FString Done(const FString& By, bool bDone, double Now);
	FString EndDubbing(const FString& By, double Now);
	FString BackToWaiting(const FString& By);
	FString PickUpReel(const FString& By);
	/** Il rullo sul proiettore (compito 021): la proiezione parte quando tutti i PC presenti sono pronti. */
	FString MountReel(const FString& By, double Now);
	FString ReplayShow(const FString& By);
	FString StopShow(const FString& By);
	/** Quanto è pronto il rullo sul PC di Key (Print: l'impronta del rullo che ha). */
	void SetReelLoad(const FString& Key, const FString& Print, int32 Load);
	/**
	 * La stanza di doppiaggio di By (compito 025), in ogni fase; Room vuota: la lascia. Una stanza è di un giocatore
	 * solo; quella di chi è uscito la può prendere un altro. Che Room sia una stanza di doppiaggio lo guarda l'host.
	 */
	FString TakeRoom(const FString& By, const FString& Room);

	/** La Policy delle take (UVoxTakeMail): vuoto se la take di Clip da Key si tiene. */
	FString TakeRefusal(const FString& Key, const FString& Clip) const;
	/** Una take arrivata all'host. Ignorata se non conta per questo giro. */
	void TakeArrived(const FString& Key, const FString& Clip, const FString& Hash, double Now);

	/** Il timer e le attese: va chiamato spesso (qualche volta al secondo). */
	void Update(double Now);

private:
	FVoxEveningPlayer* Find(const FString& Key);
	bool IsHost(const FString& Key) const;
	void Changed();
	void Say(const FString& Text) const;
	void RecountTakes();
	void EnterMontage(const FString& Why, double Now);
	void EnterReel();
	void StartShow(const FString& Why);
	void ClearShow();
	double ClockNow() const;

	FVoxEveningView State;
	/** Battuta → (giocatore, impronta) in questo giro. */
	TMap<FString, TPair<FString, FString>> Takes;
	/** Quando è uscito chi non c'è, in secondi del server. */
	TMap<FString, double> LeftAt;
	double MontageStart = 0.0;
	/** Quando si è montato il rullo, in secondi del server. */
	double MountedAt = 0.0;
};
