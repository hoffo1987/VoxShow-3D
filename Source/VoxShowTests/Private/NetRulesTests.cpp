#include "Misc/AutomationTest.h"
#include "Net/VoxNetRules.h"

// Le regole della serata in rete (compito 002): quanti entrano e che cosa legge chi resta fuori.

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxNetRulesMaxPlayersTest, "VoxShow.Rete.Regole.Giocatori",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxNetRulesMaxPlayersTest::RunTest(const FString& Parameters)
{
	TestEqual(TEXT("una serata è di 8 giocatori"), FVoxNetRules::MaxPlayers, 8);
	TestEqual(TEXT("vuoto dà 8"), FVoxNetRules::ParseMaxPlayers(TEXT("")), 8);
	TestEqual(TEXT("2 dà 2"), FVoxNetRules::ParseMaxPlayers(TEXT("2")), 2);
	TestEqual(TEXT("gli spazi non contano"), FVoxNetRules::ParseMaxPlayers(TEXT(" 3 ")), 3);
	TestEqual(TEXT("più di 8 resta 8"), FVoxNetRules::ParseMaxPlayers(TEXT("20")), 8);
	TestEqual(TEXT("0 diventa 1"), FVoxNetRules::ParseMaxPlayers(TEXT("0")), 1);
	TestEqual(TEXT("un numero negativo diventa 1"), FVoxNetRules::ParseMaxPlayers(TEXT("-4")), 1);
	TestEqual(TEXT("un testo dà 8"), FVoxNetRules::ParseMaxPlayers(TEXT("otto")), 8);
	TestEqual(TEXT("un decimale dà 8"), FVoxNetRules::ParseMaxPlayers(TEXT("2.5")), 8);

	TestTrue(TEXT("con 7 su 8 c'è posto"), FVoxNetRules::HasRoom(7, 8));
	TestFalse(TEXT("con 8 su 8 non c'è posto: il nono resta fuori"), FVoxNetRules::HasRoom(8, 8));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxNetRulesMessagesTest, "VoxShow.Rete.Regole.Messaggi",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxNetRulesMessagesTest::RunTest(const FString& Parameters)
{
	const FString Full = FVoxNetRules::FullMessage(8);
	TestEqual(TEXT("chi trova la serata piena sa perché"), Full,
		FString(TEXT("La serata è piena: ci sono già 8 giocatori su 8.")));

	// Il testo dell'host arriva com'è a chi è stato rifiutato.
	const FString Refused = FVoxNetRules::NetworkFailureMessage(ENetworkFailure::PendingConnectionFailure, Full);
	TestTrue(TEXT("il rifiutato legge il messaggio dell'host"), Refused.Contains(Full));
	TestTrue(TEXT("senza testo dell'host si dice comunque qualcosa"),
		!FVoxNetRules::NetworkFailureMessage(ENetworkFailure::FailureReceived, TEXT("  ")).IsEmpty());

	TestTrue(TEXT("Steam assente: si dice di aprirlo"), FVoxNetRules::NoSteamMessage().Contains(TEXT("apri Steam")));
	TestTrue(TEXT("Steam assente: si nomina «Doppia da solo»"),
		FVoxNetRules::NoSteamMessage().Contains(TEXT("Doppia da solo")));

	TestTrue(TEXT("entrare bene non dà messaggi"),
		FVoxNetRules::JoinFailedMessage(EOnJoinSessionCompleteResult::Success).IsEmpty());
	TestEqual(TEXT("serata piena da Steam"), FVoxNetRules::JoinFailedMessage(EOnJoinSessionCompleteResult::SessionIsFull),
		Full);

	const EOnJoinSessionCompleteResult::Type Failures[] = {
		EOnJoinSessionCompleteResult::SessionDoesNotExist, EOnJoinSessionCompleteResult::CouldNotRetrieveAddress,
		EOnJoinSessionCompleteResult::AlreadyInSession, EOnJoinSessionCompleteResult::UnknownError };
	for (const EOnJoinSessionCompleteResult::Type Failure : Failures)
	{
		TestFalse(FString::Printf(TEXT("un messaggio per %s"), LexToString(Failure)),
			FVoxNetRules::JoinFailedMessage(Failure).IsEmpty());
	}

	const ENetworkFailure::Type NetFailures[] = {
		ENetworkFailure::NetDriverAlreadyExists, ENetworkFailure::NetDriverCreateFailure,
		ENetworkFailure::NetDriverListenFailure, ENetworkFailure::ConnectionLost, ENetworkFailure::ConnectionTimeout,
		ENetworkFailure::FailureReceived, ENetworkFailure::OutdatedClient, ENetworkFailure::OutdatedServer,
		ENetworkFailure::PendingConnectionFailure, ENetworkFailure::NetGuidMismatch,
		ENetworkFailure::NetChecksumMismatch };
	for (const ENetworkFailure::Type Failure : NetFailures)
	{
		TestFalse(FString::Printf(TEXT("un messaggio per %s"), ENetworkFailure::ToString(Failure)),
			FVoxNetRules::NetworkFailureMessage(Failure, FString()).IsEmpty());
	}
	TestTrue(TEXT("la linea caduta parla dell'host"),
		FVoxNetRules::NetworkFailureMessage(ENetworkFailure::ConnectionLost, FString()).Contains(TEXT("host")));
	return true;
}
