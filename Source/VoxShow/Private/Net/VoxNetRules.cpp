#include "Net/VoxNetRules.h"

int32 FVoxNetRules::ParseMaxPlayers(const FString& Value)
{
	const FString Trimmed = Value.TrimStartAndEnd();
	if (Trimmed.IsEmpty() || !Trimmed.IsNumeric() || Trimmed.Contains(TEXT(".")))
	{
		return MaxPlayers;
	}
	return FMath::Clamp(FCString::Atoi(*Trimmed), 1, MaxPlayers);
}

FString FVoxNetRules::FullMessage(int32 Max)
{
	return FString::Printf(TEXT("La serata è piena: ci sono già %d giocatori su %d."), Max, Max);
}

FString FVoxNetRules::NoSteamMessage()
{
	return TEXT("Per ora si gioca solo «Doppia da solo»: per giocare con gli amici apri Steam e riavvia VoxShow.");
}

FString FVoxNetRules::JoinFailedMessage(EOnJoinSessionCompleteResult::Type Result)
{
	switch (Result)
	{
	case EOnJoinSessionCompleteResult::Success:
		return FString();
	case EOnJoinSessionCompleteResult::SessionIsFull:
		return FullMessage(MaxPlayers);
	case EOnJoinSessionCompleteResult::SessionDoesNotExist:
		return TEXT("Questa serata non c'è più: l'host l'ha chiusa.");
	case EOnJoinSessionCompleteResult::CouldNotRetrieveAddress:
		return TEXT("Non si trova la strada per la serata dell'host. Riprova tra poco.");
	case EOnJoinSessionCompleteResult::AlreadyInSession:
		return TEXT("Sei già in questa serata.");
	default:
		// Steam risponde così anche quando la lobby è piena o chiusa: non sa dire di più.
		return TEXT("Non si è potuto entrare nella serata: forse è piena o l'host l'ha chiusa.");
	}
}

FString FVoxNetRules::NetworkFailureMessage(ENetworkFailure::Type Failure, const FString& ServerText)
{
	switch (Failure)
	{
	case ENetworkFailure::FailureReceived:
	case ENetworkFailure::PendingConnectionFailure:
		if (!ServerText.TrimStartAndEnd().IsEmpty())
		{
			return FString::Printf(TEXT("Non sei entrato nella serata. %s"), *ServerText.TrimStartAndEnd());
		}
		return TEXT("Non sei entrato nella serata: l'host non risponde.");
	case ENetworkFailure::ConnectionLost:
	case ENetworkFailure::ConnectionTimeout:
		return TEXT("La serata si è interrotta: l'host è uscito o la linea è caduta.");
	case ENetworkFailure::OutdatedClient:
	case ENetworkFailure::OutdatedServer:
	case ENetworkFailure::NetGuidMismatch:
	case ENetworkFailure::NetChecksumMismatch:
		return TEXT("Tu e l'host avete due versioni diverse di VoxShow: serve la stessa.");
	case ENetworkFailure::NetDriverListenFailure:
	case ENetworkFailure::NetDriverCreateFailure:
	case ENetworkFailure::NetDriverAlreadyExists:
	default:
		return TEXT("Non si è potuto aprire la linea della serata. Chiudi VoxShow e riprova.");
	}
}
