#pragma once

#include "CoreMinimal.h"
#include "VoxPieces.generated.h"

// I file della serata a pezzi, con conferma e ripresa: le regole di VoxShow 2D (0.8.39, `takeupload.js` per chi manda
// e `takePiece` di `server.js` per l'host), senza la rete. Il compito 012 le usa per le take che vanno all'host; vanno
// bene anche nell'altra direzione.
//
// Le regole:
//  - ogni pezzo ha la sua conferma, e l'host risponde quanti byte ha di fila dall'inizio (Have);
//  - se la linea cade, chi rientra chiede a che punto si è (un pezzo vuoto) e aspetta la risposta (o la scadenza)
//    prima di mandare altri byte, poi riprende da lì; l'host tiene l'invio per 15 minuti, al massimo 4 aperti per
//    giocatore, e a parte le conferme di quelli finiti (le ultime 64): un invio finito non toglie il posto a uno aperto;
//  - un pezzo ripetuto non fa danni; a file completo la risposta è sempre la stessa (fatto, impronta, misura);
//  - un rifiuto dell'host ferma subito; il resto si riprova da solo fino a 4 minuti.
// Diverso dal 2D: la via è una sola (la connessione del gioco), già affidabile e in ordine. La misura dei pezzi la
// decide chi manda in base alla linea, ma non cambia per gli errori: i problemi di Hamachi del 2D qui non ci sono.
// Il 2D aveva il TCP, che rallenta da solo quando la linea fa coda; qui lo fa FVoxLineRate (compito 016).

/** La risposta dell'host a un pezzo (takePieceAck di VoxShow 2D). */
USTRUCT()
struct VOXSHOW_API FVoxPieceReply
{
	GENERATED_BODY()

	/** I byte che l'host ha di fila dall'inizio. Può essere meno di prima, se l'host ha perso l'invio. */
	UPROPERTY()
	int64 Have = 0;

	UPROPERTY()
	bool bDone = false;

	/** Un rifiuto: non si riprova (battuta non tua, doppiaggio finito, file non valido, pezzo sbagliato). */
	UPROPERTY()
	bool bRefused = false;

	/** Che cosa non va. Senza rifiuto si riprova. */
	UPROPERTY()
	FString Error;

	/** A file finito: impronta (BLAKE3, 40 cifre) e misura di quello che è arrivato. */
	UPROPERTY()
	FString Hash;

	UPROPERTY()
	int64 Size = 0;
};

/**
 * I byte di un file da mandare, che più invii possono condividere: lo stesso video va a tutti gli ospiti (compito 016)
 * e ne resta una copia sola. Possono stare in memoria o essere un file aperto in lettura (mappato), che il sistema
 * legge solo quando serve.
 */
class VOXSHOW_API FVoxPieceBytes
{
public:
	virtual ~FVoxPieceBytes() = default;

	virtual TConstArrayView<uint8> View() const = 0;

	/** Byte già in memoria (una take). */
	static TSharedRef<const FVoxPieceBytes, ESPMode::ThreadSafe> Own(TArray<uint8> Bytes);

	/** Un file su disco, mappato; se il sistema non lo mappa, letto in memoria. Nullo se non si legge o è vuoto. */
	static TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> Open(const FString& File);
};

using FVoxPieceBytesRef = TSharedRef<const FVoxPieceBytes, ESPMode::ThreadSafe>;

struct VOXSHOW_API FVoxPieceSenderTune
{
	/** Byte in viaggio senza conferma. */
	int64 Window = 64 * 1024;
	/** Quanto si aspetta la conferma di un pezzo: Base più la misura a MinRate byte al secondo. */
	double ReplyBase = 5.0;
	double MinRate = 16.0 * 1024.0;
	/** Dopo un errore si aspetta Backoff × (1 + errori di fila, al massimo 4), mai più di 3 s. */
	double Backoff = 0.4;
	/** Oltre questo tempo dall'inizio l'invio è fallito. */
	double Deadline = 240.0;
};

enum class EVoxSendState : uint8
{
	Sending,
	Done,
	Refused,
	Failed,
	Cancelled,
};

/** Chi manda: decide quale pezzo parte, legge le conferme, riprende dopo una caduta. */
class VOXSHOW_API FVoxPieceSender
{
public:
	struct FOut
	{
		/** Il numero del pezzo: la conferma lo ripete. */
		int32 Seq = 0;
		int64 Offset = 0;
		/** Zero: la domanda «a che punto sei?». */
		int32 Bytes = 0;
	};

	FVoxPieceSender(FString InUpload, FString InName, TArray<uint8> InBytes, double Now, const FVoxPieceSenderTune& InTune = {});
	FVoxPieceSender(FString InUpload, FString InName, FVoxPieceBytesRef InBytes, double Now, const FVoxPieceSenderTune& InTune = {});

	/** Il prossimo pezzo da mandare adesso, al massimo MaxBytes; falso se per ora non parte niente. */
	bool Next(double Now, int32 MaxBytes, FOut& Out);

	/** I byte di un pezzo. */
	TConstArrayView<uint8> Slice(const FOut& Piece) const;

	/**
	 * La risposta a un pezzo. Torna quanto ci ha messo, dall'invio alla risposta, se era un pezzo con dei byte di
	 * questo giro (serve a FVoxLineRate); altrimenti -1.
	 */
	double OnReply(int32 Seq, const FVoxPieceReply& Reply, double Now);

	/**
	 * La linea con l'host c'è (o non c'è più). Quando torna dopo essere caduta, la prima cosa è chiedere a che punto
	 * si è. La prima volta no: si parte da zero.
	 */
	void SetLink(bool bUp, double Now);

	void Cancel();

	/** Scadenze (conferme che non arrivano, 4 minuti): Next lo fa già. */
	void Update(double Now);

	/** C'è una domanda «a che punto sei?» senza risposta: intanto non partono byte. */
	bool IsAsking() const { return AskSeq != 0; }

	/** I byte in viaggio senza conferma, al massimo: chi manda lo adatta alla velocità della linea. */
	void SetWindow(int64 InWindow) { Tune.Window = FMath::Max<int64>(InWindow, 1024); }
	int64 GetWindow() const { return Tune.Window; }

	/** I byte mandati e non ancora confermati. */
	int64 GetInAir() const;

	/** Se adesso partirebbero dei byte (non una domanda): chi manda chiede spazio alla linea solo allora. */
	bool HasBytesToSend(double Now) const;

	/** Fin dove si è mandato (confermato o no). */
	int64 GetSentUpTo() const { return SentUpTo; }

	EVoxSendState GetState() const { return State; }
	bool IsSending() const { return State == EVoxSendState::Sending; }
	const FString& GetUpload() const { return Upload; }
	const FString& GetName() const { return Name; }
	int64 GetSize() const { return Bytes->View().Num(); }
	int64 GetHave() const { return Have; }
	const FString& GetHash() const { return Hash; }
	const FString& GetError() const { return Error; }
	int32 GetPieces() const { return Pieces; }
	int32 GetFails() const { return Fails; }
	int32 GetAsks() const { return Asks; }
	/** I byte mandati in tutto, ripetuti compresi. */
	int64 GetBytesSent() const { return BytesSent; }
	/** Il pezzo più grande mandato. */
	int32 GetLargest() const { return Largest; }
	double GetStarted() const { return T0; }
	double GetFinished() const { return T1; }

private:
	struct FFlight
	{
		int64 Offset = 0;
		int32 Bytes = 0;
		double SentAt = 0.0;
	};

	void Rewind(double Now, const FString& Why, bool bAsk, bool bCount);
	void End(EVoxSendState NewState, double Now);

	FString Upload;
	FString Name;
	FVoxPieceBytesRef Bytes;
	FVoxPieceSenderTune Tune;
	EVoxSendState State = EVoxSendState::Sending;
	TMap<int32, FFlight> InFlight;
	int64 Have = 0;
	int64 SentUpTo = 0;
	int32 NextSeq = 1;
	/** Il numero della domanda in viaggio, o 0. */
	int32 AskSeq = 0;
	bool bLinked = false;
	bool bEverLinked = false;
	bool bAsk = false;
	double WaitUntil = 0.0;
	int32 FailsInRow = 0;
	double T0 = 0.0;
	double T1 = 0.0;
	int32 Pieces = 0;
	int32 Fails = 0;
	int32 Asks = 0;
	int64 BytesSent = 0;
	int32 Largest = 0;
	FString Hash;
	FString Error;
	FString LastError;
};

/** Un pezzo arrivato all'host. */
struct VOXSHOW_API FVoxPieceIn
{
	/** Chi lo manda: la stessa chiave anche dopo una caduta (l'id di Steam, o della rete locale). */
	FString Player;
	FString Upload;
	/** Che cosa è: per le take, l'id della battuta. */
	FString Name;
	int64 Size = 0;
	int64 Offset = 0;
	TConstArrayView<uint8> Data;
};

/** Che cosa ne fa l'host di un file arrivato tutto. */
struct VOXSHOW_API FVoxPieceAccepted
{
	bool bOk = false;
	bool bRefused = false;
	FString Error;
	FString Hash;
	int64 Size = 0;
};

/** L'host: tiene gli invii aperti di ogni giocatore e risponde a ogni pezzo. */
class VOXSHOW_API FVoxPieceInbox
{
public:
	/** Le misure di un file che si accetta: quelle delle take, se chi tiene l'inbox non dice altro. */
	int64 MinBytes = 44;
	int64 MaxBytes = 30 * 1024 * 1024;
	static constexpr int64 PieceMax = 64 * 1024;
	static constexpr double KeepSeconds = 15.0 * 60.0;
	static constexpr int32 OpenPerPlayer = 4;
	/** Le conferme degli invii finiti che si tengono per giocatore (una scena ha di rado più battute a testa). */
	static constexpr int32 DonePerPlayer = 64;

	/** Al primo pezzo di un invio: vuoto se va bene, altrimenti il motivo del rifiuto. */
	TFunction<FString(const FString& Player, const FString& Name)> Refusal;

	/** Il file è arrivato tutto. How dice come (pezzi, ripresa, tempo). */
	TFunction<FVoxPieceAccepted(const FString& Player, const FString& Name, TArray<uint8>&& Bytes, const FString& How)> Accept;

	FVoxPieceReply Receive(const FVoxPieceIn& In, double Now);

	/** Gli invii ancora aperti (a metà) e quelli finiti di cui si tiene la conferma. */
	int32 NumOpen(const FString& Player) const;
	int32 NumDone(const FString& Player) const;

	/** Dimentica tutti gli invii (serata nuova). */
	void Clear() { Players.Empty(); }

private:
	struct FUpload
	{
		FString Name;
		int64 Size = 0;
		TArray<uint8> Buf;
		TArray<TPair<int64, int64>> Ranges;
		double T0 = 0.0;
		double At = 0.0;
		int32 Pieces = 0;
		int64 Small = TNumericLimits<int64>::Max();
		bool bResumed = false;
		bool bDone = false;
		FVoxPieceReply Done;
		uint64 Order = 0;
	};

	static int64 HaveOf(const FUpload& Up);
	static FVoxPieceReply Refuse(const FString& Error);
	/** Toglie il più vecchio tra gli invii aperti (bDone falso) o tra quelli finiti. */
	static void DropOldest(TMap<FString, FUpload>& Ups, bool bDone);
	static int32 Count(const TMap<FString, FUpload>& Ups, bool bDone);

	TMap<FString, TMap<FString, FUpload>> Players;
	uint64 Counter = 0;
};

/**
 * Quanto può andare un invio sulla linea, in byte al secondo, da quanto tardano le conferme dei pezzi: come LEDBAT
 * (RFC 6817), che usa la banda libera senza disturbare il resto. Il ritardo di base è il minimo visto nell'ultimo
 * minuto; quello in più è coda sulla linea (il modem di casa che non ce la fa, o i 256 KB/s fissi di una connessione di
 * Steam). All'inizio la velocità sale in fretta, finché non compare la coda; poi sale tanto meno quanto più la coda si
 * avvicina a Target, e appena lo supera scende. Così i file non tolgono posto alla voce, qualunque sia la linea: provato
 * su linee finte da 40 KB/s a 256 KB/s (VoxShow.Rete.Linea), con 40–75 ms di coda in media. Il 2D non ne aveva
 * bisogno: il TCP lo fa da solo.
 */
class VOXSHOW_API FVoxLineRate
{
public:
	struct FTune
	{
		double Start = 64.0 * 1024.0;
		double Min = 16.0 * 1024.0;
		double Max = 512.0 * 1024.0;
		/** La coda che si accetta (ritardo in più sul minimo) prima di rallentare. */
		double Target = 0.06;
		/** Ogni quanto si decide, al minimo; un giro dura almeno quanto il ritardo di base. */
		double Round = 0.1;
		/** Il ritardo di base è il minimo di Buckets intervalli da BucketSeconds. */
		int32 Buckets = 6;
		double BucketSeconds = 10.0;
		/** Coda oltre Target: si rallenta di tanto. */
		double Down = 0.75;
		/** All'inizio, finché la coda resta sotto metà di Target: si accelera di tanto a ogni giro. */
		double Up = 1.25;
		/** Poi: a ogni giro si accelera di Gain × (1 − coda / Target), cioè meno quanto più la coda è vicina a Target. */
		double Gain = 0.05;
	};

	explicit FVoxLineRate(const FTune& InTune = {});

	/** Byte al secondo. */
	double Get() const { return Rate; }

	/** Il tetto di adesso (la parte della linea che il motore lascia ai file). */
	void SetMax(double Max);

	/** In questo giro chi manda avrebbe mandato di più: la velocità lo ha frenato. Solo allora si accelera. */
	void MarkLimited() { bLimited = true; }

	/** Una conferma arrivata: quanto ci ha messo il pezzo, dall'invio alla risposta. */
	void OnDelay(double Delay, double Now);

	/** Il ritardo di base (-1 se non si sa ancora) e la coda dell'ultimo giro. */
	double GetBase() const;
	double GetQueue() const { return LastQueue; }

	/** Quante volte ha rallentato per la coda. */
	int32 GetDowns() const { return Downs; }

	const FTune& GetTune() const { return Tune; }

private:
	FTune Tune;
	double Rate = 0.0;
	double MaxNow = 0.0;
	/** Il minimo di ogni intervallo, il più recente in fondo, con il numero dell'intervallo. */
	TArray<TPair<int64, double>> Mins;
	double RoundStart = -1.0;
	double RoundMin = 0.0;
	double HoldUntil = 0.0;
	bool bStarting = true;
	bool bLimited = false;
	double LastQueue = 0.0;
	int32 Downs = 0;
};
