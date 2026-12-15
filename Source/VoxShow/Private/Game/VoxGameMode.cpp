#include "Game/VoxGameMode.h"

#include "Game/VoxCharacter.h"
#include "Game/VoxGameSession.h"
#include "Game/VoxPlayerController.h"
#include "Game/VoxPlayerState.h"
#include "GameFramework/GameSession.h"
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

void AVoxGameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	if (GetNetMode() != NM_Standalone)
	{
		UE_LOG(LogVoxShow, Display, TEXT("rete: entrato un giocatore, %d su %d"), GetNumPlayers(),
			GameSession ? GameSession->MaxPlayers : 0);
	}
}

void AVoxGameMode::Logout(AController* Exiting)
{
	Super::Logout(Exiting);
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
