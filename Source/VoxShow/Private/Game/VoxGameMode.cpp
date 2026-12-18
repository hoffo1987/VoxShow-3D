#include "Game/VoxGameMode.h"

#include "Game/VoxCharacter.h"
#include "Game/VoxGameSession.h"
#include "Game/VoxGameState.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "EngineUtils.h"
#include "GameFramework/GameSession.h"
#include "Net/VoxFileLink.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxSessionSubsystem.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxProjector.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

namespace
{
	// Tre file dal punto di partenza verso il bivio. Dietro rimane libero il sensore del portone.
	constexpr float SpawnSpacingSide = 90.f;
	constexpr float SpawnSpacingRow = 90.f;

	FVector SpawnOffset(int32 Index)
	{
		static const float Sides[] = { 0.f, -SpawnSpacingSide, SpawnSpacingSide };
		static const float Rows[] = { 0.f, SpawnSpacingRow, 2.f*SpawnSpacingRow };
		const int32 Slot = Index % 9;
		return FVector(Rows[Slot / 3], Sides[Slot % 3], 0.f);
	}
}

AVoxGameMode::AVoxGameMode()
{
	GameSessionClass = AVoxGameSession::StaticClass();
	DefaultPawnClass = AVoxCharacter::StaticClass();
	PlayerControllerClass = AVoxPlayerController::StaticClass();
	PlayerStateClass = AVoxPlayerState::StaticClass();
	GameStateClass = AVoxGameState::StaticClass();
	// La serata guarda il timer e le attese qualche volta al secondo.
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickInterval = 0.25f;
	Evening.Log = [](const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("serata: %s"), *Text);
	};
}

void AVoxGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);
	// Una partita nuova è una serata nuova: le take di prima non tornano a chi entra. Va fatto qui e non in StartPlay:
	// caricando la mappa il giocatore di questo PC entra (PostLogin) prima che la partita cominci.
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		Mail->NewEvening();
	}
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->NewEvening();
	}
}

void AVoxGameMode::StartPlay()
{
	Super::StartPlay();
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		// Si tengono solo le take delle proprie battute, mentre si doppia (compito 015).
		Mail->Policy = [this](const APlayerState* Player, const FString& Clip)
		{
			return Evening.TakeRefusal(UVoxTakeMail::PlayerKey(Player), Clip);
		};
		Mail->PolicyOwner = this;
		ArrivedHandle = Mail->OnArrived.AddUObject(this, &AVoxGameMode::OnTakeArrived);
	}
	PushEvening();
}

void AVoxGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		Mail->OnArrived.Remove(ArrivedHandle);
		if (Mail->PolicyOwner.Get() == this)
		{
			Mail->Policy = nullptr;
			Mail->PolicyOwner = nullptr;
		}
	}
	Super::EndPlay(EndPlayReason);
}

void AVoxGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Evening.Update(ServerNow());
	PushEvening();
}

double AVoxGameMode::ServerNow() const
{
	return GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0;
}

bool AVoxGameMode::IsDubbingRoom(FName RoomId) const
{
	static const FName Dubbing(TEXT("dubbing"));
	for (TActorIterator<AVoxRoom> It(GetWorld()); It; ++It)
	{
		if (It->RoomId == RoomId && It->Kind == Dubbing)
		{
			return true;
		}
	}
	return false;
}

void AVoxGameMode::PushEvening()
{
	if (AVoxGameState* State = GetGameState<AVoxGameState>())
	{
		State->SetEvening(Evening.View());
	}
	// La scena scelta si prepara subito per chi non ce l'ha (compito 016).
	const FVoxEveningScene& Scene = Evening.View().Scene;
	if (Scene.Print != SharedPrint)
	{
		SharedPrint = Scene.Print;
		const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(this);
		const FVoxDubPack* Pack = Packs && Scene.IsSet() ? Packs->FindPack(Scene.Key) : nullptr;
		if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
		{
			Scenes->HostScene(Pack);
		}
	}
	// Le take del rullo vanno a tutti i PC (compito 021).
	if (Evening.View().ReelPrint != SharedReel)
	{
		SharedReel = Evening.View().ReelPrint;
		TArray<FString> ReelHashes;
		for (const FVoxEveningPair& Line : Evening.View().Reel)
		{
			if (!Line.B.IsEmpty())
			{
				ReelHashes.AddUnique(Line.B);
			}
		}
		if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
		{
			Scenes->HostReel(SharedReel, ReelHashes);
		}
	}
}

void AVoxGameMode::OnTakeArrived(APlayerState* Player, const FVoxTakeArrived& Take)
{
	Evening.TakeArrived(UVoxTakeMail::PlayerKey(Player), Take.Clip, Take.Hash, ServerNow());
	PushEvening();
}

void AVoxGameMode::HandleEvening(AVoxPlayerController* From, EVoxEveningAsk Ask, const FString& A, const FString& B, int32 N)
{
	const FString By = From ? UVoxTakeMail::PlayerKey(From->PlayerState) : FString();
	const double Now = ServerNow();
	FString Error;
	switch (Ask)
	{
	case EVoxEveningAsk::Scena:
	{
		const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(this);
		const FVoxDubPack* Pack = Packs ? Packs->FindPack(A) : nullptr;
		Error = Pack ? Evening.SelectScene(By, FVoxEveningScene::FromPack(*Pack)) : FString::Printf(TEXT("Sull'host non c'è il pack «%s»."), *A);
		break;
	}
	case EVoxEveningAsk::Prendo:
		Error = Evening.Claim(By, A, FString(), false);
		break;
	case EVoxEveningAsk::Lascio:
		Error = Evening.Claim(By, A, FString(), true);
		break;
	case EVoxEveningAsk::Assegna:
		Error = Evening.Claim(By, A, B, B.IsEmpty());
		break;
	case EVoxEveningAsk::Via:
	{
		const int32 Round = Evening.View().Round;
		Error = Evening.Start(By, N, Now);
		if (Error.IsEmpty() && Evening.View().Round != Round)
		{
			// Un giro nuovo: le take di prima non contano più, né sull'host né nello stato dei giocatori. La serata resta
			// la stessa: chi è dentro ha già la sua via.
			if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
			{
				Mail->ForgetTakes();
			}
			if (GameState)
			{
				for (APlayerState* Player : GameState->PlayerArray)
				{
					if (AVoxPlayerState* VoxPlayer = Cast<AVoxPlayerState>(Player))
					{
						VoxPlayer->SetTakes({});
					}
				}
			}
		}
		break;
	}
	case EVoxEveningAsk::Finito:
		Error = Evening.Done(By, true, Now);
		break;
	case EVoxEveningAsk::NonFinito:
		Error = Evening.Done(By, false, Now);
		break;
	case EVoxEveningAsk::Chiudi:
		Error = Evening.EndDubbing(By, Now);
		break;
	case EVoxEveningAsk::InAttesa:
		Error = Evening.BackToWaiting(By);
		break;
	case EVoxEveningAsk::HoLaScena:
		Evening.SetHasScene(By, A, N);
		break;
	case EVoxEveningAsk::PrendiRullo:
	case EVoxEveningAsk::Proietta:
	{
		const bool bMount = Ask == EVoxEveningAsk::Proietta;
		const AVoxProjector* Unit = AVoxProjector::Find(GetWorld());
		if (!From || !From->IsLocalController() || !Unit || !Unit->CanUse(*From, bMount))
		{
			Error = TEXT("L'host prende e monta il rullo in cabina, con le mani libere.");
		}
		else if (!A.IsEmpty() && A != Evening.View().ReelPrint)
		{
			Error = TEXT("Il rullo di quel giro non c'è più.");
		}
		else
		{
			Error = bMount ? Evening.MountReel(By, Now) : Evening.PickUpReel(By);
		}
		break;
	}
	case EVoxEveningAsk::Rivedi:
		Error = Evening.ReplayShow(By);
		break;
	case EVoxEveningAsk::Ferma:
		Error = Evening.StopShow(By);
		break;
	case EVoxEveningAsk::HoIlRullo:
		Evening.SetReelLoad(By, A, N);
		break;
	case EVoxEveningAsk::Stanza:
		Error = A.IsEmpty() || IsDubbingRoom(FName(*A)) ? Evening.TakeRoom(By, A) : FString::Printf(TEXT("«%s» non è una stanza di doppiaggio"), *A);
		break;
	case EVoxEveningAsk::Nome:
		Evening.Rename(By, A);
		break;
	}
	if (!Error.IsEmpty())
	{
		UE_LOG(LogVoxShow, Display, TEXT("serata: no a %s: %s"), *Evening.View().NameOf(By), *Error);
		if (From)
		{
			From->ClientEveningNotice(Error);
		}
	}
	PushEvening();
}

void AVoxGameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	if (NewPlayer)
	{
		// La via dei file di questo giocatore (compito 012), e le sue take se era già passato di qui.
		// La via porta la serata: chi manda una take la lega a questa, e non la manda a un'altra.
		UVoxTakeMail* Mail = UVoxTakeMail::Get(this);
		if (AVoxFileLink* Link = GetWorld()->SpawnActorDeferred<AVoxFileLink>(AVoxFileLink::StaticClass(), FTransform::Identity, NewPlayer))
		{
			Link->SetEvening(Mail ? Mail->GetEveningId() : FString());
			Link->FinishSpawning(FTransform::Identity);
		}
		if (Mail)
		{
			Mail->RestoreTakes(NewPlayer->PlayerState);
		}
		if (const APlayerState* Player = NewPlayer->PlayerState)
		{
			// In LAN GetPlayerName può contenere l'identificativo del PC. L'ospite
			// invia la propria scelta appena entra in gioco, con ServerEvening.
			const bool bLocal = NewPlayer->IsLocalController();
			const auto* Session = bLocal ? UVoxSessionSubsystem::Get(this) : nullptr;
			Evening.Join(UVoxTakeMail::PlayerKey(Player), Session ? Session->GetPublicName() : FString(), bLocal, ServerNow());
			PushEvening();
		}
	}
	if (GetNetMode() != NM_Standalone)
	{
		UE_LOG(LogVoxShow, Display, TEXT("rete: entrato un giocatore, %d su %d"), GetNumPlayers(),
			GameSession ? GameSession->MaxPlayers : 0);
	}
}

void AVoxGameMode::Logout(AController* Exiting)
{
	Super::Logout(Exiting);
	if (Exiting && Exiting->PlayerState)
	{
		Evening.Leave(UVoxTakeMail::PlayerKey(Exiting->PlayerState), ServerNow());
		PushEvening();
	}
	for (TActorIterator<AVoxFileLink> It(GetWorld()); It; ++It)
	{
		if (It->GetOwner() == Exiting)
		{
			It->Destroy();
		}
	}
	if (GetNetMode() != NM_Standalone && Cast<APlayerController>(Exiting))
	{
		// Logout arriva prima che il giocatore sia tolto dal conto.
		UE_LOG(LogVoxShow, Display, TEXT("rete: uscito un giocatore, ne restano %d"), FMath::Max(0, GetNumPlayers() - 1));
	}
}

APawn* AVoxGameMode::SpawnDefaultPawnFor_Implementation(AController* NewPlayer, AActor* StartSpot)
{
	FTransform Transform = StartSpot ? StartSpot->GetActorTransform() : FTransform::Identity;
	Transform.AddToTranslation(Transform.GetRotation().RotateVector(SpawnOffset(SpawnCount++)));
	Transform.SetScale3D(FVector::OneVector);
	return SpawnDefaultPawnAtTransform(NewPlayer, Transform);
}
