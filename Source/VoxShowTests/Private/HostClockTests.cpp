#include "Misc/AutomationTest.h"
#include "Net/VoxHostClock.h"

// L'orologio dell'host su ogni PC (compito 021), come onPong di VoxShow 2D (net.js): il ping più veloce degli ultimi 30
// dice di quanto è avanti l'host; le correzioni piccole vanno piano, i salti grandi subito.

namespace VoxHostClockTests
{
	/** Un ping: parte a Sent, arriva all'host dopo Out, torna dopo Back. L'host è avanti di Ahead. */
	bool Ping(FVoxClockSync& Sync, double Sent, double Out, double Back, double Ahead)
	{
		return Sync.OnPong(Sent, Sent + Out + Ahead, Sent + Out + Back);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxHostClockTest, "VoxShow.Rete.Orologio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxHostClockTest::RunTest(const FString& Parameters)
{
	using namespace VoxHostClockTests;
	constexpr double Tol = 1e-9;
	FVoxClockSync Sync;
	TestFalse(TEXT("senza ping non si sa"), Sync.IsSynced());

	// Ping sbagliati: tornati prima di partire, o dopo dieci secondi.
	TestFalse(TEXT("tornato prima di partire"), Sync.OnPong(10.0, 12.0, 9.9));
	TestFalse(TEXT("troppo lento"), Sync.OnPong(10.0, 12.0, 25.0));
	TestFalse(TEXT("ancora niente"), Sync.IsSynced());

	// Il primo ping, pulito (20 ms all'andata e al ritorno): l'orologio dell'host si sa subito.
	const double Ahead = 2.345;
	TestTrue(TEXT("primo ping"), Ping(Sync, 100.0, 0.02, 0.02, Ahead));
	TestTrue(TEXT("si sa"), Sync.IsSynced());
	TestEqual(TEXT("l'host è avanti di 2,345 s"), Sync.GetOffset(), Ahead, Tol);
	TestEqual(TEXT("ping di 40 ms"), Sync.GetRtt(), 0.04, Tol);
	TestEqual(TEXT("da host a qui"), Sync.ToLocal(102.345), 100.0, Tol);
	TestEqual(TEXT("da qui a host"), Sync.ToHost(100.0), 102.345, Tol);

	// Ping lenti e storti (200 ms all'andata, 10 al ritorno) sbaglierebbero di 95 ms: conta il ping pulito.
	for (int32 Index = 1; Index <= 10; ++Index)
	{
		Ping(Sync, 100.0 + Index, 0.2, 0.01, Ahead);
	}
	TestEqual(TEXT("i ping storti non spostano"), Sync.GetOffset(), Ahead, Tol);
	TestEqual(TEXT("il ping è la media degli ultimi cinque"), Sync.GetRtt(), 0.21, Tol);
	TestEqual(TEXT("il più veloce resta"), Sync.GetBestRtt(), 0.04, Tol);
	TestEqual(TEXT("undici ping"), Sync.Num(), 11);

	// Dopo 30 ping il pulito esce dalla finestra: restano gli storti, e l'orologio va verso di loro 15 ms alla volta.
	for (int32 Index = 11; Index <= 29; ++Index)
	{
		Ping(Sync, 100.0 + Index, 0.2, 0.01, Ahead);
	}
	TestEqual(TEXT("trenta ping"), Sync.Num(), FVoxClockSync::MaxSamples);
	TestEqual(TEXT("il pulito è ancora dentro"), Sync.GetOffset(), Ahead, Tol);
	Ping(Sync, 130.0, 0.2, 0.01, Ahead);
	TestEqual(TEXT("la finestra resta di trenta"), Sync.Num(), FVoxClockSync::MaxSamples);
	TestEqual(TEXT("un passo di 15 ms"), Sync.GetOffset(), Ahead + 0.015, Tol);

	// L'host si corregge di 50 ms (ping un poco più veloci, che contano di più): l'orologio va piano, 15 ms a ping.
	FVoxClockSync Steps;
	Ping(Steps, 0.0, 0.02, 0.02, Ahead);
	Ping(Steps, 1.0, 0.019, 0.019, Ahead + 0.05);
	TestEqual(TEXT("primo passo"), Steps.GetOffset(), Ahead + 0.015, Tol);
	Ping(Steps, 2.0, 0.018, 0.018, Ahead + 0.05);
	TestEqual(TEXT("secondo passo"), Steps.GetOffset(), Ahead + 0.03, Tol);
	Ping(Steps, 3.0, 0.017, 0.017, Ahead + 0.05);
	Ping(Steps, 4.0, 0.016, 0.016, Ahead + 0.05);
	// 2,345 → +15, +15, +15, +5 ms: al quarto ping è arrivato.
	TestEqual(TEXT("l'host si è corretto di 50 ms: al quarto ping ci siamo"), Steps.GetOffset(), Ahead + 0.05, Tol);

	// Un salto oltre mezzo secondo (un host nuovo, l'orologio rimesso): subito.
	Ping(Steps, 5.0, 0.015, 0.015, Ahead + 1.0);
	TestEqual(TEXT("salto grande: subito"), Steps.GetOffset(), Ahead + 1.0, Tol);

	Steps.Reset();
	TestFalse(TEXT("dimenticato"), Steps.IsSynced());
	TestEqual(TEXT("niente scarto"), Steps.GetOffset(), 0.0, Tol);
	return true;
}
