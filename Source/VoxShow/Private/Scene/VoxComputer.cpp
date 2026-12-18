#include "Scene/VoxComputer.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/WidgetComponent.h"
#include "Components/WidgetInteractionComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxDubbing.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/Pawn.h"
#include "HAL/PlatformTime.h"
#include "InputCoreTypes.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxCinema.h"
#include "UI/SVoxComputerScreen.h"
#include "UObject/UObjectIterator.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

namespace VoxComputerLook
{
	const FName ComputerMesh(TEXT("SM_Computer"));
	const FName DubbingKind(TEXT("dubbing"));
	/**
	 * Il vetro nel modello di Astra (Modelli/Stanze/SM_Computer.py): centro a 31 cm d'altezza, faccia davanti a
	 * 3,225 cm dal centro del modello. Blender guarda verso −Y, Unreal (l'FBX importato) verso +Y.
	 */
	constexpr float GlassHeight = 31.f;
	constexpr float GlassFront = 3.225f;
	/** L'interfaccia sta mezzo centimetro davanti al vetro. */
	constexpr float ScreenGap = 0.5f;
	const FName ScreenSocket(TEXT("Schermo"));
	/** La vista quando si usa: campo orizzontale e quanto spazio intorno allo schermo. */
	constexpr float ViewFov = 50.f;
	constexpr float ViewMargin = 1.08f;
	/** Quanto spesso si rifà la pagina e si ridisegna uno schermo che nessuno usa da qui. */
	constexpr double RefreshEvery = 0.25;
	constexpr float IdleRedraw = 0.5f;
	/** Lo schermo si guarda se lo sguardo lo prende, con questo margine intorno (cm). */
	constexpr float LookMargin = 12.f;
	/** Mezzo metro più in là della portata si smette di usarlo (spinti via). */
	constexpr float LeaveDistance = 50.f;
}

AVoxComputer::AVoxComputer()
{
	using namespace VoxComputerLook;
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = false;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Radice"));
	RootComponent = Root;

	Screen = CreateDefaultSubobject<UWidgetComponent>(TEXT("Schermo"));
	Screen->SetupAttachment(Root);
	Screen->SetWidgetSpace(EWidgetSpace::World);
	Screen->SetDrawSize(FVector2D(PixelsX, PixelsY));
	Screen->SetPivot(FVector2D(0.5f, 0.5f));
	Screen->SetBlendMode(EWidgetBlendMode::Opaque);
	Screen->SetTwoSided(false);
	Screen->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Screen->SetGenerateOverlapEvents(false);
	Screen->SetCastShadow(false);
	Screen->SetRelativeScale3D(FVector(ScreenWidth / PixelsX));

	Pointer = CreateDefaultSubobject<UWidgetInteractionComponent>(TEXT("Puntatore"));
	Pointer->SetupAttachment(Root);
	Pointer->InteractionSource = EWidgetInteractionSource::Custom;
	Pointer->bShowDebug = false;
	Pointer->PrimaryComponentTick.bStartWithTickEnabled = false;

	View = CreateDefaultSubobject<UCameraComponent>(TEXT("Vista"));
	View->SetupAttachment(Root);
	View->SetFieldOfView(ViewFov);
	View->bConstrainAspectRatio = false;
	// Lo schermo si legge con i colori dei token: esposizione manuale a 1 (senza correzione: misurato sulle foto, con
	// +2,47 i colori venivano 5,5 volte più chiari), senza la curva del tonemapper, il bagliore e la vignettatura. Con
	// l'esposizione automatica, guardando da vicino una pagina scura, lo schermo diventava sempre più chiaro.
	FPostProcessSettings& Look = View->PostProcessSettings;
	Look.bOverride_AutoExposureMethod = true;
	Look.AutoExposureMethod = AEM_Manual;
	Look.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
	Look.AutoExposureApplyPhysicalCameraExposure = false;
	Look.bOverride_AutoExposureBias = true;
	Look.AutoExposureBias = 0.f;
	Look.bOverride_ToneCurveAmount = true;
	Look.ToneCurveAmount = 0.f;
	Look.bOverride_LocalExposureHighlightContrastScale = true;
	Look.LocalExposureHighlightContrastScale = 1.f;
	Look.bOverride_LocalExposureShadowContrastScale = true;
	Look.LocalExposureShadowContrastScale = 1.f;
	Look.bOverride_BloomIntensity = true;
	Look.BloomIntensity = 0.f;
	Look.bOverride_VignetteIntensity = true;
	Look.VignetteIntensity = 0.f;
	Look.bOverride_FilmGrainIntensity = true;
	Look.FilmGrainIntensity = 0.f;
	View->PostProcessBlendWeight = 1.f;
}

int32 AVoxComputer::Furnish(UWorld& World)
{
	using namespace VoxComputerLook;
	TArray<const UStaticMeshComponent*> Computers;
	for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
	{
		const UStaticMeshComponent* Part = *It;
		if (IsValid(Part) && !Part->IsTemplate() && Part->GetWorld() == &World && Part->GetStaticMesh()
			&& Part->GetStaticMesh()->GetFName() == ComputerMesh)
		{
			Computers.Add(Part);
		}
	}
	int32 Made = 0;
	for (TActorIterator<AVoxRoom> It(&World); It; ++It)
	{
		if (It->Kind != DubbingKind || FindInRoom(World, It->RoomId))
		{
			continue;
		}
		const FBox Space = It->GetSpaceBounds();
		const UStaticMeshComponent* Found = nullptr;
		int32 Inside = 0;
		for (const UStaticMeshComponent* Part : Computers)
		{
			if (Space.IsInsideOrOn(Part->GetComponentLocation()))
			{
				Found = Part;
				++Inside;
			}
		}
		if (Inside != 1)
		{
			// Con due non si sa quale usare; senza, la stanza resta senza computer (la console va sempre).
			UE_LOG(LogVoxShow, Display, TEXT("computer: nella stanza %s ci sono %d SM_Computer, niente schermo"), *It->RoomId.ToString(), Inside);
			continue;
		}
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		if (AVoxComputer* Computer = World.SpawnActor<AVoxComputer>(FVector::ZeroVector, FRotator::ZeroRotator, Params))
		{
			Computer->Fit(*Found, **It);
			++Made;
		}
	}
	return Made;
}

AVoxComputer* AVoxComputer::FindInRoom(UWorld& World, FName InRoomId)
{
	for (TActorIterator<AVoxComputer> It(&World); It; ++It)
	{
		if (It->RoomId == InRoomId)
		{
			return *It;
		}
	}
	return nullptr;
}

AVoxComputer* AVoxComputer::FindLookedAt(const APlayerController& Controller)
{
	using namespace VoxComputerLook;
	UWorld* World = Controller.GetWorld();
	if (!World || !Controller.GetPawn())
	{
		return nullptr;
	}
	FVector Eye;
	FRotator Gaze;
	Controller.GetPlayerViewPoint(Eye, Gaze);
	const FVector Dir = Gaze.Vector();
	AVoxComputer* Best = nullptr;
	float BestDistance = Reach;
	for (TActorIterator<AVoxComputer> It(World); It; ++It)
	{
		const FVector Center = It->GetScreenCenter();
		const FVector Normal = It->GetScreenNormal();
		const float Distance = FVector::Dist(Eye, Center);
		const float Facing = FVector::DotProduct(Dir, Normal);
		if (Distance > BestDistance || FVector::DotProduct(Eye - Center, Normal) <= 0.f || Facing > -0.2f
			|| !It->RoomBounds.IsInsideOrOn(Controller.GetPawn()->GetActorLocation()))
		{
			continue;
		}
		const FVector Hit = Eye + Dir * (FVector::DotProduct(Center - Eye, Normal) / Facing);
		const FVector Local = It->GetActorTransform().InverseTransformPositionNoScale(Hit);
		if (FMath::Abs(Local.Y) <= ScreenWidth / 2.f + LookMargin && FMath::Abs(Local.Z) <= ScreenHeight / 2.f + LookMargin)
		{
			Best = *It;
			BestDistance = Distance;
		}
	}
	return Best;
}

FVector AVoxComputer::GetScreenCenter() const
{
	return GetActorLocation();
}

FVector AVoxComputer::GetScreenNormal() const
{
	return GetActorForwardVector();
}

void AVoxComputer::Fit(const UStaticMeshComponent& Computer, const AVoxRoom& Room)
{
	using namespace VoxComputerLook;
	RoomId = Room.RoomId;
	RoomBounds = Room.GetSpaceBounds();
	const FTransform Model = Computer.GetComponentTransform();
	// +X del socket esce dal vetro. Nei modelli precedenti lo stesso punto è sulla faccia +Y del monitor.
	const FTransform Glass = Computer.DoesSocketExist(ScreenSocket) ? Computer.GetSocketTransform(ScreenSocket)
		: FTransform(FRotator(0.f, 90.f, 0.f), FVector(0.f, GlassFront, GlassHeight)) * Model;
	SetActorLocationAndRotation(Glass.TransformPosition(FVector(ScreenGap, 0.f, 0.f)), Glass.GetRotation());
	Screen->SetRelativeScale3D(FVector(ScreenWidth * Model.GetScale3D().X / PixelsX));
	const TWeakObjectPtr<AVoxComputer> Weak(this);
	Widget = SNew(SVoxComputerScreen)
		.TimeLeft_Lambda([Weak]() { return Weak.IsValid() ? Weak->GetTimeLeft() : FText::GetEmpty(); })
		.OnPress_Lambda([Weak](const FVoxComputerButton& Button)
		{
			if (Weak.IsValid())
			{
				Weak->Press(Button);
			}
		});
	Screen->SetSlateWidget(Widget);
	SetRedraw(false);
	Pointer->AddTickPrerequisiteActor(this);
	Refresh();
}

void AVoxComputer::AimView(float Aspect)
{
	using namespace VoxComputerLook;
	const float TanX = FMath::Tan(FMath::DegreesToRadians(ViewFov / 2.f));
	const float TanY = TanX / FMath::Max(Aspect, 0.5f);
	const float Distance = FMath::Max(ScreenWidth / 2.f * ViewMargin / TanX, ScreenHeight / 2.f * ViewMargin / TanY);
	View->SetWorldLocationAndRotation(GetScreenCenter() + GetScreenNormal() * Distance,
		FRotationMatrix::MakeFromXZ(-GetScreenNormal(), GetActorUpVector()).Rotator());
}

FString AVoxComputer::Begin(AVoxPlayerController& Controller)
{
	using namespace VoxComputerLook;
	Refresh();
	const APawn* Body = Controller.GetPawn();
	if (!Page.bUsable)
	{
		return Page.Lead;
	}
	if (!Body || !RoomBounds.IsInsideOrOn(Body->GetActorLocation()) || FVector::Dist(Body->GetPawnViewLocation(), GetScreenCenter()) > Reach)
	{
		return TEXT("Avvicinati al computer.");
	}
	if (FVector::DotProduct(Body->GetActorLocation() - GetScreenCenter(), GetScreenNormal()) <= 0.f)
	{
		return TEXT("Mettiti davanti allo schermo.");
	}
	if (User.IsValid() && User.Get() != &Controller)
	{
		return TEXT("Il computer è già in uso.");
	}
	User = &Controller;
	LastRefresh = 0.0;
	Pointer->SetComponentTickEnabled(true);
	SetRedraw(true);
	Controller.EnterComputer(*this);
	UE_LOG(LogVoxShow, Display, TEXT("computer: uso il computer della stanza %s"), *RoomId.ToString());
	return FString();
}

void AVoxComputer::Finish()
{
	if (!User.IsValid())
	{
		return;
	}
	User.Reset();
	LastRefresh = 0.0;
	Pointer->ReleasePointerKey(EKeys::LeftMouseButton);
	PointAt(GetScreenCenter() + GetScreenNormal(), GetScreenCenter(), false);
	if (ClickId.IsEmpty())
	{
		Pointer->SetComponentTickEnabled(false);
	}
	SetRedraw(false);
	UE_LOG(LogVoxShow, Display, TEXT("computer: lascio il computer della stanza %s"), *RoomId.ToString());
}

void AVoxComputer::SetRedraw(bool bLive)
{
	Screen->SetRedrawTime(bLive ? 0.f : VoxComputerLook::IdleRedraw);
}

void AVoxComputer::Refresh()
{
	LastRefresh = FPlatformTime::Seconds();
	UVoxEveningClient* Client = UVoxEveningClient::Get(this);
	FVoxComputerInput In;
	In.View = Client ? Client->GetView() : nullptr;
	if (In.View && In.View->Phase == EVoxEveningPhase::Proiezione)
	{
		const auto* Cinema = GetWorld()->GetSubsystem<UVoxCinema>();
		In.bFilmEnded = Cinema && Cinema->GetShownPlay() == In.View->ShowPlay && Cinema->HasEnded();
	}
	In.Me = Client && In.View ? Client->GetMyKey() : FString();
	In.Room = RoomId.ToString();
	In.bInUse = IsInUse();
	In.bFitRoom = bFitRoom;
	if (In.View && (In.View->Phase != EVoxEveningPhase::Attesa || Page.SceneKey != In.View->Scene.Key || !In.View->Scene.HasCharacter(Selected)))
	{
		Selected.Reset();
	}
	In.Selected = Selected;
	In.Minutes = Minutes;
	const FVoxEveningPlayer* Me = In.View ? In.View->FindPlayer(In.Me) : nullptr;
	// Solo lo schermo dell'host in attesa usa l'archivio. Evita otto scansioni a ogni aggiornamento.
	if (Me && Me->bHost && Me->Room == In.Room && In.View->Phase == EVoxEveningPhase::Attesa)
	{
		if (const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(this))
		{
			for (const FVoxDubPack& Pack : Packs->GetPacks())
			{
				int32 Voices = 0;
				if (In.bFitRoom)
				{
					for (const FVoxPackCharacter& Speaker : Pack.Characters)
					{
						Voices += Speaker.Lines > 0 ? 1 : 0;
					}
				}
				In.Packs.Add({ Pack.Key, Pack.Title, Pack.Clips.Num(), Pack.Characters.Num(), Voices });
			}
		}
		In.ScenePackKey = In.View->Scene.Key;
	}
	if (Me && Me->Room == In.Room && Me->Lines > 0 && !Me->bDone)
	{
		if (const UVoxDubbing* Dubbing = UVoxDubbing::Get(this))
		{
			const FVoxDubDesk& Desk = Dubbing->GetDesk();
			if (Desk.IsBusy())
			{
				In.WaitForTake = TEXT("Aspetta la fine della registrazione.");
			}
			else if (Desk.HasUnsent())
			{
				In.WaitForTake = TEXT("Aspetta che le take arrivino all'host.");
				const TArray<FVoxDubLine>& Lines = Desk.GetLines();
				const int32 Missing = Lines.IndexOfByPredicate([](const FVoxDubLine& Line)
				{
					return Line.State == EVoxDubTake::Pending || Line.State == EVoxDubTake::Failed;
				});
				if (Missing != INDEX_NONE)
				{
					In.WaitForTake = FString::Printf(TEXT("Torna alla battuta %d e premi Invio per mandare la take."), Missing + 1);
				}
			}
		}
	}
	SeenRev = In.View ? In.View->Rev : -1;
	Page = VoxComputer::MakePage(In);
	if (Widget.IsValid())
	{
		Widget->SetPage(Page);
	}
}

FText AVoxComputer::GetTimeLeft() const
{
	const AGameStateBase* State = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!State || Page.TimerEnd <= 0.0)
	{
		return FText::GetEmpty();
	}
	const int32 Left = FMath::Max(0, FMath::CeilToInt(static_cast<float>(Page.TimerEnd - State->GetServerWorldTimeSeconds())));
	return FText::FromString(FString::Printf(TEXT("%02d:%02d"), Left / 60, Left % 60));
}

void AVoxComputer::Press(const FVoxComputerButton& Button)
{
	const FVoxComputerButton* Active = Page.FindButton(Button.Id);
	if (!IsInUse() || !Page.bUsable || !Active || !Active->bEnabled || Button.N != Active->N)
	{
		return;
	}
	UE_LOG(LogVoxShow, Display, TEXT("computer: clic su «%s» (%s) nella stanza %s"), *Button.Label, *Button.Id, *RoomId.ToString());
	switch (Button.Do)
	{
	case EVoxComputerDo::Select:
		Selected = Selected == Button.A ? FString() : Button.A;
		break;
	case EVoxComputerDo::Timer:
		Minutes = Button.N;
		break;
	case EVoxComputerDo::FitRoom:
		bFitRoom = !bFitRoom;
		break;
	case EVoxComputerDo::TakeAll:
	case EVoxComputerDo::LeaveAll:
	case EVoxComputerDo::ClearCast:
		if (UVoxEveningClient* Client = UVoxEveningClient::Get(this))
		{
			const FVoxEveningView* Current = Client->GetView();
			if (Current && Current->Scene.Key == Page.SceneKey)
			{
				const auto Ask = Button.Do == EVoxComputerDo::TakeAll ? EVoxEveningAsk::Prendo : EVoxEveningAsk::Lascio;
				for (const FString& Name : VoxComputer::CastTargets(*Current, Client->GetMyKey(), Button.Do))
				{
					Client->Ask(Ask, Name);
				}
				Selected.Reset();
			}
		}
		break;
	case EVoxComputerDo::Distribute:
		if (UVoxEveningClient* Client = UVoxEveningClient::Get(this))
		{
			// Il calcolo precede le richieste perché sull'host ogni assegnazione aggiorna subito lo stato.
			const FVoxEveningView* Current = Client->GetView();
			const FVoxEveningPlayer* Me = Current ? Current->FindPlayer(Client->GetMyKey()) : nullptr;
			if (Me && Me->bHost && Current->Scene.Key == Page.SceneKey)
			{
				for (const FVoxEveningPair& Pair : VoxComputer::Distribute(*Current))
				{
					Client->Ask(EVoxEveningAsk::Assegna, Pair.A, Pair.B);
				}
				Selected.Reset();
			}
		}
		break;
	case EVoxComputerDo::Ask:
		if (UVoxEveningClient* Client = UVoxEveningClient::Get(this))
		{
			if (Button.Ask == EVoxEveningAsk::Finito || Button.Ask == EVoxEveningAsk::NonFinito)
			{
				if (UVoxDubbing* Dubbing = UVoxDubbing::Get(this))
				{
					Dubbing->SetDoneFromComputer(Button.Ask == EVoxEveningAsk::Finito);
				}
			}
			else
			{
				Client->Ask(Button.Ask, Button.A, Button.B, Button.N);
			}
		}
		if (Button.Ask == EVoxEveningAsk::Assegna)
		{
			Selected.Reset();
		}
		break;
	}
	// Lo schermo si rifà al prossimo fotogramma, non dentro il clic del suo pulsante.
	LastRefresh = 0.0;
}

FVector AVoxComputer::PixelToWorld(const FVector2D& Pixel) const
{
	// L'inverso di UWidgetComponent::GetLocalHitLocation, che è lineare sul piano del widget: si misura dove vanno il
	// centro e un centimetro in Y e in Z, e si torna indietro.
	const FTransform& Plane = Screen->GetComponentTransform();
	FVector2D Middle;
	FVector2D AlongY;
	FVector2D AlongZ;
	Screen->GetLocalHitLocation(Plane.TransformPosition(FVector::ZeroVector), Middle);
	Screen->GetLocalHitLocation(Plane.TransformPosition(FVector(0.0, 1.0, 0.0)), AlongY);
	Screen->GetLocalHitLocation(Plane.TransformPosition(FVector(0.0, 0.0, 1.0)), AlongZ);
	const double PerY = AlongY.X - Middle.X;
	const double PerZ = AlongZ.Y - Middle.Y;
	if (FMath::IsNearlyZero(PerY) || FMath::IsNearlyZero(PerZ))
	{
		return GetScreenCenter();
	}
	return Plane.TransformPosition(FVector(0.0, (Pixel.X - Middle.X) / PerY, (Pixel.Y - Middle.Y) / PerZ));
}

void AVoxComputer::PointAt(const FVector& From, const FVector& At, bool bOn)
{
	FVector Dir = At - From;
	if (!Dir.Normalize())
	{
		Dir = -GetScreenNormal();
	}
	FHitResult Hit;
	Hit.bBlockingHit = bOn;
	Hit.Component = Screen;
	Hit.Location = At;
	Hit.ImpactPoint = At;
	Hit.Normal = GetScreenNormal();
	Hit.ImpactNormal = GetScreenNormal();
	Hit.TraceStart = From;
	Hit.TraceEnd = From + Dir * (Reach * 2.f);
	Hit.Distance = FVector::Dist(From, At);
	Pointer->SetCustomHitResult(Hit);
}

void AVoxComputer::FollowMouse()
{
	AVoxPlayerController* Controller = User.Get();
	FVector From;
	FVector Dir;
	if (!Controller || !Controller->DeprojectMousePositionToWorld(From, Dir))
	{
		Pointer->ReleasePointerKey(EKeys::LeftMouseButton);
		return;
	}
	const FVector Center = GetScreenCenter();
	const FVector Normal = GetScreenNormal();
	const double Toward = FVector::DotProduct(Dir, Normal);
	bool bOn = false;
	FVector At = From;
	if (Toward < -UE_KINDA_SMALL_NUMBER)
	{
		At = From + Dir * (FVector::DotProduct(Center - From, Normal) / Toward);
		const FVector Local = GetActorTransform().InverseTransformPositionNoScale(At);
		bOn = FMath::Abs(Local.Y) <= ScreenWidth / 2.f && FMath::Abs(Local.Z) <= ScreenHeight / 2.f;
	}
	PointAt(From, At, bOn);
	if (bOn && Controller->WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		Pointer->PressPointerKey(EKeys::LeftMouseButton);
	}
	if (Controller->WasInputKeyJustReleased(EKeys::LeftMouseButton))
	{
		Pointer->ReleasePointerKey(EKeys::LeftMouseButton);
	}
	const float Wheel = (Controller->WasInputKeyJustPressed(EKeys::MouseScrollUp) ? 1.f : 0.f)
		- (Controller->WasInputKeyJustPressed(EKeys::MouseScrollDown) ? 1.f : 0.f);
	if (Wheel != 0.f)
	{
		Pointer->ScrollWheel(Wheel);
	}
}

bool AVoxComputer::Click(const FString& Id)
{
	const FVoxComputerButton* Button = Page.FindButton(Id);
	if (!IsInUse() || !ClickId.IsEmpty() || !Widget.IsValid() || !Button || !Button->bEnabled)
	{
		return false;
	}
	ClickId = Id;
	ClickStep = 0;
	Widget->Reveal(Id);
	Pointer->SetComponentTickEnabled(true);
	return true;
}

void AVoxComputer::StepClick()
{
	const TSharedPtr<SWidget> Target = Widget.IsValid() ? Widget->FindButton(ClickId) : nullptr;
	if (!Target.IsValid())
	{
		// Succede dopo la pressione, quando il clic cambia la pagina (prendo diventa lascio): si rilascia e basta.
		if (ClickStep <= 2)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("computer: il pulsante %s non c'è più"), *ClickId);
		}
		Pointer->ReleasePointerKey(EKeys::LeftMouseButton);
		ClickId.Reset();
		if (!User.IsValid())
		{
			Pointer->SetComponentTickEnabled(false);
		}
		return;
	}
	switch (ClickStep++)
	{
	case 0:
		// Un fotogramma per disegnare l'elenco scorso fino al pulsante.
		break;
	case 1:
	{
		const FVector2D Middle = Target->GetTickSpaceGeometry().GetAbsolutePositionAtCoordinates(FVector2D(0.5, 0.5));
		const FVector At = PixelToWorld(Middle);
		FVector2D Back;
		Screen->GetLocalHitLocation(At, Back);
		UE_LOG(LogVoxShow, Display, TEXT("computer: il puntatore va su %s, al pixel %.0f, %.0f dello schermo (ritorna a %.0f, %.0f)"),
			*ClickId, Middle.X, Middle.Y, Back.X, Back.Y);
		PointAt(At + GetScreenNormal() * 60.f, At, true);
		break;
	}
	case 2:
		if (!Pointer->IsOverInteractableWidget())
		{
			UE_LOG(LogVoxShow, Warning, TEXT("computer: sotto il puntatore non c'è il pulsante %s"), *ClickId);
		}
		Pointer->PressPointerKey(EKeys::LeftMouseButton);
		break;
	default:
		Pointer->ReleasePointerKey(EKeys::LeftMouseButton);
		ClickId.Reset();
		if (!User.IsValid())
		{
			Pointer->SetComponentTickEnabled(false);
		}
		break;
	}
}

void AVoxComputer::Tick(float DeltaSeconds)
{
	using namespace VoxComputerLook;
	Super::Tick(DeltaSeconds);
	const UVoxEveningClient* Client = UVoxEveningClient::Get(this);
	const FVoxEveningView* EveningView = Client ? Client->GetView() : nullptr;
	if (FPlatformTime::Seconds() - LastRefresh >= RefreshEvery || (EveningView ? EveningView->Rev : -1) != SeenRev)
	{
		Refresh();
	}
	if (!ClickId.IsEmpty())
	{
		StepClick();
	}
	else if (AVoxPlayerController* Controller = User.Get())
	{
		const APawn* Body = Controller->GetPawn();
		if (!Body || !Page.bUsable || !RoomBounds.IsInsideOrOn(Body->GetActorLocation())
			|| FVector::Dist(Body->GetPawnViewLocation(), GetScreenCenter()) > Reach + LeaveDistance)
		{
			Controller->LeaveComputer();
			return;
		}
		FollowMouse();
	}
	// Chi si avvicina e lo guarda sa che si usa con E.
	AVoxPlayerController* Local = Cast<AVoxPlayerController>(GetWorld()->GetFirstPlayerController());
	const bool bLooked = Local && Local->IsLocalController() && !Local->IsMenuOpen() && Page.bUsable && FindLookedAt(*Local) == this;
	if (bLooked && !bWasLookedAt)
	{
		Local->ShowHint(TEXT("Premi E per usare il computer."), 2.5f);
	}
	bWasLookedAt = bLooked;
}

void AVoxComputer::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (AVoxPlayerController* Controller = User.Get())
	{
		Controller->LeaveComputer();
	}
	if (Screen)
	{
		Screen->SetSlateWidget(nullptr);
	}
	Widget.Reset();
	Super::EndPlay(EndPlayReason);
}
