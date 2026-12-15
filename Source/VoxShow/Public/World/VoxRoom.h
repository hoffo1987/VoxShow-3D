#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "VoxRoom.generated.h"

class UBoxComponent;

/**
 * Un luogo della casa: una stanza o il corridoio. Lo mette nella mappa Tools/genera_mappa.py, dalla pianta: dice dove
 * comincia e dove finisce il luogo (Size, centrato sull'attore) e con che riverbero ci si sente. La voce lo usa per
 * sapere chi è nella stessa stanza (compito 004).
 */
UCLASS()
class VOXSHOW_API AVoxRoom : public AActor
{
	GENERATED_BODY()

public:
	AVoxRoom();

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Il luogo nello spazio, dal centro dell'attore e da Size. */
	FBox GetSpaceBounds() const;

	/** L'id della pianta: stanza_1, foyer, corridoio... */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName RoomId;

	/** Il nome che si legge. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FString DisplayName;

	/** Il tipo della pianta: dubbing, foyer, lounge, projector, corridor. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName Kind;

	/** Il riverbero: studio, corridoio, foyer, ristoro, proiettore. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName Reverb;

	/** Le misure interne, in cm. */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FVector Size = FVector(100.f);

protected:
	/** Si vede solo nell'editor, per controllare il luogo. Non blocca niente. */
	UPROPERTY(VisibleAnywhere, Category = "VoxShow")
	TObjectPtr<UBoxComponent> Bounds;
};
