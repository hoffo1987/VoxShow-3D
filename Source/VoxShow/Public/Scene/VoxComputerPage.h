#pragma once

#include "CoreMinimal.h"
#include "Game/VoxEvening.h"

/**
 * Che cosa mostra lo schermo del computer della stanza (compito 026) e quali pulsanti offre, senza mondo e senza Slate:
 * la pagina si fa dalla serata vista da questo PC (VoxComputer::MakePage), lo schermo (SVoxComputerScreen) la disegna
 * e AVoxComputer fa quello che dice il pulsante premuto. I test (VoxShow.Computer.Pagina) guardano la pagina.
 */

/** Che cosa fa un pulsante. */
enum class EVoxComputerDo : uint8
{
	/** Una richiesta alla serata: Ask con A, B e N. */
	Ask,
	/** Solo l'host: apre (o chiude) la riga di un personaggio con i giocatori a cui darlo (A). */
	Select,
	/** Prima del via: i minuti del timer (N, zero senza timer). */
	Timer,
	/** Come in sala 2D: assegna le voci libere, partendo dalle principali. */
	Distribute,
	/** Come in sala 2D: prendo le voci libere, lascio le mie, azzero il cast da host. */
	TakeAll,
	LeaveAll,
	ClearCast,
	/** Mostra le scene con almeno una voce per ogni presente. */
	FitRoom,
};

/** Come si colora uno stato: normale, pronto (verde) o manca qualcosa (corallo). */
enum class EVoxComputerTone : uint8
{
	Normal,
	Ready,
	Missing,
};

struct VOXSHOW_API FVoxComputerButton
{
	/** Unico nella pagina, sempre uguale per la stessa cosa: «scena:<chiave>», «prendo:<personaggio>», «via»... */
	FString Id;
	FString Label;
	EVoxComputerDo Do = EVoxComputerDo::Ask;
	EVoxEveningAsk Ask = EVoxEveningAsk::Scena;
	FString A;
	FString B;
	int32 N = 0;
	/** Il pulsante ambra: al massimo uno per pagina. */
	bool bPrimary = false;
	/** Scelto (la scena scelta, i minuti scelti, chi ha il personaggio): si vede acceso. */
	bool bOn = false;
	bool bEnabled = true;
};

/** Una riga di un elenco: il nome e sotto i dettagli; a destra lo stato e i pulsanti. */
struct VOXSHOW_API FVoxComputerRow
{
	FString Name;
	FString Detail;
	FString State;
	EVoxComputerTone Tone = EVoxComputerTone::Normal;
	/** Accesa: la scena scelta, il personaggio aperto, il proprio. */
	bool bOn = false;
	/** Se tutta la riga è un pulsante (Id vuoto: no). */
	FVoxComputerButton Click;
	TArray<FVoxComputerButton> Buttons;
	/** Sotto la riga aperta: i giocatori a cui darlo. */
	TArray<FVoxComputerButton> Choices;
	/** La spia accanto al nome in preparazione della proiezione. */
	bool bPilot = false;
};

struct VOXSHOW_API FVoxComputerList
{
	FString Title;
	/** Promemoria delle proprie voci, sempre visibile sopra l'elenco del cast. */
	FString Summary;
	/** Cosa si legge se l'elenco è vuoto. */
	FString Empty;
	TArray<FVoxComputerButton> Tools;
	TArray<FVoxComputerRow> Rows;
};

/** Un giocatore nella fila in alto: il nome e a che punto è. */
struct VOXSHOW_API FVoxComputerChip
{
	FString Name;
	FString State;
	EVoxComputerTone Tone = EVoxComputerTone::Normal;
	bool bHost = false;
	bool bMe = false;
};

struct VOXSHOW_API FVoxComputerPage
{
	/** Dove si è: «Stanza 2». */
	FString Heading;
	FString SceneTitle;
	FString SceneKey;
	bool bInUse = false;
	/** La fase della serata: «In attesa», «Doppiaggio»... */
	FString Phase;
	EVoxComputerTone PhaseTone = EVoxComputerTone::Normal;
	/** Fine del timer in secondi del server, zero senza timer: lo schermo conta da solo i secondi che restano. */
	double TimerEnd = 0.0;
	/** La riga che dice cosa fare adesso. */
	FString Lead;
	TArray<FVoxComputerChip> Players;
	FVoxComputerList Left;
	FVoxComputerList Right;
	/** In fondo a sinistra: la scelta del timer, prima del via. */
	FString OptionsTitle;
	TArray<FVoxComputerButton> Options;
	/** In fondo: perché non si può ancora fare il passo dopo, o uno stato. */
	FString Note;
	EVoxComputerTone NoteTone = EVoxComputerTone::Normal;
	/** In fondo a destra: le azioni, l'ambra per ultima. */
	TArray<FVoxComputerButton> Actions;
	/** Chi guarda può usarlo: è la sua stanza, o è libera. */
	bool bUsable = false;

	const FVoxComputerButton* FindButton(const FString& Id) const;
	/** Tutti i pulsanti della pagina, nell'ordine in cui si vedono. */
	TArray<const FVoxComputerButton*> AllButtons() const;
	int32 CountPrimary() const;
	/** Tutta la pagina in testo, tranne i secondi del timer: se non cambia, lo schermo non si rifà. */
	FString Describe() const;
};

/** La serata vista da questo PC e le scelte fatte sullo schermo. */
struct VOXSHOW_API FVoxComputerInput
{
	struct FPack
	{
		FString Key;
		FString Title;
		int32 Lines = 0;
		int32 Characters = 0;
		int32 Voices = 0;
	};

	/** Nullo se non c'è una serata. */
	const FVoxEveningView* View = nullptr;
	/** La chiave di chi guarda (UVoxEveningClient::GetMyKey). */
	FString Me;
	/** La stanza del computer (AVoxRoom::RoomId). */
	FString Room;
	/** I pack di questo PC: li sceglie solo l'host. */
	TArray<FPack> Packs;
	/** La chiave, su questo PC, del pack della scena scelta (UVoxEveningClient::FindScenePack). */
	FString ScenePackKey;
	/** Il personaggio aperto dall'host e i minuti del timer scelti. */
	FString Selected;
	int32 Minutes = 0;
	bool bInUse = false;
	bool bFitRoom = false;
	/** Se non vuoto spiega perché «Ho finito» deve aspettare. */
	FString WaitForTake;
	bool bFilmEnded = false;
};

namespace VoxComputer
{
	/** I minuti che si possono scegliere per il timer (zero: senza timer). */
	inline constexpr int32 TimerChoices[] = { 0, 5, 10, 15, 20, 30 };

	/** «stanza_2» → «Stanza 2». */
	VOXSHOW_API FString RoomName(const FString& RoomId);

	VOXSHOW_API FVoxComputerPage MakePage(const FVoxComputerInput& In);
	/** Nuove assegnazioni (personaggio, giocatore) per il pulsante «Distribuisci» dell'host. */
	VOXSHOW_API TArray<FVoxEveningPair> Distribute(const FVoxEveningView& View);
	/** I soli personaggi toccati da un comando collettivo, calcolati prima delle richieste. */
	VOXSHOW_API TArray<FString> CastTargets(const FVoxEveningView& View, const FString& Me, EVoxComputerDo Action);
}
