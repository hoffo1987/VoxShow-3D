#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VoxMouth.generated.h"

class UAudioComponent;
class USkeletalMeshComponent;
class USoundWave;

/**
 * La bocca che segue la voce (compito 007): dal volume all'apertura della forma BoccaAperta di Astra. Sotto una soglia
 * la bocca resta chiusa, sopra un'altra è aperta del tutto, in mezzo segue i decibel. Si apre in fretta e si chiude un
 * po' più piano, come una bocca che parla e non come un indicatore di volume.
 */
struct VOXSHOW_API FVoxMouthFollower
{
	/** Sotto questo volume (dB del valore efficace, 0 = fondo scala) la bocca è chiusa; da LoudDb in su, aperta. */
	float QuietDb = -45.f;
	float LoudDb = -15.f;
	/** Costanti di tempo, in secondi, per aprirsi e per chiudersi. */
	float Attack = 0.025f;
	float Release = 0.08f;

	/** Il volume adesso (ampiezza lineare, 0..1), DeltaSeconds dopo l'ultima volta: dà l'apertura, da 0 a 1. */
	float Update(float Level, float DeltaSeconds);
	/** L'apertura che quel volume vorrebbe, senza il tempo per arrivarci. */
	float Target(float Level) const;
	float GetOpening() const { return Opening; }
	void Reset() { Opening = 0.f; }

	/** Il valore efficace di un suono a pezzi di Seconds secondi: per seguirlo senza suonarlo (prove, anteprime). */
	static TArray<float> Envelope(TConstArrayView<float> Samples, int32 SampleRate, float Seconds);

private:
	float Opening = 0.f;
};

/**
 * Apre la bocca di un personaggio col volume della sua voce: quello che gli dà chi lo sa (SetLevel, la voce in rete)
 * o quello di un suono che sta suonando (ListenTo). Senza volume per un po' la bocca si chiude.
 */
UCLASS(ClassGroup = (VoxShow), meta = (BlueprintSpawnableComponent))
class VOXSHOW_API UVoxMouthComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UVoxMouthComponent();

	/** La forma da aprire: quella dei personaggi di Astra (compito 006). */
	UPROPERTY(EditAnywhere, Category = "VoxShow")
	FName MorphName = TEXT("BoccaAperta");

	/** Il corpo con la forma; senza, il primo corpo con le ossa del proprietario. */
	void SetFace(USkeletalMeshComponent* InFace);
	/** Il volume adesso, in ampiezza lineare; vale per un decimo di secondo, poi si torna al silenzio. */
	void SetLevel(float InLevel);
	/** Segue il volume di questo suono mentre suona (l'inviluppo del mixer). */
	void ListenTo(UAudioComponent* Audio);
	/** Tiene la bocca aperta così, senza seguire niente (le foto); un valore negativo torna a seguire il volume. */
	void Hold(float InOpening);
	float GetOpening() const { return Follower.GetOpening(); }
	/** L'ultimo volume arrivato dall'audio (0..1), e da quanti secondi; -1 se non è mai arrivato niente. */
	float GetLevel() const { return Level; }
	double GetLevelAge() const { return LevelTime < 0.0 ? -1.0 : FPlatformTime::Seconds() - LevelTime; }

	FVoxMouthFollower Follower;

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

protected:
	virtual void BeginPlay() override;

private:
	void OnEnvelope(const UAudioComponent* Audio, const USoundWave* Wave, float Value);
	void Apply();

	TWeakObjectPtr<USkeletalMeshComponent> Face;
	float Level = 0.f;
	double LevelTime = -1.0;
	float Held = -1.f;
};
