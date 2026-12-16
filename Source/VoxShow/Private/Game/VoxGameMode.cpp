#include "Game/VoxGameMode.h"

#include "Game/VoxCharacter.h"
#include "Game/VoxGameSession.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "EngineUtils.h"
#include "GameFramework/GameSession.h"
#include "Net/VoxFileLink.h"
#include "Net/VoxTakeMail.h"
#include "VoxShow.h"

namespace
{
	// I posti intorno alla partenza: tre file di tre nel corridoio (largo 360 cm), così nessuno nasce dentro un altro.
	constexpr float SpawnSpacingSide = 100.f;
	constexpr float SpawnSpacingRow = 120.f;

	FVector SpawnOffset(int32 Index)
	{
		static const float Sides[] = { 0.f, -SpawnSpacingSide, SpawnSpacingSide };
		static const float Rows[] = { 0.f, -SpawnSpacingRow, SpawnSpacingRow };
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
}

void AVoxGameMode::StartPlay()
{
	Super::StartPlay();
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
