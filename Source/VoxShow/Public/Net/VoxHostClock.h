#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VoxHostClock.generated.h"

class AVoxFileLink;

/**
 * L'orologio dell'host visto da un altro PC (compito 021), come in VoxShow 2D (net.js, onPong): ogni ping che torna dà
 * uno scarto tra i due orologi, che vale tanto più quanto il ping è stato veloce. Si tiene il ping più veloce dell'ultimo
 * mezzo minuto (mentre qualcuno scarica la linea fa coda, e i ping tornano lenti e sbilanciati; il più veloce di una
 * finestra lunga è quasi sempre uno pulito) e lo scarto scelto si sposta al massimo di 15 ms per ping verso il nuovo
 * migliore: niente salti che spostino di colpo la proiezione, tranne il primo e quelli oltre mezzo secondo.
 * Gli orologi sono FPlatformTime::Seconds dei due PC. Senza motore: lo prova VoxShow.Rete.Orologio.
 */
class VOXSHOW_API FVoxClockSync
{
public:
	static constexpr int32 MaxSamples = 30;
	static constexpr double MaxStep = 0.015;
	static constexpr double JumpOver = 0.5;
	static constexpr double MaxRtt = 10.0;

	/** Un ping tornato: Sent e Received sull'orologio di qui, Host su quello dell'host. Falso se non vale. */
	bool OnPong(double Sent, double Host, double Received);

	bool IsSynced() const { return Samples.Num() > 0; }
	int32 Num() const { return Samples.Num(); }

	/** Orologio dell'host meno orologio di qui. */
	double GetOffset() const { return Offset; }
	/** Il ritardo di andata e ritorno, la media degli ultimi cinque ping. */
	double GetRtt() const { return Rtt; }
	/** Il ping più veloce della finestra: quello da cui viene lo scarto. */
	double GetBestRtt() const;

	double ToLocal(double HostSeconds) const { return HostSeconds - Offset; }
	double ToHost(double LocalSeconds) const { return LocalSeconds + Offset; }

	void Reset();

private:
	struct FSample
	{
		double Rtt = 0.0;
		double Offset = 0.0;
	};
	TArray<FSample> Samples;
	double Offset = 0.0;
	double Rtt = 0.0;
};

/**
 * L'orologio dell'host su questo PC (compito 021). Sull'host (e da soli) è il suo orologio; sugli altri PC si allinea
 * con un ping al secondo sulla via dei file (AVoxFileLink), che non passa dal PlayerController. Il cinema lo usa per
 * partire insieme: l'host dice l'istante sul suo orologio, ogni PC lo porta sul suo.
 */
UCLASS()
class VOXSHOW_API UVoxHostClock : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static UVoxHostClock* Get(const UObject* WorldContext);

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Se l'orologio dell'host si sa (sull'host sempre; altrove dopo il primo ping tornato). */
	bool IsSynced() const;

	/** L'istante dell'host (sul suo orologio) portato sull'orologio di questo PC. */
	double ToLocal(double HostSeconds) const;

	/** Adesso, sull'orologio dell'host. */
	double HostNow() const;

	const FVoxClockSync& GetSync() const { return Sync; }

	// ---------------------------------------------------------------- da AVoxFileLink

	void LinkUp(AVoxFileLink* Link);
	void LinkDown(AVoxFileLink* Link);
	void OnPong(double Sent, double Host);

private:
	bool Tick(float DeltaTime);
	bool IsHostHere() const;

	FTSTicker::FDelegateHandle Ticker;
	TWeakObjectPtr<AVoxFileLink> Link;
	FVoxClockSync Sync;
	double LastPing = 0.0;
	double LastReport = 0.0;
};
