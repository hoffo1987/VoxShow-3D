#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Game/VoxPlayerState.h"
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
 * Sul PC di chi doppia: Send mette la take in coda. I pezzi usano al massimo metà della linea (CurrentNetSpeed della
 * connessione) e mai tanto da saturarla: quando la linea è satura il motore butta la voce e le RPC non affidabili.
 * Una take va all'host per cui è partita: se la connessione cade aspetta, e quando si rientra da lui riprende da dove
 * l'aveva lasciata. Da soli (anche dopo essere usciti) si è host di sé stessi: una take partita lì resta lì.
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

	/** Chi è l'host della via di adesso: il suo indirizzo, o «locale» se è questo PC. Vuoto se non c'è la via. */
	FString GetLinkHost() const;

	FOnVoxTakeSent OnSent;

	/** Quanto della linea va ai pezzi. Il resto resta alla voce e alla serata. */
	static constexpr double LineShare = 0.5;

	// ---------------------------------------------------------------- l'host

	/** Chi può mandare cosa: vuoto se va bene, altrimenti il motivo («questa battuta non è tua»). */
	TFunction<FString(const APlayerState* Player, const FString& Clip)> Policy;

	/** Chi ha messo la Policy: chi la toglie, la toglie solo se è ancora sua. */
	TWeakObjectPtr<const UObject> PolicyOwner;

	FOnVoxTakeArrived OnArrived;

	/** La cartella delle take sull'host. */
	static FString TakeDir();

	/** La chiave di un giocatore: la stessa anche se esce e rientra. */
	static FString PlayerKey(const APlayerState* Player);

	/** Sull'host, quando un giocatore entra (o rientra): le sue take già arrivate tornano nel suo stato. */
	void RestoreTakes(APlayerState* Player);

	/** Sull'host, quando si apre una serata e a ogni via: via le take e gli invii di prima. */
	void NewEvening();

	// ---------------------------------------------------------------- da AVoxFileLink

	void LinkUp(AVoxFileLink* Link);
	void LinkDown(AVoxFileLink* Link);
	void HostPiece(AVoxFileLink* Link, const FString& Upload, const FString& Clip, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data);
	void ClientReply(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply);

private:
	bool Tick(float DeltaTime);
	void Pump(double Now);
	void Finish(const TSharedRef<FVoxPieceSender>& Sender, double Now);
	FVoxPieceAccepted Keep(const FString& Player, const FString& Clip, TArray<uint8>&& Bytes, const FString& How);

	FTSTicker::FDelegateHandle Ticker;

	struct FOutgoing
	{
		TSharedRef<FVoxPieceSender> Sender;
		/** L'host per cui è partita (GetLinkHost); vuoto finché non c'è una via. */
		FString Host;
	};

	TArray<FOutgoing> Outbox;
	TMap<FString, FVoxTakeSent> Sent;
	TWeakObjectPtr<AVoxFileLink> Link;
	double Budget = 0.0;
	double LastPump = 0.0;

	FVoxPieceInbox Inbox;
	TWeakObjectPtr<APlayerState> Receiving;
	/** Per giocatore (PlayerKey), per battuta. */
	TMap<FString, TMap<FString, FVoxTakeArrived>> Arrived;
};
