#pragma once

#include "Containers/Ticker.h"
#include "CoreMinimal.h"
#include "Take/VoxTake.h"

class AVoxScreen;
class FVoxMic;

/** Com'è andata una registrazione, oltre alla take: per il registro e le prove. */
struct FVoxTakeRecordingStats
{
	/** Quanto si è aspettato il silenzio nella stanza dopo ON AIR, e se è arrivato. */
	double QuietWait = 0.0;
	bool bQuiet = false;
	/** Chi doppia è rimasto ON AIR per tutta la registrazione (falso se non c'è un giocatore). */
	bool bOnAirThroughout = false;
	/** Secondi registrati prima della battuta, misurati sull'orologio della scena. */
	double PreRoll = 0.0;
	double Recorded = 0.0;
	/** Il ritardo stimato tra la scena calcolata e quella che si sente. */
	double SceneLatency = 0.0;
	/** Da dove è ripartita la scena. */
	double From = 0.0;
	FString Device;
	int32 SampleRate = 0;
	/** Fermata da chi doppia prima della fine. */
	bool bStoppedEarly = false;
	/** Lasciata perdere (Cancel): niente take, anche se la rifinitura era già partita. */
	bool bCancelled = false;
	/** Partite davvero: la scena sullo schermo e il microfono. Senza silenzio nella stanza restano spente. */
	bool bSceneStarted = false;
	bool bMicStarted = false;
};

/** Cosa serve per registrare una take. */
struct FVoxTakeRecordingSetup
{
	/** Lo schermo della stanza, con la scena già data (SetMix, OpenVideo) e la battuta di chi doppia muta. */
	TWeakObjectPtr<AVoxScreen> Screen;
	/** Il mondo: chi gioca su questo PC va ON AIR durante la take. */
	TWeakObjectPtr<UWorld> World;
	/** Il secondo della scena in cui comincia la battuta. */
	double LineAt = 0.0;
	/** L'attacco dell'originale; senza (non si legge) la take non si sposta e si registrano 8 s. */
	FVoxTakeReference Reference;
	TSharedPtr<FVoxMic> Mic;
	float Gate = FVoxTake::DefaultGate;
	/** Quanto aspettare al massimo il silenzio dopo ON AIR: dopo, niente take e un errore («riprova»). */
	double QuietTimeout = 2.0;
	/** Per le prove: dice se nella stanza tace tutto. Senza, UVoxVoiceSubsystem::IsQuietForTake. */
	TFunction<bool()> IsQuiet;
	/**
	 * Com'è finita, una volta sola e sul thread del gioco: la take, oppure un errore da far leggere (anche quando si
	 * annulla, si chiude la scena o il microfono non parte). Dopo la chiamata la registrazione la lascia andare.
	 */
	TFunction<void(const FVoxTakeResult&, const FVoxTakeRecordingStats&)> OnDone;
};

/**
 * Una take che si registra, come recStart e recStop di VoxShow 2D: chi doppia va ON AIR, si aspetta che nella sua
 * stanza non suoni più nessuna voce (UVoxVoiceSubsystem::IsQuietForTake; se dopo QuietTimeout suona ancora qualcosa,
 * niente take), la scena riparte sullo schermo un secondo prima della battuta, il microfono registra e si ferma da solo
 * alla fine dell'originale più mezzo secondo (o prima, con Stop). Poi la take si rifinisce in un altro thread
 * (FVoxTake::Finish) e ON AIR si spegne. OnDone arriva sempre e una volta sola; un risultato che arriva dopo Cancel si
 * scarta.
 *
 * Il tempo del microfono si porta su quello della scena con l'orologio dello schermo (il punto che si sente); il ritardo
 * del microfono stesso (pochi millisecondi con WASAPI) non si conta: la take va comunque sull'attacco dell'originale.
 */
class VOXSHOW_API FVoxTakeRecording : public TSharedFromThis<FVoxTakeRecording>
{
public:
	static TSharedRef<FVoxTakeRecording> Start(FVoxTakeRecordingSetup Setup);
	~FVoxTakeRecording();

	/** Chi doppia ha finito prima: si ferma qui. */
	void Stop();
	/** Si lascia perdere: niente take, ON AIR si spegne, OnDone con l'errore «Take annullata.». */
	void Cancel();

	bool IsWaiting() const { return State == EState::WaitingQuiet; }
	bool IsRecording() const { return State == EState::Recording; }
	bool IsFinishing() const { return State == EState::Finishing; }
	bool IsDone() const { return State == EState::Done; }
	/** Quanto si registra in tutto e quanto si è registrato. */
	double GetLength() const { return Length; }
	double GetElapsed() const;

private:
	enum class EState { WaitingQuiet, Recording, Finishing, Done };

	FVoxTakeRecording() = default;
	bool Tick(float DeltaTime);
	void Begin();
	void SetOnAir(bool bOnAir) const;
	bool IsOnAir() const;
	void Finish(bool bEarly);
	/** L'unica fine: spegne quello che è acceso, poi OnDone (che si lascia andare). */
	void Conclude(const FVoxTakeResult& Result);
	void Fail(const FString& Error);
	void StopDevices();

	FVoxTakeRecordingSetup Setup;
	FVoxTakeRecordingStats Stats;
	EState State = EState::WaitingQuiet;
	double WaitSince = 0.0;
	double Length = 0.0;
	double RecordStart = 0.0;
	FTSTicker::FDelegateHandle Ticker;
};
