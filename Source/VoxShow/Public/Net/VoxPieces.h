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

	/** Il prossimo pezzo da mandare adesso, al massimo MaxBytes; falso se per ora non parte niente. */
	bool Next(double Now, int32 MaxBytes, FOut& Out);

	/** I byte di un pezzo. */
	TConstArrayView<uint8> Slice(const FOut& Piece) const;

	void OnReply(int32 Seq, const FVoxPieceReply& Reply, double Now);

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

	EVoxSendState GetState() const { return State; }
	bool IsSending() const { return State == EVoxSendState::Sending; }
	const FString& GetUpload() const { return Upload; }
	const FString& GetName() const { return Name; }
	int64 GetSize() const { return Bytes.Num(); }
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
	TArray<uint8> Bytes;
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
	static constexpr int64 MinBytes = 44;
	static constexpr int64 MaxBytes = 30 * 1024 * 1024;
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
