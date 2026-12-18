#include "Voice/VoxVoiceProbe.h"

#include "AudioDevice.h"
#include "AudioPluginUtilities.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundAttenuation.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "ISubmixBufferListener.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Net/VoiceConfig.h"
#include "OnlineSubsystemUtils.h"
#include "Sound/SoundSubmix.h"
#include "VoicePacketBuffer.h"
#include "VoipListenerSynthComponent.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"

/** Quello che esce dal mixer principale, mentre la prova lo chiede. */
class FVoxCapture : public ISubmixBufferListener
{
public:
	virtual void OnNewSubmixBuffer(const USoundSubmix* OwningSubmix, float* AudioData, int32 NumSamples, int32 NumChannels,
		const int32 SampleRate, double AudioClock) override
	{
		FScopeLock Lock(&Section);
		Channels = NumChannels;
		Rate = SampleRate;
		Frames += NumSamples / FMath::Max(1, NumChannels);
		if (bRecording)
		{
			Buffer.Append(AudioData, NumSamples);
		}
	}

	virtual const FString& GetListenerName() const override
	{
		static const FString Name(TEXT("VoxProvaVoce"));
		return Name;
	}

	FCriticalSection Section;
	TArray<float> Buffer;
	int32 Channels = 2;
	int32 Rate = 48000;
	int64 Frames = 0;
	bool bRecording = false;
};

namespace
{
	// Prima di misurare si lascia assestare il suono (posizione, volume, coda della stanza); le prove di silenzio
	// aspettano di più, perché la coda del caso prima non conti.
	constexpr double SettleSeconds = 0.4;
	constexpr double SilentSettleSeconds = 1.0;
	constexpr double RecordSeconds = 0.6;
	// Chi va ON AIR mentre l'altro parla: si registra dal cambio, e la take deve avere il via libera entro tanto.
	constexpr double TransitionSeconds = 0.8;
	constexpr double QuietLimitSeconds = 0.3;
	// Il silenzio si misura a blocchi di 10 ms.
	constexpr double BlockSeconds = 0.01;
	// Se l'audio non va avanti per tanto tempo vero, non c'è un dispositivo.
	constexpr double StallSeconds = 15.0;
	// La voce finta va un poco avanti rispetto a quello che si è già sentito, a pacchetti da 20 ms come quella vera.
	constexpr double FeedAheadSeconds = 0.12;
	constexpr float EarHeight = 160.f;
	constexpr float SideDistance = 150.f;
	constexpr float CorridorDistance = 250.f;
	// Il livello per la bocca (compito 032): letture che servono per caso, e quanto può scostarsi.
	constexpr int32 MinSpeechReads = 10;
	constexpr double SpeechSameDb = 1.5;
	constexpr double SpeechSignalDb = 1.5;
	// Le sillabe: tutte le letture insieme, e un minimo per ogni caso. Il gioco legge a raffiche fino a un decimo di
	// secondo e prende il blocco più forte: in un caso solo quanto scende dipende da dove cadono le raffiche sulle
	// sillabe (fino a circa 8 dB con la voce finta a 4 sillabe al secondo), non dal livello. Il livello per la bocca è lo
	// stesso da ogni punto d'ascolto («bocca, livello»), quindi le letture di tutti i casi si possono mettere insieme.
	// Un livello fermo su un picco vecchio oscilla quasi zero e non passa il minimo del caso.
	constexpr double SpeechSwingMinDb = 12.0;
	constexpr double SpeechCaseSwingMinDb = 6.0;

	double ToDb(double Power)
	{
		return Power > 1e-20 ? 10.0 * FMath::LogX(10.0, Power) : -200.0;
	}

	/** Il valore a quella frazione (0..1) di una serie, dal più piccolo. */
	double Percentile(TArray<double> Values, double Fraction)
	{
		if (Values.IsEmpty())
		{
			return -200.0;
		}
		Values.Sort();
		return Values[FMath::Clamp(FMath::RoundToInt(Fraction * (Values.Num() - 1)), 0, Values.Num() - 1)];
	}

	/** Una voce finta: tono che sale e scende come una frase, con tutte le armoniche, a sillabe. */
	TArray<int16> MakeSignal(int32 Rate)
	{
		TArray<int16> Samples;
		Samples.SetNumUninitialized(Rate);
		FRandomStream Noise(2004);
		double Phase = 0.0;
		for (int32 Index = 0; Index < Rate; ++Index)
		{
			const double T = static_cast<double>(Index) / Rate;
			const double Pitch = 140.0 + 12.0 * FMath::Sin(2.0 * PI * 5.0 * T);
			Phase = FMath::Fmod(Phase + Pitch / Rate, 1.0);
			const double Saw = 2.0 * Phase - 1.0;
			const double Syllables = 0.55 + 0.45 * FMath::Sin(2.0 * PI * 4.0 * T);
			const double Value = 0.3 * Syllables * (0.85 * Saw + 0.15 * Noise.FRandRange(-1.f, 1.f));
			Samples[Index] = static_cast<int16>(FMath::Clamp(Value, -1.0, 1.0) * 32767.0);
		}
		return Samples;
	}

	void WriteLe(TArray<uint8>& Out, uint32 Value, int32 Bytes)
	{
		for (int32 Index = 0; Index < Bytes; ++Index)
		{
			Out.Add(static_cast<uint8>((Value >> (8 * Index)) & 0xFF));
		}
	}

	void VoiceReport(const FString& Line)
	{
		UE_LOG(LogVoxShow, Display, TEXT("voce-prova: %s"), *Line);
	}
}

void FVoxVoiceProbe::Start(UVoxVoiceSubsystem& Voice, bool bPanning)
{
	if (Voice.Probe)
	{
		VoiceReport(TEXT("è già in corso"));
		return;
	}
	FVoxVoiceProbe* Probe = new FVoxVoiceProbe(Voice);
	Probe->bPanning = bPanning;
	FString Problem;
	if (!Probe->Setup(Problem))
	{
		Probe->Fail(Problem);
		delete Probe;
		return;
	}
	Voice.Probe = Probe;
}

FVoxVoiceProbe::FVoxVoiceProbe(UVoxVoiceSubsystem& InVoice)
	: Voice(InVoice)
{
}

FVoxVoiceProbe::~FVoxVoiceProbe()
{
	Restore();
}

bool FVoxVoiceProbe::Setup(FString& OutProblem)
{
	UWorld* World = Voice.GetWorld();
	FAudioDeviceHandle Device = World ? World->GetAudioDevice() : FAudioDeviceHandle();
	if (!Device)
	{
		OutProblem = TEXT("non c'è l'audio: lancia senza -nosound (con -DeterministicAudio va bene anche senza casse)");
		return false;
	}
	VoiceReport(FString::Printf(TEXT("spazializzatore %s, riverbero %s, voce a %d Hz"),
		*AudioPluginUtilities::GetDesiredPluginName(EAudioPlugin::SPATIALIZATION),
		*AudioPluginUtilities::GetDesiredPluginName(EAudioPlugin::REVERB), UVOIPStatics::GetVoiceSampleRate()));
	if (!Device->IsSpatializationPluginEnabled() || !Device->IsReverbPluginEnabled())
	{
		OutProblem = TEXT("lo spazializzatore o il riverbero non sono attivi: Resonance Audio deve essere tutti e due");
		return false;
	}

	Voice.BuildGraph();
	const FVoxAcoustics& Graph = Voice.GetAcoustics();
	const FVoxSpace* Room = Graph.FindSpace(TEXT("stanza_1"));
	const FVoxSpace* Lobby = Graph.FindSpace(TEXT("foyer"));
	const FVoxSpace* LeftWing = Graph.FindSpace(TEXT("corridoio_sx"));
	const FVoxSpace* RightWing = Graph.FindSpace(TEXT("corridoio_dx"));
	AVoxDoor* StudioDoor = Voice.FindDoor(TEXT("stanza_1"));
	if (!Room || !Lobby || !LeftWing || !RightWing || !StudioDoor || !StudioDoor->HasLeaf() ||
		StudioDoor->SpaceA != LeftWing->Id || StudioDoor->SpaceB != Room->Id)
	{
		OutProblem = TEXT("mancano le due ali, il foyer o lo studio 01 nella mappa della partita");
		return false;
	}
	Door = StudioDoor;
	DoorWas = Door->GetState();
	APlayerController* PC = GEngine->GetFirstLocalPlayerController(World);
	Listener = PC ? PC->GetPlayerState<AVoxPlayerState>() : nullptr;
	if (!PC || !Listener.IsValid() || !Door->HasAuthority())
	{
		OutProblem = TEXT("serve una partita da soli, con il giocatore (si lancia con -game, senza serata)");
		return false;
	}

	// Chi ascolta sta in mezzo alla stanza e guarda lungo X: la sinistra è la Y negativa.
	const FVector Center = Room->Bounds.GetCenter();
	const FVector Ear(Center.X, Center.Y, Room->Bounds.Min.Z + EarHeight);
	const FVector Corridor = Door->GetOpeningCenter() - Door->GetIntoRoom() * CorridorDistance;
	const FVector CorridorMouth(Corridor.X, Corridor.Y, Ear.Z - 12.);
	if (Graph.SpaceAt(CorridorMouth) != LeftWing->Id)
	{
		OutProblem = TEXT("la sorgente davanti allo studio 01 è fuori dall'ala sinistra");
		return false;
	}
	auto Add = [this](const TCHAR* Name, const FVector& InEar, const FVector& Mouth, EVoxDoorState State, bool bOnAir, bool bSilent)
	{
		FCase& Case = Cases.AddDefaulted_GetRef();
		Case.Name = Name;
		Case.Ear = InEar;
		Case.Mouth = Mouth;
		Case.Door = State;
		Case.bOnAir = bOnAir;
		Case.bSilent = bSilent;
	};
	Add(TEXT("sinistra"), Ear, Ear + FVector(0.f, -SideDistance, -12.f), EVoxDoorState::Open, false, false);
	Add(TEXT("destra"), Ear, Ear + FVector(0.f, SideDistance, -12.f), EVoxDoorState::Open, false, false);
	// Subito dopo «destra», con la stessa bocca e la voce che continua: il cambio vero, senza spostare niente.
	Add(TEXT("ON AIR mentre parla"), Ear, Ear + FVector(0.f, SideDistance, -12.f), EVoxDoorState::Open, true, true);
	Cases.Last().bTransition = true;
	Add(TEXT("porta aperta"), Ear, CorridorMouth, EVoxDoorState::Open, false, false);
	Add(TEXT("porta chiusa"), Ear, CorridorMouth, EVoxDoorState::Closed, false, true);
	Add(TEXT("chiusa a chiave"), Ear, CorridorMouth, EVoxDoorState::Locked, false, true);
	Add(TEXT("ON AIR"), Ear, Ear + FVector(0.f, -SideDistance, -12.f), EVoxDoorState::Open, true, true);
	// La stessa strada della prova in rete. Dalla porta si passa prima per l'ala sinistra.
	const FVector StudioMouth = Door->GetActorLocation() + Door->GetIntoRoom() * 143. + FVector(0, 0, EarHeight - 12.f);
	Add(TEXT("studio dal foyer"), Lobby->Bounds.GetCenter(), StudioMouth, EVoxDoorState::Open, false, false);
	// Le ali distano solo 9,2 m in linea d'aria, ma la voce deve aggirare il setto passando dal foyer.
	Add(TEXT("tra le ali"), LeftWing->Bounds.GetCenter(), RightWing->Bounds.GetCenter() - FVector(0, 0, 12),
		EVoxDoorState::Open, false, true);
	// Il riverbero del foyer precedente si estingue anche quando il canale è già muto.
	// Misuriamo il canale dopo 1 s e l'uscita di Resonance dopo un altro secondo.
	Cases.Last().RoomTail = 1.0;

	VoiceRate = UVOIPStatics::GetVoiceSampleRate();
	Signal = MakeSignal(VoiceRate);
	Synth = CreateVoiceSynthComponent(World, VoiceRate);
	if (!Synth.IsValid())
	{
		OutProblem = TEXT("il motore non crea il componente della voce");
		return false;
	}
	// La stessa strada della voce che arriva dalla rete (VoiceEngineImpl::SubmitRemoteVoiceData).
	FVoxRemoteVoice& Probe = Voice.AddProbeVoice(Cases[0].Mouth);
	FVoiceSettings Settings;
	Settings.ComponentToAttachTo = Probe.Anchor;
	Settings.AttenuationSettings = Voice.GetVoiceAttenuation();
	Settings.SourceEffectChain = Probe.SpeechChain;
	{
		// Quello che la bocca dovrebbe leggere: il segnale mandato, a blocchi di 10 ms, prima di ogni volume.
		TArray<double> Blocks;
		const int32 Block = FMath::Max(1, FMath::RoundToInt(VoiceRate * FVoxSpeechMeter::BlockSeconds));
		for (int32 First = 0; First + Block <= Signal.Num(); First += Block)
		{
			double Sum = 0.0;
			for (int32 Index = First; Index < First + Block; ++Index)
			{
				Sum += FMath::Square(Signal[Index] / 32767.0);
			}
			Blocks.Add(ToDb(Sum / Block));
		}
		ExpectedPeakDb = Percentile(Blocks, 1.0);
		ExpectedSwingDb = Percentile(Blocks, 0.95) - Percentile(Blocks, 0.05);
	}
	if (bPanning)
	{
		USoundAttenuation* Plain = DuplicateObject<USoundAttenuation>(Settings.AttenuationSettings, &Voice);
		Plain->Attenuation.SpatializationAlgorithm = ESoundSpatializationAlgorithm::SPATIALIZATION_Default;
		Plain->Attenuation.PluginSettings.SpatializationPluginSettingsArray.Reset();
		Settings.AttenuationSettings = Plain;
		VoiceReport(TEXT("senza Resonance: panning semplice del motore"));
	}
	TWeakPtr<float, ESPMode::ThreadSafe> Level = SynthLevel;
	Synth->OnAudioEnvelopeValueNative.AddLambda([Level](const UAudioComponent*, const float Value)
	{
		if (TSharedPtr<float, ESPMode::ThreadSafe> Pinned = Level.Pin())
		{
			*Pinned = FMath::Max(*Pinned, Value);
		}
	});
	Synth->OpenPacketStream(0, UVOIPStatics::GetNumBufferedPackets(), UVOIPStatics::GetBufferingDelay());
	ApplyVoiceSettings(Synth.Get(), Settings);
	Synth->ResetBuffer(0, UVOIPStatics::GetBufferingDelay());
	Synth->Start();

	Capture = MakeShared<FVoxCapture, ESPMode::ThreadSafe>();
	Device->RegisterSubmixBufferListener(Capture.ToSharedRef(), Device->GetMainSubmixObject());
	VoiceReport(FString::Printf(TEXT("stanza %s, porta %s, %d casi"), *Room->Id.ToString(), *Door->DoorId.ToString(), Cases.Num()));
	Current = 0;
	BeginCase();
	return true;
}

void FVoxVoiceProbe::BeginCase()
{
	FCase& Case = Cases[Current];
	if (APlayerController* PC = GEngine->GetFirstLocalPlayerController(Voice.GetWorld()))
	{
		PC->SetAudioListenerOverride(nullptr, Case.Ear, FRotator::ZeroRotator);
	}
	if (!Case.bTransition)
	{
		Voice.MoveProbeVoice(Case.Mouth);
	}
	{
		// Per il cambio si registra da subito, prima di andare ON AIR: si vede anche la voce che c'era.
		FScopeLock Lock(&Capture->Section);
		Capture->bRecording = Case.bTransition;
		Capture->Buffer.Reset();
		CaseStartFrame = Capture->Frames;
	}
	bRecording = Case.bTransition;
	QuietFrame = -1;
	Door->SetState(Case.Door);
	Listener->SetOnAir(Case.bOnAir);
	CaseRealStart = FPlatformTime::Seconds();
}

void FVoxVoiceProbe::FeedVoice()
{
	int64 Frames;
	int32 Rate;
	{
		FScopeLock Lock(&Capture->Section);
		Frames = Capture->Frames;
		Rate = Capture->Rate;
	}
	const int32 Packet = VoiceRate / 50;
	const int64 Wanted = static_cast<int64>((static_cast<double>(Frames) / Rate + FeedAheadSeconds) * VoiceRate);
	while (Synth.IsValid() && Submitted < Wanted)
	{
		TArray<int16, TInlineAllocator<1024>> Chunk;
		Chunk.SetNumUninitialized(Packet);
		for (int32 Index = 0; Index < Packet; ++Index)
		{
			Chunk[Index] = Signal[(Submitted + Index) % Signal.Num()];
		}
		Synth->SubmitPacket(Chunk.GetData(), Packet * sizeof(int16), Submitted, EVoipStreamDataFormat::Int16);
		Submitted += Packet;
	}
}

bool FVoxVoiceProbe::Tick(float DeltaTime)
{
	if (bDone || !Door.IsValid() || !Listener.IsValid() || !Synth.IsValid())
	{
		if (!bDone)
		{
			Fail(TEXT("la partita è cambiata durante la prova"));
		}
		return true;
	}
	FeedVoice();
	FCase& Case = Cases[Current];
	// Senza finestra (-nullrhi) il motore non disegna il viewport e non dice mai all'audio dove sta chi ascolta: Resonance
	// allora non parte nemmeno. Lo diciamo noi a ogni fotogramma, dalla stessa posizione che usa il gioco.
	if (UWorld* World = Voice.GetWorld())
	{
		if (FAudioDeviceHandle Device = World->GetAudioDevice())
		{
			FVector Location = Case.Ear;
			FVector Front = FVector::ForwardVector;
			FVector Right = FVector::RightVector;
			if (APlayerController* PC = GEngine->GetFirstLocalPlayerController(World))
			{
				PC->GetAudioListenerPosition(Location, Front, Right);
			}
			Device->SetListener(World, 0, FTransform(FRotationMatrix::MakeFromXY(Front, Right).Rotator(), Location), DeltaTime);
		}
	}
	int64 Frames;
	int32 Rate;
	{
		FScopeLock Lock(&Capture->Section);
		Frames = Capture->Frames;
		Rate = Capture->Rate;
	}
	const double Elapsed = static_cast<double>(Frames - CaseStartFrame) / Rate;
	if (FPlatformTime::Seconds() - CaseRealStart > StallSeconds)
	{
		Fail(FString::Printf(TEXT("l'audio non va avanti (%s): il dispositivo non suona"), *Case.Name));
		return true;
	}
	if (Case.bSilent && !Case.bTransition && !Case.bMixerChecked && Elapsed >= SilentSettleSeconds)
	{
		const UAudioComponent* Audio = Synth->GetAudioComponent();
		if (!Audio || Audio->VolumeMultiplier != 0.f)
		{
			Fail(FString::Printf(TEXT("canale non azzerato dopo un secondo in %s, volume %.6f"),
				*Case.Name,Audio ? Audio->VolumeMultiplier : -1.f));
			return true;
		}
		VoiceReport(FString::Printf(TEXT("canale a zero dopo un secondo in %s"),*Case.Name));
		Case.bMixerChecked = true;
	}
	const double Settle = Case.bTransition ? 0.0 : Case.bSilent ? SilentSettleSeconds + Case.RoomTail : SettleSeconds;
	const double Length = Case.bTransition ? TransitionSeconds : RecordSeconds;
	if (Case.bTransition && QuietFrame < 0 && Voice.IsQuietForTake())
	{
		FScopeLock Lock(&Capture->Section);
		QuietFrame = Capture->Frames - CaseStartFrame;
	}
	if (!bDiagnosed && Elapsed >= Settle)
	{
		bDiagnosed = true;
		UAudioComponent* Audio = Synth->GetAudioComponent();
		USceneComponent* Anchor = Voice.GetProbeAnchor();
		VoiceReport(FString::Printf(TEXT("diagnosi: voce %s, %s, campioni letti %llu, inviati %lld; suono %s, volume %.2f, attaccato al punto %s, inviluppo massimo %.4f"),
			Synth->IsPlaying() ? TEXT("in corso") : TEXT("ferma"), Synth->IsIdling() ? TEXT("a vuoto") : TEXT("piena"),
			Synth->GetSampleCounter(), Submitted, Audio && Audio->IsPlaying() ? TEXT("in corso") : TEXT("fermo"),
			Audio ? Audio->VolumeMultiplier : -1.f, Audio && Anchor && Audio->GetAttachParent() == Anchor ? TEXT("sì") : TEXT("no"),
			*SynthLevel));
	}
	if (!bRecording && Elapsed >= Settle)
	{
		FScopeLock Lock(&Capture->Section);
		Capture->Buffer.Reset();
		Capture->bRecording = true;
		bRecording = true;
	}
	// Il livello per la bocca come lo legge il gioco: si conta solo quando ne arriva uno nuovo mentre si registra. Si
	// segue anche quando non si registra, perché uno arrivato prima non conti dopo.
	if (const FVoxRemoteVoice* Probe = Voice.Voices.FindByPredicate([](const FVoxRemoteVoice& Candidate) { return Candidate.bFixedMouth; }))
	{
		if (Probe->SpeechReads != LastSpeechReads)
		{
			LastSpeechReads = Probe->SpeechReads;
			if (bRecording && !Case.bTransition)
			{
				Case.Speech.Add(Probe->SpeechLevel);
			}
		}
	}
	if (bRecording && Elapsed >= Settle + Length)
	{
		{
			FScopeLock Lock(&Capture->Section);
			Capture->bRecording = false;
			Case.Audio = MoveTemp(Capture->Buffer);
			Capture->Buffer.Reset();
		}
		if (Case.bTransition)
		{
			MeasureTransition(Case);
		}
		else
		{
			Measure(Case);
		}
		if (++Current < Cases.Num())
		{
			BeginCase();
			return false;
		}
		const bool bPassed = Judge();
		WriteWav();
		Restore();
		bDone = true;
		if (FParse::Param(FCommandLine::Get(), TEXT("VoxEsci")))
		{
			FPlatformMisc::RequestExitWithStatus(false, bPassed ? 0 : 1, TEXT("Vox.ProvaVoce"));
		}
		return true;
	}
	return false;
}

void FVoxVoiceProbe::Measure(FCase& Case) const
{
	const int32 Channels = FMath::Max(1, Capture->Channels);
	double Left = 0.0, Right = 0.0, Diff = 0.0, DiffL = 0.0, DiffR = 0.0;
	float PrevL = 0.f, PrevR = 0.f;
	const int32 Frames = Case.Audio.Num() / Channels;
	for (int32 Frame = 0; Frame < Frames; ++Frame)
	{
		const float L = Case.Audio[Frame * Channels];
		const float R = Channels > 1 ? Case.Audio[Frame * Channels + 1] : L;
		Left += L * L;
		Right += R * R;
		DiffL += FMath::Square(L - PrevL);
		DiffR += FMath::Square(R - PrevR);
		PrevL = L;
		PrevR = R;
	}
	const double N = FMath::Max(1, Frames);
	Case.LeftDb = ToDb(Left / N);
	Case.RightDb = ToDb(Right / N);
	Case.LevelDb = ToDb((Left + Right) / (2.0 * N));
	Diff = DiffL + DiffR;
	Case.HighSideDb = ToDb(DiffL / N) - ToDb(DiffR / N);
	// Quanto sono forti le alte rispetto al totale: la differenza tra un campione e il precedente pesa le alte.
	Case.Brightness = (Left + Right) > 1e-20 ? FMath::Sqrt(Diff / (Left + Right)) : 0.0;
	TArray<double> Speech;
	for (const float Level : Case.Speech)
	{
		Speech.Add(ToDb(static_cast<double>(Level) * Level));
	}
	Case.SpeechPeakDb = Percentile(Speech, 1.0);
	Case.SpeechDb = Percentile(Speech, 0.5);
	Case.SpeechSwingDb = Speech.IsEmpty() ? 0.0 : Percentile(Speech, 0.95) - Percentile(Speech, 0.05);
	VoiceReport(FString::Printf(TEXT("misura %s: sinistra %.1f dB, destra %.1f dB, sinistra meno destra sulle alte %+.1f dB, alte %.3f; per la bocca %s"),
		*Case.Name, Case.LeftDb, Case.RightDb, Case.HighSideDb, Case.Brightness,
		Speech.IsEmpty() ? TEXT("niente") : *FString::Printf(TEXT("picco %.1f dB, mediana %.1f dB, oscilla di %.1f dB (%d letture)"),
			Case.SpeechPeakDb, Case.SpeechDb, Case.SpeechSwingDb, Speech.Num())));
}

void FVoxVoiceProbe::MeasureTransition(FCase& Case) const
{
	const int32 Channels = FMath::Max(1, Capture->Channels);
	const int32 Rate = FMath::Max(1, Capture->Rate);
	const int32 Frames = Case.Audio.Num() / Channels;
	const int32 Block = FMath::Max(1, FMath::RoundToInt(BlockSeconds * Rate));
	auto PowerOf = [&](int32 First, int32 Last)
	{
		double Sum = 0.0;
		for (int32 Index = First * Channels; Index < Last * Channels; ++Index)
		{
			Sum += FMath::Square(Case.Audio[Index]);
		}
		return Last > First ? Sum / ((Last - First) * Channels) : 0.0;
	};
	// Silenzio vero: dopo l'ultimo blocco da 10 ms che è ancora a meno di 50 dB dalla stessa stanza.
	const double Floor = Cases[0].LevelDb - 50.0;
	int32 LastLoud = -1;
	for (int32 First = 0; First + Block <= Frames; First += Block)
	{
		if (ToDb(PowerOf(First, First + Block)) > Floor)
		{
			LastLoud = First + Block;
		}
	}
	Case.BeforeDb = ToDb(PowerOf(0, FMath::Min(Frames, 2 * Block)));
	Case.SilentAfter = LastLoud < 0 ? 0.0 : static_cast<double>(LastLoud) / Rate;
	Case.QuietAfter = QuietFrame < 0 ? -1.0 : static_cast<double>(QuietFrame) / Rate;
	const int32 From = QuietFrame < 0 ? Frames : static_cast<int32>(FMath::Min<int64>(QuietFrame, Frames));
	Case.LevelDb = ToDb(PowerOf(From, Frames));
	VoiceReport(FString::Printf(TEXT("misura %s: prima del cambio %.1f dB, silenzio dopo %.0f ms, via libera alla take dopo %s, poi %.1f dB"),
		*Case.Name, Case.BeforeDb, Case.SilentAfter * 1000.0,
		Case.QuietAfter < 0.0 ? TEXT("mai") : *FString::Printf(TEXT("%.0f ms"), Case.QuietAfter * 1000.0), Case.LevelDb));
}

bool FVoxVoiceProbe::Judge()
{
	const FCase& Left = Cases[0];
	int32 Passed = 0;
	int32 Checked = 0;
	auto Check = [&Passed, &Checked](bool bOk, const FString& Name, const FString& What)
	{
		Passed += bOk ? 1 : 0;
		++Checked;
		VoiceReport(FString::Printf(TEXT("%s %s: %s"), bOk ? TEXT("OK     ") : TEXT("FALLITO"), *Name, *What));
	};
	const bool bHeard = Left.LevelDb > -60.0;
	for (const FCase& Case : Cases)
	{
		if (Case.Name == TEXT("sinistra"))
		{
			// Sulle voci basse la testa fa poca ombra (pochi dB su tutto il suono); sulle alte tanta: si giudica lì.
			Check(bHeard && Case.HighSideDb >= 6.0, Case.Name,
				FString::Printf(TEXT("sulle alte a sinistra %.1f dB più forte che a destra (serve almeno 6; su tutto il suono %.1f), livello %.1f dB"),
					Case.HighSideDb, Case.LeftDb - Case.RightDb, Case.LevelDb));
		}
		else if (Case.Name == TEXT("destra"))
		{
			Check(bHeard && -Case.HighSideDb >= 6.0, Case.Name,
				FString::Printf(TEXT("sulle alte a destra %.1f dB più forte che a sinistra (serve almeno 6; su tutto il suono %.1f)"),
					-Case.HighSideDb, Case.RightDb - Case.LeftDb));
		}
		else if (Case.bTransition)
		{
			// Dal via libera alla take in poi non deve uscire niente: è lì che comincerebbe a registrare.
			const double Drop = Left.LevelDb - Case.LevelDb;
			const bool bInTime = Case.QuietAfter >= 0.0 && Case.QuietAfter <= QuietLimitSeconds;
			const bool bSilentAfter = Case.QuietAfter >= 0.0 && Case.SilentAfter <= Case.QuietAfter;
			Check(bHeard && bInTime && bSilentAfter && (Drop >= 50.0 || Case.LevelDb < -90.0), Case.Name,
				FString::Printf(TEXT("via libera dopo %.0f ms (al massimo %.0f), silenzio vero dopo %.0f ms, poi %.1f dB sotto la stessa stanza (serve almeno 50)"),
					Case.QuietAfter * 1000.0, QuietLimitSeconds * 1000.0, Case.SilentAfter * 1000.0, Drop));
		}
		else if (!Case.bSilent)
		{
			const double Drop = Left.LevelDb - Case.LevelDb;
			const double Dull = Left.Brightness > 0.0 ? Case.Brightness / Left.Brightness : 1.0;
			Check(bHeard && Drop >= 6.0 && Drop <= 45.0 && Dull <= 0.8, Case.Name,
				FString::Printf(TEXT("%.1f dB più bassa della stessa stanza (tra 6 e 45), alte al %.0f%% (al massimo 80)"), Drop, Dull * 100.0));
		}
		else
		{
			const double Drop = Left.LevelDb - Case.LevelDb;
			Check(bHeard && (Drop >= 50.0 || Case.LevelDb < -90.0), Case.Name,
				FString::Printf(TEXT("silenzio: %.1f dB sotto la stessa stanza (serve almeno 50)"), Drop));
		}
	}
	// La bocca (compito 032): il gioco legge il livello della voce mandata, comunque questo PC la senta.
	double Spread = 0.0;
	double MinSwing = 1000.0;
	FString FlattestCase;
	TArray<double> AllSpeech;
	int32 FewestReads = TNumericLimits<int32>::Max();
	int32 Leaks = 0;
	for (const FCase& Case : Cases)
	{
		if (Case.bTransition)
		{
			continue;
		}
		if (Case.bSilent)
		{
			Leaks += Case.Speech.Num();
			continue;
		}
		Spread = FMath::Max(Spread, FMath::Abs(Case.SpeechPeakDb - Left.SpeechPeakDb));
		if (Case.SpeechSwingDb < MinSwing)
		{
			MinSwing = Case.SpeechSwingDb;
			FlattestCase = Case.Name;
		}
		for (const float Level : Case.Speech)
		{
			AllSpeech.Add(ToDb(static_cast<double>(Level) * Level));
		}
		FewestReads = FMath::Min(FewestReads, Case.Speech.Num());
	}
	const bool bReads = FewestReads >= MinSpeechReads;
	const double Offset = Left.SpeechPeakDb - ExpectedPeakDb;
	Check(bReads && Spread <= SpeechSameDb && FMath::Abs(Offset) <= SpeechSignalDb, TEXT("bocca, livello"),
		FString::Printf(TEXT("il picco delle sillabe è uguale da vicino e dalla porta aperta (al massimo %.1f dB di differenza, serve al massimo %.1f) e %+.1f dB da quello del segnale mandato (al massimo %.1f), almeno %d letture per caso"),
			Spread, SpeechSameDb, Offset, SpeechSignalDb, FewestReads == TNumericLimits<int32>::Max() ? 0 : FewestReads));
	const double AllSwing = AllSpeech.IsEmpty() ? 0.0 : Percentile(AllSpeech, 0.95) - Percentile(AllSpeech, 0.05);
	Check(bReads && AllSwing >= SpeechSwingMinDb && MinSwing >= SpeechCaseSwingMinDb, TEXT("bocca, sillabe"),
		FString::Printf(TEXT("con le sillabe il livello oscilla di %.1f dB in tutte le %d letture (serve almeno %.0f; il segnale mandato %.1f) e di almeno %.1f dB in ogni caso (%s; serve almeno %.0f)"),
			AllSwing, AllSpeech.Num(), SpeechSwingMinDb, ExpectedSwingDb, MinSwing >= 1000.0 ? 0.0 : MinSwing,
			FlattestCase.IsEmpty() ? TEXT("nessuno") : *FlattestCase, SpeechCaseSwingMinDb));
	Check(Leaks == 0, TEXT("bocca, silenzio"),
		FString::Printf(TEXT("a porta chiusa, chiusa a chiave e ON AIR nessun livello (%d letture)"), Leaks));
	if (!bHeard)
	{
		VoiceReport(FString::Printf(TEXT("FALLITO: nella stessa stanza non si sente niente (%.1f dB): la voce non arriva all'uscita"), Left.LevelDb));
	}
	const bool bAll = Passed == Checked;
	VoiceReport(FString::Printf(TEXT("%s, %d prove su %d; il suono è in Saved/voce-prova.wav"), bAll ? TEXT("FATTO") : TEXT("FALLITO"), Passed, Checked));
	return bAll;
}

void FVoxVoiceProbe::WriteWav() const
{
	const int32 Channels = FMath::Max(1, Capture->Channels);
	const int32 Rate = Capture->Rate;
	TArray<int16> Pcm;
	for (const FCase& Case : Cases)
	{
		for (const float Sample : Case.Audio)
		{
			Pcm.Add(static_cast<int16>(FMath::Clamp(Sample, -1.f, 1.f) * 32767.f));
		}
		Pcm.AddZeroed(Rate / 4 * Channels);
	}
	TArray<uint8> Bytes;
	const uint32 DataSize = Pcm.Num() * sizeof(int16);
	Bytes.Append(reinterpret_cast<const uint8*>("RIFF"), 4);
	WriteLe(Bytes, 36 + DataSize, 4);
	Bytes.Append(reinterpret_cast<const uint8*>("WAVEfmt "), 8);
	WriteLe(Bytes, 16, 4);
	WriteLe(Bytes, 1, 2);
	WriteLe(Bytes, Channels, 2);
	WriteLe(Bytes, Rate, 4);
	WriteLe(Bytes, Rate * Channels * sizeof(int16), 4);
	WriteLe(Bytes, Channels * sizeof(int16), 2);
	WriteLe(Bytes, 16, 2);
	Bytes.Append(reinterpret_cast<const uint8*>("data"), 4);
	WriteLe(Bytes, DataSize, 4);
	Bytes.Append(reinterpret_cast<const uint8*>(Pcm.GetData()), DataSize);
	FFileHelper::SaveArrayToFile(Bytes, *FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("voce-prova.wav")));
}

void FVoxVoiceProbe::Restore()
{
	UWorld* World = Voice.GetWorld();
	if (Capture.IsValid() && World)
	{
		if (FAudioDeviceHandle Device = World->GetAudioDevice())
		{
			Device->UnregisterSubmixBufferListener(Capture.ToSharedRef(), Device->GetMainSubmixObject());
		}
		Capture.Reset();
	}
	if (Synth.IsValid())
	{
		Synth->Stop();
		Synth->ClosePacketStream();
		Synth->DestroyComponent();
		Synth.Reset();
	}
	Voice.RemoveProbeVoice();
	if (Door.IsValid())
	{
		Door->SetState(DoorWas);
	}
	if (Listener.IsValid())
	{
		Listener->SetOnAir(false);
	}
	if (APlayerController* PC = World && GEngine ? GEngine->GetFirstLocalPlayerController(World) : nullptr)
	{
		PC->ClearAudioListenerOverride();
	}
}

void FVoxVoiceProbe::Fail(const FString& Problem)
{
	VoiceReport(FString::Printf(TEXT("FERMO, %s"), *Problem));
	Restore();
	bDone = true;
	if (FParse::Param(FCommandLine::Get(), TEXT("VoxEsci")))
	{
		FPlatformMisc::RequestExitWithStatus(false, 2, TEXT("Vox.ProvaVoce"));
	}
}
