#pragma once

#include "CoreMinimal.h"

// Ogni riga corrisponde a un corpo, anche quando due pezzi usano le stesse finiture.
constexpr int32 VoxLoungeItemCount = 0
#define VOX_ITEM(...) + 1
#include "VoxLoungeItems.inl"
#undef VOX_ITEM
;
