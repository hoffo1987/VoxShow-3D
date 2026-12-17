#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxDubStation.generated.h"

class AVoxRoom;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;
class UTextRenderComponent;

/** Il cartello del registratore, in quattro parti: titolo, testo, stato della take e tasti. Le parti vuote spariscono. */
struct FVoxDubSign
{
	/** «BATTUTA 2 DI 5 · NOME», o il nome della stanza: in ambra. */
	FString Title;
	/** La frase da dire, il tempo che resta: chiaro. */
	FString Body;
	/** Lo stato della take, nel suo colore (registro: rosso; da inviare: ambra; inviata: verde). */
	FString State;
	FColor StateColor = FColor::White;
	/** Solo i tasti che servono adesso: grigio. */
	FString Keys;

	bool operator==(const FVoxDubSign& Other) const
	{
		return Title == Other.Title && Body == Other.Body && State == Other.State && StateColor == Other.StateColor && Keys == Other.Keys;
	}
	/** Tutto il testo, a righe (registro e prove). */
	FString ToString() const;
};

/**
 * La postazione di una stanza di doppiaggio (compito 025): dove va lo schermo, l'asta del microfono con la capsula e il
 * cartello del registratore. Non è replicata: ogni PC mette la sua in ogni stanza di doppiaggio della mappa che non ne
 * ha una (UVoxDubbing), contro la parete di fondo, quella senza la porta.
 *
 * Finché i modelli di Astra non sono nella casa in rete, l'asta è fatta di forme semplici. Il suo modello la estende
 * (o mette una postazione nella mappa con lo stesso RoomId) e dà la capsula vera con GetCapsule, come
 * FVoxBoom::VoiceTarget nella sala prove.
 *
 * Nello spazio dell'attore: l'origine è sul pavimento, al centro della parete di fondo; +X va nella stanza.
 */
UCLASS()
class VOXSHOW_API AVoxDubStation : public AActor
{
	GENERATED_BODY()

public:
	AVoxDubStation();

	/** La stanza: AVoxRoom::RoomId. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName RoomId;

	/** La larghezza del quadro, in cm. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	float ScreenWidth = 300.f;

	/** Si registra solo entro questa distanza dalla capsula (in pianta), come nella sala prove di Astra. */
	static constexpr float MicReach = 150.f;

	/** Il centro del quadro, rivolto verso la stanza: lì va AVoxScreen. */
	virtual FTransform GetScreenTransform() const;

	/** Dove va la voce di chi doppia: la capsula del microfono. */
	virtual FVector GetCapsule() const;

	/** Dove sta chi doppia: dietro il microfono, rivolto allo schermo (le prove ci mettono il personaggio). */
	FTransform GetDubberSpot() const;

	/** Vero se Where (un personaggio) è abbastanza vicino alla capsula per registrare. */
	bool IsAtMic(const FVector& Where) const;

	/** Il cartello: si ridisegna solo se cambia. Il pannello dietro segue il testo. */
	void SetSign(const FVoxDubSign& Text);
	const FVoxDubSign& GetSign() const { return SignText; }

	/** Mette la postazione contro la parete della stanza opposta alla porta (Door: un punto della porta, se si sa). */
	void PlaceIn(const AVoxRoom& Room, const FVector* Door);

protected:
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USceneComponent> Base;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> MicFoot;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> MicPole;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> MicCapsule;

	/** Il pannello scuro del cartello, e le sue quattro righe di testo. */
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UStaticMeshComponent> SignBoard;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> SignTitle;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> SignBody;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> SignState;

	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UTextRenderComponent> SignKeys;

	virtual void BeginPlay() override;

private:
	FVoxDubSign SignText;
	bool bSignShown = false;

	/** Il colore delle forme semplici (il materiale di base dell'engine con il suo parametro Color). */
	void Paint(UStaticMeshComponent* Part, const FLinearColor& Color);
	/** Mette le righe una sotto l'altra e il pannello dietro. */
	void LayOutSign();
};
