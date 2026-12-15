#pragma once

#include "CoreMinimal.h"
#include "VoxDoorState.generated.h"

/** I tre stati di una porta (brief, «La stanza di doppiaggio», q28). */
UENUM(BlueprintType)
enum class EVoxDoorState : uint8
{
	/** Aperta: si entra e la voce passa, attutita. */
	Open,
	/** Chiusa: si bussa; la voce non passa, il bussare sì. */
	Closed,
	/** Chiusa a chiave: non si può nemmeno bussare. */
	Locked,
};
