#pragma once

#include "CoreMinimal.h"

/**
 * I token dell'interfaccia (Data/ui-token.json, di Astra): colori per ruolo, misure del testo, spazi e raggi in pixel
 * dell'interfaccia, durate. Il pacchetto del gioco non porta la cartella Data: il gioco ne ha una copia (Defaults) e,
 * se il file c'è (nel progetto), vale il file. Il test VoxShow.Computer.Token controlla che la copia sia uguale al file.
 */
struct VOXSHOW_API FVoxUiTokens
{
	FLinearColor Background;
	FLinearColor Surface;
	FLinearColor Raised;
	FLinearColor Outline;
	FLinearColor Text;
	FLinearColor TextSecondary;
	FLinearColor Action;
	FLinearColor OnAction;
	FLinearColor Focus;
	FLinearColor Recording;
	FLinearColor Ready;
	FLinearColor Paper;
	FLinearColor Ink;

	/** Il carattere delle battute (Courier Prime): il gioco non lo ha ancora, si usa quello di base. */
	FString ScriptFont;

	/** Misure del testo in pixel. */
	float Label = 14.f;
	float Caption = 16.f;
	float Body = 18.f;
	float Dialogue = 22.f;
	float Title = 28.f;
	float Display = 40.f;

	/** Spazi in pixel. */
	float Xs = 4.f;
	float Sm = 8.f;
	float Md = 12.f;
	float Lg = 16.f;
	float Xl = 24.f;
	float Xxl = 32.f;
	float Section = 48.f;
	float Page = 64.f;

	/** Raggi in pixel. */
	float RadiusTag = 2.f;
	float RadiusControl = 6.f;
	float RadiusPanel = 12.f;

	int32 PressMs = 90;
	int32 TransitionMs = 180;
	int32 PageTurnMs = 420;

	/** La copia nel gioco. */
	static FVoxUiTokens Defaults();

	/** Legge il JSON di Data/ui-token.json. Vuoto se va bene, altrimenti cosa manca o non si legge. */
	static FString Parse(const FString& Json, FVoxUiTokens& Out);

	static FString FilePath();

	/** Quelli del file se c'è e si legge, altrimenti la copia. Si leggono una volta. */
	static const FVoxUiTokens& Get();

	/** Tutti i valori in una riga, per confrontare due serie di token. */
	FString Describe() const;

	/** Le misure in pixel diventano punti di Slate (96 punti per pollice contro 72). */
	static float FontPoints(float Pixels) { return Pixels * 0.75f; }
};
