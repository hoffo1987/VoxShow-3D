#include "Game/VoxDubbing.h"

#include "Async/Async.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxEvening.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Net/VoxPieces.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxPacks.h"
#include "Scene/VoxComputer.h"
#include "Scene/VoxDubStation.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneMix.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Take/VoxMic.h"
#include "Take/VoxTakeRecording.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"
#include "World/VoxRoom.h"

namespace VoxDubbing
{
	const FName DubbingKind(TEXT("dubbing"));
	/** Quanto aspettare prima di richiedere la stessa stanza all'host. */
	constexpr double RoomAskEvery = 2.0;
	/** Dopo una scena che non si prepara. */
	constexpr double RetryAfter = 10.0;
	/** Ogni quanto si cercano le stanze, finché la mappa non ne ha. */
	constexpr double LookForRoomsEvery = 1.0;
	/** Il benvenuto resta a schermo tanto; l'avviso del microfono non torna prima di tanto. */
	constexpr float WelcomeSeconds = 6.f;
	constexpr double MicHintEvery = 30.0;
	/** Le righe del cartello, in caratteri (lettere da 7 cm: circa 1,2 m). */
	constexpr int32 SignWidth = 32;
	/** Sulla targhetta della porta un nome lungo si accorcia: deve stare sopra la porta. */
	constexpr int32 PlateName = 14;
	/** Un personaggio è nella stanza anche un po' sopra o sotto la sua scatola (il centro della capsula). */
	constexpr float RoomSlack = 60.f;

	TSharedRef<const FVoxPcm, ESPMode::ThreadSafe> ToPcm(TConstArrayView<float> Mono)
	{
		TSharedRef<FVoxPcm, ESPMode::ThreadSafe> Pcm = MakeShared<FVoxPcm, ESPMode::ThreadSafe>();
		Pcm->Samples.SetNumUninitialized(Mono.Num() * FVoxPcm::Channels);
		for (int32 Frame = 0; Frame < Mono.Num(); ++Frame)
		{
			const int16 Value = static_cast<int16>(FMath::Clamp(FMath::RoundToInt32(Mono[Frame] * 32767.f), -32768, 32767));
			Pcm->Samples[Frame * 2] = Value;
			Pcm->Samples[Frame * 2 + 1] = Value;
		}
		return Pcm;
	}

	/** Una frase in righe da al massimo Width caratteri, a parole intere. */
	FString Wrap(const FString& Text, int32 Width)
	{
		TArray<FString> Words;
		Text.ParseIntoArrayWS(Words);
		FString Out;
		int32 Column = 0;
		for (const FString& Word : Words)
		{
			if (Column > 0 && Column + 1 + Word.Len() > Width)
			{
				Out += TEXT("\n");
				Column = 0;
			}
			else if (Column > 0)
			{
				Out += TEXT(" ");
				++Column;
			}
			Out += Word;
			Column += Word.Len();
		}
		return Out;
	}

	FString Minutes(double Seconds)
	{
		const int32 Whole = FMath::Max(0, FMath::CeilToInt32(Seconds));
		return FString::Printf(TEXT("%d:%02d"), Whole / 60, Whole % 60);
	}

	bool IsInside(const AVoxRoom& Room, const FVector& Where)
	{
		const FBox Space = Room.GetSpaceBounds();
		return Where.X >= Space.Min.X && Where.X <= Space.Max.X && Where.Y >= Space.Min.Y && Where.Y <= Space.Max.Y
			&& Where.Z >= Space.Min.Z - RoomSlack && Where.Z <= Space.Max.Z + RoomSlack;
	}

	/**
	 * La battuta senza il «[Nome] » davanti, che i pack mettono nei sottotitoli: sul cartello il nome è già nel titolo.
	 */
	FString WithoutName(const FString& Caption)
	{
		int32 Close = INDEX_NONE;
		if (Caption.StartsWith(TEXT("[")) && Caption.FindChar(TEXT(']'), Close) && Close + 1 < Caption.Len())
		{
			return Caption.Mid(Close + 1).TrimStart();
		}
		return Caption;
	}

	/** Il giocatore presente che ha questa stanza, se c'è. */
	const FVoxEveningPlayer* OwnerOf(const FVoxEveningView& View, const FString& Room)
	{
		return View.Players.FindByPredicate([&Room](const FVoxEveningPlayer& Player) { return Player.bHere && Player.Room == Room; });
	}

	/** I colori dello stato della take sul cartello. */
	const FColor StateRecording(236, 82, 64);
	const FColor StateWaiting(240, 176, 72);
	const FColor StateSent(132, 204, 140);
	const FColor StateQuiet(168, 160, 148);

	/**
	 * Lo stato della take e i tasti che servono adesso, come i pulsanti del registratore di VoxShow 2D: chi doppia non
	 * deve leggere tutti i tasti ogni volta, solo quelli che fanno qualcosa.
	 */
	void FillSign(FVoxDubSign& Sign, const FVoxDubDesk& Desk, const FVoxDubLine& Line, bool bReady, bool bAtMic)
	{
		TArray<FString> Keys;
		if (!bReady)
		{
			Sign.State = TEXT("Preparo la scena...");
			Sign.StateColor = StateQuiet;
			return;
		}
		Sign.State = FVoxDubDesk::StateText(Line);
		switch (Line.State)
		{
		case EVoxDubTake::Recording:
			Sign.StateColor = StateRecording;
			Keys.Add(TEXT("R  ferma"));
			break;
		case EVoxDubTake::Finishing:
			Sign.StateColor = StateWaiting;
			break;
		case EVoxDubTake::Pending:
			Sign.StateColor = StateWaiting;
			Keys.Add(TEXT("P  riascolta la take"));
			Keys.Add(Desk.IsLast() ? TEXT("Invio  mandala e finisci") : TEXT("Invio  mandala e vai avanti"));
			Keys.Add(TEXT("R  rifalla     Backspace  scartala"));
			break;
		case EVoxDubTake::Failed:
			Sign.StateColor = StateRecording;
			Keys.Add(TEXT("Invio  riprova a mandarla"));
			Keys.Add(TEXT("P  riascolta     R  rifalla"));
			break;
		case EVoxDubTake::Sending:
		case EVoxDubTake::Sent:
			Sign.StateColor = Line.State == EVoxDubTake::Sent ? StateSent : StateWaiting;
			Keys.Add(TEXT("P  riascolta     R  rifalla"));
			break;
		default:
			Sign.StateColor = StateQuiet;
			Keys.Add(bAtMic ? TEXT("R  registra") : TEXT("Vai al microfono per registrare"));
			Keys.Add(TEXT("O  ascolta l'originale"));
			break;
		}
		if (!Line.Note.IsEmpty())
		{
			Sign.State += TEXT("\n") + Wrap(Line.Note, SignWidth);
		}
		if (Line.State != EVoxDubTake::Recording && Line.State != EVoxDubTake::Finishing)
		{
			if (Desk.IsDone())
			{
				Sign.State += TEXT("\nHai finito: aspettiamo gli altri.");
				Keys.Add(TEXT("Freccia sinistra  torna indietro"));
			}
			else
			{
				if (Line.State != EVoxDubTake::Pending && Line.State != EVoxDubTake::Failed)
				{
					Keys.Add(Desk.IsLast() ? TEXT("Invio  ho finito") : TEXT("Invio  battuta dopo"));
				}
				if (Desk.Num() > 1)
				{
					Keys.Add(TEXT("Frecce  battuta prima e dopo"));
				}
			}
		}
		Sign.Keys = FString::Join(Keys, TEXT("\n"));
	}
}

UVoxDubbing* UVoxDubbing::Get(const UObject* WorldContext)
{
	UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	return World ? World->GetSubsystem<UVoxDubbing>() : nullptr;
}

bool UVoxDubbing::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

bool UVoxDubbing::IsTickable() const
{
	const UWorld* World = GetWorld();
	return IsInitialized() && World && World->HasBegunPlay();
}

TStatId UVoxDubbing::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UVoxDubbing, STATGROUP_Tickables);
}

void UVoxDubbing::Deinitialize()
{
	++PrepareSerial;
	++RecordSerial;
	if (Recording.IsValid())
	{
		Recording->Cancel();
		Recording.Reset();
	}
	if (Mic.IsValid())
	{
		Mic->Close();
	}
	Screen = nullptr;
	Stations.Reset();
	Super::Deinitialize();
}

void UVoxDubbing::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!bStationsMade && FPlatformTime::Seconds() - LastLook >= VoxDubbing::LookForRoomsEvery)
	{
		LastLook = FPlatformTime::Seconds();
		MakeStations(*World);
	}
	UVoxEveningClient* Client = UVoxEveningClient::Get(World);
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
	if (!View)
	{
		StopAll(TEXT("niente serata"));
		MyRoom = NAME_None;
		UpdateSign(nullptr);
		return;
	}
	UpdatePlates(*View);
	const FVoxEveningPlayer* Me = View->FindPlayer(Client->GetMyKey());
	MyRoom = Me && !Me->Room.IsEmpty() ? FName(*Me->Room) : NAME_None;
	ClaimRoom(*View);
	// Nel montaggio chi non ha finito ha ancora le sue battute: le take fatte partono da sole (Follow).
	const bool bDubbing = Me && (View->Phase == EVoxEveningPhase::Doppiaggio || (View->Phase == EVoxEveningPhase::Montaggio && !Me->bDone));
	Follow(*View, bDubbing ? Client->GetMyLines() : TArray<FString>());
	SyncSends();
	UpdateSign(View);
	const bool bActive = IsActive();
	if (bActive && !bWasActive && Desk.Current() && !bWelcomed)
	{
		bWelcomed = true;
		const AVoxDubStation* Station = FindStation(MyRoom);
		Say(FString::Printf(TEXT("Questa è la tua stanza: %d battute da doppiare. Vai al microfono, i tasti sono sul cartello %s."),
			Desk.Num(), Station && Station->IsInStudio() ? TEXT("sotto lo schermo") : TEXT("accanto allo schermo")), VoxDubbing::WelcomeSeconds);
		QuietUntil = FPlatformTime::Seconds() + VoxDubbing::WelcomeSeconds;
	}
	bWasActive = bActive;
	const bool bAtMic = bActive && IsAtMyMic();
	const double Now = FPlatformTime::Seconds();
	const FVoxDubLine* Line = Desk.Current();
	if (bAtMic && !bWasAtMic && Now >= QuietUntil && Now - LastMicHint >= VoxDubbing::MicHintEvery
		&& Line && Line->State == EVoxDubTake::None && !Desk.IsDone() && !Recording.IsValid())
	{
		LastMicHint = Now;
		Say(TEXT("Sei al microfono: R per registrare, O per sentire l'originale."));
	}
	// Chi arriva al microfono durante il benvenuto lo vede dopo, se è ancora lì.
	bWasAtMic = bAtMic && Now >= QuietUntil;
}

void UVoxDubbing::MakeStations(UWorld& World)
{
	if (FParse::Param(FCommandLine::Get(), TEXT("VoxDemo")))
	{
		// La sala prove di Astra ha la sua asta e il suo schermo.
		bStationsMade = true;
		return;
	}
	// La casa arreda gli studi nel suo BeginPlay: sull'ospite il mondo gira già prima, mentre aspetta lo stato della
	// partita. Le postazioni si cercano dopo, se no non trovano schermo e microfono di Astra.
	if (!World.HasBegunPlay())
	{
		return;
	}
	for (TActorIterator<AVoxDubStation> It(&World); It; ++It)
	{
		if (!It->RoomId.IsNone())
		{
			Stations.Add(It->RoomId, *It);
		}
	}
	int32 Rooms = 0;
	int32 Made = 0;
	int32 InStudios = 0;
	// Gli studi della casa di Astra hanno già schermo e microfono: la postazione usa quelli.
	TArray<UStaticMeshComponent*> StudioScreens;
	TArray<UStaticMeshComponent*> StudioMics;
	AVoxDubStation::FindStudioParts(World, StudioScreens, StudioMics);
	for (TActorIterator<AVoxRoom> It(&World); It; ++It)
	{
		if (It->Kind != VoxDubbing::DubbingKind)
		{
			continue;
		}
		++Rooms;
		if (Stations.Contains(It->RoomId))
		{
			continue;
		}
		FVector DoorAt = FVector::ZeroVector;
		bool bDoor = false;
		for (TActorIterator<AVoxDoor> Door(&World); Door && !bDoor; ++Door)
		{
			if (Door->SpaceA == It->RoomId || Door->SpaceB == It->RoomId)
			{
				DoorAt = Door->GetActorLocation();
				bDoor = true;
			}
		}
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AVoxDubStation* Station = World.SpawnActor<AVoxDubStation>(FVector::ZeroVector, FRotator::ZeroRotator, Params);
		if (!Station)
		{
			continue;
		}
		if (Station->FitStudio(**It, StudioScreens, StudioMics))
		{
			++InStudios;
		}
		else
		{
			Station->PlaceIn(**It, bDoor ? &DoorAt : nullptr);
		}
		Stations.Add(It->RoomId, Station);
		++Made;
	}
	if (Rooms > 0)
	{
		bStationsMade = true;
		// Le targhette si rifanno con le postazioni nuove, anche se la serata intanto non è cambiata.
		PlatesRev = -1;
		UE_LOG(LogVoxShow, Display, TEXT("stanza: %d stanze di doppiaggio, %d postazioni messe da qui, %d con schermo e microfono dello studio"),
			Rooms, Made, InStudios);
		// Il computer di ogni studio (compito 026), con lo stesso tempo: la casa li ha già arredati.
		UE_LOG(LogVoxShow, Display, TEXT("computer: %d computer nelle stanze di doppiaggio"), AVoxComputer::Furnish(World));
	}
}

AVoxDubStation* UVoxDubbing::FindStation(FName RoomId) const
{
	const TObjectPtr<AVoxDubStation>* Found = Stations.Find(RoomId);
	return Found ? Found->Get() : nullptr;
}

AVoxRoom* UVoxDubbing::FindRoom(FName RoomId) const
{
	if (RoomId.IsNone())
	{
		return nullptr;
	}
	for (TActorIterator<AVoxRoom> It(GetWorld()); It; ++It)
	{
		if (It->RoomId == RoomId)
		{
			return *It;
		}
	}
	return nullptr;
}

APawn* UVoxDubbing::GetMyPawn() const
{
	const APlayerController* Controller = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	return Controller ? Controller->GetPawn() : nullptr;
}

AVoxRoom* UVoxDubbing::GetRoomHere() const
{
	const APawn* Pawn = GetMyPawn();
	if (!Pawn)
	{
		return nullptr;
	}
	const FVector Where = Pawn->GetActorLocation();
	for (TActorIterator<AVoxRoom> It(GetWorld()); It; ++It)
	{
		if (It->Kind == VoxDubbing::DubbingKind && VoxDubbing::IsInside(**It, Where))
		{
			return *It;
		}
	}
	return nullptr;
}

bool UVoxDubbing::IsAtMyMic() const
{
	const AVoxDubStation* Station = FindStation(MyRoom);
	const APawn* Pawn = GetMyPawn();
	return Station && Pawn && GetRoomHere() == FindRoom(MyRoom) && Station->IsAtMic(Pawn->GetActorLocation());
}

bool UVoxDubbing::IsActive() const
{
	const UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
	if (!View || MyRoom.IsNone() || Desk.Num() == 0
		|| (View->Phase != EVoxEveningPhase::Doppiaggio && View->Phase != EVoxEveningPhase::Montaggio))
	{
		return false;
	}
	const AVoxRoom* Here = GetRoomHere();
	return Here && Here->RoomId == MyRoom;
}

const TArray<float>* UVoxDubbing::FindTake(const FString& Clip) const
{
	const TArray<float>* Take = Fresh.Find(Clip);
	return Take ? Take : Kept.Find(Clip);
}

bool UVoxDubbing::IsRecording() const
{
	return Recording.IsValid() && !Recording->IsDone();
}

void UVoxDubbing::Say(const FString& Text, float Seconds)
{
	LastNotice = Text;
	UE_LOG(LogVoxShow, Display, TEXT("stanza: «%s»"), *Text);
	if (AVoxPlayerController* Controller = GetWorld() ? Cast<AVoxPlayerController>(GetWorld()->GetFirstPlayerController()) : nullptr)
	{
		Controller->ShowHint(Text, Seconds);
	}
}

void UVoxDubbing::AskRoom(const FString& RoomId)
{
	UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	if (!Client || !Client->Ask(EVoxEveningAsk::Stanza, RoomId))
	{
		return;
	}
	LastRoomAsk = FPlatformTime::Seconds();
	LastRoomAsked = RoomId;
	UE_LOG(LogVoxShow, Display, TEXT("stanza: %s"), RoomId.IsEmpty() ? TEXT("lascio la mia stanza") : *FString::Printf(TEXT("chiedo la stanza %s"), *RoomId));
}

void UVoxDubbing::ClaimRoom(const FVoxEveningView& View)
{
	if (!MyRoom.IsNone())
	{
		return;
	}
	const AVoxRoom* Here = GetRoomHere();
	if (!Here || VoxDubbing::OwnerOf(View, Here->RoomId.ToString()))
	{
		return;
	}
	const FString Room = Here->RoomId.ToString();
	if (Room == LastRoomAsked && FPlatformTime::Seconds() - LastRoomAsk < VoxDubbing::RoomAskEvery)
	{
		return;
	}
	AskRoom(Room);
}

void UVoxDubbing::UpdatePlates(const FVoxEveningView& View)
{
	if (View.Rev == PlatesRev)
	{
		return;
	}
	PlatesRev = View.Rev;
	for (TActorIterator<AVoxDoor> Door(GetWorld()); Door; ++Door)
	{
		const FName Room = Stations.Contains(Door->SpaceB) ? Door->SpaceB : (Stations.Contains(Door->SpaceA) ? Door->SpaceA : NAME_None);
		if (Room.IsNone())
		{
			continue;
		}
		const FVoxEveningPlayer* Owner = VoxDubbing::OwnerOf(View, Room.ToString());
		const FString Who = Owner && Owner->Name.Len() > VoxDubbing::PlateName ? Owner->Name.Left(VoxDubbing::PlateName - 2) + TEXT("..") : (Owner ? Owner->Name : FString());
		// Il nome sotto, sulla seconda riga: su una riga sola un nome lungo arriva alla finestra accanto alla porta. Le
		// porte della casa non hanno l'etichetta (il numero dello studio è sulla targa di Astra): lì solo il nome.
		const FString Plate = Door->Label.IsEmpty() ? Who : (Owner ? FString::Printf(TEXT("%s\n%s"), *Door->Label, *Who) : Door->Label);
		Door->ShowPlate(Plate);
	}
}

void UVoxDubbing::Follow(const FVoxEveningView& View, const TArray<FString>& Lines)
{
	if (View.Round != DeskRound)
	{
		// Un giro nuovo: le take di prima non contano più (l'host le ha dimenticate).
		DeskRound = View.Round;
		Desk.Clear();
		Fresh.Reset();
		Kept.Reset();
		bWelcomed = false;
	}
	if (Lines.Num() == 0 || MyRoom.IsNone())
	{
		StopAll(Lines.Num() == 0 ? TEXT("niente battute") : TEXT("nessuna stanza"));
		if (Lines.Num() > 0)
		{
			Desk.SetLines(Lines);
		}
		return;
	}
	Desk.SetLines(Lines);
	if (View.Phase == EVoxEveningPhase::Montaggio)
	{
		// Il tempo è finito (VoxShow 2D, onTimeUp): la registrazione si ferma e le take fatte partono.
		if (Recording.IsValid() && Recording->IsRecording())
		{
			Recording->Stop();
		}
		StopPlaying();
		for (const FVoxDubLine& Line : TArray<FVoxDubLine>(Desk.GetLines()))
		{
			if (Line.State == EVoxDubTake::Pending)
			{
				SendCurrent(Line.Clip);
			}
		}
	}
	UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	const FVoxDubPack* Pack = Client ? Client->FindScenePack() : nullptr;
	const FString Key = FString::Printf(TEXT("%s/%d/%s"), *View.Scene.Print, View.Round, *FString::Join(Lines, TEXT(",")));
	const double Now = FPlatformTime::Seconds();
	if (Pack && Key != PreparedKey && !bPreparing && Now - FailedAt >= VoxDubbing::RetryAfter)
	{
		Prepare(*Pack, Lines, Key);
	}
	if (!bReady)
	{
		return;
	}
	EnsureScreen();
	if (Recording.IsValid() && Recording->IsFinishing())
	{
		Desk.Finishing(RecordingClip);
	}
	if (Playing != EVoxDubPlay::Nothing && Now >= PlayUntil)
	{
		StopPlaying();
	}
	ShowLine();
}

void UVoxDubbing::Prepare(const FVoxDubPack& Pack, const TArray<FString>& Lines, const FString& Key)
{
	StopAll(TEXT("scena nuova"));
	bReady = false;
	bPreparing = true;
	PreparedKey = Key;
	const int32 Serial = ++PrepareSerial;
	FVoxSceneRequest Request;
	Request.Pack = Pack;
	TMap<FString, FLineAudio> Audio;
	TArray<TPair<FString, FString>> Files;
	for (const FString& Clip : Lines)
	{
		const FVoxPackClip* Found = Pack.Clips.FindByPredicate([&Clip](const FVoxPackClip& Each) { return Each.Id == Clip; });
		if (!Found)
		{
			continue;
		}
		Request.Muted.Add(Clip);
		FLineAudio& Line = Audio.Add(Clip);
		Line.At = Found->Timestamps.Num() > 0 ? Found->Timestamps[0] : 0.0;
		Line.Caption = Found->Caption;
		Line.Character = Found->Characters.Num() > 0 ? Found->Characters[0] : FString();
		Files.Emplace(Clip, Found->AudioPath);
	}
	UE_LOG(LogVoxShow, Display, TEXT("stanza: preparo «%s» senza le mie %d battute"), *Pack.Title, Files.Num());
	TWeakObjectPtr<UVoxDubbing> Weak(this);
	Async(EAsyncExecution::Thread, [Weak, Serial, Request = MoveTemp(Request), Files = MoveTemp(Files), Audio = MoveTemp(Audio)]() mutable
	{
		FVoxSceneAssets Assets = FVoxScene::PrepareNow(Request);
		for (const TPair<FString, FString>& File : Files)
		{
			FVoxPcm Pcm;
			FString Error;
			if (FVoxAudio::Load(File.Value, Pcm, Error) && Pcm.Frames() > 0)
			{
				FLineAudio& Line = Audio.FindChecked(File.Key);
				Line.Reference = FVoxTake::Reference(Pcm);
				Line.Original = MakeShared<FVoxPcm, ESPMode::ThreadSafe>(MoveTemp(Pcm));
			}
		}
		AsyncTask(ENamedThreads::GameThread, [Weak, Serial, Assets = MoveTemp(Assets), Audio = MoveTemp(Audio)]() mutable
		{
			UVoxDubbing* Self = Weak.Get();
			if (!Self || Serial != Self->PrepareSerial)
			{
				return;
			}
			Self->bPreparing = false;
			for (const FString& Warning : Assets.Warnings)
			{
				UE_LOG(LogVoxShow, Warning, TEXT("stanza: %s"), *Warning);
			}
			if (!Assets.bOk || !Assets.Mix.IsValid())
			{
				Self->FailedAt = FPlatformTime::Seconds();
				Self->PreparedKey.Reset();
				UE_LOG(LogVoxShow, Warning, TEXT("stanza: la scena non si prepara: %s"), *Assets.Error);
				return;
			}
			int32 Readable = 0;
			for (const TPair<FString, FLineAudio>& Line : Audio)
			{
				Readable += Line.Value.Reference.bValid ? 1 : 0;
			}
			Self->BaseMix = Assets.Mix;
			Self->VideoFile = Assets.VideoFile;
			Self->LineAudio = MoveTemp(Audio);
			Self->bReady = true;
			UE_LOG(LogVoxShow, Display, TEXT("stanza: scena pronta in %.1f s: %d mie battute mute, %d originali letti"),
				Assets.Seconds, Self->LineAudio.Num(), Readable);
		});
	});
}

void UVoxDubbing::EnsureScreen()
{
	AVoxDubStation* Station = FindStation(MyRoom);
	if (!Station)
	{
		return;
	}
	if (Screen && ScreenRoom != MyRoom)
	{
		Screen->Destroy();
		Screen = nullptr;
	}
	if (!Screen)
	{
		const FTransform Spot = Station->GetScreenTransform();
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		Screen = GetWorld()->SpawnActor<AVoxScreen>(Spot.GetLocation(), Spot.Rotator(), Params);
		if (!Screen)
		{
			return;
		}
		Screen->SetWidth(Station->ScreenWidth);
		// Sul telo di uno studio il video resta dentro il telo anche se è più stretto del 16:9.
		Screen->SetMaxHeight(Station->ScreenMaxHeight);
		if (bMute)
		{
			Screen->GetSound()->SetVolumeMultiplier(0.f);
		}
		ScreenRoom = MyRoom;
		ShownClip.Reset();
		UE_LOG(LogVoxShow, Display, TEXT("stanza: lo schermo della stanza %s è acceso"), *MyRoom.ToString());
	}
	if (!Screen->HasVideo(VideoFile))
	{
		ShownClip.Reset();
	}
}

void UVoxDubbing::ShowLine()
{
	const FVoxDubLine* Line = Desk.Current();
	const FLineAudio* Audio = Line ? LineAudio.Find(Line->Clip) : nullptr;
	if (!Screen || !Audio || Playing != EVoxDubPlay::Nothing || Recording.IsValid() || ShownClip == Line->Clip)
	{
		return;
	}
	// Il quadro fermo dove comincia la scena della battuta, con il suono senza le proprie battute pronto per R.
	ShownClip = Line->Clip;
	Screen->StopScene();
	Screen->SetMix(BaseMix);
	Screen->OpenVideo(VideoFile, FMath::Max(0.0, Audio->At - FVoxScene::PreRoll));
}

void UVoxDubbing::StopPlaying()
{
	if (Playing == EVoxDubPlay::Nothing)
	{
		return;
	}
	Playing = EVoxDubPlay::Nothing;
	if (Screen)
	{
		Screen->StopScene();
		Screen->SetMix(BaseMix);
	}
	ShownClip.Reset();
}

void UVoxDubbing::StopAll(const TCHAR* Why)
{
	if (Recording.IsValid())
	{
		UE_LOG(LogVoxShow, Display, TEXT("stanza: lascio perdere la take (%s)"), Why);
		Recording->Cancel();
		Recording.Reset();
	}
	StopPlaying();
	if (Screen)
	{
		UE_LOG(LogVoxShow, Display, TEXT("stanza: spengo lo schermo (%s)"), Why);
		Screen->Destroy();
		Screen = nullptr;
		ScreenRoom = NAME_None;
		ShownClip.Reset();
	}
}

void UVoxDubbing::Play(EVoxDubPlay What)
{
	if (!IsActive())
	{
		return;
	}
	const FVoxDubLine* Line = Desk.Current();
	const FLineAudio* Audio = Line ? LineAudio.Find(Line->Clip) : nullptr;
	if (!bReady || !Screen || !Audio)
	{
		Say(TEXT("La scena si sta ancora preparando: un momento."));
		return;
	}
	if (Recording.IsValid())
	{
		Say(TEXT("Aspetta la fine della take."));
		return;
	}
	const double Original = Audio->Reference.bValid ? Audio->Reference.Duration : (Audio->Original.IsValid() ? Audio->Original->Duration() : 3.0);
	double Length = Original;
	TSharedRef<FVoxSceneMix, ESPMode::ThreadSafe> Mix = MakeShared<FVoxSceneMix, ESPMode::ThreadSafe>(*BaseMix);
	FVoxMixTrack Track;
	Track.At = Audio->At;
	if (What == EVoxDubPlay::Mine)
	{
		const TArray<float>* Take = Fresh.Find(Line->Clip);
		Take = Take ? Take : Kept.Find(Line->Clip);
		if (!Take)
		{
			Say(TEXT("Nessuna take da riascoltare: R per registrarla."));
			return;
		}
		Track.Pcm = VoxDubbing::ToPcm(*Take);
		Track.Gain = FVoxScene::TakeGain;
		// Come nel rullo: la take non sborda nella battuta dopo.
		Track.MaxDuration = Original + FVoxScene::PlayTail;
		Length = FMath::Max(Original, FMath::Min(Track.Pcm->Duration(), Track.MaxDuration));
	}
	else
	{
		if (!Audio->Original.IsValid())
		{
			Say(TEXT("L'originale di questa battuta non si legge."));
			return;
		}
		Track.Pcm = Audio->Original;
		Track.Gain = FVoxScene::OriginalGain;
	}
	Mix->Add(Track);
	const double From = FMath::Max(0.0, Audio->At - FVoxScene::PreRoll);
	Screen->StopScene();
	Screen->SetMix(Mix);
	Screen->GetSound()->TakePeak();
	Screen->StartAt(From);
	Playing = What;
	PlayUntil = FPlatformTime::Seconds() + (Audio->At + Length + FVoxScene::PlayTail - From);
	ShownClip.Reset();
	UE_LOG(LogVoxShow, Display, TEXT("stanza: riascolto %s della battuta %s, da %.2f s per %.2f s"),
		What == EVoxDubPlay::Mine ? TEXT("la mia take") : TEXT("l'originale"), *Line->Clip, From, PlayUntil - FPlatformTime::Seconds());
}

void UVoxDubbing::PlayOriginal()
{
	Play(EVoxDubPlay::Original);
}

void UVoxDubbing::PlayMine()
{
	Play(EVoxDubPlay::Mine);
}

void UVoxDubbing::UndoDone()
{
	if (UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld()))
	{
		Client->RequestNotDone();
	}
	UE_LOG(LogVoxShow, Display, TEXT("stanza: non ho più finito"));
}

void UVoxDubbing::Record()
{
	if (Recording.IsValid())
	{
		if (Recording->IsRecording())
		{
			Recording->Stop();
		}
		else if (Recording->IsWaiting())
		{
			Recording->Cancel();
		}
		return;
	}
	if (!IsActive())
	{
		return;
	}
	const FVoxDubLine* Line = Desk.Current();
	const FLineAudio* Audio = Line ? LineAudio.Find(Line->Clip) : nullptr;
	if (!bReady || !Screen || !Audio)
	{
		Say(TEXT("La scena si sta ancora preparando: un momento."));
		return;
	}
	const UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
	if (!View || View->Phase != EVoxEveningPhase::Doppiaggio)
	{
		Say(TEXT("Il tempo è finito: le take fatte partono da sole."));
		return;
	}
	if (!IsAtMyMic())
	{
		Say(TEXT("Vai al microfono per registrare."));
		return;
	}
	StopPlaying();
	if (!Mic.IsValid())
	{
		Mic = MakeShared<FVoxMic>();
	}
	if (FakeVoice)
	{
		// Ogni take con la voce finta di adesso: le prove la cambiano tra una take e l'altra.
		Mic->OpenFake(FakeVoice, FVoxTake::Rate);
	}
	else if (!Mic->IsOpen())
	{
		FString Error;
		if (!Mic->Open(Error))
		{
			Say(Error);
			return;
		}
	}
	const FString Clip = Line->Clip;
	const bool bWasDone = Desk.IsDone();
	Desk.StartRecording();
	if (bWasDone)
	{
		UndoDone();
	}
	Screen->StopScene();
	Screen->SetMix(BaseMix);
	FVoxTakeRecordingSetup Setup;
	Setup.Screen = Screen;
	Setup.World = GetWorld();
	Setup.LineAt = Audio->At;
	Setup.Reference = Audio->Reference;
	Setup.Mic = Mic;
	if (FakeQuiet)
	{
		Setup.IsQuiet = FakeQuiet;
	}
	const int32 Serial = ++RecordSerial;
	TWeakObjectPtr<UVoxDubbing> Weak(this);
	Setup.OnDone = [Weak, Clip, Serial](const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats)
	{
		if (UVoxDubbing* Self = Weak.Get())
		{
			Self->OnTake(Clip, Serial, Result, Stats);
		}
	};
	RecordingClip = Clip;
	ShownClip.Reset();
	UE_LOG(LogVoxShow, Display, TEXT("stanza: registro la battuta %s (%d di %d)"), *Clip, Desk.GetIndex() + 1, Desk.Num());
	const TSharedRef<FVoxTakeRecording> Started = FVoxTakeRecording::Start(MoveTemp(Setup));
	// OnDone può arrivare subito (lo schermo che manca): allora la registrazione è già finita.
	if (!Started->IsDone() && Serial == RecordSerial)
	{
		Recording = Started;
	}
}

void UVoxDubbing::OnTake(const FString& Clip, int32 Serial, const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats)
{
	if (Serial != RecordSerial)
	{
		return;
	}
	++RecordSerial;
	Recording.Reset();
	ShownClip.Reset();
	if (!Result.bOk)
	{
		Desk.RecordFailed(Clip, Result.Error);
		UE_LOG(LogVoxShow, Display, TEXT("stanza: la take di %s non si è fatta: %s"), *Clip, *Result.Error);
		if (!Stats.bCancelled)
		{
			Say(Result.Error);
		}
		return;
	}
	Fresh.Add(Clip, Result.Pcm);
	Desk.Recorded(Clip, Result.Advice);
	UE_LOG(LogVoxShow, Display, TEXT("stanza: take di %s pronta: %.2f s, ritardo %+.0f ms, spostata di %+.0f ms%s"),
		*Clip, Result.Duration, Result.Lag * 1000.0, Result.Fix * 1000.0, Result.Advice.IsEmpty() ? TEXT("") : *(TEXT(" («") + Result.Advice + TEXT("»)")));
	Say(Result.Advice.IsEmpty() ? FString(TEXT("Take pronta: P per riascoltarla, Invio per mandarla, R per rifarla."))
		: Result.Advice + TEXT(" P per riascoltarla, R per rifarla."), 6.f);
}

void UVoxDubbing::SendCurrent(const FString& Clip)
{
	UVoxTakeMail* Mail = UVoxTakeMail::Get(GetWorld());
	const TArray<float>* Found = Fresh.Find(Clip);
	Found = Found ? Found : Kept.Find(Clip);
	if (!Mail || !Found)
	{
		return;
	}
	TArray<float> Take = *Found;
	TArray<uint8> Wav = FVoxTake::EncodeWav(Take);
	const FString Hash = UVoxTakeMail::TakeHash(Wav);
	Mail->Send(Clip, MoveTemp(Wav));
	Fresh.Remove(Clip);
	Kept.Add(Clip, MoveTemp(Take));
	Desk.Sending(Clip, Hash);
	UE_LOG(LogVoxShow, Display, TEXT("stanza: mando la take di %s, impronta %s"), *Clip, *Hash);
}

void UVoxDubbing::Enter()
{
	if (!IsActive())
	{
		return;
	}
	if (Recording.IsValid())
	{
		Say(TEXT("Aspetta la fine della take."));
		return;
	}
	const FVoxDubLine* Line = Desk.Current();
	if (!Line)
	{
		return;
	}
	const FString Clip = Line->Clip;
	bool bSend = false;
	const EVoxDubEnter Step = Desk.Enter(bSend);
	if (bSend)
	{
		SendCurrent(Clip);
	}
	if (Step == EVoxDubEnter::Next)
	{
		StopPlaying();
		ShownClip.Reset();
		Say(FString::Printf(TEXT("Battuta %d di %d."), Desk.GetIndex() + 1, Desk.Num()));
	}
	else if (Step == EVoxDubEnter::Done)
	{
		StopPlaying();
		if (UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld()))
		{
			Client->RequestDone();
		}
		UE_LOG(LogVoxShow, Display, TEXT("stanza: ho finito: %d take all'host su %d battute%s"), Desk.CountSent(), Desk.Num(),
			Desk.HasUnsent() ? TEXT(", altre in viaggio") : TEXT(""));
		Say(Desk.HasUnsent() ? FString(TEXT("Hai finito: lo dico all'host appena le take sono arrivate. Freccia sinistra per tornare indietro."))
			: FString(TEXT("Hai finito. Freccia sinistra per tornare indietro.")), 6.f);
	}
}

void UVoxDubbing::Prev()
{
	if (!IsActive())
	{
		return;
	}
	const bool bWasDone = Desk.IsDone();
	if (!Desk.Prev())
	{
		if (Desk.IsBusy())
		{
			Say(TEXT("Aspetta la fine della take."));
		}
		return;
	}
	if (bWasDone)
	{
		UndoDone();
	}
	StopPlaying();
	ShownClip.Reset();
	Say(FString::Printf(TEXT("Battuta %d di %d."), Desk.GetIndex() + 1, Desk.Num()));
}

void UVoxDubbing::Next()
{
	if (!IsActive())
	{
		return;
	}
	if (!Desk.Next())
	{
		if (Desk.IsBusy())
		{
			Say(TEXT("Aspetta la fine della take."));
		}
		return;
	}
	StopPlaying();
	ShownClip.Reset();
	Say(FString::Printf(TEXT("Battuta %d di %d."), Desk.GetIndex() + 1, Desk.Num()));
}

void UVoxDubbing::Drop()
{
	if (!IsActive())
	{
		return;
	}
	const FVoxDubLine* Line = Desk.Current();
	const FString Clip = Line ? Line->Clip : FString();
	if (!Desk.Drop())
	{
		Say(TEXT("Non c'è una take nuova da scartare."));
		return;
	}
	Fresh.Remove(Clip);
	StopPlaying();
	UE_LOG(LogVoxShow, Display, TEXT("stanza: scartata la take nuova di %s"), *Clip);
	Say(TEXT("Take scartata."));
}

void UVoxDubbing::SyncSends()
{
	UVoxTakeMail* Mail = UVoxTakeMail::Get(GetWorld());
	const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
	const AVoxPlayerState* Me = Controller ? Controller->GetPlayerState<AVoxPlayerState>() : nullptr;
	if (!Mail)
	{
		return;
	}
	for (const FVoxDubLine& Line : TArray<FVoxDubLine>(Desk.GetLines()))
	{
		if (Line.State == EVoxDubTake::Sending)
		{
			if (const FVoxPieceSender* Sender = Mail->FindSending(Line.Clip))
			{
				Desk.SetProgress(Line.Clip, Sender->GetSize() > 0 ? static_cast<int32>(Sender->GetHave() * 100 / Sender->GetSize()) : 0);
			}
			else if (const FVoxTakeSent* Sent = Mail->FindSent(Line.Clip))
			{
				if (Sent->State == EVoxSendState::Done && Sent->Hash == Line.Hash)
				{
					Desk.SetSent(Line.Clip, Sent->Hash);
					UE_LOG(LogVoxShow, Display, TEXT("stanza: la take di %s è all'host"), *Line.Clip);
				}
				else if ((Sent->State == EVoxSendState::Refused || Sent->State == EVoxSendState::Failed) && (Sent->Hash.IsEmpty() || Sent->Hash == Line.Hash))
				{
					Desk.SetSendFailed(Line.Clip, Sent->Error);
					Say(FString::Printf(TEXT("La take non è arrivata all'host: %s. Invio per riprovare."), *Sent->Error), 6.f);
				}
			}
		}
		else if (Line.State == EVoxDubTake::None && Me)
		{
			if (const FVoxTakeArrived* Known = Me->FindTake(Line.Clip))
			{
				Desk.SetKnownAtHost(Line.Clip, Known->Hash);
			}
		}
	}
}

void UVoxDubbing::UpdateSign(const FVoxEveningView* View)
{
	for (const TPair<FName, TObjectPtr<AVoxDubStation>>& Pair : Stations)
	{
		AVoxDubStation* Station = Pair.Value.Get();
		if (!Station)
		{
			continue;
		}
		const AVoxRoom* Room = FindRoom(Pair.Key);
		const FString Name = Room && !Room->DisplayName.IsEmpty() ? Room->DisplayName : Pair.Key.ToString();
		const FVoxEveningPlayer* Owner = View ? VoxDubbing::OwnerOf(*View, Pair.Key.ToString()) : nullptr;
		const FVoxDubLine* Line = Desk.Current();
		FVoxDubSign Sign;
		if (!View || Pair.Key != MyRoom || !Line)
		{
			// Per chi passa: di chi è la stanza.
			Sign.Title = Name.ToUpper();
			Sign.Body = Pair.Key == MyRoom ? FString(TEXT("La tua stanza"))
				: Owner ? FString::Printf(TEXT("Di %s"), *Owner->Name) : FString(TEXT("Libera: entra per prenderla"));
			Station->SetSign(Sign);
			continue;
		}
		const FLineAudio* Audio = LineAudio.Find(Line->Clip);
		Sign.Title = FString::Printf(TEXT("BATTUTA %d DI %d%s"), Desk.GetIndex() + 1, Desk.Num(),
			Audio && !Audio->Character.IsEmpty() ? *(TEXT(" · ") + Audio->Character.ToUpper()) : TEXT(""));
		TArray<FString> Body;
		if (Audio && !Audio->Caption.IsEmpty())
		{
			Body.Add(VoxDubbing::Wrap(TEXT("«") + VoxDubbing::WithoutName(Audio->Caption) + TEXT("»"), VoxDubbing::SignWidth));
		}
		const AGameStateBase* Game = GetWorld()->GetGameState();
		if (View->TimerEnd > 0.0 && Game)
		{
			Body.Add(TEXT("Tempo: ") + VoxDubbing::Minutes(View->TimerEnd - Game->GetServerWorldTimeSeconds()));
		}
		Sign.Body = FString::Join(Body, TEXT("\n"));
		VoxDubbing::FillSign(Sign, Desk, *Line, bReady, IsAtMyMic());
		Station->SetSign(Sign);
	}
}

namespace VoxDubbing
{
	FAutoConsoleCommandWithWorldAndArgs RoomCommand(TEXT("Vox.Stanza"),
		TEXT("Vox.Stanza <id della stanza di doppiaggio>: la prendo; Vox.Stanza lascio: la lascio."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVoxDubbing* Dubbing = UVoxDubbing::Get(World);
			if (!Dubbing)
			{
				return;
			}
			const FString Room = Args.Num() > 0 ? Args[0] : FString();
			Dubbing->AskRoom(Room == TEXT("lascio") ? FString() : Room);
		}));

	FAutoConsoleCommandWithWorldAndArgs DubCommand(TEXT("Vox.Doppia"),
		TEXT("Vox.Doppia registra|originale|mia|invio|indietro|avanti|scarta: i tasti della stanza di doppiaggio."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVoxDubbing* Dubbing = UVoxDubbing::Get(World);
			const FString What = Args.Num() > 0 ? Args[0] : FString();
			if (!Dubbing)
			{
				return;
			}
			if (What == TEXT("registra")) { Dubbing->Record(); }
			else if (What == TEXT("originale")) { Dubbing->PlayOriginal(); }
			else if (What == TEXT("mia")) { Dubbing->PlayMine(); }
			else if (What == TEXT("invio")) { Dubbing->Enter(); }
			else if (What == TEXT("indietro")) { Dubbing->Prev(); }
			else if (What == TEXT("avanti")) { Dubbing->Next(); }
			else if (What == TEXT("scarta")) { Dubbing->Drop(); }
			else
			{
				UE_LOG(LogVoxShow, Display, TEXT("stanza: Vox.Doppia registra|originale|mia|invio|indietro|avanti|scarta"));
			}
		}));
}
