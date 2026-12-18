#include "Voice/VoxVoiceSubsystem.h"

#include "AudioDevice.h"
#include "AudioPluginUtilities.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxGameState.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/VoiceInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Net/VoiceConfig.h"
#include "OnlineSubsystem.h"
#include "OnlineSubsystemUtils.h"
#include "ResonanceAudioBlueprintFunctionLibrary.h"
#include "ResonanceAudioEnums.h"
#include "ResonanceAudioSpatializationSourceSettings.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include "UObject/UObjectIterator.h"
#include "Voice/VoxVoiceProbe.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"
#include "World/VoxRoom.h"

namespace
{
	// La bocca sta poco sotto gli occhi.
	constexpr float MouthBelowEyes = 12.f;
	// Quanto in fretta volume, taglio e posizione seguono le regole: abbastanza da non sentire scatti.
	constexpr float GainSmoothing = 0.06f;
	constexpr float PlaceSmoothing = 0.08f;
	constexpr float NoFilterAboveHz = 19000.f;
	// Sull'host si ricontrolla chi può sentire chi quattro volte al secondo, e subito quando cambia una porta o qualcuno
	// va ON AIR.
	constexpr double ServerCheckSeconds = 0.25;
	// Con le voci a zero il mixer suona ancora il blocco già calcolato (circa 40 ms sul PC di casa): la take aspetta
	// un decimo di secondo.
	constexpr double QuietMarginSeconds = 0.1;
	// Per il ritardo: sopra questo livello la voce si sente, e dopo questo silenzio ricomincia.
	constexpr float HeardLevel = 0.01f;
	constexpr double SilenceBeforeOnset = 0.6;
	constexpr int32 KeptLatencies = 10;
	// Il livello per la bocca vale un decimo di secondo da quando il mixer l'ha misurato (FVoxSpeechCell::FreshSeconds,
	// come in UVoxMouthComponent); la prima volta che passa i -50 dB lo scrive il registro.
	constexpr float SpeechLogLevel = 0.003f;
	constexpr int32 KnockSampleRate = 48000;

	/**
	 * Il suono di una stanza per Resonance: materiali e coda, dalle tre parole di Astra per luogo (revisione del 004).
	 * Da confermare in cuffia su due PC.
	 */
	struct FVoxRoomSound
	{
		const TCHAR* Reverb;
		ERaMaterialName Walls;
		ERaMaterialName Floor;
		ERaMaterialName Ceiling;
		float Reflections;
		float ReverbGain;
		float ReverbTime;
		float Brightness;
	};

	const FVoxRoomSound RoomSounds[] = {
		// Stanza di doppiaggio: asciutta, calda, raccolta (pannelli e tende, come uno studio).
		{ TEXT("studio"), ERaMaterialName::CURTAIN_HEAVY, ERaMaterialName::PARQUET_ONCONCRETE, ERaMaterialName::ACOUSTIC_CEILING_TILES, 0.6f, 0.4f, 0.45f, -0.25f },
		// Corridoio: breve, morbido, diffuso (intonaco grezzo, controsoffitto, linoleum).
		{ TEXT("corridoio"), ERaMaterialName::PLASTER_ROUGH, ERaMaterialName::LINOLEUM_ON_CONCRETE, ERaMaterialName::ACOUSTIC_CEILING_TILES, 0.8f, 0.7f, 0.65f, -0.15f },
		// Foyer: ampio, marmo, rimbomba.
		{ TEXT("foyer"), ERaMaterialName::PLASTER_SMOOTH, ERaMaterialName::MARBLE, ERaMaterialName::PLASTER_SMOOTH, 1.f, 1.f, 1.2f, 0.1f },
		// Sala ristoro: calda, viva, intima (legno, una coda corta ma presente).
		{ TEXT("ristoro"), ERaMaterialName::WOOD_PANEL, ERaMaterialName::PARQUET_ONCONCRETE, ERaMaterialName::WOOD_CEILING, 0.9f, 0.8f, 0.7f, -0.1f },
		// Stanza del proiettore: piccola, cemento, dura.
		{ TEXT("proiettore"), ERaMaterialName::CONCRETE_BLOCK_PAINTED, ERaMaterialName::POLISHED_CONCRETE_OR_TILE, ERaMaterialName::CONCRETE_BLOCK_PAINTED, 1.f, 0.9f, 0.9f, 0.1f },
		// Cinema: ampio, ovattato, controllato (tende pesanti e moquette: la coda è lunga ma bassa e scura).
		{ TEXT("cinema"), ERaMaterialName::CURTAIN_HEAVY, ERaMaterialName::CURTAIN_HEAVY, ERaMaterialName::ACOUSTIC_CEILING_TILES, 0.5f, 0.5f, 1.f, -0.3f },
	};

	/** Chiama una funzione di Blueprint con un parametro solo: la stanza di Resonance è in un header privato. */
	template <typename T>
	void CallWith(UObject* Target, const TCHAR* Name, const T& Value)
	{
		UFunction* Function = Target ? Target->FindFunction(FName(Name)) : nullptr;
		FProperty* Param = Function ? CastField<FProperty>(Function->ChildProperties) : nullptr;
		if (!Param || Param->GetElementSize() != sizeof(T))
		{
			UE_LOG(LogVoxShow, Warning, TEXT("voce: Resonance non ha %s come me lo aspetto, la stanza resta com'era"), Name);
			return;
		}
		TArray<uint8> Buffer;
		Buffer.SetNumZeroed(Function->ParmsSize);
		Param->InitializeValue_InContainer(Buffer.GetData());
		Param->CopyCompleteValue(Param->ContainerPtrToValuePtr<void>(Buffer.GetData()), &Value);
		Target->ProcessEvent(Function, Buffer.GetData());
		Param->DestroyValue_InContainer(Buffer.GetData());
	}

	/** Tre colpi su una porta di legno, fatti al momento: niente file da caricare. */
	const TArray<uint8>& KnockPcm()
	{
		static TArray<uint8> Bytes;
		if (Bytes.IsEmpty())
		{
			const float Length = 0.6f;
			const int32 NumSamples = FMath::CeilToInt(Length * KnockSampleRate);
			TArray<int16> Samples;
			Samples.SetNumZeroed(NumSamples);
			FRandomStream Noise(4004);
			const float Starts[] = { 0.f, 0.17f, 0.36f };
			const float Strength[] = { 1.f, 0.82f, 0.93f };
			for (int32 Knock = 0; Knock < 3; ++Knock)
			{
				const int32 First = FMath::RoundToInt(Starts[Knock] * KnockSampleRate);
				for (int32 Index = First; Index < NumSamples; ++Index)
				{
					const float T = static_cast<float>(Index - First) / KnockSampleRate;
					if (T > 0.15f)
					{
						break;
					}
					// Il legno: due note basse che si spengono in fretta, più il colpo secco delle nocche.
					const float Body = FMath::Exp(-T / 0.028f) * (0.7f * FMath::Sin(2.f * PI * 112.f * T)
						+ 0.4f * FMath::Sin(2.f * PI * 238.f * T + 0.3f) + 0.22f * FMath::Sin(2.f * PI * 547.f * T));
					const float Click = FMath::Exp(-T / 0.004f) * Noise.FRandRange(-1.f, 1.f) * 0.45f;
					const float Value = Samples[Index] / 32767.f + Strength[Knock] * 0.55f * (Body + Click);
					Samples[Index] = static_cast<int16>(FMath::Clamp(Value, -1.f, 1.f) * 32767.f);
				}
			}
			Bytes.Append(reinterpret_cast<const uint8*>(Samples.GetData()), Samples.Num() * sizeof(int16));
		}
		return Bytes;
	}

	FString NameOf(const APlayerState* PlayerState)
	{
		if (!PlayerState) { return TEXT("la prova"); }
		const FString SpeakerName = AVoxGameState::GetPublicName(PlayerState);
		return SpeakerName.IsEmpty() ? FString(TEXT("Giocatore")) : SpeakerName;
	}

	FString Decibels(float Gain)
	{
		return Gain <= 0.0001f ? FString(TEXT("muto")) : FString::Printf(TEXT("%+.0f dB"), 20.f * FMath::LogX(10.f, Gain));
	}

	bool IsFresh(const FVoxRemoteVoice& Voice)
	{
		return Voice.SpeechTime >= 0.0 && FPlatformTime::Seconds() - Voice.SpeechTime <= FVoxSpeechCell::FreshSeconds;
	}

	UVoxVoiceSubsystem* VoiceOf(UWorld* World)
	{
		return World ? World->GetSubsystem<UVoxVoiceSubsystem>() : nullptr;
	}

	FAutoConsoleCommandWithWorldAndArgs VoiceCommand(TEXT("Vox.Voce"),
		TEXT("Com'è la voce adesso: dove sei, chi senti e come, i ritardi misurati."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (UVoxVoiceSubsystem* Voice = VoiceOf(World))
			{
				UE_LOG(LogVoxShow, Display, TEXT("%s"), *Voice->Describe());
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs OnAirCommand(TEXT("Vox.InOnda"),
		TEXT("Vox.InOnda [0|1]: va ON AIR (non senti nessuno) o smette. Senza numero cambia."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			APlayerController* PC = World ? GEngine->GetFirstLocalPlayerController(World) : nullptr;
			AVoxPlayerState* State = PC ? PC->GetPlayerState<AVoxPlayerState>() : nullptr;
			if (!State)
			{
				UE_LOG(LogVoxShow, Warning, TEXT("voce: Vox.InOnda funziona solo in partita"));
				return;
			}
			const bool bOnAir = Args.Num() > 0 ? Args[0] != TEXT("0") : !State->IsOnAir();
			State->RequestOnAir(bOnAir);
		}));

	FAutoConsoleCommandWithWorldAndArgs DoorCommand(TEXT("Vox.Porta"),
		TEXT("Vox.Porta <stanza> aperta|chiusa|chiave: cambia una porta. Solo sull'host, per le prove."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVoxVoiceSubsystem* Voice = VoiceOf(World);
			AVoxDoor* Door = Voice && Args.Num() >= 2 ? Voice->FindDoor(FName(*Args[0])) : nullptr;
			if (!Door || !Door->HasAuthority())
			{
				UE_LOG(LogVoxShow, Warning, TEXT("voce: Vox.Porta <stanza> aperta|chiusa|chiave, solo sull'host e con una porta che c'è"));
				return;
			}
			const EVoxDoorState State = Args[1] == TEXT("chiusa") ? EVoxDoorState::Closed
				: Args[1] == TEXT("chiave") ? EVoxDoorState::Locked : EVoxDoorState::Open;
			Door->SetState(State);
			UE_LOG(LogVoxShow, Display, TEXT("voce: porta %s %s"), *Args[0], *Args[1]);
		}));

	FAutoConsoleCommandWithWorldAndArgs ProbeCommand(TEXT("Vox.ProvaVoce"),
		TEXT("La prova del suono della voce (Tools/voce.ps1): sinistra, destra, porta aperta, chiusa, a chiave, ON AIR."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVoxVoiceSubsystem* Voice = VoiceOf(World))
			{
				FVoxVoiceProbe::Start(*Voice, Args.Contains(TEXT("panning")));
			}
		}));
}

UVoxVoiceSubsystem::UVoxVoiceSubsystem()
{
}

UVoxVoiceSubsystem* UVoxVoiceSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	return World ? World->GetSubsystem<UVoxVoiceSubsystem>() : nullptr;
}

bool UVoxVoiceSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

bool UVoxVoiceSubsystem::IsTickable() const
{
	const UWorld* World = GetWorld();
	return IsInitialized() && World && World->HasBegunPlay();
}

TStatId UVoxVoiceSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UVoxVoiceSubsystem, STATGROUP_Tickables);
}

void UVoxVoiceSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	BuildGraph();
	if (InWorld.GetNetMode() != NM_DedicatedServer)
	{
		if (IOnlineSubsystem* Online = Online::GetSubsystem(&InWorld))
		{
			if (IOnlineVoicePtr VoiceInterface = Online->GetVoiceInterface())
			{
				TalkingHandle = VoiceInterface->AddOnPlayerTalkingStateChangedDelegate_Handle(
					FOnPlayerTalkingStateChangedDelegate::CreateWeakLambda(this, [this](FUniqueNetIdRef Talker, bool bTalking)
					{
						const APlayerController* PC = GetLocalController();
						if (PC && PC->PlayerState && PC->PlayerState->GetUniqueId().IsValid() && *PC->PlayerState->GetUniqueId() == *Talker)
						{
							OnLocalTalking(bTalking);
						}
					}));
			}
		}
	}
}

void UVoxVoiceSubsystem::Deinitialize()
{
	delete Probe;
	Probe = nullptr;
	if (TalkingHandle.IsValid())
	{
		if (IOnlineSubsystem* Online = Online::GetSubsystem(GetWorld()))
		{
			if (IOnlineVoicePtr VoiceInterface = Online->GetVoiceInterface())
			{
				VoiceInterface->ClearOnPlayerTalkingStateChangedDelegate_Handle(TalkingHandle);
			}
		}
	}
	for (FVoxRemoteVoice& Voice : Voices)
	{
		if (Voice.PlayerState.IsValid())
		{
			UVOIPStatics::ResetPlayerVoiceTalker(Voice.PlayerState.Get());
		}
	}
	Voices.Reset();
	Super::Deinitialize();
}

void UVoxVoiceSubsystem::BuildGraph()
{
	UWorld* World = GetWorld();
	Acoustics.Reset();
	if (!World)
	{
		return;
	}
	for (TActorIterator<AVoxRoom> It(World); It; ++It)
	{
		FVoxSpace Space;
		Space.Id = It->RoomId;
		Space.Bounds = It->GetSpaceBounds();
		Space.Reverb = It->Reverb;
		Acoustics.AddSpace(Space);
	}
	for (TActorIterator<AVoxDoor> It(World); It; ++It)
	{
		FVoxPortal Portal;
		Portal.Id = It->DoorId;
		Portal.SpaceA = It->SpaceA;
		Portal.SpaceB = It->SpaceB;
		Portal.Center = It->GetOpeningCenter();
		Portal.Normal = It->GetIntoRoom();
		Portal.bHasDoor = It->HasLeaf();
		Portal.State = It->GetState();
		Acoustics.AddPortal(Portal);
	}
	ListenerSpace = NAME_None;
	bServerDirty = true;
	UE_LOG(LogVoxShow, Display, TEXT("voce: %d luoghi e %d passaggi nella mappa%s"), Acoustics.GetSpaces().Num(),
		Acoustics.GetPortals().Num(), Acoustics.IsEmpty() ? TEXT(": senza stanze la voce va diretta") : TEXT(""));
}

AVoxDoor* UVoxVoiceSubsystem::FindDoor(FName DoorId) const
{
	for (TActorIterator<AVoxDoor> It(GetWorld()); It; ++It)
	{
		if (It->DoorId == DoorId)
		{
			return *It;
		}
	}
	return nullptr;
}

TArray<AVoxDoor*> UVoxVoiceSubsystem::DoorsOf(FName RoomId) const
{
	TArray<AVoxDoor*> Doors;
	for (TActorIterator<AVoxDoor> It(GetWorld()); It; ++It)
	{
		if (It->HasLeaf() && (It->SpaceA == RoomId || It->SpaceB == RoomId))
		{
			Doors.Add(*It);
		}
	}
	return Doors;
}

int32 UVoxVoiceSubsystem::CountPawnsIn(FName Space, const AActor* Except) const
{
	int32 Count = 0;
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		if (*It != Except && It->GetPlayerState() && Acoustics.SpaceAt(It->GetActorLocation()) == Space)
		{
			++Count;
		}
	}
	return Count;
}

void UVoxVoiceSubsystem::OnDoorChanged(const AVoxDoor* Door)
{
	if (!Door)
	{
		return;
	}
	if (!Acoustics.SetDoorState(Door->DoorId, Door->GetState()))
	{
		BuildGraph();
	}
	// Subito, non al prossimo giro: chi chiude la porta non deve lasciar scappare mezza parola.
	bServerDirty = true;
	TickServer(0.f);
	TickLocal(0.f);
}

APlayerController* UVoxVoiceSubsystem::GetLocalController() const
{
	UWorld* World = GetWorld();
	return World && GEngine ? GEngine->GetFirstLocalPlayerController(World) : nullptr;
}

bool UVoxVoiceSubsystem::GetListener(FVoxEar& OutEar) const
{
	APlayerController* PC = GetLocalController();
	if (!PC)
	{
		return false;
	}
	FVector Front, Right;
	PC->GetAudioListenerPosition(OutEar.Position, Front, Right);
	OutEar.Space = Acoustics.SpaceAt(OutEar.Position);
	const AVoxPlayerState* State = PC->GetPlayerState<AVoxPlayerState>();
	OutEar.bOnAir = State && State->IsOnAir();
	return true;
}

bool UVoxVoiceSubsystem::GetMouth(const APlayerState* PlayerState, FVector& OutMouth)
{
	const APawn* Pawn = PlayerState ? PlayerState->GetPawn() : nullptr;
	if (!Pawn)
	{
		return false;
	}
	OutMouth = Pawn->GetPawnViewLocation() - FVector(0.f, 0.f, MouthBelowEyes);
	return true;
}

USoundAttenuation* UVoxVoiceSubsystem::GetVoiceAttenuation()
{
	if (!VoiceAttenuation)
	{
		VoiceAttenuation = NewObject<USoundAttenuation>(this, TEXT("VoceNelloSpazio"));
		FSoundAttenuationSettings& Settings = VoiceAttenuation->Attenuation;
		// La distanza la decidono le regole (VoxAcoustics): il motore non attenua per conto suo.
		Settings.bAttenuate = false;
		Settings.bSpatialize = true;
		Settings.SpatializationAlgorithm = ESoundSpatializationAlgorithm::SPATIALIZATION_HRTF;
		Settings.bAttenuateWithLPF = false;
		Settings.bEnableListenerFocus = false;
		Settings.bEnableOcclusion = false;
		Settings.bEnableReverbSend = true;
		UResonanceAudioSpatializationSourceSettings* Resonance =
			NewObject<UResonanceAudioSpatializationSourceSettings>(VoiceAttenuation, TEXT("Resonance"));
		Resonance->SpatializationMethod = ERaSpatializationMethod::HRTF;
		// Una bocca parla in avanti ma si sente intorno: niente direttività per ora.
		Resonance->Pattern = 0.f;
		Resonance->Sharpness = 1.f;
		Resonance->Spread = 0.f;
		Resonance->Rolloff = ERaDistanceRolloffModel::NONE;
		Settings.PluginSettings.SpatializationPluginSettingsArray.Add(Resonance);
	}
	return VoiceAttenuation;
}

void UVoxVoiceSubsystem::ApplyToAttached(USceneComponent* Anchor, float Gain, float LowpassHz)
{
	if (!Anchor)
	{
		return;
	}
	const bool bFilter = LowpassHz < NoFilterAboveHz;
	for (USceneComponent* Child : Anchor->GetAttachChildren())
	{
		UAudioComponent* Audio = Cast<UAudioComponent>(Child);
		if (!Audio)
		{
			continue;
		}
		// La tolleranza fra aggiornamenti non deve lasciare una voce residua a fine dissolvenza.
		if ((Gain == 0.f && Audio->VolumeMultiplier != 0.f) || !FMath::IsNearlyEqual(Audio->VolumeMultiplier, Gain, 0.002f))
		{
			Audio->SetVolumeMultiplier(Gain);
		}
		if (Audio->bEnableLowPassFilter != bFilter)
		{
			Audio->SetLowPassFilterEnabled(bFilter);
		}
		if (bFilter && !FMath::IsNearlyEqual(Audio->LowPassFilterFrequency, LowpassHz, LowpassHz * 0.02f))
		{
			Audio->SetLowPassFilterFrequency(LowpassHz);
		}
	}
}

USceneComponent* UVoxVoiceSubsystem::MakeAnchor()
{
	UWorld* World = GetWorld();
	if (!AnchorOwner && World)
	{
		FActorSpawnParameters Params;
		Params.Name = TEXT("VoxVoci");
		Params.ObjectFlags |= RF_Transient;
		Params.NameMode = FActorSpawnParameters::ESpawnActorNameMode::Requested;
		AnchorOwner = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, Params);
		if (AnchorOwner)
		{
			USceneComponent* Root = NewObject<USceneComponent>(AnchorOwner, TEXT("Radice"));
			AnchorOwner->SetRootComponent(Root);
			Root->RegisterComponent();
		}
	}
	if (!AnchorOwner)
	{
		return nullptr;
	}
	USceneComponent* Anchor = NewObject<USceneComponent>(AnchorOwner);
	Anchor->SetUsingAbsoluteLocation(true);
	Anchor->SetUsingAbsoluteRotation(true);
	Anchor->SetupAttachment(AnchorOwner->GetRootComponent());
	Anchor->RegisterComponent();
	return Anchor;
}

void UVoxVoiceSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	TickServer(DeltaTime);
	TickLocal(DeltaTime);
	if (Probe && Probe->Tick(DeltaTime))
	{
		delete Probe;
		Probe = nullptr;
	}
}

void UVoxVoiceSubsystem::SyncTalkers()
{
	UWorld* World = GetWorld();
	AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
	APlayerController* PC = GetLocalController();
	if (!GameState || !PC)
	{
		return;
	}
	// Chi sono io. Sul client il mio PlayerState arriva dalla rete prima che il controller lo conosca: per un po'
	// PC->PlayerState è vuoto e il confronto da solo mi prenderebbe per un altro. L'ID di rete del giocatore locale
	// c'è da subito.
	const ULocalPlayer* Local = PC->GetLocalPlayer();
	const FUniqueNetIdRepl LocalId = Local ? Local->GetPreferredUniqueNetId() : FUniqueNetIdRepl();
	auto IsMe = [PC, &LocalId](const APlayerState* State)
	{
		return State == PC->PlayerState || (LocalId.IsValid() && State->GetUniqueId() == LocalId)
			|| (State->GetOwner() == PC);
	};
	for (int32 Index = Voices.Num() - 1; Index >= 0; --Index)
	{
		FVoxRemoteVoice& Voice = Voices[Index];
		if (!Voice.bFixedMouth && (!Voice.PlayerState.IsValid() || IsMe(Voice.PlayerState.Get())))
		{
			if (Voice.Anchor)
			{
				Voice.Anchor->DestroyComponent();
			}
			if (Voice.Talker)
			{
				// Toglie anche la voce dalla mappa dei talker del motore (OnComponentDestroyed).
				Voice.Talker->DestroyComponent();
			}
			UE_LOG(LogVoxShow, Display, TEXT("voce: una voce in meno"));
			Voices.RemoveAt(Index);
		}
	}
	for (APlayerState* State : GameState->PlayerArray)
	{
		if (!State || IsMe(State) || !State->GetUniqueId().IsValid()
			|| Voices.ContainsByPredicate([State](const FVoxRemoteVoice& Voice) { return Voice.PlayerState == State; }))
		{
			continue;
		}
		FVoxRemoteVoice& Voice = Voices.AddDefaulted_GetRef();
		Voice.PlayerState = State;
		Voice.Anchor = MakeAnchor();
		Voice.Talker = UVOIPTalker::CreateTalkerForPlayer(State);
		AddSpeechMeter(Voice);
		if (Voice.Talker)
		{
			Voice.Talker->Settings.ComponentToAttachTo = Voice.Anchor;
			Voice.Talker->Settings.AttenuationSettings = GetVoiceAttenuation();
			Voice.Talker->Settings.SourceEffectChain = Voice.SpeechChain;
		}
		UE_LOG(LogVoxShow, Display, TEXT("voce: %s parla nello spazio, dalla sua bocca"), *NameOf(State));
	}
}

void UVoxVoiceSubsystem::TickLocal(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || World->GetNetMode() == NM_DedicatedServer)
	{
		return;
	}
	FVoxEar Listener;
	if (!GetListener(Listener))
	{
		return;
	}
	if (Listener.Space != ListenerSpace)
	{
		ListenerSpace = Listener.Space;
		UpdateRoomAcoustics(ListenerSpace);
	}
	if (Listener.bOnAir != bListenerOnAir)
	{
		bListenerOnAir = Listener.bOnAir;
		UE_LOG(LogVoxShow, Display, TEXT("voce: %s"), bListenerOnAir ? TEXT("sei ON AIR, non senti nessuno") : TEXT("non sei più ON AIR"));
	}
	SyncTalkers();
	bool bQuiet = Listener.bOnAir;
	for (FVoxRemoteVoice& Voice : Voices)
	{
		UpdateVoice(Voice, Listener, DeltaTime);
		ReadSpeech(Voice);
		bQuiet &= Voice.Gain <= 0.f;
	}
	if (!bQuiet)
	{
		QuietSince = -1.0;
	}
	else if (QuietSince < 0.0)
	{
		QuietSince = AudioNow();
	}
}

double UVoxVoiceSubsystem::AudioNow() const
{
	if (const UWorld* World = GetWorld())
	{
		if (FAudioDeviceHandle Device = World->GetAudioDevice())
		{
			return Device->GetAudioClock();
		}
	}
	return FPlatformTime::Seconds();
}

void UVoxVoiceSubsystem::OnOnAirChanged()
{
	// Subito, non al prossimo giro: chi va in onda non deve sentire la coda della frase di un altro.
	bServerDirty = true;
	TickServer(0.f);
	TickLocal(0.f);
}

bool UVoxVoiceSubsystem::IsQuietForTake() const
{
	return QuietSince >= 0.0 && AudioNow() - QuietSince >= QuietMarginSeconds;
}

void UVoxVoiceSubsystem::UpdateVoice(FVoxRemoteVoice& Voice, const FVoxEar& Listener, float DeltaTime)
{
	FVector Mouth;
	FVoxHearing Hearing;
	const bool bHasMouth = Voice.bFixedMouth ? (Mouth = Voice.FixedMouth, true) : GetMouth(Voice.PlayerState.Get(), Mouth);
	if (bHasMouth)
	{
		FVoxEar Source;
		Source.Position = Mouth;
		Source.Space = Voice.FixedSpace;
		Hearing = Acoustics.Hear(Listener, Source);
	}
	const float TargetGain = Hearing.bBlocked ? 0.f : Hearing.Gain;
	const float TargetLowpass = Hearing.bBlocked ? Voice.LowpassHz : Hearing.LowpassHz;
	// Le voci si spengono di colpo quando cambia una regola (porta, ON AIR) e restano spente finché chi ascolta è ON AIR;
	// per il resto seguono piano.
	if (!Voice.bPlaced || (Hearing.bBlocked && (DeltaTime <= 0.f || Listener.bOnAir)))
	{
		Voice.Gain = TargetGain;
		Voice.LowpassHz = TargetLowpass;
		Voice.Apparent = Hearing.Apparent;
		Voice.bPlaced = bHasMouth;
	}
	else if (DeltaTime > 0.f)
	{
		const float GainAlpha = 1.f - FMath::Exp(-DeltaTime / GainSmoothing);
		const float PlaceAlpha = 1.f - FMath::Exp(-DeltaTime / PlaceSmoothing);
		Voice.Gain = FMath::Lerp(Voice.Gain, TargetGain, GainAlpha);
		// Anche una via aperta, come quella fra le due ali, può superare la distanza udibile.
		if (TargetGain == 0.f && Voice.Gain < 0.005f)
		{
			Voice.Gain = 0.f;
		}
		Voice.LowpassHz = FMath::Exp(FMath::Lerp(FMath::Loge(Voice.LowpassHz), FMath::Loge(TargetLowpass), GainAlpha));
		Voice.Apparent = FMath::Lerp(Voice.Apparent, Hearing.Apparent, PlaceAlpha);
	}
	if (Voice.Anchor)
	{
		Voice.Anchor->SetWorldLocation(Voice.Apparent);
		ApplyToAttached(Voice.Anchor, Voice.Gain, Voice.LowpassHz);
	}

	// Sull'host nessuno blocca la voce in rete prima che arrivi: la si ferma qui, prima che suoni.
	UWorld* World = GetWorld();
	APlayerState* State = Voice.PlayerState.Get();
	if (World && World->GetNetMode() == NM_ListenServer && State && State->GetUniqueId().IsValid())
	{
		const bool bMute = Hearing.bBlocked;
		if (bMute != Voice.bLocallyMuted)
		{
			if (IOnlineSubsystem* Online = Online::GetSubsystem(World))
			{
				if (IOnlineVoicePtr VoiceInterface = Online->GetVoiceInterface())
				{
					if (bMute)
					{
						VoiceInterface->MuteRemoteTalker(0, *State->GetUniqueId(), false);
					}
					else
					{
						VoiceInterface->UnmuteRemoteTalker(0, *State->GetUniqueId(), false);
					}
				}
			}
			Voice.bLocallyMuted = bMute;
		}
	}

	const FString Now = bHasMouth ? Hearing.Describe() + (Hearing.bBlocked ? TEXT(", non si sente") : TEXT(""))
		: FString(TEXT("senza corpo, non si sente"));
	if (Now != Voice.LastLog)
	{
		Voice.LastLog = Now;
		UE_LOG(LogVoxShow, Display, TEXT("voce: %s -> %s"), *NameOf(State), *Now);
	}
	Voice.Last = Hearing;
	MeasureLatency(Voice);
}

void UVoxVoiceSubsystem::UpdateRoomAcoustics(FName Space)
{
	const FVoxSpace* Room = Acoustics.FindSpace(Space);
	const FVoxRoomSound* Sound = nullptr;
	if (Room)
	{
		for (const FVoxRoomSound& Candidate : RoomSounds)
		{
			if (Room->Reverb == FName(Candidate.Reverb))
			{
				Sound = &Candidate;
				break;
			}
		}
	}
	UE_LOG(LogVoxShow, Display, TEXT("voce: sei in %s%s"), Space.IsNone() ? TEXT("un posto senza stanza") : *Space.ToString(),
		Sound ? *FString::Printf(TEXT(", riverbero %s"), Sound->Reverb) : TEXT(", senza riverbero"));

	if (!RoomPreset)
	{
		UClass* PresetClass = FindObject<UClass>(nullptr, TEXT("/Script/ResonanceAudio.ResonanceAudioReverbPluginPreset"));
		if (!PresetClass)
		{
			return;
		}
		RoomPreset = NewObject<UObject>(this, PresetClass, TEXT("StanzaResonance"));
		// La classe è in un header privato del plugin: il puntatore si passa così com'è.
		UResonanceAudioBlueprintFunctionLibrary::SetGlobalReverbPreset(reinterpret_cast<UResonanceAudioReverbPluginPreset*>(RoomPreset.Get()));
	}
	CallWith(RoomPreset, TEXT("SetEnableRoomEffects"), Sound != nullptr);
	if (!Sound)
	{
		return;
	}
	CallWith(RoomPreset, TEXT("SetRoomPosition"), Room->Bounds.GetCenter());
	CallWith(RoomPreset, TEXT("SetRoomRotation"), FQuat::Identity);
	CallWith(RoomPreset, TEXT("SetRoomDimensions"), Room->Bounds.GetSize());
	const TArray<ERaMaterialName> Materials = { Sound->Walls, Sound->Walls, Sound->Floor, Sound->Ceiling, Sound->Walls, Sound->Walls };
	CallWith(RoomPreset, TEXT("SetRoomMaterials"), Materials);
	CallWith(RoomPreset, TEXT("SetReflectionScalar"), Sound->Reflections);
	CallWith(RoomPreset, TEXT("SetReverbGain"), Sound->ReverbGain);
	CallWith(RoomPreset, TEXT("SetReverbTimeModifier"), Sound->ReverbTime);
	CallWith(RoomPreset, TEXT("SetReverbBrightness"), Sound->Brightness);
}

void UVoxVoiceSubsystem::TickServer(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || (World->GetNetMode() != NM_ListenServer && World->GetNetMode() != NM_DedicatedServer))
	{
		return;
	}
	const double Now = World->GetTimeSeconds();
	if (!bServerDirty && Now < NextServerCheck)
	{
		return;
	}
	NextServerCheck = Now + ServerCheckSeconds;
	bServerDirty = false;
	AGameStateBase* GameState = World->GetGameState();
	if (!GameState)
	{
		return;
	}

	// Le stanze vuote si riaprono con la chiave: nessuno resta chiuso fuori da una stanza senza nessuno.
	for (TActorIterator<AVoxDoor> It(World); It; ++It)
	{
		if (It->GetState() == EVoxDoorState::Locked && CountPawnsIn(It->SpaceB, nullptr) == 0)
		{
			It->SetState(EVoxDoorState::Closed);
			UE_LOG(LogVoxShow, Display, TEXT("voce: %s è vuota, la porta non è più chiusa a chiave"), *It->SpaceB.ToString());
		}
	}

	for (auto It = ServerMuted.CreateIterator(); It; ++It)
	{
		if (!It.Key().IsValid())
		{
			It.RemoveCurrent();
		}
	}
	for (FConstPlayerControllerIterator It = World->GetPlayerControllerIterator(); It; ++It)
	{
		APlayerController* PC = It->Get();
		// Il PC dell'host no: il motore lo silenzierebbe per sempre (ClientMutePlayer gira in locale). L'host si
		// ferma la voce da solo, in UpdateVoice.
		if (!PC || PC->IsLocalController() || !PC->PlayerState)
		{
			continue;
		}
		FVoxEar Ear;
		const AVoxPlayerState* ListenerState = Cast<AVoxPlayerState>(PC->PlayerState);
		Ear.bOnAir = ListenerState && ListenerState->IsOnAir();
		const bool bHasEar = GetMouth(PC->PlayerState, Ear.Position);
		TMap<FString, FUniqueNetIdRepl>& Muted = ServerMuted.FindOrAdd(PC);
		for (APlayerState* Other : GameState->PlayerArray)
		{
			if (!Other || Other == PC->PlayerState || !Other->GetUniqueId().IsValid())
			{
				continue;
			}
			bool bBlocked = Ear.bOnAir;
			FVoxHearing Hearing;
			FVoxEar Source;
			if (!bBlocked && bHasEar && GetMouth(Other, Source.Position))
			{
				Hearing = Acoustics.Hear(Ear, Source);
				bBlocked = Hearing.bBlocked;
			}
			const FString Key = Other->GetUniqueId().ToString();
			const bool bWasMuted = Muted.Contains(Key);
			if (bBlocked && !bWasMuted)
			{
				PC->GameplayMutePlayer(Other->GetUniqueId());
				Muted.Add(Key, Other->GetUniqueId());
				UE_LOG(LogVoxShow, Display, TEXT("voce: in rete, %s non arriva più a %s (%s)"), *NameOf(Other),
					*NameOf(PC->PlayerState), Ear.bOnAir ? TEXT("chi ascolta è ON AIR") : *Hearing.Describe());
			}
			else if (!bBlocked && bWasMuted)
			{
				PC->GameplayUnmutePlayer(Muted.FindAndRemoveChecked(Key));
				UE_LOG(LogVoxShow, Display, TEXT("voce: in rete, %s arriva di nuovo a %s"), *NameOf(Other), *NameOf(PC->PlayerState));
			}
		}
	}
}

void UVoxVoiceSubsystem::OnLocalTalking(bool bTalking)
{
	if (bTalking == bLocalTalking)
	{
		return;
	}
	bLocalTalking = bTalking;
	UWorld* World = GetWorld();
	APlayerController* PC = GetLocalController();
	AVoxPlayerState* State = PC ? PC->GetPlayerState<AVoxPlayerState>() : nullptr;
	AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
	if (bTalking && State && GameState && World->GetNetMode() != NM_Standalone)
	{
		State->ServerVoiceOnset(GameState->GetServerWorldTimeSeconds());
	}
}

void UVoxVoiceSubsystem::MeasureLatency(FVoxRemoteVoice& Voice)
{
	UWorld* World = GetWorld();
	AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
	const AVoxPlayerState* State = Cast<AVoxPlayerState>(Voice.PlayerState.Get());
	if (!GameState || !State || !Voice.Talker)
	{
		return;
	}
	const double Now = GameState->GetServerWorldTimeSeconds();
	if (Voice.Talker->GetVoiceLevel() > HeardLevel)
	{
		if (Now - Voice.LastHeard > SilenceBeforeOnset)
		{
			Voice.OnsetHeard = Now;
		}
		Voice.LastHeard = Now;
	}
	const double Announced = State->GetLastVoiceOnset();
	if (Announced > 0.0 && Announced != Voice.OnsetAnnounced && Voice.OnsetHeard > 0.0)
	{
		const double Delay = Voice.OnsetHeard - Announced;
		if (Delay >= 0.0 && Delay < 3.0)
		{
			Voice.OnsetAnnounced = Announced;
			if (Delay >= 0.04 && Delay <= 1.0)
			{
				Voice.SpeechDelay = Delay;
				Voice.MeasuredAt = FPlatformTime::Seconds();
			}
			const float Ping = State->GetPingInMilliseconds();
			const FString Line = FString::Printf(TEXT("%s: %.0f ms (ping %.0f ms)"), *NameOf(State), Delay * 1000.0, Ping);
			UE_LOG(LogVoxShow, Display, TEXT("voce: ritardo misurato da %s"), *Line);
			RecentLatencies.Add(Line);
			if (RecentLatencies.Num() > KeptLatencies)
			{
				RecentLatencies.RemoveAt(0);
			}
			Voice.OnsetHeard = -1.0;
		}
	}
}

void UVoxVoiceSubsystem::AddSpeechMeter(FVoxRemoteVoice& Voice)
{
	Voice.SpeechCell = MakeShared<FVoxSpeechCell, ESPMode::ThreadSafe>();
	Voice.SpeechChain = UVoxSpeechLevelPreset::MakeChain(this, Voice.SpeechCell);
}

void UVoxVoiceSubsystem::ReadSpeech(FVoxRemoteVoice& Voice)
{
	float Level = 0.f;
	double Measured = 0.0;
	if (!Voice.SpeechCell || !Voice.SpeechCell->Take(FPlatformTime::Seconds(), Level, Measured))
	{
		return;
	}
	Voice.SpeechLevel = Level;
	// Quando il mixer l'ha misurato, non quando il gioco lo legge: dopo una pausa del gioco non torna buono.
	Voice.SpeechTime = Measured;
	++Voice.SpeechReads;
	if (!Voice.bSpeechLogged && Level >= SpeechLogLevel)
	{
		Voice.bSpeechLogged = true;
		UE_LOG(LogVoxShow, Display, TEXT("voce: %s, la bocca segue la voce (%.0f dB)"), *NameOf(Voice.PlayerState.Get()),
			20.f * FMath::LogX(10.f, Level));
	}
}

double UVoxVoiceSubsystem::GetSpeechDelay(const APlayerState* Player) const
{
	for (const FVoxRemoteVoice& Voice : Voices)
	{
		if (Voice.PlayerState.Get() == Player && FPlatformTime::Seconds() - Voice.MeasuredAt <= 30.0)
		{
			return Voice.SpeechDelay;
		}
	}
	return -1.0;
}

bool UVoxVoiceSubsystem::GetSpeechLevel(const APlayerState* Player, float& OutLevel) const
{
	const FVoxRemoteVoice* Voice = Player ? Voices.FindByPredicate([Player](const FVoxRemoteVoice& Candidate)
		{
			return !Candidate.bFixedMouth && Candidate.PlayerState.Get() == Player;
		}) : nullptr;
	if (!Voice || !IsFresh(*Voice))
	{
		return false;
	}
	OutLevel = Voice->SpeechLevel;
	return true;
}

void UVoxVoiceSubsystem::PlayKnock(const AVoxDoor* Door)
{
	UWorld* World = GetWorld();
	FVoxEar Listener;
	if (!Door || !World || World->GetNetMode() == NM_DedicatedServer || !GetListener(Listener))
	{
		return;
	}
	const FVoxHearing Hearing = Acoustics.HearKnock(Listener, Door->DoorId);
	UE_LOG(LogVoxShow, Display, TEXT("voce: bussano a %s -> %s"), *Door->DoorId.ToString(),
		Hearing.bBlocked ? TEXT("non si sente") : *FString::Printf(TEXT("%s, %s"), *Hearing.Describe(), *Decibels(Hearing.Gain)));
	if (Hearing.bBlocked || Hearing.Gain <= 0.f)
	{
		return;
	}
	if (Listener.Space == Door->SpaceB && Door->GetState() == EVoxDoorState::Closed)
	{
		if (AVoxPlayerController* PC = Cast<AVoxPlayerController>(GetLocalController()))
		{
			PC->ShowHint(TEXT("Bussano alla porta: premi E per aprire"), 6.f);
		}
	}
	USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(this);
	const TArray<uint8>& Pcm = KnockPcm();
	Wave->SetSampleRate(KnockSampleRate);
	Wave->NumChannels = 1;
	Wave->Duration = static_cast<float>(Pcm.Num() / sizeof(int16)) / KnockSampleRate;
	Wave->bLooping = false;
	Wave->QueueAudio(Pcm.GetData(), Pcm.Num());
	if (UAudioComponent* Audio = UGameplayStatics::SpawnSoundAtLocation(this, Wave, Hearing.Apparent, FRotator::ZeroRotator,
		Hearing.Gain, 1.f, 0.f, GetVoiceAttenuation()))
	{
		if (Hearing.LowpassHz < NoFilterAboveHz)
		{
			Audio->SetLowPassFilterEnabled(true);
			Audio->SetLowPassFilterFrequency(Hearing.LowpassHz);
		}
		Audio->StopDelayed(Wave->Duration + 0.2f);
	}
}

FVoxRemoteVoice& UVoxVoiceSubsystem::AddProbeVoice(const FVector& Mouth)
{
	RemoveProbeVoice();
	FVoxRemoteVoice& Voice = Voices.AddDefaulted_GetRef();
	Voice.bFixedMouth = true;
	Voice.FixedMouth = Mouth;
	Voice.Anchor = MakeAnchor();
	AddSpeechMeter(Voice);
	return Voice;
}

void UVoxVoiceSubsystem::MoveProbeVoice(const FVector& Mouth)
{
	for (FVoxRemoteVoice& Voice : Voices)
	{
		if (Voice.bFixedMouth)
		{
			Voice.FixedMouth = Mouth;
			Voice.bPlaced = false;
		}
	}
}

void UVoxVoiceSubsystem::RemoveProbeVoice()
{
	for (int32 Index = Voices.Num() - 1; Index >= 0; --Index)
	{
		if (Voices[Index].bFixedMouth)
		{
			if (Voices[Index].Anchor)
			{
				Voices[Index].Anchor->DestroyComponent();
			}
			Voices.RemoveAt(Index);
		}
	}
}

USceneComponent* UVoxVoiceSubsystem::GetProbeAnchor() const
{
	const FVoxRemoteVoice* Voice = Voices.FindByPredicate([](const FVoxRemoteVoice& Candidate) { return Candidate.bFixedMouth; });
	return Voice ? Voice->Anchor.Get() : nullptr;
}

FString UVoxVoiceSubsystem::Describe() const
{
	TStringBuilder<1024> Text;
	Text << TEXT("voce: sei in ") << (ListenerSpace.IsNone() ? FString(TEXT("un posto senza stanza")) : ListenerSpace.ToString());
	Text << (bListenerOnAir ? TEXT(", ON AIR") : TEXT(""));
	Text << TEXT("; spazializzatore ") << AudioPluginUtilities::GetDesiredPluginName(EAudioPlugin::SPATIALIZATION);
	Text << TEXT(", riverbero ") << AudioPluginUtilities::GetDesiredPluginName(EAudioPlugin::REVERB);
	Text << TEXT("; voce a ") << UVOIPStatics::GetVoiceSampleRate() << TEXT(" Hz");
	if (Voices.IsEmpty())
	{
		Text << TEXT("; nessun altro giocatore");
	}
	for (const FVoxRemoteVoice& Voice : Voices)
	{
		Text << TEXT("\n  ") << NameOf(Voice.PlayerState.Get()) << TEXT(": ") << Voice.LastLog << TEXT(", ") << Decibels(Voice.Gain);
		if (IsFresh(Voice))
		{
			Text << FString::Printf(TEXT(", per la bocca %.0f dB"), 20.f * FMath::LogX(10.f, FMath::Max(Voice.SpeechLevel, 1e-6f)));
		}
		if (Voice.LowpassHz < NoFilterAboveHz)
		{
			Text << FString::Printf(TEXT(", alte tagliate a %.0f Hz"), Voice.LowpassHz);
		}
	}
	if (!RecentLatencies.IsEmpty())
	{
		Text << TEXT("\n  ritardi misurati: ") << FString::Join(RecentLatencies, TEXT("; "));
	}
	return Text.ToString();
}
