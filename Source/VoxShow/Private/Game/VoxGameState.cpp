#include "Game/VoxGameState.h"

#include "Engine/World.h"
#include "Net/UnrealNetwork.h"

void AVoxGameState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AVoxGameState, Evening);
}

AVoxGameState* AVoxGameState::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	return World ? World->GetGameState<AVoxGameState>() : nullptr;
}

void AVoxGameState::SetEvening(const FVoxEveningView& InEvening)
{
	if (!HasAuthority() || InEvening.Rev == Evening.Rev)
	{
		return;
	}
	Evening = InEvening;
	ForceNetUpdate();
	OnEveningChanged.Broadcast();
}

void AVoxGameState::OnRep_Evening()
{
	OnEveningChanged.Broadcast();
}
