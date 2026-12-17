#pragma once

#include "CoreMinimal.h"
#include "World/VoxDoorState.h"

class AVoxDoor;
class AVoxPlayerState;
class FVoxCapture;
class UVoipListenerSynthComponent;
class UVoxVoiceSubsystem;

/**
 * La prova del suono della voce (Vox.ProvaVoce, Tools/voce.ps1). Senza rete e senza microfono: una voce finta passa
 * dalla stessa strada di quella vera (il componente del motore che suona la voce che arriva dalla rete, con le
 * impostazioni della voce spaziale) e si registra quello che esce, per misurare:
 * - sinistra e destra nella stessa stanza: Resonance deve mettere la voce dalla parte giusta;
 * - porta aperta: più bassa e più ovattata;
 * - dal foyer si sente la voce dello studio aperto e a metà di un'ala l'altra è fuori portata;
 * - porta chiusa, porta chiusa a chiave, chi ascolta ON AIR: silenzio;
 * - chi ascolta va ON AIR mentre l'altro parla, senza che nessuno si sposti: dal via libera alla take
 *   (UVoxVoiceSubsystem::IsQuietForTake) non deve uscire più niente;
 * - il livello per la bocca (compito 032): quello che il gioco legge è il livello della voce mandata, uguale da
 *   vicino e dalla porta aperta, segue le sillabe, e dove non si sente non c'è.
 * Il registro ha una riga «voce-prova:» per caso e una finale; quello che si è sentito va in Saved/voce-prova.wav, da
 * ascoltare in cuffia. Va lanciata con l'audio vero (-DeterministicAudio va bene, -nosound no).
 */
class FVoxVoiceProbe
{
public:
	/** bPanning: senza Resonance, col panning semplice del motore (per capire di chi è la colpa se non suona). */
	static void Start(UVoxVoiceSubsystem& Voice, bool bPanning = false);
	~FVoxVoiceProbe();

	/** Vero quando ha finito. */
	bool Tick(float DeltaTime);

private:
	struct FCase
	{
		FString Name;
		FVector Ear = FVector::ZeroVector;
		FVector Mouth = FVector::ZeroVector;
		EVoxDoorState Door = EVoxDoorState::Open;
		bool bOnAir = false;
		bool bSilent = false;
		double RoomTail = 0.0;
		bool bMixerChecked = false;
		/** Si registra dal cambio in poi, con la voce che continua da dove era: niente assestamento. */
		bool bTransition = false;
		/** Per il cambio: dopo quanto la take ha il via libera, e dopo quanto il suono tace davvero. */
		double QuietAfter = -1.0;
		double SilentAfter = -1.0;
		double BeforeDb = -200.0;
		// Misure.
		double LeftDb = -200.0;
		double RightDb = -200.0;
		/** Sinistra meno destra sulle alte: è lì che la testa fa ombra e l'orecchio capisce da dove viene. */
		double HighSideDb = 0.0;
		double LevelDb = -200.0;
		double Brightness = 0.0;
		TArray<float> Audio;
		/**
		 * Il livello per la bocca letto dal gioco, uno per lettura nuova; in dB il picco delle sillabe, la mediana e
		 * l'oscillazione. Si confronta il picco: la mediana su poche sillabe dipende da dove cade la finestra.
		 */
		TArray<float> Speech;
		double SpeechPeakDb = -200.0;
		double SpeechDb = -200.0;
		double SpeechSwingDb = 0.0;
	};

	explicit FVoxVoiceProbe(UVoxVoiceSubsystem& InVoice);
	bool Setup(FString& OutProblem);
	void BeginCase();
	void Measure(FCase& Case) const;
	void MeasureTransition(FCase& Case) const;
	void FeedVoice();
	bool Judge();
	void WriteWav() const;
	void Restore();
	void Fail(const FString& Problem);

	UVoxVoiceSubsystem& Voice;
	TWeakObjectPtr<AVoxDoor> Door;
	TWeakObjectPtr<AVoxPlayerState> Listener;
	TWeakObjectPtr<UVoipListenerSynthComponent> Synth;
	TSharedPtr<FVoxCapture, ESPMode::ThreadSafe> Capture;
	EVoxDoorState DoorWas = EVoxDoorState::Open;
	TArray<FCase> Cases;
	int32 Current = -1;
	bool bRecording = false;
	int64 CaseStartFrame = 0;
	/** Nel caso del cambio: il fotogramma audio (dall'inizio del caso) in cui IsQuietForTake è diventato vero. */
	int64 QuietFrame = -1;
	double CaseRealStart = 0.0;
	int32 VoiceRate = 16000;
	int64 Submitted = 0;
	TArray<int16> Signal;
	bool bDone = false;
	bool bPanning = false;
	bool bDiagnosed = false;
	/** Quante letture del livello per la bocca ha fatto il gioco fin qui, e quello che dovrebbe leggere dal segnale mandato. */
	int32 LastSpeechReads = 0;
	double ExpectedPeakDb = -200.0;
	double ExpectedSwingDb = 0.0;
	TSharedPtr<float, ESPMode::ThreadSafe> SynthLevel = MakeShared<float, ESPMode::ThreadSafe>(0.f);
};
