#pragma once

#include "VoxLectern.h"
#include "Scene/VoxScriptPage.h"

class UWidgetComponent;

/** Un solo copione per PC. Si sposta con l'assegnazione della stanza. */
struct FVoxScriptBook
{
	TMap<FName, FVoxLectern> Stands;
	void Update(UWorld* World, float Delta);
	FVector Center() const;
	const FVoxScriptPage& GetPage() const { return Page; }

private:
	FName Studio;
	int32 Round = INDEX_NONE;
	FVoxScriptPage Page;
	TWeakObjectPtr<UWidgetComponent> Front;
	TWeakObjectPtr<UWidgetComponent> Under;
	void Clear();
	void Show(FVoxLectern& Stand, const FVoxScriptPage& NewPage, bool bTurn);
};
