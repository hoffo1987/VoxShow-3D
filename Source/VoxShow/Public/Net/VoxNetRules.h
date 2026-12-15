#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineBaseTypes.h"
#include "Interfaces/OnlineSessionInterface.h"

/**
 * Le regole della serata in rete che non hanno bisogno di un mondo: quanti giocatori entrano e che cosa si dice
 * quando qualcosa va storto. Stanno qui per poterle provare con i test (VoxShow.Rete.*).
 *
 * I messaggi sono in italiano e vanno direttamente sullo schermo del giocatore.
 */
struct VOXSHOW_API FVoxNetRules
{
	/** I giocatori di una serata, host compreso (brief: da 2 a 8). */
	static constexpr int32 MaxPlayers = 8;

	/** Il numero di giocatori scritto a mano (riga di comando, per i test): tenuto tra 1 e 8; vuoto o sbagliato dà 8. */
	static int32 ParseMaxPlayers(const FString& Value);

	/** C'è posto per un altro giocatore? */
	static bool HasRoom(int32 Current, int32 Max) { return Current < Max; }

	/** Quello che legge chi bussa a una serata piena. */
	static FString FullMessage(int32 Max);

	/** Quello che si legge nel menu quando Steam non c'è. */
	static FString NoSteamMessage();

	/** Perché non si è entrati in una serata, dal risultato di JoinSession. Vuoto se è andata bene. */
	static FString JoinFailedMessage(EOnJoinSessionCompleteResult::Type Result);

	/**
	 * Perché la serata si è interrotta, da un errore di rete del motore. ServerText è il testo che arriva dall'host
	 * quando rifiuta qualcuno (per esempio FullMessage): se c'è, si mostra quello.
	 */
	static FString NetworkFailureMessage(ENetworkFailure::Type Failure, const FString& ServerText);
};
