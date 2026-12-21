#include "Game/VoxDubbing.h"

#include "Engine/World.h"
#include "Game/VoxEvening.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxGameState.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Misc/App.h"
#include "Net/VoxHostClock.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxDubStation.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneMix.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Take/VoxTakeRecording.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

bool FVoxVisitCue::Start(const FVoxEveningView& View, const FString& Key, FName AtRoom, int32 InRound,
	const FString& InClip, double StartTime, double Length, double HostNow)
{
	const FVoxEveningPlayer* Owner = View.RoomOwner(AtRoom.ToString());
	if (!Clip.IsEmpty() || View.Phase != EVoxEveningPhase::Doppiaggio || View.Round != InRound ||
		AtRoom.IsNone() || !Owner || Key.IsEmpty() || Owner->Key != Key ||
		!View.Scene.FindClip(InClip) || View.OwnerOf(InClip) != Key ||
		!FMath::IsFinite(StartTime) || StartTime < HostNow - 2.0 || StartTime > HostNow + 0.5 ||
		!FMath::IsFinite(Length) || Length <= 0.0 || Length > FVoxTake::MaxSeconds)
	{
		return false;
	}
	Round = InRound;
	Room = AtRoom;
	Clip = InClip;
	Started = StartTime;
	Ends = StartTime + Length;
	return true;
}

bool FVoxVisitCue::Sample(const FVoxEveningView& View, const FString& Key, FName Here, bool bRecording,
	double HostNow, double Delay, double& Zero) const
{
	if (bRecording || Room.IsNone() || Room != Here || View.Round != Round ||
		View.Phase != EVoxEveningPhase::Doppiaggio || HostNow >= Ends + Delay)
	{
		return false;
	}
	const FVoxEveningPlayer* Owner = View.RoomOwner(Room.ToString());
	const FVoxEveningClip* Line = View.Scene.FindClip(Clip);
	if (!Owner || Owner->Key != Key || !Line || View.OwnerOf(Clip) != Key)
	{
		return false;
	}
	Zero = Started + Delay - FMath::Max(0.0, Line->At - FVoxScene::PreRoll);
	return true;
}

void AVoxPlayerState::ServerStartVisit_Implementation(int32 InRound, const FString& InClip, double InHostStart, double Length)
{
	const AVoxGameState* Game = AVoxGameState::Get(this);
	const UVoxDubbing* Dubbing = UVoxDubbing::Get(this);
	if (!bOnAir || !Game || !Dubbing || !GetPawn())
	{
		return;
	}
	const FVoxEveningView& View = Game->GetEvening();
	const FString Key = UVoxTakeMail::PlayerKey(this);
	const FVoxEveningPlayer* CastMember = View.FindPlayer(Key);
	const FName Room = CastMember ? FName(*CastMember->Room) : NAME_None;
	const AVoxDubStation* Station = Dubbing->FindStation(Room);
	const AVoxRoom* Studio = Dubbing->FindRoom(Room);
	const FVector Position = GetPawn()->GetActorLocation();
	if (Station && Studio && Studio->GetSpaceBounds().IsInsideOrOn(Position) && Station->IsAtMic(Position) &&
		Visit.Start(View, Key, Room, InRound, InClip, InHostStart, Length, FPlatformTime::Seconds()))
	{
		ForceNetUpdate();
		UE_LOG(LogVoxShow, Display, TEXT("stanza: dal vivo %s in %s, %.2f s"), *InClip, *Room.ToString(), Length);
	}
}

void UVoxDubbing::EndVisit()
{
	if (VisitScreen)
	{
		VisitScreen->StopScene();
		VisitScreen->Destroy();
		VisitScreen = nullptr;
	}
	VisitRoom = NAME_None;
	VisitStarted = -1.0;
	VisitRole.Reset();
}

bool UVoxDubbing::FollowVisit(const FVoxEveningView& View)
{
	if (View.Phase != EVoxEveningPhase::Doppiaggio)
	{
		return false;
	}
	APlayerController* Local = GetWorld()->GetFirstPlayerController();
	AVoxPlayerState* Me = Local ? Local->GetPlayerState<AVoxPlayerState>() : nullptr;
	const UVoxHostClock* Clock = UVoxHostClock::Get(this);
	if (!Me || !Clock || !Clock->IsSynced())
	{
		return false;
	}
	const double Now = Clock->HostNow();
	// ON AIR protegge il microfono già prima del primo blocco. L'immagine segue invece il suono effettivo.
	if (Recording.IsValid() && Recording->IsRecording() && AnnouncedRecord != RecordSerial &&
		Screen && Screen->GetSound()->IsClockRunning())
	{
		if (const FVoxEveningClip* Line = View.Scene.FindClip(RecordingClip))
		{
			const double From = FMath::Max(0.0, Line->At - FVoxScene::PreRoll);
			Me->ServerStartVisit(View.Round, RecordingClip, Now - Screen->GetScenePosition() + From, Recording->GetLength());
			AnnouncedRecord = RecordSerial;
		}
	}

	const AVoxRoom* Here = GetRoomHere();
	if (!Here || Here->RoomId == MyRoom || Me->IsOnAir())
	{
		return false;
	}
	const FVoxEveningPlayer* Owner = View.RoomOwner(Here->RoomId.ToString());
	const AVoxDubStation* Station = FindStation(Here->RoomId);
	const AGameStateBase* Game = GetWorld()->GetGameState();
	if (!Owner || !Station || !Game)
	{
		return false;
	}
	// Anche chi è solo spettatore può entrare. Prepariamo il video locale già alla soglia.
	if (!bReady && VisitVideo && VisitVideo->IsDone() && !VisitVideo->GetResult().bOk)
	{
		// Un errore di conversione non deve lasciare il telo vuoto per tutto il giro.
		VisitVideo.Reset();
		VisitRetryAt = Now + 10.0;
	}
	if (!bReady && !VisitVideo && Now >= VisitRetryAt)
	{
		const UVoxEveningClient* Client = UVoxEveningClient::Get(this);
		const FVoxDubPack* Pack = Client ? Client->FindScenePack() : nullptr;
		const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(this);
		if (Packs && Pack)
		{
			VisitRetryAt = 0.0;
			VisitVideo = Packs->PrepareVideo(*Pack);
		}
	}
	const AVoxPlayerState* Performer = nullptr;
	for (const APlayerState* Player : Game->PlayerArray)
	{
		const AVoxPlayerState* State = Cast<AVoxPlayerState>(Player);
		if (State && State != Me && State->GetVisit().Room == Here->RoomId && UVoxTakeMail::PlayerKey(State) == Owner->Key)
		{
			Performer = State;
			break;
		}
	}
	if (!Performer || !Performer->GetPawn() || !Here->GetSpaceBounds().IsInsideOrOn(Performer->GetPawn()->GetActorLocation()))
	{
		return false;
	}
	const FVoxVisitCue& Cue = Performer->GetVisit();
	if (VisitStarted != Cue.Started || VisitRoom != Cue.Room)
	{
		EndVisit();
		// Una sola misura per take: la correzione non deve far saltare i labiali a metà frase.
		const UVoxVoiceSubsystem* Voice = UVoxVoiceSubsystem::Get(this);
		const double Measured = Voice ? Voice->GetSpeechDelay(Performer) : -1.0;
		VisitDelay = Measured >= 0.0 ? Measured : FVoxVisitCue::LiveDelay;
	}
	double Zero = 0.0;
	if (!Cue.Sample(View, Owner->Key, Here->RoomId, Me->IsOnAir(), Now, VisitDelay, Zero))
	{
		return false;
	}
	if (VisitRoom.IsNone())
	{
		VisitStarted = Cue.Started;
		VisitRoom = Cue.Room;
		VisitRole = FString::Join(View.Scene.FindClip(Cue.Clip)->Characters, TEXT(", "));
	}
	if (!VisitScreen)
	{
		if (!bReady && (!VisitVideo || !VisitVideo->IsDone() || !VisitVideo->GetResult().bOk))
		{
			return true;
		}
		VisitScreen = MakeScreen(*Station);
		if (!VisitScreen)
		{
			return false;
		}
		// Il mix vuoto fa avanzare l'orologio. La voce passa solo per la chat spaziale, con le regole delle porte.
		VisitScreen->SetMix(MakeShared<FVoxSceneMix, ESPMode::ThreadSafe>());
		if (FApp::CanEverRender())
		{
			const double Position = FMath::Max(Now, VisitStarted + VisitDelay) - Zero;
			VisitScreen->OpenVideo(bReady ? VideoFile : VisitVideo->GetResult().File, Position);
		}
	}
	// Un ingresso a metà battuta o un lettore lento raggiungono il punto di tutti gli altri.
	if (Now >= VisitStarted + VisitDelay && (!VisitScreen->IsRunning() ||
		(Now >= VisitCheck && FMath::Abs(VisitScreen->GetScenePosition() - (Now - Zero)) > 0.08)))
	{
		VisitScreen->StartAtTime(Clock->ToLocal(Zero));
		VisitCheck = Now + 1.0;
	}
	return true;
}
