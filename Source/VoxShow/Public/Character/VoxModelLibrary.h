#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "VoxModelLibrary.generated.h"

class USkeletalMesh;
class UStaticMesh;

/** Quello che serve agli script dell'editor sui modelli (Tools/modelli.py) e che Python da solo non vede. */
UCLASS()
class VOXSHOW_API UVoxModelLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Lo scheletro di un modello in JSON, per confrontarlo con un altro (il manichino di UE5 e i personaggi di Astra):
	 * per ogni osso nome, padre, posa di riposo rispetto al padre (posizione, rotazione, scala) e posizione rispetto al
	 * modello, in cm e gradi.
	 */
	UFUNCTION(BlueprintCallable, Category = "VoxShow")
	static FString DescribeSkeleton(USkeletalMesh* Mesh);

#if WITH_EDITOR
	/** Prepara le tangenti del foyer in memoria. Numero di angoli corretti, -1 se i dati non sono adatti. */
	UFUNCTION(BlueprintCallable, Category = "VoxShow")
	static int32 PrepareEntranceTangents(UStaticMesh* Mesh);
#endif
};
