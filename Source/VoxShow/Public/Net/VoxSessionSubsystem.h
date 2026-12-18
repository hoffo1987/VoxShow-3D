#pragma once

#include "CoreMinimal.h"
#include "Interfaces/OnlineSessionInterface.h"
#include "OnlineSessionSettings.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VoxSessionSubsystem.generated.h"

class IOnlineSubsystem;

/** Dove si trova il giocatore rispetto a una serata in rete. */
UENUM()
enum class EVoxNetMode : uint8
{
	/** Nessuna serata: la casa vuota, «Doppia da solo». */
	Solo,
	/** Si sta aprendo una serata. */
	Opening,
	/** Si ospita una serata: questo PC fa da server. */
	Host,
	/** Si sta entrando nella serata di un altro. */
	Joining,
	/** Si è nella serata di un altro. */
	Guest,
	/** Si sta uscendo da una serata. */
	Leaving,
};

/**
 * La serata in rete: apre la lobby, manda gli inviti, entra quando si accetta un invito e torna alla casa vuota
 * quando la linea cade.
 *
 * Con Steam aperto usa una lobby privata di Steam (si entra solo su invito) e l'host fa da server; il traffico
 * passa dal relay di Valve (SteamSockets), quindi niente porte da aprire. Senza Steam si gioca solo «Doppia da
 * solo». Con -VoxLan sulla riga di comando si prova la stessa strada in rete locale, senza Steam (Tools/rete.ps1).
 *
 * Comandi della console, per i test e per provare senza menu: Vox.Ospita, Vox.Invita, Vox.Entra [indirizzo] (solo
 * -VoxLan), Vox.Lascia, Vox.Stato.
 */
UCLASS()
class VOXSHOW_API UVoxSessionSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Il sottosistema della partita di questo oggetto, o nullptr. */
	static UVoxSessionSubsystem* Get(const UObject* WorldContext);

	/** Apre una serata e ricarica la casa come server. */
	void HostEvening();
	/** Apre la finestra degli inviti di Steam. */
	void InviteFriends();
	/**
	 * Solo con -VoxLan: entra nella prima serata della rete locale, o in quella all'indirizzo dato (per esempio
	 * 127.0.0.1: i test di Tools/rete.ps1 restano su questo PC e non svegliano il firewall).
	 */
	void JoinLanEvening(const FString& Address = FString());
	/** Chiude la propria serata o esce da quella di un altro, e torna alla casa vuota. */
	void LeaveEvening();

	EVoxNetMode GetMode() const { return Mode; }
	bool IsSteamReady() const { return bSteam; }
	bool IsLanTest() const { return bLan; }
	bool CanHost() const;
	bool CanInvite() const;
	int32 GetMaxPlayers() const { return MaxPlayers; }

	/** L'alias facoltativo del menu. Se è vuoto si usa il nome di Steam o «Giocatore». */
	const FString& GetNickname() const { return Nickname; }
	FString GetDefaultNickname() const;
	FString GetPublicName() const { return Nickname.IsEmpty() ? GetDefaultNickname() : Nickname; }
	void SetNickname(const FString& Text);

	/** Una riga su Steam: chi sei, o che non c'è. */
	FString GetStatusLine() const;
	/** L'ultimo avviso per il giocatore (un errore, un invito che parte); vuoto se non c'è niente da dire. */
	const FString& GetNotice() const { return Notice; }

private:
	void HandleCreateComplete(FName SessionName, bool bWasSuccessful);
	void HandleJoinComplete(FName SessionName, EOnJoinSessionCompleteResult::Type Result);
	void HandleDestroyComplete(FName SessionName, bool bWasSuccessful);
	void HandleFindComplete(bool bWasSuccessful);
	void HandleInviteAccepted(const bool bWasSuccessful, const int32 ControllerId, FUniqueNetIdPtr UserId,
		const FOnlineSessionSearchResult& InviteResult);
	void HandleNetworkFailure(UWorld* World, UNetDriver* NetDriver, ENetworkFailure::Type FailureType,
		const FString& ErrorString);
	void HandleTravelFailure(UWorld* World, ETravelFailure::Type FailureType, const FString& ErrorString);
	void HandleMapLoaded(UWorld* World);

	void JoinFromResult(const FOnlineSessionSearchResult& Result);
	void DestroySessionIfAny();
	void OpenHouse(bool bListen);
	void SetNotice(const FString& Text);

	IOnlineSubsystem* Online = nullptr;
	IOnlineSessionPtr Sessions;
	TSharedPtr<FOnlineSessionSearch> LanSearch;
	TOptional<FOnlineSessionSearchResult> PendingInvite;

	EVoxNetMode Mode = EVoxNetMode::Solo;
	bool bSteam = false;
	bool bLan = false;
	int32 MaxPlayers = 8;
	FString PlayerName;
	FString Nickname;
	FString Notice;

	FDelegateHandle CreateHandle;
	FDelegateHandle JoinHandle;
	FDelegateHandle DestroyHandle;
	FDelegateHandle FindHandle;
	FDelegateHandle InviteHandle;
	FDelegateHandle NetworkFailureHandle;
	FDelegateHandle TravelFailureHandle;
	FDelegateHandle MapLoadedHandle;
};
