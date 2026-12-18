#pragma once

#include "CoreMinimal.h"
#include "Game/VoxDubDesk.h"

struct FVoxDubPack;

/** I due fogli del leggio, nell'ordine delle battute assegnate al giocatore. */
struct VOXSHOW_API FVoxScriptPage
{
	struct FCue
	{
		FString Name;
		FString Words;
		FString Time;
	};
	FCue Current;
	FCue Next;
	FString Title;
	FString Player;
	FString Clip;
	int32 Number = 0;
	int32 Total = 0;
	EVoxDubTake State = EVoxDubTake::None;

	static FCue Split(const FString& Caption, const TArray<FString>& Characters, double At);
	static FVoxScriptPage Read(const FVoxDubDesk& Desk, const FVoxDubPack& Pack, const FString& PlayerName);
};
