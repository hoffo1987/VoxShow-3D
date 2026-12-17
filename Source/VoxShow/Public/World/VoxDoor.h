#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "World/VoxDoorState.h"
#include "VoxDoor.generated.h"

class APawn;
class UStaticMeshComponent;
class UTextRenderComponent;

/** Che cosa ha fatto il giocatore che ha usato una porta: lo dice l'host, il PC lo scrive sullo schermo. */
UENUM()
enum class EVoxDoorResult : uint8
{
	Nothing,
	Opened,
	Closed,
	Locked,
	Unlocked,
	Knocked,
	/** Bussa una porta chiusa a chiave: non si può. */
	IsLocked,
	/** Vuole chiudere a chiave da fuori: la chiave è dentro. */
	KeyInside,
};

/**
 * Una porta della casa, o un passaggio senza anta (foyer, ristoro). La mette Tools/genera_mappa.py dalla pianta:
 * l'origine è sul pavimento al centro dell'apertura, a metà del muro, e l'asse X guarda dentro la stanza (SpaceB);
 * dall'altra parte c'è il corridoio (SpaceA).
 *
 * Tre stati (brief, q28): aperta, chiusa (si bussa e chi è dentro apre), chiusa a chiave (non si bussa nemmeno). Lo
 * stato lo decide l'host e arriva a tutti; l'anta gira sul cardine da sola. La voce passa solo dalle porte aperte
 * (compito 004, Voice/VoxAcoustics.h).
 *
 * L'anta è una scatola provvisoria con le misure di SM_Porta di Astra (106 × 219 × 4 cm, cardine a sinistra vista
 * dal corridoio, si apre verso la stanza): il modello vero arriva con il compito 007.
 */
UCLASS()
class VOXSHOW_API AVoxDoor : public AActor
{
	GENERATED_BODY()

public:
	AVoxDoor();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	EVoxDoorState GetState() const { return bHasLeaf ? State : EVoxDoorState::Open; }
	bool HasLeaf() const { return bHasLeaf; }

	/** Il centro dell'apertura, a metà altezza, nel mondo. */
	FVector GetOpeningCenter() const;
	/** Dal corridoio verso la stanza. */
	FVector GetIntoRoom() const { return GetActorForwardVector(); }
	/** Il punto è dalla parte della stanza? */
	bool IsOnRoomSide(const FVector& Point) const;

	/** Solo sull'host: cambia lo stato e lo manda a tutti. */
	void SetState(EVoxDoorState NewState);

	/**
	 * Solo sull'host: User ha usato la porta (tasto E) o la chiave (tasto L). bSomeoneElseInside dice se nella stanza
	 * c'è qualcun altro: una porta chiusa con qualcuno dentro si bussa, una stanza vuota si apre.
	 */
	EVoxDoorResult Use(const APawn* User, bool bKey, bool bSomeoneElseInside);

	/**
	 * Solo sull'host: chi è nella stanza risponde a chi ha bussato da poco e apre. FromSpace è il luogo di chi risponde,
	 * From dove si trova: deve essere la stanza di questa porta, dalla parte della stanza. Da fuori non si risponde,
	 * nemmeno lontano dalla porta. Il colpo vale finché la porta non cambia stato. Vero se ha aperto.
	 */
	bool AnswerKnock(FName FromSpace, const FVector& From);

	/** Quando qualcuno ha bussato l'ultima volta, in secondi del mondo. */
	double GetLastKnockTime() const { return LastKnockTime; }

	/** Il testo che si legge per un risultato. */
	static FString ResultMessage(EVoxDoorResult Result);

	/** L'id della pianta (lo stesso della stanza). */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName DoorId;

	/** Il luogo dalla parte del corridoio e quello dalla parte della stanza. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName SpaceA;

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName SpaceB;

	/** Falso per un passaggio senza anta: sempre aperto. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	bool bHasLeaf = true;

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	float OpeningWidth = 110.f;

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	float OpeningHeight = 220.f;

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	float WallThickness = 20.f;

	/** Quello che c'è scritto sulla targhetta, dalla parte del corridoio. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FString Label;

	/**
	 * L'anta e il telaio di Astra (SM_Porta e SM_Telaio, compito 007), fatti per il vano della pianta: li assegna
	 * Tools/genera_mappa.py quando ci sono. Senza, l'anta è una scatola provvisoria e il telaio non c'è.
	 */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMesh> LeafModel;

	UPROPERTY(EditAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMesh> FrameModel;

	/**
	 * I modelli di Blender guardano −Y con la larghezza lungo X (CONTRATTI.md, «Modelli»); in Unreal arrivano con la
	 * stanza verso −Y. Nella porta la stanza è +X: si girano di 90 gradi.
	 */
	static constexpr float ModelYaw = 90.f;

	UStaticMeshComponent* GetLeaf() const { return Leaf; }
	UStaticMeshComponent* GetFrameMesh() const { return FrameMesh; }
	USceneComponent* GetHinge() const { return Hinge; }
	/** Rifà anta, telaio e targhetta dalle proprietà (le prove la chiamano dopo averle cambiate). */
	void Layout();

	/** Cambia solo il testo della targhetta, su questo PC: chi ha la stanza (compito 025). Label resta. */
	void ShowPlate(const FString& Text);
	FString GetPlateText() const;

protected:
	UFUNCTION()
	void OnRep_State();

	UFUNCTION(NetMulticast, Unreliable)
	void MulticastKnock();

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USceneComponent> Frame;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USceneComponent> Hinge;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> Leaf;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> FrameMesh;

	/** L'anta provvisoria, quando il modello non c'è. */
	UPROPERTY()
	TObjectPtr<UStaticMesh> PlaceholderMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> PlaceholderMaterial;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> Plate;

private:
	void StartSwing();

	/** Le porte cominciano aperte: la casa vuota si gira liberamente. Chiudere è una scelta di chi è dentro. */
	UPROPERTY(ReplicatedUsing = OnRep_State)
	EVoxDoorState State = EVoxDoorState::Open;

	/** L'angolo dell'anta adesso: 0 chiusa, -90 aperta (verso la stanza). */
	float Angle = 0.f;
	double LastKnockTime = -1000.0;
};
