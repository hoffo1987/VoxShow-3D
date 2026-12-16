#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Game/VoxPlayerState.h"
#include "Net/VoxLine.h"
#include "Net/VoxPieces.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VoxTakeMail.generated.h"

class AVoxFileLink;
class APlayerState;

/** Com'è finito l'invio di una take, sul PC di chi l'ha mandata. */
struct VOXSHOW_API FVoxTakeSent
{
	FString Clip;
	EVoxSendState State = EVoxSendState::Sending;
	FString Hash;
	FString Error;
	int64 Bytes = 0;
	double Seconds = 0.0;
	int32 Pieces = 0;
	int32 Asks = 0;
	int64 BytesSent = 0;
};

DECLARE_MULTICAST_DELEGATE_OneParam(FOnVoxTakeSent, const FVoxTakeSent&);
DECLARE_MULTICAST_DELEGATE_TwoParams(FOnVoxTakeArrived, APlayerState*, const FVoxTakeArrived&);

/**
 * Le take in rete (compito 012), come in VoxShow 2D: ogni take parte appena è pronta e va all'host a pezzi, con
 * conferma e ripresa (FVoxPieceSender), e l'host la tiene (FVoxPieceInbox).
 *
 * Sul PC di chi doppia: Send mette la take in coda, e ne tiene una copia in TakeDir per il cinema (compito 021). I pezzi vanno alla velocità che la linea permette (FVoxLine: al
 * massimo metà della connessione del motore, mai tanto da saturarla, e meno se le conferme cominciano a tardare).
 * Una take va alla serata in cui è partita (l'id che porta AVoxFileLink), anche se parte mentre la connessione è
 * caduta: aspetta, e quando si rientra in quella serata riprende da dove l'aveva lasciata. In un'altra serata non
 * manda un byte, anche se l'host ha lo stesso indirizzo. Da soli (anche dopo essere usciti) si è host di sé stessi, in
 * una serata a parte: una take partita lì resta lì.
 *
 * Sull'host: Policy decide chi può mandare cosa (il cast e la fase della serata: la mette AVoxGameMode, compito 015). Una take arrivata
 * finisce in Saved/Serata/Take/<impronta>.wav e nello stato del giocatore (AVoxPlayerState::GetTakes), che lo fa vedere
 * a tutti; l'host se le ricorda anche se il giocatore esce e rientra.
 */
UCLASS()
class VOXSHOW_API UVoxTakeMail : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVoxTakeMail* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	// ---------------------------------------------------------------- chi manda

	/** Manda una take all'host. Una take nuova della stessa battuta prende il posto di quella che sta ancora andando. */
	void Send(const FString& Clip, TArray<uint8> Wav);

	/** L'invio di una battuta, se c'è ancora (in viaggio); nullo se finito o mai partito. */
	const FVoxPieceSender* FindSending(const FString& Clip) const;

	/** Com'è finito l'ultimo invio di una battuta. */
	const FVoxTakeSent* FindSent(const FString& Clip) const;

	/** Se c'è la via con un host (da soli: sé stessi). */
	bool HasLink() const;

	/** Se ci sono take ancora in viaggio (anche in attesa di rientrare). */
	bool IsSending() const { return Outbox.Num() > 0; }

	/** Se ci sono take in viaggio verso questa serata: quelle rimaste a metà in un'altra non contano. */
	bool IsSendingTo(const FString& Evening) const;

	/** Chi è l'host della via di adesso: il suo indirizzo, o «locale» se è questo PC. Vuoto se non c'è la via. */
	FString GetLinkHost() const;

	/** La serata della via di adesso, o dell'ultima che c'era se è caduta: lì va una take che parte ora. */
	const FString& GetSendEvening() const { return LastEvening; }

	/** Per le prove: fa come se la via fosse caduta (la connessione resta, ma non passa niente fino alla prossima via). */
	void SimulateLinkLost();

	FOnVoxTakeSent OnSent;

	/** La linea verso l'host (per le prove: velocità e ritardi). */
	const FVoxLine& GetLine() const { return Line; }

	// ---------------------------------------------------------------- l'host

	/** Chi può mandare cosa: vuoto se va bene, altrimenti il motivo («questa battuta non è tua»). */
	TFunction<FString(const APlayerState* Player, const FString& Clip)> Policy;

	/** Chi ha messo la Policy: chi la toglie, la toglie solo se è ancora sua. */
	TWeakObjectPtr<const UObject> PolicyOwner;

	FOnVoxTakeArrived OnArrived;

	/** La cartella delle take, sull'host e (le proprie e quelle del rullo, compito 021) sugli altri PC. */
	static FString TakeDir();

	/** L'impronta di una take: le prime 40 cifre del suo BLAKE3. È il nome del suo file e quello che sta nel rullo. */
	static FString TakeHash(const TArray<uint8>& Wav);

	/** Il file di una take con questa impronta (TakeDir/<impronta>.wav). */
	static FString TakeFile(const FString& Hash);

	/**
	 * Scrive una take nel suo file (TakeFile), se non c'è già giusta: un file con quel nome ma con altri byte (una take
	 * troncata, rimasta da prima) si sostituisce. Prima in un file a parte, poi al suo posto. Vero solo se alla fine nel
	 * file ci sono proprio questi byte: la stessa lunghezza non basta (compito 021, revisione di Astra). Legge e scrive
	 * il disco: da un altro thread, o con take piccole.
	 */
	static bool StoreTake(const TArray<uint8>& Wav, const FString& Hash);

	/** Vero se nel file c'è proprio la take con questa impronta. */
	static bool IsTakeStored(const FString& Hash);

	/** La chiave di un giocatore: la stessa anche se esce e rientra. */
	static FString PlayerKey(const APlayerState* Player);

	/** Sull'host, quando un giocatore entra (o rientra): le sue take già arrivate tornano nel suo stato. */
	void RestoreTakes(APlayerState* Player);

	/**
	 * Sull'host, quando si apre una serata (o si torna da soli), prima che entri chiunque (AVoxGameMode::InitGame): un id
	 * nuovo, e via le take e gli invii della serata di prima.
	 */
	void NewEvening();

	/**
	 * Sull'host, a un giro nuovo della stessa serata (compito 015): via le take e gli invii di prima, ma la serata resta
	 * quella (chi è dentro ha già la sua via).
	 */
	void ForgetTakes();

	/** La serata di questo PC come host (un GUID); le vie la portano a chi entra. */
	const FString& GetEveningId() const { return EveningId; }

	// ---------------------------------------------------------------- da AVoxFileLink

	void LinkUp(AVoxFileLink* Link);
	void LinkDown(AVoxFileLink* Link);
	void HostPiece(AVoxFileLink* Link, const FString& Upload, const FString& Clip, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data);
	void ClientReply(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply);

private:
	bool Tick(float DeltaTime);
	void Pump(double Now);
	static void KeepCopy(const TArray<uint8>& Wav);
	void Finish(const TSharedRef<FVoxPieceSender>& Sender, double Now);
	FVoxPieceAccepted Keep(const FString& Player, const FString& Clip, TArray<uint8>&& Bytes, const FString& How);

	FTSTicker::FDelegateHandle Ticker;

	struct FOutgoing
	{
		TSharedRef<FVoxPieceSender> Sender;
		/** La serata per cui è partita: va solo lì. */
		FString Evening;
	};

	TArray<FOutgoing> Outbox;
	TMap<FString, FVoxTakeSent> Sent;
	TWeakObjectPtr<AVoxFileLink> Link;
	/** La serata della via di adesso (vuota senza via) e l'ultima che c'è stata. */
	FString LinkEvening;
	FString LastEvening;
	FVoxLine Line;

	FVoxPieceInbox Inbox;
	FString EveningId;
	TWeakObjectPtr<APlayerState> Receiving;
	/** Per giocatore (PlayerKey), per battuta. */
	TMap<FString, TMap<FString, FVoxTakeArrived>> Arrived;
};
