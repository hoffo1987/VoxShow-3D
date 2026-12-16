#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Game/VoxEvening.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VoxEveningClient.generated.h"

class AVoxGameState;
class AVoxPlayerController;
struct FVoxDubPack;

/**
 * La serata dal PC di ogni giocatore (compito 015), host compreso: legge lo stato (AVoxGameState) e manda le richieste
 * (AVoxPlayerController::ServerEvening). Da sola:
 * - dice all'host se su questo PC c'è la scena scelta (stessa impronta, FVoxEveningScene::Print);
 * - «ho finito» parte solo quando tutte le take sono arrivate all'host (UVoxTakeMail::IsSending);
 * - a doppiaggio chiuso (montaggio) lo dice da sola, appena le take in viaggio sono arrivate;
 * - con il rullo dice a che punto è su questo PC (UVoxCinema, compito 021).
 * Comandi di console: Vox.Serata, Vox.Scena, Vox.Prendo, Vox.Lascio, Vox.Assegna, Vox.Via, Vox.Finito, Vox.Chiudi,
 * Vox.InAttesa, Vox.Proietta, Vox.Rivedi, Vox.Ferma. L'interfaccia del computer della stanza userà le stesse funzioni.
 */
UCLASS()
class VOXSHOW_API UVoxEveningClient : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVoxEveningClient* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Lo stato della serata, se c'è una partita. */
	const FVoxEveningView* GetView() const;

	/** La chiave di questo giocatore (UVoxTakeMail::PlayerKey); vuota se non è ancora nella partita. */
	FString GetMyKey() const;

	/** Le battute di questo giocatore in questo giro, nell'ordine della scena. */
	TArray<FString> GetMyLines() const;

	/**
	 * Il pack di questo PC con la scena scelta dall'host, così com'è sull'host; nullo se non c'è (ancora). Sull'host è
	 * quello scelto; su un ospite quello uguale file per file, o quello messo insieme dall'host (UVoxSceneMail::Want).
	 */
	const FVoxDubPack* FindScenePack() const;

	/** Manda una richiesta all'host. Falso se non c'è una partita. */
	bool Ask(EVoxEveningAsk What, const FString& A = FString(), const FString& B = FString(), int32 N = 0);

	/** «Ho finito»: parte appena le take di questo PC per questa serata sono tutte all'host (FVoxDoneIntent). */
	void RequestDone();

	/** «Non ho finito»: l'host riapre il doppiaggio, e un «ho finito» ancora in attesa non parte più. */
	void RequestNotDone();

	/** L'ultima fase che questo PC ha scritto nel registro («serata: qui: …»). */
	EVoxEveningPhase GetReportedPhase() const { return LastPhase; }

private:
	bool Tick(float DeltaTime);
	AVoxPlayerController* GetController() const;
	FString LocalPrint(const FString& Print) const;
	void Report(const FVoxEveningView& View);

	FTSTicker::FDelegateHandle Ticker;
	/** «Ho finito», per una serata e un giro. */
	FVoxDoneIntent Done;
	double LastHaveSent = 0.0;
	double LastReelSent = 0.0;
	FString LastSceneLine;
	int32 LastRev = -1;
	EVoxEveningPhase LastPhase = EVoxEveningPhase::Attesa;
	int32 LastRound = -1;
	/** Impronta → chiave del pack, per i pack di questo PC. */
	TMap<FString, FString> Prints;
	int32 PrintsFor = -1;
	/** L'host non può mandare la scena e si usa quella di qui così com'è: scritto una volta nel registro. */
	mutable FString WarnedFallback;
	FDelegateHandle PacksChanged;
};
