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
#include "Scene/VoxScriptPage.h"
#include "Take/VoxMic.h"
#include "Take/VoxTakeRecording.h"
#include "UI/VoxUiTokens.h"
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

	/** Il giocatore presente che ha questa stanza, se c'è. */
	const FVoxEveningPlayer* OwnerOf(const FVoxEveningView& View, const FString& Room)
	{
		return View.Players.FindByPredicate([&Room](const FVoxEveningPlayer& Player) { return Player.bHere && Player.Room == Room; });
	}
}

/** Sul cartello restano i comandi validi in questo momento, come sul registratore del 2D. */
void UVoxDubbing::FillSign(FVoxDubSign& Sign, const FVoxDubLine& Line, const FLineAudio* Audio, bool bMontage) const
{
	const FVoxUiTokens& Colors = FVoxUiTokens::Get();
	Sign.StateColor = Colors.TextSecondary.ToFColor(true);
	if (!bReady || !Audio || !Screen)
	{
		Sign.State = TEXT("Preparo la scena...");
		return;
	}
	Sign.State = FVoxDubDesk::StateText(Line);
	if (Recording.IsValid())
	{
		Sign.StateColor = Colors.Action.ToFColor(true);
		if (Recording->IsWaiting())
		{
			Sign.State = TEXT("Attendo il silenzio");
			Sign.Keys = TEXT("R  annulla");
		}
		else if (Recording->IsRecording())
		{
			// Il momento dell'attacco è quello della voce originale, anche se la clip comincia in silenzio.
			const double Until = Audio->At + Audio->Reference.Attack - Screen->GetScenePosition();
			const double Left = FMath::Max(0.0, Recording->GetLength() - Recording->GetElapsed());
			Sign.State = Until > 0.0 ? FString::Printf(TEXT("Attacco tra %.1f s"), Until)
				: FString::Printf(TEXT("REGISTRO    %.1f s rimasti"), Left);
			Sign.StateColor = Until > 0.0 ? Colors.Focus.ToFColor(true) : Colors.Recording.ToFColor(true);
			Sign.Keys = TEXT("R  ferma     Invio  ferma e invia");
		}
		return;
	}

	const bool bNew = Line.State == EVoxDubTake::Pending;
	const bool bRetry = Line.State == EVoxDubTake::Failed;
	if (Line.State == EVoxDubTake::Sent)
	{
		Sign.StateColor = Colors.Ready.ToFColor(true);
	}
	else if (bRetry)
	{
		Sign.StateColor = Colors.Recording.ToFColor(true);
	}
	else if (bNew || Line.State == EVoxDubTake::Sending)
	{
		Sign.StateColor = Colors.Action.ToFColor(true);
	}
	if (bMontage)
	{
		Sign.Keys = bRetry ? TEXT("Invio  riprova") : TEXT("Montaggio in corso");
		return;
	}
	if (!Line.Note.IsEmpty())
	{
		Sign.State += TEXT("\n") + VoxDubbing::Wrap(Line.Note, VoxDubbing::SignWidth);
	}
	if (Desk.IsDone())
	{
		Sign.State = Desk.HasUnsent() ? TEXT("Aspetto le conferme") : TEXT("Hai finito");
		Sign.Keys = TEXT("Freccia sinistra  torna a doppiare");
		return;
	}
	TArray<FString> Keys;
	const TCHAR* RecordKey = Line.State == EVoxDubTake::None ? TEXT("R  registra") : TEXT("R  rifai");
	Keys.Add(IsAtMyMic() ? RecordKey : TEXT("Avvicinati al microfono"));
	FString Listen;
	if (Audio->Original.IsValid())
	{
		Listen = Playing == EVoxDubPlay::Original ? TEXT("O  ferma l'originale") : TEXT("O  originale");
	}
	if (FindTake(Line.Clip))
	{
		if (!Listen.IsEmpty())
		{
			Listen += TEXT("     ");
		}
		Listen += Playing == EVoxDubPlay::Mine ? TEXT("P  ferma la take") : TEXT("P  tua take");
	}
	if (!Listen.IsEmpty())
	{
		Keys.Add(Listen);
	}
	if (bRetry)
	{
		Keys.Add(TEXT("Invio  riprova"));
	}
	else if (bNew)
	{
		Keys.Add(Desk.IsLast() ? TEXT("Invio  invia e finisci") : TEXT("Invio  invia e continua"));
	}
	else
	{
		Keys.Add(Desk.IsLast() ? TEXT("Invio  finisci") : TEXT("Invio  avanti"));
	}
	if (bNew || bRetry)
	{
		Keys.Add(TEXT("Backspace  scarta"));
	}
	if (Desk.Num() > 1)
	{
		Keys.Add(TEXT("Frecce  cambia battuta"));
	}
	Sign.Keys = FString::Join(Keys, TEXT("\n"));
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
	EndVisit();
	VisitVideo.Reset();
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
		EndVisit();
		VisitVideo.Reset();
		VisitRetryAt = 0.0;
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
	if (!FollowVisit(*View))
	{
		EndVisit();
	}
	SyncSends();
	UpdateSign(View);
	const AVoxPlayerController* Local = Cast<AVoxPlayerController>(World->GetFirstPlayerController());
	const bool bActive = IsActive() && Local && !Local->IsMenuOpen() && View->Phase == EVoxEveningPhase::Doppiaggio;
	if (bActive && !bWasActive && Desk.Current() && !bWelcomed && !Desk.IsDone())
	{
		bWelcomed = true;
		const AVoxDubStation* Station = FindStation(MyRoom);
		const FString Count = Desk.Num() == 1 ? TEXT("Una battuta") : FString::Printf(TEXT("%d battute"), Desk.Num());
		Say(FString::Printf(TEXT("%s da doppiare. I comandi sono %s. Al microfono premi R per registrare."),
			*Count, Station && Station->IsInStudio() ? TEXT("sotto lo schermo") : TEXT("accanto allo schermo")), VoxDubbing::WelcomeSeconds);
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
		Say(TEXT("Premi R per registrare e O per sentire l'originale."));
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
		if (!Controller->IsMenuOpen())
		{
			Controller->ShowHint(Text, Seconds);
		}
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
		StopAll(TEXT("giro nuovo"));
		EndVisit();
		VisitVideo.Reset();
		VisitRetryAt = 0.0;
		++PrepareSerial;
		bPreparing = false;
		bReady = false;
		FailedAt = -1000.0;
		PreparedKey.Reset();
		LineAudio.Reset();
		BaseMix.Reset();
		DeskRound = View.Round;
		Desk.Clear();
		Fresh.Reset();
		Kept.Reset();
		bWelcomed = false;
	}
	if (Lines.Num() == 0)
	{
		StopAll(TEXT("niente battute"));
		return;
	}
	Desk.SetLines(Lines);
	// L'allontanamento non deve lasciare accesi il microfono e ON AIR fuori dalla stanza.
	if (Recording.IsValid() && !Recording->IsFinishing() && !IsAtMyMic())
	{
		Recording->Stop();
	}
	if (View.Phase == EVoxEveningPhase::Montaggio)
	{
		// Il tempo è finito (VoxShow 2D, onTimeUp): la registrazione si ferma e le take fatte partono.
		if (Recording.IsValid() && !Recording->IsFinishing())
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
	if (MyRoom.IsNone())
	{
		if (!Recording.IsValid())
		{
			StopAll(TEXT("nessuna stanza"));
		}
		return;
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
	if (Playing != EVoxDubPlay::Nothing && (Now >= PlayUntil || !IsActive()))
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
		const auto Cue = FVoxScriptPage::Split(Found->Caption, Found->Characters, Line.At);
		Line.Caption = Cue.Words;
		Line.Character = Cue.Name;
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

AVoxScreen* UVoxDubbing::MakeScreen(const AVoxDubStation& Station)
{
	const FTransform Spot = Station.GetScreenTransform();
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AVoxScreen* Result = GetWorld()->SpawnActor<AVoxScreen>(Spot.GetLocation(), Spot.Rotator(), Params);
	if (Result)
	{
		Result->SetWidth(Station.ScreenWidth);
		// Sul telo di uno studio il video resta dentro il telo anche se è più stretto del 16:9.
		Result->SetMaxHeight(Station.ScreenMaxHeight);
	}
	return Result;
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
		Screen = MakeScreen(*Station);
		if (!Screen)
		{
			return;
		}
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
	bEnterAfterTake = false;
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
	if (Playing == What)
	{
		StopPlaying();
		return;
	}
	const double Original = Audio->Reference.bValid ? Audio->Reference.Duration : (Audio->Original.IsValid() ? Audio->Original->Duration() : 3.0);
	double Length = Original;
	TSharedRef<FVoxSceneMix, ESPMode::ThreadSafe> Mix = MakeShared<FVoxSceneMix, ESPMode::ThreadSafe>(*BaseMix);
	FVoxMixTrack Track;
	Track.At = Audio->At;
	if (What == EVoxDubPlay::Mine)
	{
		const TArray<float>* Take = FindTake(Line->Clip);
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

void UVoxDubbing::SetDoneFromComputer(bool bDone)
{
	UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
	if (!View || View->Phase != EVoxEveningPhase::Doppiaggio || (bDone && HasWorkForRound(View->Round)))
	{
		return;
	}
	Desk.SetDone(bDone);
	if (bDone)
	{
		StopPlaying();
		Client->RequestDone();
	}
	else
	{
		UndoDone();
	}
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
	// Il flusso della take non serve più. La chat ha il proprio ingresso indipendente.
	if (Mic.IsValid())
	{
		Mic->Close();
	}
	const bool bSubmit = bEnterAfterTake;
	bEnterAfterTake = false;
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
	const UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
	if (View && View->Phase == EVoxEveningPhase::Montaggio)
	{
		// Follow invia la take al prossimo fotogramma, anche se la stanza è cambiata.
		return;
	}
	if (bSubmit && Desk.Current() && Desk.Current()->Clip == Clip && IsActive())
	{
		Enter();
		return;
	}
	Say(Result.Advice.IsEmpty() ? FString(TEXT("Take pronta. P per riascoltarla, Invio per mandarla, R per rifarla."))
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
		if (Recording->IsRecording())
		{
			// Come goNext nel 2D, attendiamo la nuova take prima di mandarla.
			bEnterAfterTake = true;
			Recording->Stop();
		}
		else
		{
			Say(TEXT("Aspetta la fine della take."));
		}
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
	else if (Step == EVoxDubEnter::Review)
	{
		StopPlaying();
		ShownClip.Reset();
		Say(FString::Printf(TEXT("Resta da mandare la battuta %d. Premi Invio per inviarla."), Desk.GetIndex() + 1));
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
	const bool bFailed = Line && Line->State == EVoxDubTake::Failed;
	if (!Desk.Drop())
	{
		Say(TEXT("Non c'è una take nuova da scartare."));
		return;
	}
	Fresh.Remove(Clip);
	if (bFailed)
	{
		// L'invio fallito stava già fra le take mandate. L'eventuale take all'host torna con SyncSends.
		Kept.Remove(Clip);
	}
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
					const bool bWasDone = Desk.IsDone();
					Desk.SetSendFailed(Line.Clip, Sent->Error);
					if (bWasDone)
					{
						StopPlaying();
						const UVoxEveningClient* Client = UVoxEveningClient::Get(GetWorld());
						const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
						if (View && View->Phase == EVoxEveningPhase::Doppiaggio)
						{
							UndoDone();
						}
					}
					Say(FString::Printf(TEXT("Invio fallito per %s. %s. Torna alla battuta e premi Invio."), *Line.Clip, *Sent->Error), 6.f);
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
		if (!View || Pair.Key != MyRoom || !Line ||
			(View->Phase != EVoxEveningPhase::Doppiaggio && View->Phase != EVoxEveningPhase::Montaggio))
		{
			// Per chi passa: di chi è la stanza.
			Sign.Title = Name.ToUpper();
			Sign.Body = Pair.Key == MyRoom ? FString(TEXT("La tua stanza"))
				: Owner ? FString::Printf(TEXT("Di %s"), *Owner->Name) : FString(TEXT("Libera: entra per prenderla"));
			if (Owner && Pair.Key == VisitRoom)
			{
				Sign.Title = TEXT("DAL VIVO");
				Sign.Body = VisitRole.IsEmpty() ? Owner->Name : Owner->Name + TEXT(" · ") + VisitRole;
				Sign.State = TEXT("ON AIR");
				Sign.StateColor = FVoxUiTokens::Get().Recording.ToFColor(true);
				Sign.Keys = VisitScreen ? TEXT("Chi registra non ti sente")
					: VisitRetryAt > 0.0 ? TEXT("Video non disponibile · Riprovo tra poco")
					: TEXT("Preparo il video · Chi registra non ti sente");
			}
			Station->SetSign(Sign);
			continue;
		}
		const FLineAudio* Audio = LineAudio.Find(Line->Clip);
		Sign.Title = FString::Printf(TEXT("BATTUTA %d DI %d%s"), Desk.GetIndex() + 1, Desk.Num(),
			Audio && !Audio->Character.IsEmpty() ? *(TEXT(" · ") + Audio->Character.ToUpper()) : TEXT(""));
		TArray<FString> Body;
		if (Audio && !Audio->Caption.IsEmpty())
		{
			Body.Add(VoxDubbing::Wrap(TEXT("«") + Audio->Caption + TEXT("»"), VoxDubbing::SignWidth));
		}
		const AGameStateBase* Game = GetWorld()->GetGameState();
		if (View->TimerEnd > 0.0 && Game)
		{
			Body.Add(TEXT("Tempo: ") + VoxDubbing::Minutes(View->TimerEnd - Game->GetServerWorldTimeSeconds()));
		}
		Sign.Body = FString::Join(Body, TEXT("\n"));
		FillSign(Sign, *Line, Audio, View->Phase == EVoxEveningPhase::Montaggio);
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
