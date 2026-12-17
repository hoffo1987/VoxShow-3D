#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxDubStation.generated.h"

class AVoxRoom;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;
class UTextRenderComponent;
class UWorld;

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
 * Negli studi della casa di Astra (compito 024) la postazione usa i suoi oggetti (FitStudio): il video va sul telo del
 * suo schermo, la voce sulla capsula del suo microfono (come FVoxBoom::VoiceTarget) e il cartello diventa una striscia
 * inclinata sotto lo schermo. Dove i suoi modelli non ci sono (mappa senza arredi) resta l'asta di forme semplici, con
 * il cartello accanto al quadro (PlaceIn).
 *
 * Nello spazio dell'attore: l'origine è sul pavimento, contro la parete dello schermo, sotto il suo centro; +X va nella
 * stanza.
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

	/** L'altezza massima del quadro, in cm (il telo di Astra); 0: l'altezza segue il video. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	float ScreenMaxHeight = 0.f;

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

	/** Gli schermi e i microfoni degli studi di Astra in World (i modelli SM_Schermo e SM_Microfono), in un giro solo. */
	static void FindStudioParts(UWorld& World, TArray<UStaticMeshComponent*>& Screens, TArray<UStaticMeshComponent*>& Mics);

	/**
	 * Se nella stanza ci sono uno schermo e un microfono di Astra (da FindStudioParts), la postazione li usa: va sotto
	 * lo schermo, prende le misure del telo, nasconde l'asta semplice e mette il cartello inclinato. Falso se non ci
	 * sono, o se ce n'è più di uno (allora PlaceIn).
	 */
	bool FitStudio(const AVoxRoom& Room, const TArray<UStaticMeshComponent*>& Screens, const TArray<UStaticMeshComponent*>& Mics);

	/** Vero se la postazione usa lo schermo e il microfono di uno studio di Astra. */
	bool IsInStudio() const { return bStudio; }

protected:
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USceneComponent> Base;

	/** Il cartello ruota intorno a questo punto: il suo bordo in basso. */
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<USceneComponent> SignPivot;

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

	/** Lo studio di Astra: il suo microfono, il centro del telo (un filo davanti) e dove guarda. */
	bool bStudio = false;
	TWeakObjectPtr<UStaticMeshComponent> StudioMic;
	FVector ScreenCenter = FVector::ZeroVector;
	FVector ScreenFacing = FVector::ForwardVector;

	/** Il colore delle forme semplici (il materiale di base dell'engine con il suo parametro Color). */
	void Paint(UStaticMeshComponent* Part, const FLinearColor& Color);
	/** Mette le righe una sotto l'altra e il pannello dietro. */
	void LayOutSign();
	/** Negli studi: titolo e battuta a sinistra, stato e tasti a destra, su una striscia larga quanto il telo. */
	void LayOutStrip();
};
