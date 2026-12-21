// Vox.ProvaStanza: il doppiaggio nella stanza in rete (compito 025), con Tools/rete.ps1 -SoloStanza. Un host e un ospite
// sullo stesso PC, con il suono acceso ma muto (l'orologio della scena è la scheda audio) e una cartella di pack in più
// (-VoxPacks=<cartella>) dove l'host scrive un pack con un video vero, «Prova stanza».
// - L'host sceglie la scena, prende Due e dà Uno all'ospite, dà il via, porta l'ospite al microfono della stanza 2 e
//   prova a prendere la stessa stanza (no). Alla fine deve avere la take rifatta dell'ospite e vederlo «ha finito».
// - L'ospite, col microfono finto (un tono, ogni volta un altro): prende la stanza entrando, registra la prima battuta,
//   riascolta l'originale e la sua take, la rifà e la manda con Invio; indietro e avanti; registra la seconda, la scarta,
//   la rifà e con Invio finisce.
// Le righe del registro cominciano con «stanza-prova:».

#include "AssetCompilingManager.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxDubbing.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxPackSubsystem.h"
#include "Packs/VoxVideo.h"
#include "Scene/VoxDubStation.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "ShaderCompiler.h"
#include "Take/VoxTake.h"
#include "UnrealClient.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"
#include "World/VoxRoom.h"
#include "Character/VoxHouse.h"

namespace VoxDubbingProbe
{
	const TCHAR* const PackFolder = TEXT("Prova stanza");
	const TCHAR* const PackTitle = TEXT("Prova stanza");
	const TCHAR* const HostCharacter = TEXT("Due");
	const TCHAR* const GuestCharacter = TEXT("Uno");
	const TCHAR* const FirstLine = TEXT("01_Uno");
	const TCHAR* const SecondLine = TEXT("03_Uno");
	const FName TargetRoom(TEXT("stanza_2"));
	constexpr int32 VideoSeconds = 18;
	constexpr double StepTimeout = 90.0;
	constexpr float QuitDelay = 3.f;
	/** Le foto: quanto aspettare un passo (la prima volta gli shader si compilano) e la luce dopo ogni spostamento. */
	constexpr double PhotoTimeout = 400.0;
	constexpr double PhotoSettle = 2.0;
	/** Le battute dell'originale: 0,2 s di silenzio, poi 0,8 s di tono. La voce finta attacca lì. */
	constexpr double LineAttack = 0.2;
	constexpr double LineSeconds = 1.0;
	/** Dove stanno le battute di Uno nella scena (dub_timestamps). */
	constexpr double FirstAt = 2.0;
	constexpr double SecondAt = 10.0;

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("stanza-prova: %s"), *Text);
	}

	UWorld* GameWorld()
	{
		if (!GEngine)
		{
			return nullptr;
		}
		for (const FWorldContext& Context : GEngine->GetWorldContexts())
		{
			if ((Context.WorldType == EWorldType::Game || Context.WorldType == EWorldType::PIE) && Context.World())
			{
				return Context.World();
			}
		}
		return nullptr;
	}

	bool WriteLine(const FString& File, float Hz)
	{
		FVoxPcm Pcm;
		const int32 Frames = static_cast<int32>(LineSeconds * FVoxPcm::Rate);
		Pcm.Samples.SetNumZeroed(Frames * FVoxPcm::Channels);
		for (int32 Frame = static_cast<int32>(LineAttack * FVoxPcm::Rate); Frame < Frames; ++Frame)
		{
			const int16 Value = static_cast<int16>(12000.f * FMath::Sin(2.f * PI * Hz * Frame / FVoxPcm::Rate));
			Pcm.Samples[Frame * 2] = Value;
			Pcm.Samples[Frame * 2 + 1] = Value;
		}
		return Pcm.SaveWav(File);
	}

	/** Il pack, nel formato di The Choicer Voicer, con un video vero (la stanza lo converte e lo mostra). */
	FString WritePack(const FString& Root)
	{
		const FString Dir = FPaths::Combine(Root, PackFolder);
		if (IFileManager::Get().FileExists(*FPaths::Combine(Dir, TEXT("_pack_info.ini"))))
		{
			return FString();
		}
		const FString Ffmpeg = FVoxVideo::FindFfmpeg();
		if (Ffmpeg.IsEmpty())
		{
			return TEXT("ffmpeg non c'è");
		}
		IFileManager::Get().MakeDirectory(*Dir, true);
		const FString Part = FPaths::Combine(Dir, TEXT("video.part.ogv"));
		const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, FString::Printf(
			TEXT("-y -hide_banner -nostdin -f lavfi -i testsrc=size=320x180:rate=24:duration=%d -f lavfi -i sine=frequency=330:duration=%d ")
			TEXT("-c:v libtheora -q:v 5 -c:a libvorbis -q:a 2 -threads 1 %s"), VideoSeconds, VideoSeconds, *FVoxVideo::QuotePath(Part)), 120.0);
		if (!Error.IsEmpty() || !IFileManager::Get().Move(*FPaths::Combine(Dir, TEXT("dub_video.ogv")), *Part))
		{
			return FString::Printf(TEXT("il video non si fa: %s"), Error.IsEmpty() ? TEXT("non si sposta") : *Error);
		}
		const TCHAR* Who[] = { GuestCharacter, HostCharacter, GuestCharacter, HostCharacter };
		bool bOk = true;
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FString Id = FString::Printf(TEXT("0%d_%s"), Index + 1, Who[Index]);
			bOk &= WriteLine(FPaths::Combine(Dir, Id + TEXT(".wav")), 300.f + 50.f * Index);
			bOk &= FFileHelper::SaveStringToFile(FString::Printf(
				TEXT("[data]\n\ncaption=\"[%s] Battuta %d della prova della stanza\"\ndub_timestamps=[%d.0]\ndub_characters=PackedStringArray(\"%s\")\n"),
				Who[Index], Index + 1, 2 + 4 * Index, Who[Index]), *FPaths::Combine(Dir, Id + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		bOk &= FFileHelper::SaveStringToFile(FString::Printf(TEXT("[data]\n\ntitle=\"%s\"\nauthors=PackedStringArray(\"Prova\")\nsubtitle=\"Pack sintetico\"\n"), PackTitle),
			*FPaths::Combine(Dir, TEXT("_pack_info.ini")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		return bOk ? FString() : FString::Printf(TEXT("non riesco a scrivere in %s"), *Dir);
	}

	/**
	 * Il microfono finto: un tono a Hz dove attacca l'originale della battuta (a LineAt della scena), su un fondo a
	 * -60 dB. Dove cade lo dice l'orologio dello schermo della stanza, come nella prova della take.
	 */
	TFunction<TArray<float>(double, int32)> Voice(TWeakObjectPtr<UVoxDubbing> Dubbing, float Hz, double LineAt)
	{
		return [Dubbing, Hz, LineAt](double FirstSampleTime, int32 Count)
		{
			TArray<float> Out;
			Out.SetNumZeroed(Count);
			FRandomStream Noise(static_cast<int32>(Hz));
			for (float& Sample : Out)
			{
				Sample = Noise.FRandRange(-1.f, 1.f) * 0.001f;
			}
			const AVoxScreen* Screen = Dubbing.IsValid() ? Dubbing->GetScreen() : nullptr;
			const double SceneAtStart = Screen ? Screen->GetScenePosition() - (FPlatformTime::Seconds() - FirstSampleTime) : LineAt - FVoxScene::PreRoll;
			const int32 From = FMath::Max(0, FMath::RoundToInt32((LineAt + LineAttack - SceneAtStart) * FVoxTake::Rate));
			const int32 To = FMath::Min(Count, From + static_cast<int32>((LineSeconds - LineAttack) * FVoxTake::Rate));
			for (int32 Sample = From; Sample < To; ++Sample)
			{
				Out[Sample] += 0.4f * FMath::Sin(2.f * PI * Hz * (Sample - From) / FVoxTake::Rate);
			}
			return Out;
		};
	}

	FString HashOf(const TArray<float>* Take)
	{
		return Take ? UVoxTakeMail::TakeHash(FVoxTake::EncodeWav(*Take)) : FString(TEXT("nessuna"));
	}

	APlayerState* FindPlayer(UWorld& World, const FString& Key)
	{
		const AGameStateBase* Game = World.GetGameState();
		if (!Game)
		{
			return nullptr;
		}
		for (APlayerState* Player : Game->PlayerArray)
		{
			if (Player && UVoxTakeMail::PlayerKey(Player) == Key)
			{
				return Player;
			}
		}
		return nullptr;
	}

	class FProbe
	{
	public:
		bool bHost = false;
		bool bQuit = false;

		bool Tick()
		{
			UWorld* World = GameWorld();
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxDubbing* Dubbing = UVoxDubbing::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			if (FPlatformTime::Seconds() - StepStart > StepTimeout)
			{
				return End(FString::Printf(TEXT("FALLITO al passo %d: non arriva %s (ultimo avviso: «%s»)"), Step, *Waiting,
					Dubbing ? *Dubbing->GetLastNotice() : TEXT("")));
			}
			if (!World || !Client || !Dubbing || !View)
			{
				return true;
			}
			return bHost ? HostTick(*World, *Client, *Dubbing, *View) : GuestTick(*World, *Client, *Dubbing, *View);
		}

	private:
		int32 Step = 0;
		double StepStart = FPlatformTime::Seconds();
		FString Waiting = TEXT("la serata");
		FString FirstHash;
		FString SecondHash;
		float OriginalPeak = 0.f;
		float MinePeak = 0.f;
		bool bSawBusy = false;
		double LastMove = 0.0;
		bool bLightOn = false;
		bool bLightOff = false;
		bool bVisitStopped = false;
		bool bSawTail = false;
		int32 ClockChecks = 0;
		int32 VideoChecks = 0;
		double LastFrame = -1.0;
		double LastVisit = -1.0;
		bool bMoving = false;

		bool ObserveVisit(UWorld& World, UVoxDubbing& Dubbing, const AVoxPlayerState& Guest)
		{
			// La maschera mostrata dagli arredi, in ordine. Lo zero iniziale non è uno spegnimento.
			for (TActorIterator<AVoxHouse> House(&World); House; ++House)
			{
				const uint8 Mask = House->GetDisplayedStudios();
				if (Guest.IsOnAir() && Mask == 2) { bLightOn = true; }
				if (bLightOn && !Guest.IsOnAir() && Mask == 0) { bLightOff = true; }
			}
			AVoxScreen* Screen = Dubbing.GetVisitScreen();
			if (!Screen)
			{
				bVisitStopped |= ClockChecks > 0 && !Guest.IsOnAir();
				return true;
			}
			if (!Screen->GetSound()->IsClockRunning())
			{
				return true;
			}
			if (Screen->GetSound()->TakePeak() > 0.f || Dubbing.IsActive())
			{
				return End(TEXT("FALLITO host: in visita suona il mix o sono attivi i comandi del registratore"));
			}
			const FVoxVisitCue& Cue = Guest.GetVisit();
			const AVoxDubStation* Station = Dubbing.FindStation(TargetRoom);
			if (!Station || Station->GetSign().State != TEXT("ON AIR") || Cue.Room != TargetRoom)
			{
				return End(TEXT("FALLITO host: sul cartello della stanza 2 manca ON AIR"));
			}
			const double Now = FPlatformTime::Seconds();
			const double Elapsed = Now - Cue.Started - 0.4;
			const double Expected = (Cue.Clip == FirstLine ? FirstAt : SecondAt) - FVoxScene::PreRoll + Elapsed;
			if (Elapsed < 0.25 || FMath::Abs(Screen->GetScenePosition() - Expected) > 0.08)
			{
				return true;
			}
			++ClockChecks;
			bSawTail |= !Guest.IsOnAir() && Now < Cue.Ends + 0.4;
			if (FApp::CanEverRender() && Screen->IsVideoReady())
			{
				const double Frame = Screen->GetVideoTime();
				if (FMath::Abs(Frame - Expected) <= 0.15)
				{
					if (LastVisit != Cue.Started)
					{
						LastFrame = Frame;
						LastVisit = Cue.Started;
					}
					bMoving |= Frame - LastFrame >= 0.25;
					++VideoChecks;
				}
			}
			return true;
		}

		void Next(const FString& What)
		{
			Report(What);
			++Step;
			StepStart = FPlatformTime::Seconds();
		}

		bool End(const FString& Verdict)
		{
			Report(Verdict);
			if (bQuit)
			{
				// Non subito: l'host deve fare in tempo a vedere l'ultima cosa che ha visto anche qui.
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float)
				{
					if (UWorld* World = GameWorld())
					{
						UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
					}
					return false;
				}), QuitDelay);
			}
			return false;
		}

		bool HostTick(UWorld& World, UVoxEveningClient& Client, UVoxDubbing& Dubbing, const FVoxEveningView& View)
		{
			const FString MyKey = Client.GetMyKey();
			const FVoxEveningPlayer* Guest = View.Players.FindByPredicate([&MyKey](const FVoxEveningPlayer& Player)
			{
				return Player.Key != MyKey && Player.bHere;
			});
			if (!Guest)
			{
				Waiting = TEXT("un ospite");
				return true;
			}
			switch (Step)
			{
			case 0:
			{
				Waiting = TEXT("il pack sull'host");
				UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(&World);
				const FVoxDubPack* Pack = Packs ? Packs->GetPacks().FindByPredicate([](const FVoxDubPack& Each) { return Each.Title == PackTitle; }) : nullptr;
				if (!Pack)
				{
					return true;
				}
				Client.Ask(EVoxEveningAsk::Scena, Pack->Key);
				Next(TEXT("host: scelgo la scena"));
				return true;
			}
			case 1:
				Waiting = TEXT("la scena sul PC dell'ospite");
				if (View.Scene.Title != PackTitle || !Guest->bHasScene)
				{
					return true;
				}
				Client.Ask(EVoxEveningAsk::Prendo, HostCharacter);
				Client.Ask(EVoxEveningAsk::Assegna, GuestCharacter, Guest->Key);
				Next(TEXT("host: prendo Due, Uno all'ospite"));
				return true;
			case 2:
				Waiting = TEXT("il cast");
				if (View.ClaimOf(HostCharacter) != MyKey || View.ClaimOf(GuestCharacter) != Guest->Key)
				{
					return true;
				}
				Client.Ask(EVoxEveningAsk::Via);
				Next(TEXT("host: via"));
				return true;
			case 3:
			{
				Waiting = TEXT("il doppiaggio e la postazione della stanza 2");
				const AVoxDubStation* Station = Dubbing.FindStation(TargetRoom);
				APlayerState* GuestState = FindPlayer(World, Guest->Key);
				APawn* GuestPawn = GuestState ? GuestState->GetPawn() : nullptr;
				if (View.Phase != EVoxEveningPhase::Doppiaggio || !Station || !GuestPawn)
				{
					return true;
				}
				// Sull'host, che decide dove sono i personaggi: l'ospite si ritrova al microfono.
				const FTransform Spot = Station->GetDubberSpot();
				GuestPawn->TeleportTo(Spot.GetLocation() + FVector(0.f, 0.f, GuestPawn->GetSimpleCollisionHalfHeight() + 2.f), Spot.Rotator());
				Next(FString::Printf(TEXT("host: porto l'ospite al microfono della %s"), *TargetRoom.ToString()));
				return true;
			}
			case 4:
			{
				Waiting = TEXT("l'ospite che prende la stanza 2 e la targhetta con il suo nome");
				const AVoxDoor* Plate = nullptr;
				for (TActorIterator<AVoxDoor> Door(&World); Door && !Plate; ++Door)
				{
					if (Door->SpaceA == TargetRoom || Door->SpaceB == TargetRoom)
					{
						Plate = *Door;
					}
				}
				// Il nome (un nome lungo si accorcia); sotto l'etichetta, se la porta ne ha una.
				const FString Said = Plate ? Plate->GetPlateText() : FString();
				const FString Wanted = Guest->Name.Left(8);
				if (Guest->Room != TargetRoom.ToString() || !Plate || !(Said.StartsWith(Wanted) || Said.Contains(TEXT("\n") + Wanted)))
				{
					return true;
				}
				Report(FString::Printf(TEXT("host: la targhetta dice «%s»"), *Plate->GetPlateText().Replace(TEXT("\n"), TEXT(" / "))));
				// La stessa stanza: l'host deve dire di no (il registro: «serata: no a …»).
				Dubbing.AskRoom(TargetRoom.ToString());
				const AVoxDubStation* Station = Dubbing.FindStation(TargetRoom);
				APlayerController* Local = World.GetFirstPlayerController();
				APawn* Pawn = Local ? Local->GetPawn() : nullptr;
				if (!Station || !Pawn)
				{
					return End(TEXT("FALLITO host: nessun visitatore o postazione"));
				}
				const FTransform Spot = Station->GetDubberSpot();
				const FVector Place = Spot.GetLocation() - Spot.GetRotation().GetForwardVector() * 130.0
					+ FVector(0.0, 0.0, Pawn->GetSimpleCollisionHalfHeight() + 2.0);
				if (!Pawn->TeleportTo(Place, Spot.Rotator()) || Dubbing.GetRoomHere() != Dubbing.FindRoom(TargetRoom))
				{
					return End(TEXT("FALLITO host: non entro nello studio come visitatore"));
				}
				Local->SetControlRotation(Spot.Rotator());
				Next(TEXT("host: provo a prendere la stanza dell'ospite"));
				return true;
			}
			case 5:
			{
				Waiting = TEXT("l'ospite che finisce con le due take");
				const AVoxPlayerState* GuestState = Cast<AVoxPlayerState>(FindPlayer(World, Guest->Key));
				const FVoxTakeArrived* Take = GuestState ? GuestState->FindTake(FirstLine) : nullptr;
				if (GuestState && !ObserveVisit(World, Dubbing, *GuestState))
				{
					return false;
				}
				if (!Guest->bDone || !Take || Guest->Takes < 2 || Dubbing.GetVisitScreen())
				{
					return true;
				}
				const FString VisitStats = FString::Printf(TEXT("spia %d/%d, orologio %d, coda %d, stop %d, video %s"),
					int32(bLightOn), int32(bLightOff), ClockChecks, int32(bSawTail), int32(bVisitStopped),
					FApp::CanEverRender() ? *FString::Printf(TEXT("%d misure, movimento %d"), VideoChecks, int32(bMoving)) : TEXT("non provato"));
				if (!bLightOn || !bLightOff || ClockChecks < 3 || !bVisitStopped || !bSawTail ||
					(FApp::CanEverRender() && (VideoChecks < 3 || !bMoving)))
				{
					return End(TEXT("FALLITO host: visita, ") + VisitStats);
				}
				Report(TEXT("host: visita riuscita, spia 2 poi 0, ") + VisitStats);
				const FVoxEveningPlayer* Owner = View.RoomOwner(TargetRoom.ToString());
				if (!Owner || Owner->Key != Guest->Key)
				{
					return End(TEXT("FALLITO host: la stanza 2 non è più dell'ospite"));
				}
				Report(FString::Printf(TEXT("host: ho la take di %s: impronta %s"), FirstLine, *Take->Hash));
				return End(FString::Printf(TEXT("FATTO host: %s ha finito con %d take su %d battute, nella %s"), *Guest->Name, Guest->Takes, Guest->Lines, *Owner->Room));
			}
			default:
				return false;
			}
		}

		const FVoxDubLine* Line(const UVoxDubbing& Dubbing, const TCHAR* Clip) const
		{
			return Dubbing.GetDesk().Find(Clip);
		}

		/** Una take pronta (dopo averla vista registrare); vero se c'è. Fallisce se non si fa. */
		bool TakeReady(UVoxDubbing& Dubbing, const TCHAR* Clip, bool& bOutFailed)
		{
			bOutFailed = false;
			bSawBusy |= Dubbing.IsRecording();
			const FVoxDubLine* Found = Line(Dubbing, Clip);
			if (!Found)
			{
				return false;
			}
			if (bSawBusy && !Dubbing.IsRecording() && Found->State != EVoxDubTake::Pending && Found->State != EVoxDubTake::Finishing
				&& Found->State != EVoxDubTake::Recording)
			{
				bOutFailed = true;
				End(FString::Printf(TEXT("FALLITO: la take di %s non si fa: %s"), Clip, *Found->Note));
				return false;
			}
			return bSawBusy && Found->State == EVoxDubTake::Pending;
		}

		/**
		 * L'host porta l'ospite al microfono; lo fa anche l'ospite, nello stesso posto, così il movimento di qui non
		 * contraddice quello dell'host. Ogni 3 s finché non è nella stanza.
		 */
		void MoveToMic(UWorld& World, const UVoxDubbing& Dubbing)
		{
			const AVoxRoom* Here = Dubbing.GetRoomHere();
			const AVoxDubStation* Station = Dubbing.FindStation(TargetRoom);
			const APlayerController* Controller = World.GetFirstPlayerController();
			APawn* Pawn = Controller ? Controller->GetPawn() : nullptr;
			if ((Here && Here->RoomId == TargetRoom) || !Station || !Pawn || FPlatformTime::Seconds() - LastMove < 3.0)
			{
				return;
			}
			LastMove = FPlatformTime::Seconds();
			const FTransform Spot = Station->GetDubberSpot();
			Pawn->TeleportTo(Spot.GetLocation() + FVector(0.f, 0.f, Pawn->GetSimpleCollisionHalfHeight() + 2.f), Spot.Rotator());
		}

		bool Record(UVoxDubbing& Dubbing, float Hz, double LineAt)
		{
			Dubbing.FakeVoice = Voice(&Dubbing, Hz, LineAt);
			bSawBusy = false;
			Dubbing.Record();
			return Dubbing.IsRecording();
		}

		bool GuestTick(UWorld& World, UVoxEveningClient& Client, UVoxDubbing& Dubbing, const FVoxEveningView& View)
		{
			bool bFailed = false;
			switch (Step)
			{
			case 0:
			{
				Waiting = TEXT("le mie battute");
				Dubbing.bMute = true;
				Dubbing.FakeQuiet = []() { return true; };
				const TArray<FString> Mine = Client.GetMyLines();
				if (View.Phase != EVoxEveningPhase::Doppiaggio || Mine.Num() != 2)
				{
					return true;
				}
				Next(FString::Printf(TEXT("ospite: le mie battute: %s"), *FString::Join(Mine, TEXT(", "))));
				return true;
			}
			case 1:
				Waiting = TEXT("la mia stanza, il microfono e la scena pronta");
				MoveToMic(World, Dubbing);
				if (Dubbing.GetMyRoom() != TargetRoom || !Dubbing.IsReady() || !Dubbing.IsActive() || !Dubbing.GetScreen())
				{
					return true;
				}
				if (!Record(Dubbing, 220.f, FirstAt))
				{
					return End(FString::Printf(TEXT("FALLITO: R non registra («%s»)"), *Dubbing.GetLastNotice()));
				}
				Next(FString::Printf(TEXT("ospite: sono nella %s; registro la prima take di %s"), *TargetRoom.ToString(), FirstLine));
				return true;
			case 2:
				Waiting = TEXT("la prima take");
				if (!TakeReady(Dubbing, FirstLine, bFailed))
				{
					return !bFailed;
				}
				FirstHash = HashOf(Dubbing.FindTake(FirstLine));
				Dubbing.SetDoneFromComputer(true);
				if (Dubbing.GetDesk().IsDone())
				{
					return End(TEXT("FALLITO: il computer chiude il doppiaggio con una take da inviare"));
				}
				Dubbing.Next();
				Dubbing.Enter();
				if (Dubbing.GetDesk().GetIndex() != 0 || Dubbing.GetDesk().IsDone())
				{
					return End(TEXT("FALLITO: Invio ha perso la take saltata con la freccia"));
				}
				Dubbing.PlayOriginal();
				Dubbing.PlayOriginal();
				Dubbing.PlayMine();
				Dubbing.PlayMine();
				if (Dubbing.GetPlaying() != EVoxDubPlay::Nothing)
				{
					return End(TEXT("FALLITO: il secondo tocco non ferma il riascolto"));
				}
				Report(TEXT("ospite: il computer aspetta, Invio recupera la take saltata, O e P fermano il riascolto"));
				Dubbing.GetScreen()->GetSound()->TakePeak();
				Dubbing.PlayOriginal();
				Next(TEXT("ospite: riascolto l'originale (O)"));
				return true;
			case 3:
				Waiting = TEXT("la fine dell'originale");
				OriginalPeak = FMath::Max(OriginalPeak, Dubbing.GetScreen()->GetSound()->TakePeak());
				if (Dubbing.GetPlaying() != EVoxDubPlay::Nothing)
				{
					return true;
				}
				if (OriginalPeak < 0.001f)
				{
					return End(TEXT("FALLITO: l'originale non ha suonato"));
				}
				Dubbing.PlayMine();
				Next(TEXT("ospite: riascolto la mia take (P)"));
				return true;
			case 4:
				Waiting = TEXT("la fine della mia take");
				MinePeak = FMath::Max(MinePeak, Dubbing.GetScreen()->GetSound()->TakePeak());
				if (Dubbing.GetPlaying() != EVoxDubPlay::Nothing)
				{
					return true;
				}
				if (MinePeak < 0.001f)
				{
					return End(TEXT("FALLITO: la mia take non ha suonato"));
				}
				if (!Record(Dubbing, 440.f, FirstAt))
				{
					return End(FString::Printf(TEXT("FALLITO: R non rifà la take («%s»)"), *Dubbing.GetLastNotice()));
				}
				Next(TEXT("ospite: rifaccio la take (R)"));
				return true;
			case 5:
			{
				Waiting = TEXT("la take rifatta");
				if (!TakeReady(Dubbing, FirstLine, bFailed))
				{
					return !bFailed;
				}
				SecondHash = HashOf(Dubbing.FindTake(FirstLine));
				if (SecondHash == FirstHash)
				{
					return End(TEXT("FALLITO: la take rifatta è uguale alla prima"));
				}
				Dubbing.Enter();
				const FVoxDubLine* Sent = Line(Dubbing, FirstLine);
				if (Dubbing.GetDesk().GetIndex() != 1 || !Sent || Sent->State != EVoxDubTake::Sending || Sent->Hash != SecondHash)
				{
					return End(TEXT("FALLITO: Invio non manda la take rifatta o non va alla battuta dopo"));
				}
				Report(FString::Printf(TEXT("ospite: mandata la take rifatta di %s: impronta %s (la prima era %s)"), FirstLine, *SecondHash, *FirstHash));
				Dubbing.Prev();
				const int32 Back = Dubbing.GetDesk().GetIndex();
				Dubbing.Next();
				if (Back != 0 || Dubbing.GetDesk().GetIndex() != 1)
				{
					return End(TEXT("FALLITO: le frecce non cambiano battuta"));
				}
				if (!Record(Dubbing, 330.f, SecondAt))
				{
					return End(FString::Printf(TEXT("FALLITO: R non registra la seconda battuta («%s»)"), *Dubbing.GetLastNotice()));
				}
				Next(FString::Printf(TEXT("ospite: indietro e avanti; registro %s"), SecondLine));
				return true;
			}
			case 6:
				Waiting = TEXT("la take della seconda battuta");
				if (!TakeReady(Dubbing, SecondLine, bFailed))
				{
					return !bFailed;
				}
				Dubbing.Drop();
				if (Line(Dubbing, SecondLine)->State != EVoxDubTake::None || Dubbing.FindTake(SecondLine))
				{
					return End(TEXT("FALLITO: Backspace non scarta la take"));
				}
				if (!Record(Dubbing, 360.f, SecondAt))
				{
					return End(FString::Printf(TEXT("FALLITO: R non registra dopo lo scarto («%s»)"), *Dubbing.GetLastNotice()));
				}
				Next(TEXT("ospite: scartata (Backspace); la rifaccio"));
				return true;
			case 7:
				Waiting = TEXT("la take rifatta della seconda battuta");
				if (!TakeReady(Dubbing, SecondLine, bFailed))
				{
					return !bFailed;
				}
				Dubbing.Enter();
				if (!Dubbing.GetDesk().IsDone())
				{
					return End(TEXT("FALLITO: Invio all'ultima battuta non dice «ho finito»"));
				}
				Next(TEXT("ospite: Invio all'ultima battuta: ho finito"));
				return true;
			case 8:
			{
				Waiting = TEXT("l'host che conferma: finito, con le due take");
				const FVoxEveningPlayer* Me = View.FindPlayer(Client.GetMyKey());
				const FVoxDubLine* One = Line(Dubbing, FirstLine);
				const FVoxDubLine* Two = Line(Dubbing, SecondLine);
				if (!Me || !Me->bDone || Me->Takes < 2 || !One || !Two || One->State != EVoxDubTake::Sent || Two->State != EVoxDubTake::Sent)
				{
					return true;
				}
				return End(FString::Printf(TEXT("FATTO ospite: la take rifatta %s è all'host (la prima, %s, no); originale %.0f dB, la mia %.0f dB; ho finito con %d take"),
					*One->Hash, *FirstHash, 20.f * FMath::LogX(10.f, OriginalPeak), 20.f * FMath::LogX(10.f, MinePeak), Me->Takes));
			}
			default:
				return false;
			}
		}
	};

	/**
	 * Vox.ProvaStanza foto: com'è la stanza per chi doppia, da soli e con la finestra (Tools/foto.ps1 -Stanza). L'host
	 * prende i due personaggi, dà il via, va al microfono della stanza 2 e fotografa in Saved/Foto/Stanza/: al
	 * microfono, dall'ingresso, la porta dal corridoio, mentre registra e con la take pronta. Con i messaggi a schermo.
	 */
	class FPhotos
	{
	public:
		bool bQuit = false;

		bool Tick()
		{
			const double Now = FPlatformTime::Seconds();
			UWorld* World = GameWorld();
			UVoxEveningClient* Client = UVoxEveningClient::Get(World);
			UVoxDubbing* Dubbing = UVoxDubbing::Get(World);
			const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
			if (Now - StepStart > PhotoTimeout)
			{
				return Finish(FString::Printf(TEXT("FALLITO al passo %d: non arriva %s (ultimo avviso: «%s»)"), Step, *Waiting,
					Dubbing ? *Dubbing->GetLastNotice() : TEXT("")));
			}
			if (!World || !Client || !Dubbing || !View)
			{
				return true;
			}
			if (!Shooting.IsEmpty())
			{
				// Lo scatto chiesto: si aspetta il file.
				if (IFileManager::Get().FileSize(*Shooting) > 0)
				{
					Shot.Add(FPaths::GetCleanFilename(Shooting));
					Shooting.Reset();
					Next(TEXT("foto fatta"));
				}
				return true;
			}
			Dubbing->bMute = true;
			Dubbing->FakeQuiet = []() { return true; };
			switch (Step)
			{
			case 0:
			{
				Waiting = TEXT("il pack");
				UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
				const FVoxDubPack* Pack = Packs ? Packs->GetPacks().FindByPredicate([](const FVoxDubPack& Each) { return Each.Title == PackTitle; }) : nullptr;
				if (Pack)
				{
					Client->Ask(EVoxEveningAsk::Scena, Pack->Key);
					Next(TEXT("foto: scelgo la scena"));
				}
				return true;
			}
			case 1:
				Waiting = TEXT("la scena");
				if (View->Scene.Title == PackTitle)
				{
					Client->Ask(EVoxEveningAsk::Prendo, GuestCharacter);
					Client->Ask(EVoxEveningAsk::Prendo, HostCharacter);
					Next(TEXT("foto: prendo Uno e Due"));
				}
				return true;
			case 2:
				Waiting = TEXT("il cast");
				if (!View->ClaimOf(GuestCharacter).IsEmpty() && !View->ClaimOf(HostCharacter).IsEmpty())
				{
					Client->Ask(EVoxEveningAsk::Via);
					Next(TEXT("foto: via"));
				}
				return true;
			case 3:
				Waiting = TEXT("la stanza 2, la scena e il video sullo schermo");
				if (View->Phase != EVoxEveningPhase::Doppiaggio || !Stand(*World, *Dubbing, EWhere::Mic))
				{
					return true;
				}
				if (Dubbing->GetMyRoom() != TargetRoom || !Dubbing->IsReady() || !Dubbing->GetScreen())
				{
					return true;
				}
				// Il video si apre sulla battuta: qualche secondo perché arrivi il primo fotogramma.
				ReadyAt = ReadyAt > 0.0 ? ReadyAt : Now;
				return Now - ReadyAt > 4.0 ? Shoot(TEXT("1-al-microfono")) : true;
			case 4:
				Waiting = TEXT("l'ingresso della stanza");
				return Stand(*World, *Dubbing, EWhere::Entrance) ? Shoot(TEXT("2-dall-ingresso")) : true;
			case 5:
				Waiting = TEXT("il corridoio davanti alla porta");
				return Stand(*World, *Dubbing, EWhere::Corridor) ? Shoot(TEXT("3-porta")) : true;
			case 6:
				Waiting = TEXT("il microfono, di nuovo");
				if (!Stand(*World, *Dubbing, EWhere::Mic) || !Dubbing->IsActive())
				{
					return true;
				}
				Dubbing->FakeVoice = Voice(Dubbing, 220.f, FirstAt);
				Dubbing->Record();
				RecordStart = Now;
				Next(TEXT("foto: registro"));
				return true;
			case 7:
				Waiting = TEXT("la registrazione");
				// A metà della battuta: lo schermo va, il cartello dice «Registro...».
				return Dubbing->IsRecording() && Now - RecordStart > FVoxScene::PreRoll + 0.4 ? Shoot(TEXT("4-registra"), false) : true;
			case 8:
			{
				Waiting = TEXT("la take pronta");
				const FVoxDubLine* Line = Dubbing->GetDesk().Current();
				if (Dubbing->IsRecording() || !Line || Line->State != EVoxDubTake::Pending)
				{
					return true;
				}
				// Un momento: il testo appena cambiato lascia la scia dell'antialiasing per qualche fotogramma.
				PendingAt = PendingAt > 0.0 ? PendingAt : Now;
				return Now - PendingAt > 1.5 ? Shoot(TEXT("5-take-pronta")) : true;
			}
			case 9:
				Waiting = TEXT("il copione della prima battuta");
				return Stand(*World, *Dubbing, EWhere::Book) ? Shoot(TEXT("6-copione")) : true;
			case 10:
				Dubbing->Next();
				Next(TEXT("foto: volto pagina"));
				return true;
			case 11:
				Waiting = TEXT("il copione della seconda battuta");
				return Stand(*World, *Dubbing, EWhere::Book) ? Shoot(TEXT("7-copione-dopo")) : true;
			default:
				return Finish(FString::Printf(TEXT("FATTO, %d foto in %s: %s"), Shot.Num(), *Folder(), *FString::Join(Shot, TEXT(", "))));
			}
		}

	private:
		enum class EWhere { Mic, Entrance, Corridor, Book };

		int32 Step = 0;
		double StepStart = FPlatformTime::Seconds();
		double StoodAt = 0.0;
		double RecordStart = 0.0;
		double ReadyAt = 0.0;
		double PendingAt = 0.0;
		FString Waiting = TEXT("la serata");
		FString Shooting;
		TArray<FString> Shot;

		static FString Folder()
		{
			return FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto"), TEXT("Stanza")));
		}

		void Next(const FString& What)
		{
			Report(What);
			++Step;
			StepStart = FPlatformTime::Seconds();
			StoodAt = 0.0;
		}

		bool Finish(const FString& Verdict)
		{
			Report(Verdict);
			// La riga che aspetta Tools/foto.ps1.
			UE_LOG(LogVoxShow, Display, TEXT("foto: %s"), *Verdict);
			if (bQuit)
			{
				if (UWorld* World = GameWorld())
				{
					UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
				}
			}
			return false;
		}

		/**
		 * Mette chi gioca in un posto e lo fa guardare dove serve; vero quando è lì da PhotoSettle secondi (la luce si
		 * assesta) e gli shader sono pronti.
		 */
		bool Stand(UWorld& World, const UVoxDubbing& Dubbing, EWhere Where)
		{
			const AVoxDubStation* Station = Dubbing.FindStation(TargetRoom);
			APlayerController* Controller = World.GetFirstPlayerController();
			APawn* Pawn = Controller ? Controller->GetPawn() : nullptr;
			if (AVoxPlayerController* Vox = Cast<AVoxPlayerController>(Controller))
			{
				// Chi ospita parte con il menu aperto: nelle foto si gioca.
				Vox->SetMenuOpen(false);
			}
			const AVoxDoor* Door = nullptr;
			for (TActorIterator<AVoxDoor> It(&World); It && !Door; ++It)
			{
				Door = It->SpaceA == TargetRoom || It->SpaceB == TargetRoom ? *It : nullptr;
			}
			if (!Station || !Pawn || !Door)
			{
				return false;
			}
			const double Now = FPlatformTime::Seconds();
			if (StoodAt <= 0.0)
			{
				const FVector Opening = Door->GetOpeningCenter();
				// Dalla porta verso il centro della stanza: negli studi della casa lo schermo è su una parete di lato.
				const AVoxRoom* Room = Dubbing.FindRoom(TargetRoom);
				const FVector Inside = Room ? Room->GetSpaceBounds().GetCenter() : Station->GetActorLocation();
				const FVector Inward = (Inside - Opening).GetSafeNormal2D();
				const FVector Screen = Station->GetScreenTransform().GetLocation();
				const float Half = Pawn->GetSimpleCollisionHalfHeight();
				FVector Feet;
				FVector LookAt = Screen;
				switch (Where)
				{
				case EWhere::Book:
				{
					TActorIterator<AVoxHouse> House(&World);
					if (!House || House->GetBook().GetPage().Number != (Step == 9 ? 1 : 2)) { return false; }
					LookAt = House->GetBook().Center();
					Feet = Station->GetDubberSpot().GetLocation();
					break;
				}
				case EWhere::Mic:
					Feet = Station->GetDubberSpot().GetLocation();
					break;
				case EWhere::Entrance:
					Feet = FVector(Opening.X, Opening.Y, Station->GetActorLocation().Z) + Inward * 120.f;
					LookAt = Screen - FVector(0.f, 0.f, 40.f);
					break;
				default:
					Feet = FVector(Opening.X, Opening.Y, Station->GetActorLocation().Z) - Inward * 250.f;
					LookAt = Opening + FVector(0.f, 0.f, 60.f);
					break;
				}
				const FVector Body = Feet + FVector(0.f, 0.f, Half + 2.f);
				Pawn->TeleportTo(Body, FRotator(0.f, (LookAt - Body).Rotation().Yaw, 0.f));
				const FVector Eye = Body + FVector(0.f, 0.f, Pawn->BaseEyeHeight);
				Controller->SetControlRotation((LookAt - Eye).Rotation());
				StoodAt = Now;
				return false;
			}
			const bool bBusy = (GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0)
				|| FAssetCompilingManager::Get().GetNumRemainingAssets() > 0;
			if (bBusy)
			{
				StoodAt = FMath::Max(StoodAt, Now - PhotoSettle + 0.5);
				return false;
			}
			return Now - StoodAt >= PhotoSettle;
		}

		bool Shoot(const TCHAR* Name, bool bWaitStill = true)
		{
			IFileManager::Get().MakeDirectory(*Folder(), true);
			Shooting = FPaths::Combine(Folder(), FString(Name) + TEXT(".png"));
			IFileManager::Get().Delete(*Shooting, false, true, true);
			// Con i messaggi a schermo: anche loro fanno parte di come si usa la stanza.
			FScreenshotRequest::RequestScreenshot(Shooting, true, false);
			StepStart = FPlatformTime::Seconds();
			return true;
		}
	};

	FAutoConsoleCommandWithWorldAndArgs DubbingProbeCommand(TEXT("Vox.ProvaStanza"),
		TEXT("La prova del doppiaggio nella stanza in rete (Tools/rete.ps1 -SoloStanza), con -VoxPacks=<cartella>: Vox.ProvaStanza host, o [esci] sull'ospite; Vox.ProvaStanza foto [esci]: le foto della stanza, da soli (Tools/foto.ps1 -Stanza)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			FString Root;
			if (!FParse::Value(FCommandLine::Get(), TEXT("VoxPacks="), Root) || Root.IsEmpty())
			{
				Report(TEXT("FALLITO (serve -VoxPacks=<cartella>)"));
				return;
			}
			if (Args.Contains(TEXT("foto")))
			{
				const FString Error = WritePack(Root);
				if (!Error.IsEmpty())
				{
					Report(FString::Printf(TEXT("FALLITO (il pack di prova: %s)"), *Error));
					UE_LOG(LogVoxShow, Display, TEXT("foto: FALLITO (il pack di prova: %s)"), *Error);
					return;
				}
				if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
				{
					Packs->Rescan();
				}
				TSharedRef<FPhotos> Photos = MakeShared<FPhotos>();
				Photos->bQuit = Args.Contains(TEXT("esci"));
				Report(TEXT("foto: aspetto la serata"));
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Photos](float)
				{
					return Photos->Tick();
				}), 0.1f);
				return;
			}
			TSharedRef<FProbe> Probe = MakeShared<FProbe>();
			Probe->bHost = Args.Contains(TEXT("host"));
			Probe->bQuit = Args.Contains(TEXT("esci"));
			if (Probe->bHost)
			{
				// Solo l'host scrive il pack: l'ospite parte dopo («pack pronto»), con la stessa cartella.
				const FString Error = WritePack(Root);
				if (!Error.IsEmpty())
				{
					Report(FString::Printf(TEXT("FALLITO (il pack di prova: %s)"), *Error));
					return;
				}
				Report(TEXT("host: pack pronto"));
			}
			if (UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World))
			{
				Packs->Rescan();
			}
			Report(Probe->bHost ? TEXT("host: aspetto un ospite") : TEXT("ospite: aspetto di entrare"));
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), 0.1f);
		}));
}
