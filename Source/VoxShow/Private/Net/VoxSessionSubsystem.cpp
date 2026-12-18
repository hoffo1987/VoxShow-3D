#include "Net/VoxSessionSubsystem.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/NetDriver.h"
#include "Engine/World.h"
#include "Game/VoxEvening.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "GameMapsSettings.h"
#include "HAL/IConsoleManager.h"
#include "Interfaces/OnlineExternalUIInterface.h"
#include "Interfaces/OnlineIdentityInterface.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/PackageName.h"
#include "Net/VoxNetRules.h"
#include "OnlineSubsystem.h"
#include "OnlineSubsystemNames.h"
#include "UObject/UObjectGlobals.h"
#include "VoxShow.h"

// Tutti i messaggi di rete nel registro cominciano con «rete:». Tools/rete.ps1 li legge per dire com'è andata.

namespace
{
	// Un valore della serata scritto nella lobby: serve solo a riconoscere le serate di VoxShow in rete locale.
	const FName VoxSessionKey(TEXT("VOXSHOW"));
	constexpr const TCHAR* ProfileSection = TEXT("VoxShow.Profilo");

	const TCHAR* ModeName(EVoxNetMode Mode)
	{
		switch (Mode)
		{
		case EVoxNetMode::Solo: return TEXT("da solo");
		case EVoxNetMode::Opening: return TEXT("apre la serata");
		case EVoxNetMode::Host: return TEXT("ospita");
		case EVoxNetMode::Joining: return TEXT("entra");
		case EVoxNetMode::Guest: return TEXT("ospite");
		case EVoxNetMode::Leaving: return TEXT("esce");
		default: return TEXT("?");
		}
	}

	void RunOnSubsystem(UWorld* World, TFunctionRef<void(UVoxSessionSubsystem&)> Action)
	{
		if (UVoxSessionSubsystem* Subsystem = UVoxSessionSubsystem::Get(World))
		{
			Action(*Subsystem);
		}
		else
		{
			UE_LOG(LogVoxShow, Warning, TEXT("rete: nessuna partita a cui dare il comando"));
		}
	}

	FAutoConsoleCommandWithWorldAndArgs HostCommand(TEXT("Vox.Ospita"),
		TEXT("Apre una serata: lobby di Steam, o rete locale con -VoxLan."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			RunOnSubsystem(World, [](UVoxSessionSubsystem& S) { S.HostEvening(); });
		}));

	FAutoConsoleCommandWithWorldAndArgs InviteCommand(TEXT("Vox.Invita"),
		TEXT("Apre la finestra degli inviti di Steam."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			RunOnSubsystem(World, [](UVoxSessionSubsystem& S) { S.InviteFriends(); });
		}));

	FAutoConsoleCommandWithWorldAndArgs JoinLanCommand(TEXT("Vox.Entra"),
		TEXT("Solo con -VoxLan: entra nella prima serata della rete locale, o in quella all'indirizzo dato."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			const FString Address = Args.Num() > 0 ? Args[0] : FString();
			RunOnSubsystem(World, [&Address](UVoxSessionSubsystem& S) { S.JoinLanEvening(Address); });
		}));

	FAutoConsoleCommandWithWorldAndArgs LeaveCommand(TEXT("Vox.Lascia"),
		TEXT("Chiude la propria serata o esce da quella di un altro."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			RunOnSubsystem(World, [](UVoxSessionSubsystem& S) { S.LeaveEvening(); });
		}));

	FAutoConsoleCommandWithWorldAndArgs StatusCommand(TEXT("Vox.Stato"),
		TEXT("Scrive nel registro come sta la serata."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			RunOnSubsystem(World, [World](UVoxSessionSubsystem& S)
			{
				const AGameStateBase* GameState = World ? World->GetGameState() : nullptr;
				UE_LOG(LogVoxShow, Display, TEXT("rete: stato %s, %d giocatori, %s"), ModeName(S.GetMode()),
					GameState ? GameState->PlayerArray.Num() : 0, *S.GetStatusLine());
			});
		}));
}

void UVoxSessionSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

	bLan = FParse::Param(FCommandLine::Get(), TEXT("VoxLan"));
	GConfig->GetString(ProfileSection, TEXT("Nome"), Nickname, GGameUserSettingsIni);
	Nickname = FVoxEvening::CleanNickname(Nickname);
	FString MaxText;
	FParse::Value(FCommandLine::Get(), TEXT("VoxMaxGiocatori="), MaxText);
	MaxPlayers = FVoxNetRules::ParseMaxPlayers(MaxText);

	Online = IOnlineSubsystem::Get();
	bSteam = Online && Online->GetSubsystemName() == STEAM_SUBSYSTEM;
	Sessions = Online ? Online->GetSessionInterface() : nullptr;

	if (bSteam)
	{
		if (const IOnlineIdentityPtr Identity = Online->GetIdentityInterface())
		{
			PlayerName = Identity->GetPlayerNickname(0);
		}
		UE_LOG(LogVoxShow, Display, TEXT("rete: Steam pronto (App ID di prova), serate fino a %d giocatori"),
			MaxPlayers);
	}
	else if (bLan)
	{
		UE_LOG(LogVoxShow, Display, TEXT("rete: prova in rete locale senza Steam (%s), serate fino a %d giocatori"),
			Online ? *Online->GetSubsystemName().ToString() : TEXT("nessun sottosistema"), MaxPlayers);
	}
	else
	{
		Notice = FVoxNetRules::NoSteamMessage();
		UE_LOG(LogVoxShow, Display, TEXT("rete: Steam non c'è (%s), si gioca solo «Doppia da solo»"),
			Online ? *Online->GetSubsystemName().ToString() : TEXT("nessun sottosistema"));
	}

	if (Sessions)
	{
		CreateHandle = Sessions->AddOnCreateSessionCompleteDelegate_Handle(
			FOnCreateSessionCompleteDelegate::CreateUObject(this, &ThisClass::HandleCreateComplete));
		JoinHandle = Sessions->AddOnJoinSessionCompleteDelegate_Handle(
			FOnJoinSessionCompleteDelegate::CreateUObject(this, &ThisClass::HandleJoinComplete));
		DestroyHandle = Sessions->AddOnDestroySessionCompleteDelegate_Handle(
			FOnDestroySessionCompleteDelegate::CreateUObject(this, &ThisClass::HandleDestroyComplete));
		FindHandle = Sessions->AddOnFindSessionsCompleteDelegate_Handle(
			FOnFindSessionsCompleteDelegate::CreateUObject(this, &ThisClass::HandleFindComplete));
		InviteHandle = Sessions->AddOnSessionUserInviteAcceptedDelegate_Handle(
			FOnSessionUserInviteAcceptedDelegate::CreateUObject(this, &ThisClass::HandleInviteAccepted));
	}

	if (GEngine)
	{
		NetworkFailureHandle = GEngine->OnNetworkFailure().AddUObject(this, &ThisClass::HandleNetworkFailure);
		TravelFailureHandle = GEngine->OnTravelFailure().AddUObject(this, &ThisClass::HandleTravelFailure);
	}
	MapLoadedHandle = FCoreUObjectDelegates::PostLoadMapWithWorld.AddUObject(this, &ThisClass::HandleMapLoaded);
}

void UVoxSessionSubsystem::Deinitialize()
{
	if (Sessions)
	{
		Sessions->ClearOnCreateSessionCompleteDelegate_Handle(CreateHandle);
		Sessions->ClearOnJoinSessionCompleteDelegate_Handle(JoinHandle);
		Sessions->ClearOnDestroySessionCompleteDelegate_Handle(DestroyHandle);
		Sessions->ClearOnFindSessionsCompleteDelegate_Handle(FindHandle);
		Sessions->ClearOnSessionUserInviteAcceptedDelegate_Handle(InviteHandle);
	}
	if (GEngine)
	{
		GEngine->OnNetworkFailure().Remove(NetworkFailureHandle);
		GEngine->OnTravelFailure().Remove(TravelFailureHandle);
	}
	FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(MapLoadedHandle);
	Super::Deinitialize();
}

UVoxSessionSubsystem* UVoxSessionSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxSessionSubsystem>() : nullptr;
}

bool UVoxSessionSubsystem::CanHost() const
{
	return Sessions.IsValid() && (bSteam || bLan) && Mode == EVoxNetMode::Solo;
}

bool UVoxSessionSubsystem::CanInvite() const
{
	return bSteam && Mode == EVoxNetMode::Host;
}

FString UVoxSessionSubsystem::GetDefaultNickname() const
{
	const FString SteamName = bSteam && !bLan ? FVoxEvening::CleanNickname(PlayerName) : FString();
	return SteamName.IsEmpty() ? FString(TEXT("Giocatore")) : SteamName;
}

void UVoxSessionSubsystem::SetNickname(const FString& Text)
{
	const FString Clean = FVoxEvening::CleanNickname(Text);
	if (Nickname == Clean) { return; }
	Nickname = Clean;
	GConfig->SetString(ProfileSection, TEXT("Nome"), *Nickname, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

FString UVoxSessionSubsystem::GetStatusLine() const
{
	if (bSteam)
	{
		return PlayerName.IsEmpty()
			? FString(TEXT("Steam è aperto."))
			: FString::Printf(TEXT("Steam è aperto: sei «%s»."), *PlayerName);
	}
	if (bLan)
	{
		return TEXT("Prova in rete locale, senza Steam.");
	}
	return TEXT("Steam non è aperto.");
}

void UVoxSessionSubsystem::HostEvening()
{
	if (!CanHost())
	{
		if (!bSteam && !bLan)
		{
			SetNotice(FVoxNetRules::NoSteamMessage());
		}
		UE_LOG(LogVoxShow, Warning, TEXT("rete: non si può aprire una serata adesso (%s)"), ModeName(Mode));
		return;
	}

	FOnlineSessionSettings Settings;
	Settings.NumPublicConnections = MaxPlayers;
	Settings.NumPrivateConnections = 0;
	Settings.bIsLANMatch = !bSteam;
	Settings.bShouldAdvertise = true;
	Settings.bAllowJoinInProgress = true;
	// Su Steam: lobby privata, si entra solo con un invito (vedi BuildLobbyType in OnlineSubsystemSteam).
	Settings.bUsesPresence = bSteam;
	Settings.bUseLobbiesIfAvailable = bSteam;
	Settings.bAllowInvites = true;
	Settings.bAllowJoinViaPresence = false;
	Settings.bAllowJoinViaPresenceFriendsOnly = false;
	Settings.Set(VoxSessionKey, FString(TEXT("1")), EOnlineDataAdvertisementType::ViaOnlineService);

	// Una serata rimasta aperta da prima (un'uscita a metà) si chiude prima di aprirne un'altra.
	if (Sessions->GetNamedSession(NAME_GameSession))
	{
		Sessions->DestroySession(NAME_GameSession);
	}

	Mode = EVoxNetMode::Opening;
	SetNotice(TEXT("Apro la serata…"));
	UE_LOG(LogVoxShow, Display, TEXT("rete: apro una serata %s, %d posti"),
		bSteam ? TEXT("su Steam (lobby privata)") : TEXT("in rete locale"), MaxPlayers);
	Sessions->CreateSession(0, NAME_GameSession, Settings);
}

void UVoxSessionSubsystem::HandleCreateComplete(FName SessionName, bool bWasSuccessful)
{
	if (SessionName != NAME_GameSession || Mode != EVoxNetMode::Opening)
	{
		return;
	}
	if (!bWasSuccessful)
	{
		Mode = EVoxNetMode::Solo;
		SetNotice(bSteam
			? TEXT("Steam non ha aperto la serata. Controlla di essere in linea su Steam e riprova.")
			: TEXT("Non si è potuto aprire la serata in rete locale."));
		UE_LOG(LogVoxShow, Warning, TEXT("rete: la serata non si è aperta"));
		return;
	}

	Mode = EVoxNetMode::Host;
	SetNotice(bSteam ? TEXT("Serata aperta. Invita gli amici: entrano solo con un invito.") : TEXT("Serata aperta."));
	UE_LOG(LogVoxShow, Display, TEXT("rete: serata creata, ricarico la casa come server"));
	OpenHouse(true);
}

void UVoxSessionSubsystem::InviteFriends()
{
	if (!CanInvite())
	{
		SetNotice(bSteam ? TEXT("Prima apri una serata, poi inviti.") : TEXT("Gli inviti passano da Steam, che non è aperto."));
		return;
	}
	const IOnlineExternalUIPtr ExternalUI = Online->GetExternalUIInterface();
	if (ExternalUI && ExternalUI->ShowInviteUI(0, NAME_GameSession))
	{
		SetNotice(TEXT("Scegli chi invitare nella finestra di Steam."));
		UE_LOG(LogVoxShow, Display, TEXT("rete: finestra degli inviti di Steam aperta"));
	}
	else
	{
		SetNotice(TEXT("La finestra di Steam non si apre. Controlla in Steam, Impostazioni, In gioco, che l'overlay sia "
			"attivo, oppure invita dalla lista amici di Steam."));
		UE_LOG(LogVoxShow, Warning, TEXT("rete: la finestra degli inviti di Steam non si apre"));
	}
}

void UVoxSessionSubsystem::JoinLanEvening(const FString& Address)
{
	if (!bLan || !Sessions || Mode != EVoxNetMode::Solo)
	{
		UE_LOG(LogVoxShow, Warning, TEXT("rete: Vox.Entra serve solo con -VoxLan, da soli (%s)"), ModeName(Mode));
		return;
	}
	if (!Address.IsEmpty())
	{
		APlayerController* Controller = GetGameInstance()->GetFirstLocalPlayerController();
		if (!Controller)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("rete: manca il giocatore locale"));
			return;
		}
		Mode = EVoxNetMode::Joining;
		SetNotice(TEXT("Entro nella serata…"));
		UE_LOG(LogVoxShow, Display, TEXT("rete: mi collego a %s"), *Address);
		Controller->ClientTravel(Address, TRAVEL_Absolute);
		return;
	}
	LanSearch = MakeShared<FOnlineSessionSearch>();
	LanSearch->bIsLanQuery = true;
	LanSearch->MaxSearchResults = 20;
	Mode = EVoxNetMode::Joining;
	SetNotice(TEXT("Cerco una serata in rete locale…"));
	UE_LOG(LogVoxShow, Display, TEXT("rete: cerco una serata in rete locale"));
	Sessions->FindSessions(0, LanSearch.ToSharedRef());
}

void UVoxSessionSubsystem::HandleFindComplete(bool bWasSuccessful)
{
	if (!LanSearch || Mode != EVoxNetMode::Joining)
	{
		return;
	}
	const TSharedPtr<FOnlineSessionSearch> Search = MoveTemp(LanSearch);
	for (const FOnlineSessionSearchResult& Result : Search->SearchResults)
	{
		FString Tag;
		if (Result.IsValid() && Result.Session.SessionSettings.Get(VoxSessionKey, Tag))
		{
			JoinFromResult(Result);
			return;
		}
	}
	Mode = EVoxNetMode::Solo;
	SetNotice(TEXT("Nessuna serata in rete locale."));
	UE_LOG(LogVoxShow, Warning, TEXT("rete: nessuna serata in rete locale (%d risultati)"), Search->SearchResults.Num());
}

void UVoxSessionSubsystem::HandleInviteAccepted(const bool bWasSuccessful, const int32 ControllerId,
	FUniqueNetIdPtr UserId, const FOnlineSessionSearchResult& InviteResult)
{
	if (!bWasSuccessful || !InviteResult.IsValid())
	{
		SetNotice(TEXT("L'invito non vale più: chiedi all'host di invitarti di nuovo."));
		UE_LOG(LogVoxShow, Warning, TEXT("rete: invito accettato ma non valido"));
		return;
	}
	UE_LOG(LogVoxShow, Display, TEXT("rete: invito accettato"));

	// Chi è già in una serata (anche la propria) ne esce prima di entrare nell'altra.
	if (Sessions->GetNamedSession(NAME_GameSession))
	{
		PendingInvite = InviteResult;
		Mode = EVoxNetMode::Leaving;
		Sessions->DestroySession(NAME_GameSession);
		return;
	}
	JoinFromResult(InviteResult);
}

void UVoxSessionSubsystem::JoinFromResult(const FOnlineSessionSearchResult& Result)
{
	Mode = EVoxNetMode::Joining;
	SetNotice(bLan || Result.Session.OwningUserName.IsEmpty()
		? FString(TEXT("Entro nella serata…"))
		: FString::Printf(TEXT("Entro nella serata di %s…"), *Result.Session.OwningUserName));
	UE_LOG(LogVoxShow, Display, TEXT("rete: entro in una serata"));
	Sessions->JoinSession(0, NAME_GameSession, Result);
}

void UVoxSessionSubsystem::HandleJoinComplete(FName SessionName, EOnJoinSessionCompleteResult::Type Result)
{
	if (SessionName != NAME_GameSession || Mode != EVoxNetMode::Joining)
	{
		return;
	}
	FString Url;
	if (Result == EOnJoinSessionCompleteResult::Success && !Sessions->GetResolvedConnectString(NAME_GameSession, Url))
	{
		Result = EOnJoinSessionCompleteResult::CouldNotRetrieveAddress;
	}
	if (Result != EOnJoinSessionCompleteResult::Success)
	{
		Mode = EVoxNetMode::Solo;
		SetNotice(FVoxNetRules::JoinFailedMessage(Result));
		UE_LOG(LogVoxShow, Warning, TEXT("rete: non entrato nella serata (%s)"), LexToString(Result));
		if (Result != EOnJoinSessionCompleteResult::AlreadyInSession)
		{
			DestroySessionIfAny();
		}
		return;
	}

	APlayerController* Controller = GetGameInstance()->GetFirstLocalPlayerController();
	if (!Controller)
	{
		Mode = EVoxNetMode::Solo;
		SetNotice(TEXT("Non si è potuto entrare nella serata: manca il giocatore locale."));
		DestroySessionIfAny();
		return;
	}
	UE_LOG(LogVoxShow, Display, TEXT("rete: mi collego all'host (%s)"),
		Url.StartsWith(TEXT("steam.")) ? TEXT("relay di Steam") : TEXT("indirizzo diretto"));
	Controller->ClientTravel(Url, TRAVEL_Absolute);
}

void UVoxSessionSubsystem::LeaveEvening()
{
	if (Mode == EVoxNetMode::Solo || Mode == EVoxNetMode::Leaving)
	{
		return;
	}
	const bool bWasHost = Mode == EVoxNetMode::Host;
	Mode = EVoxNetMode::Leaving;
	SetNotice(bWasHost ? TEXT("Hai chiuso la serata.") : TEXT("Sei uscito dalla serata."));
	UE_LOG(LogVoxShow, Display, TEXT("rete: %s"), bWasHost ? TEXT("chiudo la serata") : TEXT("esco dalla serata"));
	DestroySessionIfAny();
	OpenHouse(false);
}

void UVoxSessionSubsystem::HandleDestroyComplete(FName SessionName, bool bWasSuccessful)
{
	if (SessionName != NAME_GameSession || !PendingInvite.IsSet())
	{
		return;
	}
	const FOnlineSessionSearchResult Result = PendingInvite.GetValue();
	PendingInvite.Reset();
	JoinFromResult(Result);
}

void UVoxSessionSubsystem::HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType,
	const FString& ErrorString)
{
	// Solo la linea della partita: le altre (registrazioni, beacon) non toccano la serata.
	if (NetDriver && NetDriver->NetDriverName != NAME_GameNetDriver && NetDriver->NetDriverName != NAME_PendingNetDriver)
	{
		return;
	}
	SetNotice(FVoxNetRules::NetworkFailureMessage(FailureType, ErrorString));
	UE_LOG(LogVoxShow, Warning, TEXT("rete: errore %s: %s"), ENetworkFailure::ToString(FailureType), *ErrorString);
	DestroySessionIfAny();
	// Chi non è mai entrato resta nella casa vuota com'era. Chi era dentro viene riportato dal motore alla mappa di
	// partenza, e quando è caricata torna «da solo» (HandleMapLoaded).
	const bool bWasInside = World && World->GetNetMode() == NM_Client;
	Mode = (FailureType == ENetworkFailure::PendingConnectionFailure || !bWasInside)
		? EVoxNetMode::Solo : EVoxNetMode::Leaving;
}

void UVoxSessionSubsystem::HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType,
	const FString& ErrorString)
{
	SetNotice(TEXT("Il viaggio verso la serata non è riuscito. Riprova."));
	UE_LOG(LogVoxShow, Warning, TEXT("rete: viaggio fallito %s: %s"), ETravelFailure::ToString(FailureType),
		*ErrorString);
	DestroySessionIfAny();
	Mode = EVoxNetMode::Leaving;
}

void UVoxSessionSubsystem::HandleMapLoaded(UWorld* World)
{
	if (!World || World->GetGameInstance() != GetGameInstance())
	{
		return;
	}
	switch (World->GetNetMode())
	{
	case NM_ListenServer:
	{
		const UNetDriver* Driver = World->GetNetDriver();
		UE_LOG(LogVoxShow, Display, TEXT("rete: serata aperta, l'host ascolta con %s"),
			Driver ? *Driver->GetClass()->GetName() : TEXT("nessuna linea"));
		Mode = EVoxNetMode::Host;
		break;
	}
	case NM_Client:
	{
		const UNetDriver* Driver = World->GetNetDriver();
		UE_LOG(LogVoxShow, Display, TEXT("rete: entrato nella serata con %s"),
			Driver ? *Driver->GetClass()->GetName() : TEXT("nessuna linea"));
		Mode = EVoxNetMode::Guest;
		SetNotice(TEXT("Sei nella serata."));
		break;
	}
	default:
		// Si apre la serata dopo la casa vuota: fino ad allora si resta come si è.
		if (Mode != EVoxNetMode::Opening && Mode != EVoxNetMode::Joining)
		{
			Mode = EVoxNetMode::Solo;
		}
		break;
	}
}

void UVoxSessionSubsystem::DestroySessionIfAny()
{
	if (Sessions && Sessions->GetNamedSession(NAME_GameSession))
	{
		Sessions->DestroySession(NAME_GameSession);
	}
}

void UVoxSessionSubsystem::OpenHouse(bool bListen)
{
	const FString Map = FPackageName::ObjectPathToPackageName(UGameMapsSettings::GetGameDefaultMap());
	UGameplayStatics::OpenLevel(GetGameInstance(), FName(*Map), true, bListen ? TEXT("listen") : TEXT(""));
}

void UVoxSessionSubsystem::SetNotice(const FString& Text)
{
	Notice = Text;
}
