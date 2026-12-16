#include "VoxStudioProp.h"

#include "VoxCushionComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "VoxShow.h"

namespace
{
	struct FVoxResponse
	{
		float Grip, Bounce, Drag, SpinDrag;
	};

	FVoxResponse StudioResponse(EVoxMatter Kind)
	{
		switch (Kind)
		{
		case EVoxMatter::Fabric:  return {.87f, .046f, .62f, 2.45f};
		case EVoxMatter::Paper:   return {.51f, .09f, .17f, 1.12f};
		case EVoxMatter::Ceramic: return {.42f, .29f, .07f, .43f};
		case EVoxMatter::Metal:   return {.31f, .22f, .08f, .53f};
		case EVoxMatter::Biscuit: return {.49f, .17f, .29f, 1.2f};
		default:                  return {.54f, .18f, .12f, .84f};
		}
	}
}

AVoxStudioProp::AVoxStudioProp()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	SetRootComponent(Body);
	Body->SetMobility(EComponentMobility::Movable);
	Body->SetCanEverAffectNavigation(false);
	Body->SetGenerateOverlapEvents(false);
	Body->SetCollisionObjectType(ECC_PhysicsBody);
	Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Body->SetCollisionResponseToAllChannels(ECR_Block);
	// Il giocatore può camminare sopra un giornale. Niente gradini o spinte della capsula.
	Body->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	Body->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Body->CanCharacterStepUpOn = ECB_No;
	Body->SetNotifyRigidBodyCollision(true);
}

bool AVoxStudioProp::Prepare(UStaticMesh* Model, const TCHAR* Name, EVoxMatter Material, float Kg, const FTransform& Pose)
{
	if (!Model || !Model->GetBodySetup() || Model->GetBodySetup()->AggGeom.GetElementCount() == 0)
	{
		UE_LOG(LogVoxShow, Error, TEXT("sala: mancano i volumi fisici di %s"), Name);
		return false;
	}
	Home = Pose;
	Label = Name;
	Mass = Kg;
	Matter = Material;
	Body->SetStaticMesh(Model);
	const FVoxResponse R = StudioResponse(Matter);
	auto* Surface = NewObject<UPhysicalMaterial>(this);
	Surface->Friction = R.Grip;
	Surface->StaticFriction = R.Grip + .08f;
	Surface->Restitution = R.Bounce;
	Surface->bOverrideRestitutionCombineMode = true;
	Surface->RestitutionCombineMode = EFrictionCombineMode::Min;
	Body->SetPhysMaterialOverride(Surface);
	Body->SetLinearDamping(R.Drag);
	Body->SetAngularDamping(R.SpinDrag);
	Body->SetUseCCD(true);
	Body->SetMassOverrideInKg(NAME_None, Mass);
	Body->SetPhysicsMaxAngularVelocityInRadians(26.f);
	Body->OnComponentHit.AddDynamic(this, &AVoxStudioProp::Impact);
	Body->SetSimulatePhysics(true);
	if (!Body->IsSimulatingPhysics()) { return false; }
	PutBack();
	return true;
}

bool AVoxStudioProp::FitCover()
{
	Cover = NewObject<UVoxCushionComponent>(this);
	Cover->SetupAttachment(Body);
	Cover->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Cover->SetCanEverAffectNavigation(false);
	if (!Cover->Fit(*Body)) { return false; }
	Cover->RegisterComponent();
	Body->SetVisibility(false);
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	return true;
}

FVector AVoxStudioProp::Center() const
{
	return Body->GetCenterOfMass();
}

void AVoxStudioProp::PutBack()
{
	SetActorTransform(Home, false, nullptr, ETeleportType::ResetPhysics);
	Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	Body->PutRigidBodyToSleep();
	if (Cover) { Cover->Restore(); }
	LastHit = -1.;
	SetActorTickEnabled(false);
}

void AVoxStudioProp::Throw(FVector Direction, FVector InheritedVelocity, float Charge)
{
	const float Speed = FMath::Lerp(355.f, 1030.f, Charge) / FMath::Sqrt(.83f + .86f*Mass);
	const FVector Right = FVector::CrossProduct(FVector::UpVector, Direction).GetSafeNormal();
	Body->SetPhysicsLinearVelocity(InheritedVelocity + Direction*Speed + FVector::UpVector*(64.f+78.f*Charge));
	const FVector Spin = Matter == EVoxMatter::Paper ? GetActorUpVector()*.93 + Right*.07 : Right;
	Body->SetPhysicsAngularVelocityInRadians(Spin*(2.3+6.6*Charge) + Direction*.76);
	// I fogli offrono resistenza soprattutto di piatto.
	if (Matter == EVoxMatter::Paper) { SetActorTickEnabled(true); }
}

void AVoxStudioProp::Impact(UPrimitiveComponent*, AActor*, UPrimitiveComponent*,
	FVector Impulse, const FHitResult& Contact)
{
	// Il pavimento sostiene il peso anche a riposo. Evitare impulsi artificiali a pochi fps.
	const double Support = FMath::Abs(Contact.ImpactNormal.Z*GetWorld()->GetGravityZ())*GetWorld()->GetDeltaSeconds();
	const double Speed = Impulse.Size()/Mass-Support;
	const double Now = GetWorld()->GetTimeSeconds();
	if (Speed < 15.f) { return; }
	if (Speed >= 58.f && Now - LastHit > .11) { LastHit = Now; ++Hits; }
	if (Cover)
	{
		Cover->Push(Contact, Speed);
		SetActorTickEnabled(true);
	}
}

void AVoxStudioProp::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Cover)
	{
		if (!Cover->Advance(*Body, DeltaSeconds)) { SetActorTickEnabled(false); }
	}
	else
	{
		const FVector Velocity = Body->GetPhysicsLinearVelocity();
		if (Velocity.SizeSquared() < 60.*60.) { SetActorTickEnabled(false); return; }
		const double V = FVector::DotProduct(Velocity, GetActorUpVector());
		// cm/s, masse in kg. La resistenza varia con l'angolo del foglio rispetto alla traiettoria.
		Body->AddForce(GetActorUpVector()*(-.00042*V*FMath::Abs(V)));
	}
}

void FVoxStudioHands::Create(AActor* Owner)
{
	auto* Grip = NewObject<UPhysicsHandleComponent>(Owner);
	Grip->SetInterpolationSpeed(14.f);
	Grip->SetLinearStiffness(1950.f);
	Grip->SetLinearDamping(85.f);
	Grip->SetAngularStiffness(1650.f);
	Grip->SetAngularDamping(80.f);
	Grip->RegisterComponent();
	Handle = Grip;
}

void FVoxStudioHands::Take(AVoxStudioProp* Item, const FHitResult& Hit)
{
	if (!Handle.IsValid() || Held.IsValid() || !Item) { return; }
	Item->Body->WakeAllRigidBodies();
	Handle->GrabComponentAtLocationWithRotation(Item->Body, NAME_None, Item->Center(), Item->GetActorRotation());
	if (Handle->GetGrabbedComponent() != Item->Body) { return; }
	Held = Item;
	if (Item->Cover)
	{
		Item->Cover->Pinch(Hit.ImpactPoint);
		Item->SetActorTickEnabled(true);
	}
	if (Item->Matter == EVoxMatter::Paper) { Item->SetActorTickEnabled(false); }
	Charge = -1.f;
	Twist = 0.f;
	Reach = Item->Matter == EVoxMatter::Fabric ? 82.f : 64.f;
	// Prima sfila la bobina in piano tra i due ripiani, poi portala davanti agli occhi.
	bExtracting = Item->Matter == EVoxMatter::Metal && Item->GetActorLocation().Equals(Item->Home.GetLocation(),2.);
	if (bExtracting) { ShelfTarget = Item->Center() + Item->Home.GetUnitAxis(EAxis::Y)*20.; }
}

void FVoxStudioHands::Release()
{
	if (Handle.IsValid() && Handle->GetGrabbedComponent()) { Handle->ReleaseComponent(); }
	if (Held.IsValid() && Held->Cover) { Held->Cover->LetGo(); }
	Held.Reset();
	Charge = -1.f;
}

void FVoxStudioHands::BeginThrow()
{
	if (Held.IsValid()) { Charge = 0.f; }
}

void FVoxStudioHands::Launch(const FVector& Aim, const FVector& Movement)
{
	if (!Held.IsValid() || Charge < 0.f) { return; }
	auto* Item = Held.Get();
	const float Strength = Charge;
	Release();
	Item->Throw(Aim, Movement, Strength);
}

void FVoxStudioHands::Update(const FVector& Eye, const FRotator& Look, float DeltaTime, int32 Wheel, float Turn)
{
	if (!Held.IsValid() || !Handle.IsValid()) { Release(); return; }
	if (Charge >= 0.f) { Charge = FMath::Min(1.f, Charge + DeltaTime/.82f); }
	if (Held->Cover) { Held->Cover->Tension = FMath::Max(0.f, Charge); }
	Reach = FMath::Clamp(Reach+Wheel*9.f, 41.f, 120.f);
	Twist += Turn*DeltaTime*108.f;
	const FQuat View = Look.Quaternion();
	const bool bBook = Held->Matter == EVoxMatter::Paper;
	// Un po' a destra, sotto la mira. La copertina si inclina verso il lettore.
	const FVector Offset(Reach - FMath::Max(0.f,Charge)*9.f, Reach*.17, -Reach*.183);
	const double Tilt = Held->Matter == EVoxMatter::Ceramic ? 0. : Look.Pitch + (bBook ? 65. : 0.);
	const double Hang = Held->Cover ? Held->Cover->HangingAngle() : 0.;
	const FRotator Carry(Hang, Look.Yaw+90.+Twist, Tilt);
	const FVector Target = Eye+View.RotateVector(Offset);
	FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxHands), false, Held.Get());
	Query.AddIgnoredActor(Handle->GetOwner());
	FHitResult Hit;
	// Il vincolo segue la mano finché il tragitto è libero. Se si gira oltre uno stipite
	// l'oggetto rimane dal proprio lato, senza attraversare il muro al seguito della camera.
	if (FVector::DistSquared(Eye,Held->Center()) > 260.*260. ||
		(Held->GetWorld()->LineTraceSingleByChannel(Hit, Eye, Held->Center(), ECC_PhysicsBody, Query)
		&& Hit.Distance + 12. < FVector::Distance(Eye,Held->Center()) && Hit.GetActor() && !Hit.GetActor()->IsA<AVoxStudioProp>()))
	{
		Release();
		return;
	}
	if (bExtracting)
	{
		const FVector Out = Held->Home.GetUnitAxis(EAxis::Y);
		bExtracting = FVector::DotProduct(ShelfTarget-Held->Center(), Out) > 4.;
		if (bExtracting)
		{
			Handle->SetTargetLocationAndRotation(ShelfTarget, Held->Home.Rotator());
			return;
		}
	}
	Handle->SetTargetLocationAndRotation(Target, Carry);
}
