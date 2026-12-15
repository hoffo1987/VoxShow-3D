#pragma once

#include "CoreMinimal.h"
#include "World/VoxDoorState.h"

/**
 * Come si sentono le voci nella casa, senza bisogno di un mondo: la rete dei luoghi (stanze, corridoio) e dei passaggi
 * (porte, aperture) e le regole garantite sopra la fisica (brief, «Voce e audio»):
 * - nello stesso luogo la voce arriva diretta, dalla bocca di chi parla;
 * - da un'altra stanza arriva solo attraverso porte aperte e aperture, attutita, e sembra venire dal passaggio più
 *   vicino a chi ascolta;
 * - da una porta chiusa, o chiusa a chiave, non passa niente;
 * - chi è ON AIR non sente nessuno: la loro voce finirebbe nella take.
 *
 * Sono le fondamenta degli interfoni (brief, «Fondamenta per il dopo»): sorgenti, ascoltatori, regole, e un domani
 * oggetti che scavalcano le regole. Le prove sono in VoxShowTests (VoxShow.Voce.*).
 */

/** Un luogo della casa: una stanza o il corridoio. */
struct VOXSHOW_API FVoxSpace
{
	FName Id;
	FBox Bounds = FBox(ForceInit);
	/** Il riverbero del luogo (pianta: reverb). */
	FName Reverb;
};

/** Un passaggio tra due luoghi: una porta con l'anta o un'apertura sempre aperta. */
struct VOXSHOW_API FVoxPortal
{
	FName Id;
	FName SpaceA;
	FName SpaceB;
	/** Il centro dell'apertura, a metà altezza. */
	FVector Center = FVector::ZeroVector;
	/** Da SpaceA verso SpaceB. */
	FVector Normal = FVector::ForwardVector;
	bool bHasDoor = true;
	EVoxDoorState State = EVoxDoorState::Open;

	bool IsOpen() const { return !bHasDoor || State == EVoxDoorState::Open; }
	bool Connects(FName Space) const { return Space == SpaceA || Space == SpaceB; }
	FName Other(FName Space) const { return Space == SpaceA ? SpaceB : SpaceA; }
};

/** Perché una voce si sente così. */
enum class EVoxHearingReason : uint8
{
	/** Stesso luogo: voce diretta. */
	SameSpace,
	/** Fuori dai luoghi conosciuti (una mappa senza stanze): voce diretta. */
	Unknown,
	/** Da un altro luogo, attraverso porte aperte o aperture. */
	ThroughPortals,
	/** Tutte le strade passano da una porta chiusa o chiusa a chiave. */
	DoorClosed,
	/** Chi ascolta è ON AIR. */
	OnAir,
};

/** Quello che arriva a chi ascolta da una sorgente. */
struct VOXSHOW_API FVoxHearing
{
	/** Le regole fermano la voce: non deve arrivare niente, nemmeno in rete. */
	bool bBlocked = true;
	/** Volume, da 0 a 1: distanza e passaggi. Può essere 0 anche se non è bloccata (troppo lontano). */
	float Gain = 0.f;
	/** Taglio delle frequenze alte, in Hz: più passaggi, voce più ovattata. */
	float LowpassHz = 20000.f;
	/** Da dove sembra venire la voce: la bocca, o il passaggio più vicino a chi ascolta. */
	FVector Apparent = FVector::ZeroVector;
	/** La strada della voce, in cm. */
	float PathLength = 0.f;
	/** Quanti passaggi attraversa, e quanti di questi sono porte con l'anta. */
	int32 Portals = 0;
	int32 Doors = 0;
	EVoxHearingReason Reason = EVoxHearingReason::DoorClosed;

	/** La ragione in italiano, per il registro e Vox.Voce. */
	FString Describe() const;
};

/** Chi ascolta e chi parla. */
struct VOXSHOW_API FVoxEar
{
	FVector Position = FVector::ZeroVector;
	/** NAME_None: lo cerca la rete dalla posizione. */
	FName Space;
	bool bOnAir = false;
};

/** I numeri delle regole, in un posto solo. */
struct VOXSHOW_API FVoxAcousticTuning
{
	/** Fino a questa distanza la voce è piena. */
	float RefDistance = 120.f;
	/** Quanto cala con la distanza: 1 è la fisica in campo libero, meno di 1 tiene conto della stanza. */
	float Rolloff = 0.75f;
	/** Da qui la voce sfuma, e qui sparisce. */
	float FadeStart = 2000.f;
	float MaxDistance = 2600.f;
	/** Una porta aperta: volume e taglio delle alte. */
	float DoorGain = 0.45f;
	float DoorLowpassHz = 2500.f;
	/** Un'apertura senza anta (foyer, ristoro). */
	float OpeningGain = 0.85f;
	float OpeningLowpassHz = 9000.f;
	float MaxLowpassHz = 20000.f;
	/** Oltre questi passaggi non si cerca più: la voce è comunque persa. */
	int32 MaxPortals = 4;
};

/** La rete dei luoghi della casa. */
class VOXSHOW_API FVoxAcoustics
{
public:
	FVoxAcousticTuning Tuning;

	void Reset();
	void AddSpace(const FVoxSpace& Space);
	void AddPortal(const FVoxPortal& Portal);
	/** Cambia lo stato di una porta. Falso se la porta non c'è. */
	bool SetDoorState(FName PortalId, EVoxDoorState State);

	const TArray<FVoxSpace>& GetSpaces() const { return Spaces; }
	const TArray<FVoxPortal>& GetPortals() const { return Portals; }
	const FVoxSpace* FindSpace(FName Id) const;
	const FVoxPortal* FindPortal(FName Id) const;
	bool IsEmpty() const { return Spaces.IsEmpty(); }

	/**
	 * Il luogo che contiene il punto. Chi sta sulla soglia di un passaggio (dentro lo spessore del muro) è nel luogo più
	 * vicino, entro Tolerance cm. NAME_None se è fuori da tutto.
	 */
	FName SpaceAt(const FVector& Point, float Tolerance = 60.f) const;

	/** Il volume per la sola distanza (stessa formula per la voce diretta e per la strada tra i passaggi). */
	float DistanceGain(float Distance) const;

	/** Come Listener sente Source. */
	FVoxHearing Hear(const FVoxEar& Listener, const FVoxEar& Source) const;

	/**
	 * Come Listener sente qualcuno che bussa alla porta PortalId: il colpo è sull'anta, quindi si sente dai due lati
	 * anche a porta chiusa, poi segue le regole di sempre. Una porta chiusa a chiave non si può bussare: bloccato.
	 */
	FVoxHearing HearKnock(const FVoxEar& Listener, FName PortalId) const;

private:
	FVoxHearing HearFrom(const FVoxEar& Listener, FName ListenerSpace, const FVector& Source, FName SourceSpace) const;
	float PortalGain(const FVoxPortal& Portal) const;
	float PathLowpass(float LowestCutoff, int32 Count) const;

	TArray<FVoxSpace> Spaces;
	TArray<FVoxPortal> Portals;
};
