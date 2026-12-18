#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Scene/VoxComputerPage.h"
#include "VoxComputer.generated.h"

class AVoxPlayerController;
class AVoxRoom;
class SVoxComputerScreen;
class UCameraComponent;
class UStaticMeshComponent;
class UWidgetComponent;
class UWidgetInteractionComponent;

/**
 * Il computer della stanza di doppiaggio (compito 026): lo schermo del SM_Computer di Astra diventa un'interfaccia fatta
 * dal codice (SVoxComputerScreen, con i token di Data/ui-token.json) da cui si sceglie la scena, si prendono e si danno
 * i personaggi, si sceglie il timer e si dà il via.
 *
 * Ogni PC mette i suoi computer da solo, uno per stanza (UVoxDubbing, con le postazioni): non è replicato. Lo schermo
 * mostra la serata vista da questo PC (VoxComputer::MakePage) e le richieste vanno all'host come dalla console.
 * Con E davanti allo schermo la vista si avvicina e il puntatore clicca sullo schermo stesso (un
 * UWidgetInteractionComponent con il punto calcolato qui); E, Esc o un passo fanno tornare a camminare.
 */
UCLASS(NotPlaceable, Transient)
class VOXSHOW_API AVoxComputer : public AActor
{
	GENERATED_BODY()

public:
	AVoxComputer();

	/** Il vetro dello schermo nel modello (Modelli/Stanze/SM_Computer.py), in cm. */
	static constexpr float ScreenWidth = 60.f;
	static constexpr float ScreenHeight = 33.75f;
	/** Quanti pixel ha l'interfaccia: i token valgono come su uno schermo da 1600 × 900. */
	static constexpr int32 PixelsX = 1600;
	static constexpr int32 PixelsY = 900;
	/** Da quanto lontano si usa, dagli occhi al centro dello schermo. */
	static constexpr float Reach = 220.f;

	/** Un computer per ogni stanza di doppiaggio che ha dentro uno e un solo SM_Computer. Dice quanti ne ha messi. */
	static int32 Furnish(UWorld& World);

	/** Il computer davanti a chi gioca su questo PC, se ne guarda uno da vicino. */
	static AVoxComputer* FindLookedAt(const APlayerController& Controller);

	static AVoxComputer* FindInRoom(UWorld& World, FName RoomId);

	FName GetRoomId() const { return RoomId; }
	FVector GetScreenCenter() const;
	/** Verso dove guarda lo schermo. */
	FVector GetScreenNormal() const;
	const FVoxComputerPage& GetPage() const { return Page; }
	bool IsInUse() const { return User.IsValid(); }

	/**
	 * Con E: se chi gioca è abbastanza vicino e il computer è suo (o libero), la vista va sullo schermo
	 * (AVoxPlayerController::EnterComputer). Vuoto se si usa, altrimenti il perché.
	 */
	FString Begin(AVoxPlayerController& Controller);

	/** Lo chiama il controller quando si torna a camminare. */
	void Finish();

	/** Mette la vista davanti allo schermo, alla distanza giusta per vederlo tutto in una finestra larga Aspect volte l'altezza. */
	void AimView(float Aspect);

	/**
	 * Per le prove: clicca il pulsante con il puntatore, passando dallo schermo come il mouse (tre fotogrammi: il
	 * puntatore va sul pulsante, si preme, si lascia). Falso se il pulsante non c'è o un clic è già in corso.
	 */
	bool Click(const FString& Id);
	bool IsClicking() const { return !ClickId.IsEmpty(); }

	virtual void Tick(float DeltaSeconds) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void Fit(const UStaticMeshComponent& Computer, const AVoxRoom& Room);
	void Refresh();
	void Press(const FVoxComputerButton& Button);
	FText GetTimeLeft() const;
	/** Il punto del mondo che sta a quel pixel dello schermo. */
	FVector PixelToWorld(const FVector2D& Pixel) const;
	/** Il puntatore in un punto del mondo sul piano dello schermo; bOn falso: fuori dallo schermo. */
	void PointAt(const FVector& From, const FVector& At, bool bOn);
	void FollowMouse();
	void StepClick();
	void SetRedraw(bool bLive);

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<USceneComponent> Root;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UWidgetComponent> Screen;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UWidgetInteractionComponent> Pointer;

	UPROPERTY(VisibleAnywhere)
	TObjectPtr<UCameraComponent> View;

	TSharedPtr<SVoxComputerScreen> Widget;
	FName RoomId;
	TWeakObjectPtr<AVoxPlayerController> User;
	FVoxComputerPage Page;
	/** Il personaggio aperto dall'host e i minuti scelti, solo su questo schermo. */
	FString Selected;
	bool bFitRoom = false;
	FBox RoomBounds = FBox(ForceInit);
	int32 Minutes = 0;
	int32 SeenRev = -1;
	double LastRefresh = 0.0;
	/** Il clic delle prove: quale pulsante e a che fotogramma è. */
	FString ClickId;
	int32 ClickStep = 0;
	bool bWasLookedAt = false;
};
