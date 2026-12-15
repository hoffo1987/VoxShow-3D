#include "Game/VoxGameSession.h"

#include "Misc/CommandLine.h"
#include "Net/VoxNetRules.h"
#include "VoxShow.h"

AVoxGameSession::AVoxGameSession()
{
	MaxPlayers = FVoxNetRules::MaxPlayers;
}

void AVoxGameSession::InitOptions(const FString& Options)
{
	Super::InitOptions(Options);
	FString MaxText;
	FParse::Value(FCommandLine::Get(), TEXT("VoxMaxGiocatori="), MaxText);
	MaxPlayers = FVoxNetRules::ParseMaxPlayers(MaxText);
}

FString AVoxGameSession::ApproveLogin(const FString& Options)
{
	if (AtCapacity(false))
	{
		const FString Message = FVoxNetRules::FullMessage(MaxPlayers);
		UE_LOG(LogVoxShow, Display, TEXT("rete: rifiutato un giocatore, %s"), *Message);
		return Message;
	}
	return Super::ApproveLogin(Options);
}
