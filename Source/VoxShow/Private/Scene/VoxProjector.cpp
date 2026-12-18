#include "Scene/VoxProjector.h"

#include "Character/VoxGrabComponent.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxGameState.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerState.h"
#include "Net/VoxTakeMail.h"
#include "Scene/VoxCinema.h"
#include "UI/VoxUiTokens.h"

namespace
{
	bool CanReplay(const FVoxEveningView& View, const UVoxCinema* Cinema)
	{
		return !View.bShowWaiting && (View.ShowStart <= 0. ||
			(Cinema && Cinema->GetShownPlay() == View.ShowPlay && Cinema->HasEnded()));
	}
}

AVoxReel::AVoxReel()
{
	auto* Box = CreateDefaultSubobject<UBoxComponent>(TEXT("Mozzo"));
	SetRootComponent(Box);
	Box->InitBoxExtent({3,20.5,20.5});
	Box->SetCanEverAffectNavigation(false);
	Box->SetGenerateOverlapEvents(false);
	Box->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Box->SetCollisionResponseToAllChannels(ECR_Ignore);
	Box->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	Box->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Block);
	Box->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
	Box->CanCharacterStepUpOn = ECB_No;
}

void AVoxReel::Place(const FTransform& Pose, bool bOnStand)
{
	SetActorEnableCollision(bOnStand);
	SetActorTransform(Pose);
	if (!GetRootComponent()->IsVisible()) { GetRootComponent()->SetVisibility(true, true); }
}

void AVoxReel::PutAway()
{
	SetActorEnableCollision(false);
	GetRootComponent()->SetVisibility(false, true);
}

AVoxProjector::AVoxProjector()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Proiettore")));
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
}

void AVoxProjector::Install(UStaticMeshComponent& Unit, UStaticMeshComponent& Feed, USceneComponent& Takeup,
	UTextRenderComponent& Sign, const FVector& Stand)
{
	UWorld* World = Unit.GetWorld();
	auto* Projector = World->SpawnActor<AVoxProjector>(Unit.GetComponentLocation(), Unit.GetComponentRotation());
	if (!Projector) { return; }
	Projector->Reel = World->SpawnActor<AVoxReel>(Stand, FRotator(0,90,0));
	if (!Projector->Reel) { Projector->Destroy(); return; }
	Projector->Machine = &Unit;
	Projector->Film = &Feed;
	Projector->Winder = &Takeup;
	Projector->Panel = &Sign;
	Projector->Bench = Stand;
	// Si sposta l'intero gruppo della bobina superiore della cabina, pellicola compresa.
	Feed.GetAttachParent()->AttachToComponent(Projector->Reel->GetRootComponent(), FAttachmentTransformRules::SnapToTargetIncludingScale);
	Projector->Reel->PutAway();
}

AVoxProjector* AVoxProjector::Find(UWorld* World)
{
	for (TActorIterator<AVoxProjector> It(World); It; ++It)
	{
		if (IsValid(It->Machine)) { return *It; }
	}
	return nullptr;
}

FVector AVoxProjector::Target(bool bMount) const
{
	return bMount ? Machine->GetSocketLocation(TEXT("Rullo")) : Bench;
}

bool AVoxProjector::IsMounted() const
{
	return Film->IsVisible() && Film->GetSocketLocation(TEXT("Presa")).Equals(Target(true), .1);
}

bool AVoxProjector::IsCarrying(const APawn& Player)
{
	const auto* State = Player.GetWorld()->GetGameState<AVoxGameState>();
	if (!State || !State->GetEvening().bReelHeld) { return false; }
	const auto* Person = State->GetEvening().FindPlayer(UVoxTakeMail::PlayerKey(Player.GetPlayerState()));
	return Person && Person->bHost && Person->bHere;
}

FTransform AVoxProjector::Hand(const APawn& Player)
{
	if (Player.IsLocallyControlled())
	{
		const FRotator View = Player.GetViewRotation();
		return FTransform(View.Quaternion() * FRotator(0,146,0).Quaternion(),
			Player.GetPawnViewLocation() + View.RotateVector({58,32,-32}));
	}
	return FTransform(FRotator(0,146,0), FVector(44,25,30)) * Player.GetActorTransform();
}

bool AVoxProjector::InReach(const AVoxPlayerController& PC, bool bMount) const
{
	const APawn* Body = PC.GetPawn();
	if (!Body || PC.IsMenuOpen()) { return false; }
	const FVector Eyes = Body->GetPawnViewLocation();
	const FVector Point = Target(bMount);
	const FVector Delta = Point - Eyes;
	const double Ahead = FVector::DotProduct(Delta, PC.GetControlRotation().Vector());
	if (Ahead <= 0. || Delta.SizeSquared() > FMath::Square(170.) ||
		Delta.SizeSquared() - Ahead * Ahead > FMath::Square(26.)) { return false; }
	// Si controllano gli occhi del personaggio anche sul server. L'anta,
	// il fondo del banco e la scala chiusa non consentono prese attraverso i muri.
	FHitResult Hit;
	FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxReelReach), false, Body);
	Query.AddIgnoredActor(Reel);
	return !GetWorld()->LineTraceSingleByChannel(Hit, Eyes, Point, ECC_Camera, Query)
		|| (bMount && Hit.GetComponent() == Machine && Hit.ImpactPoint.Equals(Point, 30.));
}

bool AVoxProjector::CanUse(const AVoxPlayerController& PC, bool bMount) const
{
	if (!InReach(PC, bMount)) { return false; }
	const auto* Grab = PC.GetPawn()->FindComponentByClass<UVoxGrabComponent>();
	return !Grab || !Grab->Held();
}

bool AVoxProjector::Interact(AVoxPlayerController& PC)
{
	auto* World = PC.GetWorld();
	const auto* State = World->GetGameState<AVoxGameState>();
	if (!State) { return false; }
	const auto& View = State->GetEvening();
	const bool bMounted = View.Phase == EVoxEveningPhase::Proiezione;
	if (!bMounted && View.Phase != EVoxEveningPhase::Rullo) { return false; }
	const auto* Unit = Find(World);
	const bool bAtMachine = bMounted || View.bReelHeld;
	if (!Unit || !Unit->InReach(PC, bAtMachine)) { return false; }
	if (!PC.HasAuthority())
	{
		PC.ShowHint(TEXT("Al rullo pensa l'host. La platea è giù per le scale."));
	}
	else if (bMounted)
	{
		if (CanReplay(View, World->GetSubsystem<UVoxCinema>()))
		{
			PC.ServerEvening(EVoxEveningAsk::Rivedi, {}, {}, 0);
		}
		else
		{
			PC.ShowHint(View.bShowWaiting ? TEXT("Il rullo è montato. Partiamo appena tutti sono pronti, entro un minuto.")
				: TEXT("Proiezione in corso. Dal computer puoi fermarla o rivederla."));
		}
	}
	else if (!Unit->CanUse(PC, bAtMachine))
	{
		PC.ShowHint(TEXT("Premi F per posare l'oggetto prima di prendere il rullo."));
	}
	else
	{
		PC.ServerEvening(bAtMachine ? EVoxEveningAsk::Proietta : EVoxEveningAsk::PrendiRullo, View.ReelPrint, {}, 0);
	}
	return true;
}

void AVoxProjector::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	auto* World = GetWorld();
	const auto* State = World->GetGameState<AVoxGameState>();
	if (!State || !IsValid(Machine) || !IsValid(Reel)) { return; }
	const auto& View = State->GetEvening();
	auto* PC = Cast<AVoxPlayerController>(World->GetFirstPlayerController());
	const bool bHost = PC && PC->HasAuthority();
	const auto& T = FVoxUiTokens::Get();
	const TCHAR* Label = TEXT("PREPARAZIONE");
	FLinearColor Color = T.TextSecondary;
	FString Message;
	if (View.Phase == EVoxEveningPhase::Rullo)
	{
		if (View.bReelHeld)
		{
			const APawn* Host = nullptr;
			for (const APlayerState* P : State->PlayerArray)
			{
				if (P && P->GetPawn() && IsCarrying(*P->GetPawn())) { Host = P->GetPawn(); break; }
			}
			if (Host) { Reel->Place(Hand(*Host), false); }
			else { Reel->PutAway(); }
			Label = TEXT("IN MANO");
			Message = TEXT("Guarda il perno superiore del proiettore e premi E per montare il rullo.");
		}
		else
		{
			Reel->Place(FTransform(FRotator(0,90,0), Bench), true);
			Label = TEXT("RULLO PRONTO");
			Message = TEXT("Il rullo è in cabina. Guardalo sul banco e premi E per prenderlo.");
		}
		Color = T.Action;
		if (!bHost) { Message = TEXT("Rullo pronto. Scendi in platea, al proiettore pensa l'host."); }
		else if (InReach(*PC, View.bReelHeld))
		{
			Message = View.bReelHeld ? TEXT("E   Monta il rullo") : TEXT("E   Prendi il rullo");
		}
	}
	else if (View.Phase == EVoxEveningPhase::Proiezione)
	{
		const auto* Cinema = World->GetSubsystem<UVoxCinema>();
		// 35 mm, 24 fotogrammi al secondo. Ricavare i giri dallo zero del cinema
		// evita di far ripartire le bobine da ferme a chi rientra a film iniziato.
		const double Length = Cinema && Cinema->IsShowing()
			? FMath::Max(0., FPlatformTime::Seconds() - Cinema->GetLocalStart()) * 45.6 : 0.;
		FTransform Hub = Machine->GetSocketTransform(TEXT("Rullo"));
		Hub.ConcatenateRotation(FQuat(FVector::ForwardVector, Length/18.));
		Reel->Place(Hub, true);
		Winder->SetRelativeRotation(FRotator(0,90,FMath::RadiansToDegrees(Length/13.)));
		Color = T.Ready;
		if (View.bShowWaiting)
		{
			int32 Ready = 0, Here = 0;
			for (const auto& Person : View.Players)
			{
				if (Person.bHere) { ++Here; Ready += Person.ReelLoad >= 100; }
			}
			Label = TEXT("CARICAMENTO");
			Color = T.Action;
			Message = FString::Printf(TEXT("Rullo montato   ·   Pronti %d su %d   ·   Si parte entro un minuto"), Ready, Here);
		}
		else if (CanReplay(View, Cinema))
		{
			Label = TEXT("RIGUARDA");
			if (bHost) { Message = InReach(*PC, true) ? TEXT("E   Riguarda") : TEXT("Riguarda dal computer o premi E sul proiettore."); }
		}
		else { Label = TEXT("PROIEZIONE"); }
	}
	else if (Reel->GetRootComponent()->IsVisible())
	{
		Reel->PutAway();
		Winder->SetRelativeRotation(FRotator(0,90,0));
	}
	if (LastLabel != Label)
	{
		LastLabel = Label;
		Panel->SetText(FText::FromString(LastLabel));
		Panel->SetTextRenderColor(Color.ToFColor(true));
	}
	if (PC && !PC->IsMenuOpen() && LastMessage != Message)
	{
		LastMessage = Message;
		if (!Message.IsEmpty()) { PC->ShowHint(Message, 5.f); }
	}
}
