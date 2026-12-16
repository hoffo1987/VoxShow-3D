#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Net/VoxLine.h"
#include "Net/VoxPieces.h"
#include "Net/VoxSceneFiles.h"
#include "Packs/VoxPacks.h"
#include "Packs/VoxVideo.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VoxSceneMail.generated.h"

class AVoxFileLink;

/** A che punto è la scena su questo PC, quando arriva dall'host. */
enum class EVoxSceneFetch : uint8
{
	/** Niente da prendere. */
	None,
	/** Si chiede l'elenco all'host (che magari la sta ancora preparando). */
	Asking,
	/** Si guarda cosa c'è già (scene ricevute prima, file uguali nei pack di questo PC). */
	Checking,
	/** Arrivano i file. */
	Receiving,
	/** Si rileggono i pack: tra poco la serata la vede. */
	Finishing,
	Done,
	Failed,
};

/**
 * La scena a chi non ce l'ha (compito 016), come in VoxShow 2D (server.js: i file della scena per impronta;
 * localpack.js: quello che c'è già non si scarica).
 *
 * Sull'host: quando si sceglie la scena (AVoxGameMode, compito 015) si prepara l'elenco dei file del pack, con misura e
 * impronta, il video già convertito (lo stesso MP4 muto che usa l'host) e, se il pack non ha la musica, il suono del
 * video a parte (AAC). A chi lo chiede manda l'elenco, poi i file che gli mancano, a pezzi con conferma e ripresa
 * (FVoxPieceSender), sulla via di ogni giocatore (AVoxFileLink) e alla velocità che la sua linea permette (FVoxLine). Lo
 * stesso file va a tutti da una copia sola (FVoxPieceBytes).
 *
 * Sull'ospite: la serata (UVoxEveningClient) chiama Want quando la scena scelta non c'è. Si guarda cosa c'è già: i file
 * arrivati prima, quelli uguali (stessa impronta) nei pack di questo PC, e lo stesso video di partenza, che allora si
 * converte qui invece di scaricarlo. Il resto lo manda l'host. La scena si mette insieme in FVoxPacks::ArrivingDir e,
 * finita, passa in FVoxPacks::ReceivedDir; i pack si rileggono e la serata la trova (stessa impronta). Se la
 * connessione cade, al rientro si richiede l'elenco e i file a metà riprendono da dove erano.
 *
 * Il rullo (compito 021) passa di qui allo stesso modo: l'host offre le take del rullo (HostReel, con l'impronta del
 * rullo al posto di quella della scena), ogni PC chiede quelle che non ha in UVoxTakeMail::TakeDir (WantReel: il nome
 * di ogni file è l'impronta della take, che si controlla all'arrivo) e le tiene lì. Non serve un elenco: il rullo
 * arriva a tutti con lo stato della serata.
 *
 * Il registro: «scena-rete: …».
 */
UCLASS()
class VOXSHOW_API UVoxSceneMail : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVoxSceneMail* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	// ---------------------------------------------------------------- l'host

	/** La scena della serata è cambiata (nullo: nessuna). Si prepara subito, prima che qualcuno la chieda. */
	void HostScene(const FVoxDubPack* Pack);

	/** Una serata nuova: via la scena preparata e gli invii. */
	void NewEvening();

	/** Per le prove: l'elenco della scena preparata (bReady falso finché non è pronta). */
	const FVoxSceneManifest* GetHostManifest() const;

	/** Per le prove: la linea verso un giocatore (UVoxTakeMail::PlayerKey), se gli si sta mandando qualcosa. */
	const FVoxLine* FindGuestLine(const FString& PlayerKey) const;

	/** Il rullo della serata (compito 021): le take (impronte) che gli altri PC possono chiedere. Print vuota: nessuno. */
	void HostReel(const FString& Print, const TArray<FString>& TakeHashes);

	// ---------------------------------------------------------------- l'ospite

	/**
	 * La scena della serata, uguale a quella dell'host, su questo PC: va chiamata spesso, finché non è pronta. Un pack di
	 * qui con le stesse battute vale solo se ha anche gli stessi file (musica, video, audio delle battute): se no la
	 * scena si mette insieme dall'host, con i file uguali presi da qui (compito 021, revisione di Astra).
	 */
	void Want(const FString& Print, const FString& Title);

	/** La scena c'è (o non serve più): quello che si stava prendendo si ferma, e l'host smette di mandarlo. */
	void NotNeeded(const FString& Print);

	EVoxSceneFetch GetFetchState() const { return Fetch.State; }
	const FString& GetFetchPrint() const { return Fetch.Print; }
	const FString& GetFetchError() const { return Fetch.Error; }

	/** A scena pronta (Done): il pack da usare, uno di qui uguale all'host o quello arrivato (FVoxPacks::ReceivedKey). */
	FString GetFetchPackKey() const;

	/** A scena pronta: vero se è un pack di qui, uguale file per file a quello dell'host (niente si è scaricato). */
	bool IsFetchLocal() const { return !Fetch.LocalKey.IsEmpty(); }

	/** Perché l'host non può mandare la scena (il suo video non si converte...): vuoto se la manda. */
	const FString& GetFetchHostError() const { return Fetch.HostError; }

	/** Da 0 a 1 mentre arriva; -1 se non si sta prendendo niente. */
	float GetFetchProgress() const;

	/** Per le prove: quanti byte sono arrivati dall'host e quanti ne servivano. */
	int64 GetBytesReceived() const { return Fetch.BytesIn; }
	int64 GetBytesWanted() const { return Fetch.BytesWanted; }

	/** Per le prove: l'elenco dell'host, quanti file sono venuti dai pack di qui e se il video si è convertito qui. */
	const FVoxSceneManifest& GetFetchManifest() const { return Fetch.Manifest; }
	int32 GetReused() const { return Fetch.Reused; }
	bool IsVideoLocal() const { return Fetch.LocalVideo.IsValid(); }

	// ---------------------------------------------------------------- il rullo su ogni PC (compito 021)

	/**
	 * Le take del rullo devono essere su questo PC: quelle che mancano in UVoxTakeMail::TakeDir si chiedono all'host.
	 * Va chiamata spesso, finché c'è il rullo; un rullo nuovo prende il posto di quello di prima.
	 */
	void WantReel(const FString& Print, const TArray<FString>& TakeHashes);

	/** Il rullo non serve più (si torna in attesa): l'host smette di mandarlo. */
	void NotNeededReel();

	EVoxSceneFetch GetReelState() const { return Reel.State; }
	const FString& GetReelPrint() const { return Reel.Print; }
	/** Da 0 a 1 (quante take ci sono), 1 se è tutto qui; -1 se non si prende niente. */
	float GetReelProgress() const;
	/** Per le prove: quante take sono arrivate dall'host e quanti byte. */
	int32 GetReelFromHost() const { return Reel.FromHost; }
	int64 GetReelBytes() const { return Reel.BytesIn; }

	// ---------------------------------------------------------------- da AVoxFileLink

	void LinkUp(AVoxFileLink* Link);
	void LinkDown(AVoxFileLink* Link);
	/** Per le prove: il collegamento dei file con l'host (nullo finché non c'è). */
	AVoxFileLink* GetLink() const { return Link.Get(); }
	void HostAsk(AVoxFileLink* Via, const FString& Print);
	void HostWant(AVoxFileLink* Via, const FString& Print, const TArray<FString>& Names);
	void HostReply(AVoxFileLink* Via, const FString& Upload, int32 Seq, const FVoxPieceReply& Reply);
	void GuestManifest(const FVoxSceneManifest& Manifest);
	void GuestPiece(AVoxFileLink* Via, const FString& Upload, const FString& Name, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data);

	/** Un nome di file che può arrivare da un altro PC: niente cartelle, niente «..», niente caratteri strani. */
	static bool IsSafeName(const FString& Name);

	/** Perché l'host non può mandare questo elenco (troppi file, troppo lungo per un messaggio); vuoto se va. */
	static FString ManifestProblem(const FVoxSceneManifest& Manifest);

	/**
	 * Il pack di qui è la scena dell'host così com'è (compito 021, revisione di Astra): gli stessi file usati, con la
	 * stessa impronta, e lo stesso video. Le battute uguali non bastano: la musica o il video possono essere diversi.
	 * Legge i file: da un altro thread.
	 */
	static bool SameAsHost(const FVoxSceneManifest& Manifest, const FVoxDubPack& Pack);

private:
	bool Tick(float DeltaTime);

	// l'host
	struct FShare
	{
		FString Print;
		FVoxDubPack Pack;
		/** bReady quando ci sono l'elenco e il video. */
		FVoxSceneManifest Manifest;
		/** Nome nella scena → file su questo PC. */
		TMap<FString, FString> Paths;
		TSharedPtr<FVoxVideoJob, ESPMode::ThreadSafe> Video;
		bool bListed = false;
		bool bVideoDone = false;
		FString ListError;
		FString VideoError;
		double T0 = 0.0;
		/** Chi l'ha chiesta mentre si preparava: riceve l'elenco appena è pronto. */
		TArray<TWeakObjectPtr<AVoxFileLink>> Waiting;
	};

	/** Quello che un ospite ha chiesto di una scena (o di un rullo), per il registro. */
	struct FJob
	{
		bool bReel = false;
		int32 Files = 0;
		int64 Bytes = 0;
		int32 DoneFiles = 0;
		int32 FailedFiles = 0;
		double T0 = 0.0;
		bool bReported = true;
	};

	struct FGuest
	{
		FString Name;
		TWeakObjectPtr<AVoxFileLink> Via;
		FVoxLine Line;
		/** Gli invii, nell'ordine dell'elenco; i primi FVoxPieceInbox::OpenPerPlayer vanno insieme. */
		TArray<TSharedRef<FVoxPieceSender>> Queue;
		/** Per impronta (della scena o del rullo). */
		TMap<FString, FJob> Jobs;
		double LastSeen = 0.0;
		bool bAsked = false;
		/** Connessione nuova: non si manda niente finché l'ospite non dice cosa gli manca. */
		bool bHold = false;
	};

	void TryReady(const TSharedRef<FShare>& Ready);
	void PumpHost(double Now);
	void SendManifest(AVoxFileLink* Via) const;
	FGuest* GuestOf(AVoxFileLink* Via, bool bCreate);
	/** La scena o il rullo con questa impronta, se è pronto da mandare. */
	FShare* FindShare(const FString& Print) const;
	TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe> OpenBytes(const FShare& From, const FString& Name);
	void CancelGuests();
	/** Smette di mandare a tutti i file di una scena (o di un rullo). */
	void CancelPrint(const FString& Print);

	TSharedPtr<FShare> Share;
	/** Il rullo che si offre (compito 021): una «scena» le cui file sono le take. */
	TSharedPtr<FShare> ReelShare;
	TMap<FString, FGuest> Guests;
	/** I byte già aperti dei file della scena, condivisi tra gli ospiti. */
	TMap<FString, TSharedPtr<const FVoxPieceBytes, ESPMode::ThreadSafe>> OpenFiles;

	// l'ospite
	struct FFetch
	{
		EVoxSceneFetch State = EVoxSceneFetch::None;
		FString Print;
		FString Title;
		FString Error;
		FVoxSceneManifest Manifest;
		/** I file che deve mandare l'host (anche quelli arrivati e da scrivere). */
		TSet<FString> Missing;
		/** Arrivati, si stanno scrivendo. */
		TSet<FString> Saving;
		/** Il video si converte su questo PC (lo stesso video di partenza è in un pack di qui). */
		TSharedPtr<FVoxVideoJob, ESPMode::ThreadSafe> LocalVideo;
		bool bVideoPending = false;
		int64 BytesWanted = 0;
		int64 BytesIn = 0;
		int64 BytesDone = 0;
		int32 FilesFromHost = 0;
		int32 Reused = 0;
		int32 Retries = 0;
		double T0 = 0.0;
		double LastAsk = 0.0;
		double LastPiece = 0.0;
		double LastWant = 0.0;
		double ReceiveStart = 0.0;
		double LastNote = 0.0;
		FString LastNoteText;
		int32 Serial = 0;
		/** Arrivato tutto: si controlla la cartella prima di passarla tra le scene ricevute. */
		bool bVerifying = false;
		/** Il pack di qui uguale a quello dell'host, se c'è: la scena è quella (niente da mettere insieme). */
		FString LocalKey;
		/** L'ultimo errore dell'host per questa scena (il suo elenco non si fa). */
		FString HostError;
	};

	void StartFetch(const FString& Print, const FString& Title);
	void CheckLocal();
	void OnChecked(int32 Serial, TSet<FString> Missing, int32 Reused, FString LocalSource, FString SameKey);
	void SendWant();
	void OnSaved(int32 Serial, const FString& Name, const FString& Error);
	void OnLocalVideo(int32 Serial, const FVoxVideoResult& Result);
	void MaybeFinish();
	void OnVerified(int32 Serial, TArray<FString> Bad, int32 Removed);
	void Promote();
	void FailFetch(const FString& Error);
	FVoxPieceAccepted KeepPiece(const FString& Name, TArray<uint8>&& Bytes);
	/** Una riga del registro, ma non la stessa di continuo. */
	void Note(const FString& Text, double Every);

	// il rullo su questo PC
	struct FReelFetch
	{
		EVoxSceneFetch State = EVoxSceneFetch::None;
		FString Print;
		/** Le impronte delle take del rullo (senza doppioni). */
		TArray<FString> Hashes;
		/** I file («<impronta>.wav») che deve mandare l'host, anche quelli arrivati e da scrivere. */
		TSet<FString> Missing;
		TSet<FString> Saving;
		int32 FromHost = 0;
		int32 Retries = 0;
		int64 BytesIn = 0;
		double T0 = 0.0;
		double LastPiece = 0.0;
		double LastWant = 0.0;
		int32 Serial = 0;
	};

	void OnReelChecked(int32 Serial, TSet<FString> Missing);
	void SendReelWant();
	FVoxPieceAccepted KeepReelPiece(const FString& File, TArray<uint8>&& Bytes);
	void OnReelSaved(int32 Serial, const FString& File, const FString& Error);
	void FinishReel();

	FTSTicker::FDelegateHandle Ticker;
	FFetch Fetch;
	int32 FetchSerial = 0;
	FReelFetch Reel;
	FVoxPieceInbox Inbox;
	TWeakObjectPtr<AVoxFileLink> Link;
	FDelegateHandle PacksChanged;
};
