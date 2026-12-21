#pragma once

#include "CoreMinimal.h"
#include "GameFramework/OnlineReplStructs.h"
#include "Subsystems/WorldSubsystem.h"
#include "Voice/VoxAcoustics.h"
#include "Voice/VoxSpeechLevel.h"
#include "VoxVoiceSubsystem.generated.h"

class AActor;
class AVoxDoor;
class APlayerController;
class APlayerState;
class UAudioComponent;
class USceneComponent;
class USoundAttenuation;
class USoundEffectSourcePresetChain;
class UVOIPTalker;
class FVoxVoiceProbe;

/** La voce di un altro giocatore come la sente questo PC. */
USTRUCT()
struct FVoxRemoteVoice
{
	GENERATED_BODY()

	UPROPERTY()
	TWeakObjectPtr<APlayerState> PlayerState;

	/** Dice al motore dove e come suonare la voce che arriva dalla rete. */
	UPROPERTY()
	TObjectPtr<UVOIPTalker> Talker;

	/** Il punto da cui si sente la voce: la bocca, o la porta da cui entra. Il motore ci aggancia il suono. */
	UPROPERTY()
	TObjectPtr<USceneComponent> Anchor;

	/** Solo per la prova (Vox.ProvaVoce): una bocca ferma, senza giocatore. */
	bool bFixedMouth = false;
	FVector FixedMouth = FVector::ZeroVector;
	FName FixedSpace;

	float Gain = 0.f;
	float LowpassHz = 20000.f;
	FVector Apparent = FVector::ZeroVector;
	bool bPlaced = false;
	/** Sull'host: la voce fermata prima che suoni (il motore non la blocca in rete per il PC dell'host). */
	bool bLocallyMuted = false;
	FVoxHearing Last;
	FString LastLog;

	/** Per misurare il ritardo: quando la voce si è sentita l'ultima volta e quando ha ricominciato. */
	double LastHeard = -100.0;
	double OnsetHeard = -1.0;
	double OnsetAnnounced = -1.0;
	double SpeechDelay = -1.0;
	double MeasuredAt = -1.0;

	/** Il misuratore per la bocca (compito 032): la catena data al motore con la voce, e la cella da cui si legge. */
	UPROPERTY()
	TObjectPtr<USoundEffectSourcePresetChain> SpeechChain;
	TSharedPtr<FVoxSpeechCell, ESPMode::ThreadSafe> SpeechCell;
	/**
	 * L'ultimo livello letto (valore efficace, 0..1) e quando il mixer ha misurato il blocco più recente di quella
	 * lettura (FPlatformTime::Seconds); negativo se mai. SpeechReads conta le letture.
	 */
	float SpeechLevel = 0.f;
	double SpeechTime = -1.0;
	int32 SpeechReads = 0;
	bool bSpeechLogged = false;
};

/**
 * La voce spaziale (compito 004). Su ogni PC:
 * - per ogni altro giocatore un UVOIPTalker: il motore aggancia la sua voce a un punto che qui si sposta dove la voce
 *   deve sembrare venire (la bocca, o la porta aperta più vicina), con volume e taglio delle alte delle regole di
 *   Voice/VoxAcoustics.h;
 * - lo spazializzatore è Resonance Audio (binaurale in cuffia), e il riverbero è quello della stanza in cui si è;
 * - il bussare si sente dai due lati di una porta chiusa, non da una chiusa a chiave.
 * Sull'host, in più: a chi sta dietro una porta chiusa la voce non viene proprio mandata (si blocca in rete, non solo
 * col volume), e chi è ON AIR non riceve nessuno.
 *
 * Comandi: Vox.Voce (com'è adesso), Vox.InOnda [0|1], Vox.Porta <stanza> aperta|chiusa|chiave (solo host),
 * Vox.ProvaVoce (la prova del suono di Tools/voce.ps1).
 */
UCLASS()
class VOXSHOW_API UVoxVoiceSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	UVoxVoiceSubsystem();

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool IsTickable() const override;

	static UVoxVoiceSubsystem* Get(const UObject* WorldContext);

	const FVoxAcoustics& GetAcoustics() const { return Acoustics; }

	/** Una porta ha cambiato stato: le regole si aggiornano subito, anche in rete. */
	void OnDoorChanged(const AVoxDoor* Door);

	/**
	 * Un giocatore è andato ON AIR o ha smesso: le regole si aggiornano subito, come per le porte. Sull'host smette
	 * subito di mandargli le voci; sul suo PC le voci tacciono senza dissolvenza.
	 */
	void OnOnAirChanged();

	/**
	 * Vero se chi gioca su questo PC è ON AIR e da almeno un decimo di secondo non gli suona più nessuna voce (il mixer
	 * ha finito anche il blocco già calcolato): da qui la take può cominciare. La stanza di doppiaggio lo aspetta.
	 */
	bool IsQuietForTake() const;

	/**
	 * Quanto forte parla adesso Player, per la sua bocca (compito 032): il valore efficace della sua voce già
	 * decodificata, a blocchi di 10 ms come FVoxMouthTrack, senza il volume con cui la sente questo PC; il blocco più
	 * forte arrivato dall'ultimo fotogramma. È già a tempo con quello che si sente: niente ritardo da aggiungere.
	 * Falso se da un decimo di secondo non arriva la sua voce (non parla, porta chiusa, ON AIR, volume a zero) o se
	 * Player è chi gioca su questo PC.
	 */
	bool GetSpeechLevel(const APlayerState* Player, float& OutLevel) const;
	/** Ritardo di questa voce alle nostre orecchie, in secondi. Negativo senza una misura recente. */
	double GetSpeechDelay(const APlayerState* Player) const;

	/** Qualcuno ha bussato a questa porta: il colpo si sente secondo le regole. */
	void PlayKnock(const AVoxDoor* Door);

	/** Il luogo in cui si trova un punto. */
	FName SpaceAt(const FVector& Point) const { return Acoustics.SpaceAt(Point); }

	/** Le porte con l'anta che chiudono la stanza RoomId. */
	TArray<AVoxDoor*> DoorsOf(FName RoomId) const;

	/** Una porta dal suo id. */
	AVoxDoor* FindDoor(FName DoorId) const;

	/** Quanti giocatori ci sono nel luogo, escluso Except. */
	int32 CountPawnsIn(FName Space, const AActor* Except) const;

	/** Com'è la voce adesso, in italiano: per Vox.Voce e per il registro. */
	FString Describe() const;

	/** Le impostazioni del suono della voce: spazializzazione Resonance, niente attenuazione del motore. */
	USoundAttenuation* GetVoiceAttenuation();

	/** Applica volume e taglio a tutti i suoni agganciati a un punto (le voci dei giocatori, la prova). */
	static void ApplyToAttached(USceneComponent* Anchor, float Gain, float LowpassHz);

	/** Solo per la prova: una voce senza giocatore, con la bocca ferma in Mouth. */
	FVoxRemoteVoice& AddProbeVoice(const FVector& Mouth);
	void MoveProbeVoice(const FVector& Mouth);
	void RemoveProbeVoice();
	USceneComponent* GetProbeAnchor() const;

	/** Ricostruisce la rete dei luoghi dalle stanze e dalle porte della mappa. */
	void BuildGraph();

private:
	void TickLocal(float DeltaTime);
	void TickServer(float DeltaTime);
	void SyncTalkers();
	void UpdateVoice(FVoxRemoteVoice& Voice, const FVoxEar& Listener, float DeltaTime);
	void UpdateRoomAcoustics(FName Space);
	void MeasureLatency(FVoxRemoteVoice& Voice);
	void AddSpeechMeter(FVoxRemoteVoice& Voice);
	void ReadSpeech(FVoxRemoteVoice& Voice);
	void OnLocalTalking(bool bTalking);
	USceneComponent* MakeAnchor();
	APlayerController* GetLocalController() const;
	bool GetListener(FVoxEar& OutEar) const;
	static bool GetMouth(const APlayerState* PlayerState, FVector& OutMouth);

	FVoxAcoustics Acoustics;

	UPROPERTY()
	TArray<FVoxRemoteVoice> Voices;

	UPROPERTY()
	TObjectPtr<AActor> AnchorOwner;

	UPROPERTY()
	TObjectPtr<USoundAttenuation> VoiceAttenuation;

	/** Il riverbero di Resonance: la stanza in cui si trova chi ascolta. */
	UPROPERTY()
	TObjectPtr<UObject> RoomPreset;

	/** Sull'host: per ogni PC remoto, chi gli abbiamo tolto noi (gli altri muti non si toccano). */
	TMap<TWeakObjectPtr<APlayerController>, TMap<FString, FUniqueNetIdRepl>> ServerMuted;

	FName ListenerSpace;
	bool bListenerOnAir = false;
	/** Da quando (orologio dell'audio) chi ascolta è ON AIR e tutte le voci sono a zero; negativo se non lo è. */
	double QuietSince = -1.0;
	/** L'orologio del mixer: va col suono calcolato, anche quando l'audio corre più del tempo vero (le prove). */
	double AudioNow() const;
	double NextServerCheck = 0.0;
	bool bServerDirty = true;
	TArray<FString> RecentLatencies;
	FDelegateHandle TalkingHandle;
	bool bLocalTalking = false;

	/** La prova del suono in corso, se c'è: la chiude Deinitialize. */
	FVoxVoiceProbe* Probe = nullptr;
	friend class FVoxVoiceProbe;
};
