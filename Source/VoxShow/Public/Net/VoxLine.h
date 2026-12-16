#pragma once

#include "CoreMinimal.h"
#include "Net/VoxPieces.h"

class UNetConnection;

/**
 * La linea dei file verso un altro PC (take all'host, compito 012; scena agli ospiti, compito 016): quanto può partire
 * adesso. Due limiti insieme:
 *  - la connessione del motore: al massimo Share della sua velocità (CurrentNetSpeed), e mai tanto da saturarla, perché
 *    con la linea satura il motore butta la voce e le RPC non affidabili;
 *  - la linea vera tra i due PC: la velocità che le conferme permettono (FVoxLineRate).
 * Una per connessione: sull'host una per ogni ospite.
 */
struct VOXSHOW_API FVoxLine
{
	/** Quanto della connessione del motore va ai file. Il resto resta alla voce e alla serata. */
	static constexpr double Share = 0.5;
	/** I pezzi più grandi di così si spezzano in troppi pacchetti affidabili. */
	static constexpr int32 PieceMax = 16 * 1024;
	/**
	 * Un pezzo non passa più di tanto tempo sulla linea, alla velocità di adesso: il suo ritardo deve dire quanta coda
	 * c'è, non quanto è grande (su un ADSL un pezzo da 16 KB ci mette 160 ms da solo).
	 */
	static constexpr double PieceSeconds = 0.025;
	/** Più piccoli di così non partono (le intestazioni peserebbero troppo), a meno che sia la coda del file. */
	static constexpr int32 PieceFloor = 512;
	/** Il secchio dei byte non si riempie oltre questo: dopo una pausa non parte una raffica. */
	static constexpr double BudgetSeconds = 0.1;
	/** I byte in viaggio di un invio: mai meno, mai più (oltre, i pacchetti affidabili di un canale non bastano). */
	static constexpr int64 WindowMin = 64 * 1024;
	static constexpr int64 WindowMax = 256 * 1024;

	FVoxLineRate Rate;

	/** Il pezzo per una velocità: PieceSeconds di linea, tra 1 KB e PieceMax. */
	static int32 PieceFor(double Speed)
	{
		return FMath::Clamp(static_cast<int32>(Speed * PieceSeconds), 2 * PieceFloor, PieceMax);
	}

	/** Il secchio pieno: BudgetSeconds di linea, ma almeno un pezzo. */
	static double BudgetFor(double Speed)
	{
		return FMath::Max(Speed * BudgetSeconds, static_cast<double>(PieceFor(Speed)));
	}

	/** A ogni giro, prima dei pezzi: il tetto dalla connessione e i byte che si possono mandare da qui. */
	void Refill(const UNetConnection& Connection, double Now);

	/** Il pezzo più grande che può partire adesso, per un file che ha ancora Remaining byte da mandare; 0: niente. */
	int32 Room(const UNetConnection& Connection, int64 Remaining);

	void Spend(int32 Bytes) { Budget -= Bytes; }

	/** I byte in viaggio per un invio: quanti ne passano, alla velocità di adesso, in due ritardi pieni. */
	int64 Window() const;

	/** La connessione è nuova (o tornata): il secchio riparte vuoto, la velocità resta quella imparata. */
	void Restart() { Budget = 0.0; LastPump = 0.0; }

private:
	double Budget = 0.0;
	double LastPump = 0.0;
};
