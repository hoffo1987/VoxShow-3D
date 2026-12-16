#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Math/RandomStream.h"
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
	float Release = 0.042f;

	/** Il volume adesso (ampiezza lineare, 0..1), DeltaSeconds dopo l'ultima volta: dà l'apertura, da 0 a 1. */
	float Update(float Level, float DeltaSeconds);
	/** L'apertura che quel volume vorrebbe, senza il tempo per arrivarci. */
	float Target(float Level) const;
	float GetOpening() const { return Opening; }
	void Reset() { Opening = 0.f; }

	/** Valore efficace del PCM prima del mixer. I canali interlacciati contribuiscono tutti all'energia. */
	static TArray<float> Envelope(TConstArrayView<float> Samples, int32 SampleRate, float Seconds, int32 Channels = 1);

private:
	float Opening = 0.f;
};

/** Inviluppo salvato insieme al personaggio di prova. In gioco non serve decodificare la voce una seconda volta. */
USTRUCT()
struct VOXSHOW_API FVoxMouthTrack
{
	GENERATED_BODY()

#if WITH_EDITOR
	void BuildFromWave(const USoundWave* Wave);
#endif
	void Build(TConstArrayView<float> Samples, int32 SampleRate, int32 Channels = 1);
	float LevelAt(double Seconds, bool bLoop) const;
	double GetDuration() const { return Duration; }

private:
	UPROPERTY()
	TArray<float> Levels;

	UPROPERTY()
	double Duration = 0.0;

	UPROPERTY()
	double Step = 0.0;
};

/** Riceve il livello della voce in rete (SetLevel) oppure segue la posizione di una registrazione (ListenTo). */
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
	/** Chiamare prima di Play. Con nullptr interrompe la lettura e torna a SetLevel. */
	void ListenTo(UAudioComponent* Audio, const FVoxMouthTrack& Track);
	/** Per le foto tiene la bocca aperta così e il resto del viso a riposo. Un valore negativo riprende la mimica. */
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
	void OnProgress(const UAudioComponent* Audio, const USoundWave* Wave, float Percent);
	void Apply();
	void ResetExpression();
	void UpdateExpression(float DeltaTime);

	// Solo sul viso 03. Il ritmo di palpebre e sguardo è locale e ripetibile per personaggio.
	FRandomStream ExpressionRandom;
	FVector2f Gaze = FVector2f::ZeroVector;
	FVector2f GazeTarget = FVector2f::ZeroVector;
	float BlinkTime = 0.f;
	float FixationTime = 0.f;
	float Emphasis = 0.f;
	float Travel = 0.f;
	float Stride = 0.f;
	float Effort = 0.f;
	float PreviousSpeed = 0.f;
	float SprintSeconds = 0.f;
	float LongRun = 0.f;
	float BrakeTime = 1.f;
	float BrakeStrength = 0.f;
	float StepSide = 0.f;
	float ReversalTime = 1.f;
	FVector LastDirection = FVector::ZeroVector;
	float QuietTime = 1.f;
	float AccentTime = 1.f;
	float Smile = 0.f;
	bool bPhraseStart = false;
	bool bAccentReady = true;
	bool bHasExpression = false;

	TWeakObjectPtr<UAudioComponent> Voice;
	FVoxMouthTrack Playback;
	double Position = 0.0;
	float LastPercent = -1.f;
	bool bPositionUpdated = false;
	bool bLoop = false;
	TWeakObjectPtr<USkeletalMeshComponent> Face;
	float Level = 0.f;
	double LevelTime = -1.0;
	float Held = -1.f;
};
