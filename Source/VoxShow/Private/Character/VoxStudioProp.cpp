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
		case EVoxMatter::Glass:   return {.34f, .21f, .075f, .56f};
		case EVoxMatter::Food:    return {.68f, .072f, .34f, 1.56f};
		case EVoxMatter::Wood:    return {.57f, .145f, .19f, .91f};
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

bool AVoxStudioProp::Prepare(UStaticMesh* Model, const TCHAR* Name, EVoxMatter Material, float Kg, const FTransform& Pose, bool bSimulate)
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
	// Un corpo di sola interrogazione permette di mirare senza simulare due volte.
	if (!bSimulate)
	{
		Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Body->SetNotifyRigidBodyCollision(false);
		SetActorTransform(Home);
		return true;
	}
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
	return Body->IsSimulatingPhysics() ? Body->GetCenterOfMass() : Body->Bounds.Origin;
}

FRotator FVoxPropPose::Rotation() const
{
	return FRotator(FRotator::DecompressAxisFromShort(Pitch), FRotator::DecompressAxisFromShort(Yaw),
		FRotator::DecompressAxisFromShort(Roll));
}

void AVoxStudioProp::Capture(FVoxPropPose& Pose)
{
	bAtRest = HolderId == INDEX_NONE && !Body->IsAnyRigidBodyAwake();
	const FVector At = GetActorLocation();
	const FRotator Angles = GetActorRotation();
	// Ripristino automatico solo se l'oggetto esce dal volume del livello.
	// Il cinema è sotto l'ingresso, compreso fra le quote -836 e 0.
	if (HolderId == INDEX_NONE && (At.ContainsNaN() || Angles.ContainsNaN() || At.Z < -1050. ||
		At.Z > 600. || At.X < -1600. || At.X > 5000. || FMath::Abs(At.Y) > 2000.))
	{
		PutBack();
		bAtRest = true;
	}
	const auto Where = GetActorLocation();
	const auto Facing = GetActorRotation();
	// Nei piccoli impilamenti (dolce, vassoio, alzata) Chaos può continuare a
	// risolvere contatti submillimetrici per tutta la partita. Dorme solo un corpo
	// libero che resta nello stesso intorno per tutto l'intervallo, mai alla presa.
	if (HolderId != INDEX_NONE)
	{
		StableSince = -1.;
	}
	else if (!bAtRest)
	{
		const double Now = GetWorld()->GetTimeSeconds();
		if (StableSince < 0. || FVector::DistSquared(Where,StablePosition) > .06*.06 ||
			GetActorQuat().AngularDistance(StableRotation) > FMath::DegreesToRadians(.6))
		{
			StablePosition = Where;
			StableRotation = GetActorQuat();
			StableSince = Now;
		}
		else if (Now - StableSince > .65)
		{
			// Il contatto del vassoio può risvegliare il dolce già al passo
			// seguente. La quiete di rete dura fino a un movimento effettivo,
			// così anche l'ospite riceve l'ultima posa tra due invii.
			bAtRest = true;
			if (Now >= NextSleep && Body->GetPhysicsLinearVelocity().SizeSquared() < 4. &&
				Body->GetPhysicsAngularVelocityInRadians().SizeSquared() < .04)
			{
				Body->PutRigidBodyToSleep();
				NextSleep = Now + .5;
			}
		}
	}
	Pose.Position = Where.GridSnap(.1);
	Pose.Pitch = FRotator::CompressAxisToShort(Facing.Pitch);
	Pose.Yaw = FRotator::CompressAxisToShort(Facing.Yaw);
	Pose.Roll = FRotator::CompressAxisToShort(Facing.Roll);
	Pose.Holder = HolderId;
	Pose.Charge = GripCharge < 0.f ? 0 : uint8(1 + FMath::RoundToInt(FMath::Clamp(GripCharge, 0.f, 1.f)*254.f));
	Pose.bResting = bAtRest;
	Pose.Throws = ThrowSerial;
	if (Matter == EVoxMatter::Fabric)
	{
		Pose.Velocity = bAtRest ? FVector::ZeroVector : Body->GetPhysicsLinearVelocity().GridSnap(.1);
		Pose.Spin = bAtRest ? FVector::ZeroVector : Body->GetPhysicsAngularVelocityInRadians().GridSnap(.1);
	}
	if (Cover || bHeadphones)
	{
		Pose.Pinch = GripPoint;
		Pose.Impacts = CushionImpact.Impacts;
		Pose.Contact = CushionImpact.Contact;
		Pose.Normal = CushionImpact.Normal;
		Pose.Speed = CushionImpact.Speed;
	}
}

void AVoxStudioProp::Receive(const FVoxPropPose& Pose, double Now)
{
	const bool bFirst = ReceivedAt < 0.;
	const bool bMove = bFirst || Pose.Position != Target.Position || Pose.Pitch != Target.Pitch ||
		Pose.Yaw != Target.Yaw || Pose.Roll != Target.Roll || Pose.bResting != Target.bResting;
	if (bMove)
	{
		StartLocation = GetActorLocation();
		StartRotation = GetActorQuat();
		Elapsed = 0.f;
		// Ingresso a partita iniziata, recupero da fuori mappa e quiete devono
		// convergere anche se non arriva più alcun aggiornamento.
		if (bFirst || Pose.bResting || FVector::DistSquared(StartLocation, Pose.Position) > FMath::Square(210.))
		{
			BlendSeconds = 0.f;
			SetActorLocationAndRotation(Pose.Position, Pose.Rotation(), false, nullptr, ETeleportType::TeleportPhysics);
		}
		else
		{
			BlendSeconds = float(FMath::Clamp(Now-ReceivedAt, .016, .065));
		}
		ReceivedAt = Now;
	}
	GripCharge = Pose.Charge ? float(Pose.Charge-1)/254.f : -1.f;
	if (bHeadphones && !bFirst && Target.Impacts != Pose.Impacts)
	{
		FlexSpeed = FMath::Clamp(FlexSpeed+(.55-FMath::Abs(Pose.Normal.X))*Pose.Speed*.05,-11.,11.);
	}
	if (Cover)
	{
		if (Pose.Holder != HolderId || (Pose.Holder != INDEX_NONE && Pose.Pinch != Target.Pinch))
		{
			if (Pose.Holder != INDEX_NONE) { Cover->Pinch(GetActorTransform().TransformPosition(Pose.Pinch)); }
			else { Cover->LetGo(); }
			SetActorTickEnabled(true);
		}
		Cover->Tension = FMath::Max(0.f, GripCharge);
		if (!Pose.bResting) { SetActorTickEnabled(true); }
		if (!bFirst && Target.Impacts != Pose.Impacts)
		{
			FHitResult Hit;
			Hit.ImpactPoint = GetActorTransform().TransformPosition(Pose.Contact);
			Hit.ImpactNormal = GetActorTransform().TransformVectorNoScale(Pose.Normal);
			Cover->Push(Hit, Pose.Speed);
			SetActorTickEnabled(true);
		}
	}
	HolderId = Pose.Holder;
	bAtRest = Pose.bResting;
	ThrowSerial = Pose.Throws;
	Target = Pose;
}

void AVoxStudioProp::Interpolate(float DeltaSeconds)
{
	if (Elapsed >= BlendSeconds) { return; }
	Elapsed = FMath::Min(Elapsed+DeltaSeconds, BlendSeconds);
	const float Weight = Elapsed / BlendSeconds;
	SetActorLocationAndRotation(FMath::Lerp(StartLocation, FVector(Target.Position), Weight),
		FQuat::Slerp(StartRotation,Target.Rotation().Quaternion(),Weight),false,nullptr,ETeleportType::TeleportPhysics);
}

void AVoxStudioProp::StepHeadband(double DeltaSeconds, bool bHeld, float Charging)
{
	// Molla torsionale smorzata. Vicino ai padiglioni la forcella trasla con tutta
	// la coppa. Fra le cerniere il materiale incurva la lamina e le sue cuciture.
	if (!bHeld && !bHeadbandActive && FlexSpeed == 0.) { return; }
	const double TargetSpread = bHeld ? .37 - .64*FMath::Max(0.f, Charging) : 0.;
	const double Start = Spread;
	double Time = FMath::Clamp(DeltaSeconds,0.,.1);
	while (Time > 0.)
	{
		const double Step = FMath::Min(Time,1./180.);
		FlexSpeed += (690.*(TargetSpread-Spread) - 25.*FlexSpeed)*Step;
		Spread = FMath::Clamp(Spread+Step*FlexSpeed,-.35,.55);
		Time -= Step;
	}
	if (FMath::Abs(TargetSpread-Spread)<.0005 && FMath::Abs(FlexSpeed)<.01)
	{
		Spread = TargetSpread;
		FlexSpeed = 0.;
	}
	if (Spread != Start || Start != LastSpread)
	{
		Body->SetScalarParameterValueOnMaterials(TEXT("Spread"),float(Spread));
		Body->SetScalarParameterValueOnMaterials(TEXT("LastSpread"),float(Start));
		LastSpread = Start;
	}
	// La prima posa a zero conserva ancora il movimento del fotogramma precedente.
	// Dopo l'ultima coppia di zeri basta un nuovo urto o la presa per riattivare la fascia.
	const bool bActive = bHeld || Spread != 0. || LastSpread != 0. || FlexSpeed != 0.;
	if (bActive != bHeadbandActive)
	{
		Body->SetEvaluateWorldPositionOffset(bActive);
		bHeadbandActive = bActive;
	}
}

void AVoxStudioProp::PutBack()
{
	StableSince = -1.;
	SetActorTransform(Home, false, nullptr, ETeleportType::ResetPhysics);
	Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
	Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	Body->PutRigidBodyToSleep();
	if (Cover) { Cover->Restore(); }
	if (bHeadphones && (bHeadbandActive || FlexSpeed != 0.))
	{
		Spread = LastSpread = FlexSpeed = 0.;
		Body->SetScalarParameterValueOnMaterials(TEXT("Spread"),0.f);
		Body->SetScalarParameterValueOnMaterials(TEXT("LastSpread"),0.f);
		Body->SetEvaluateWorldPositionOffset(false);
		bHeadbandActive = false;
	}
	LastHit = -1.;
	LastSeatContact = -1.;
	SetActorTickEnabled(false);
}

void AVoxStudioProp::Throw(FVector Direction, FVector InheritedVelocity, float Charge)
{
	++ThrowSerial;
	const float Speed = FMath::Lerp(355.f, 1030.f, Charge) / FMath::Sqrt(.83f + .86f*Mass);
	const FVector Right = FVector::CrossProduct(FVector::UpVector, Direction).GetSafeNormal();
	Body->SetPhysicsLinearVelocity(InheritedVelocity + Direction*Speed + FVector::UpVector*(64.f+78.f*Charge));
	const FVector Spin = Matter == EVoxMatter::Paper ? GetActorUpVector()*.93 + Right*.07 : Right;
	Body->SetPhysicsAngularVelocityInRadians(Spin*(2.3+6.6*Charge) + Direction*.76);
	// I fogli offrono resistenza soprattutto di piatto.
	if (Matter == EVoxMatter::Paper) { SetActorTickEnabled(true); }
}

void AVoxStudioProp::Impact(UPrimitiveComponent*, AActor*, UPrimitiveComponent* Part,
	FVector Impulse, const FHitResult& Contact)
{
	// Il pavimento sostiene il peso anche a riposo. Evitare impulsi artificiali a pochi fps.
	const double Support = FMath::Abs(Contact.ImpactNormal.Z*GetWorld()->GetGravityZ())*GetWorld()->GetDeltaSeconds();
	const double Speed = Impulse.Size()/Mass-Support;
	const double Now = GetWorld()->GetTimeSeconds();
	if (Part && Contact.ImpactNormal.Z > .4 &&
		(Part->ComponentHasTag(TEXT("VoxSeatL")) || Part->ComponentHasTag(TEXT("VoxSeatR"))))
	{
		// Il cambio di quota genera reazioni di appoggio consecutive anche
		// quando un guanciale è fermo. Solo un nuovo arrivo comprime il sedile.
		if (Now-LastSeatContact > .12 && Speed > 75.)
		{
			const double Load = FMath::Max(0.,FMath::Abs(Impulse.Z)-Mass*Support);
			SeatImpulse[Part->ComponentHasTag(TEXT("VoxSeatL")) ? 0 : 1] += Load;
		}
		LastSeatContact = Now;
	}
	if (Speed < 15.f) { return; }
	if (Speed >= 58.f && Now - LastHit > .11) { LastHit = Now; ++Hits; }
	if (bHeadphones && Speed >= 48.)
	{
		const double Side = FMath::Abs(Contact.ImpactNormal | GetActorForwardVector());
		FlexSpeed = FMath::Clamp(FlexSpeed+(.55-Side)*Speed*.05,-11.,11.);
	}
	if (GetNetMode() == NM_ListenServer && ((Cover && Speed >= 58.) || (bHeadphones && Speed >= 48.)))
	{
		++CushionImpact.Impacts;
		CushionImpact.Contact = GetActorTransform().InverseTransformPosition(Contact.ImpactPoint);
		CushionImpact.Normal = GetActorTransform().InverseTransformVectorNoScale(Contact.ImpactNormal);
		CushionImpact.Speed = uint16(FMath::Min(4000.,Speed));
	}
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
		const FVoxPropPose* Remote = Body->IsSimulatingPhysics() ? nullptr : &Target;
		if (!Cover->Advance(*Body, DeltaSeconds, Remote)) { SetActorTickEnabled(false); }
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
	Item->GripPoint = Item->GetActorTransform().InverseTransformPosition(Hit.ImpactPoint);
	if (Item->Cover)
	{
		Item->Cover->Pinch(Hit.ImpactPoint);
		Item->SetActorTickEnabled(true);
	}
	if (Item->Matter == EVoxMatter::Paper) { Item->SetActorTickEnabled(false); }
	Charge = -1.f;
	Twist = 0.f;
	Reach = Item->Matter == EVoxMatter::Fabric ? 82.f : 64.f;
	// Prima sfila il pezzo nel verso libero del ripiano. Una volta spostato,
	// la stessa presa è libera anche se lo si raccoglie dal pavimento.
	FVector Pull = Item->Pull;
	if (Item->Body->GetStaticMesh()->GetFName() == TEXT("SM_Bobina"))
	{
		Pull = Item->Home.GetUnitAxis(EAxis::Y)*20.;
	}
	if (Item->bTwoSidedShelf && Hit.TraceStart.Y < Item->Center().Y)
	{
		Pull.Y = -FMath::Min(56.,FMath::Max(28.,90.-Pull.Y));
	}
	bExtracting = !Pull.IsNearlyZero() && Item->GetActorLocation().Equals(Item->Home.GetLocation(),2.);
	ExtractionTime = 0.f;
	ShelfDirection = Pull.GetSafeNormal();
	ShelfTarget = Item->Center()+Pull;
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
	const bool bLevel = Held->Matter == EVoxMatter::Ceramic || Held->Matter == EVoxMatter::Glass ||
		Held->Matter == EVoxMatter::Food || Held->Matter == EVoxMatter::Wood;
	const double Tilt = bLevel ? 0. : Look.Pitch + (bBook ? 65. : 0.);
	const double Hang = Held->Cover ? Held->Cover->HangingAngle() : 0.;
	const FRotator Carry(Hang, Look.Yaw+90.+Twist, Tilt);
	FVector Target = Eye+View.RotateVector(Offset);
	FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxHands), false, Held.Get());
	Query.AddIgnoredActor(Handle->GetOwner());
	FHitResult Hit;
	// Il vincolo segue la mano finché il tragitto è libero. Se si gira oltre uno stipite
	// l'oggetto rimane dal proprio lato, senza attraversare il muro al seguito della camera.
	// Sul ripiano si può vedere il collo di una bottiglia e non il baricentro.
	// Durante la breve estrazione guidata il corpo resta vincolato alla traiettoria
	// del mobile e alle collisioni fisiche, anche se il bordo ne nasconde il centro.
	if (FVector::DistSquared(Eye,Held->Center()) > 260.*260. ||
		(!bExtracting && Held->GetWorld()->LineTraceSingleByChannel(Hit, Eye, Held->Center(), ECC_PhysicsBody, Query)
		&& Hit.Distance + 12. < FVector::Distance(Eye,Held->Center()) && Hit.GetActor() && !Hit.GetActor()->IsA<AVoxStudioProp>()))
	{
		Release();
		return;
	}
	if (bExtracting)
	{
		ExtractionTime += DeltaTime;
		bExtracting = ExtractionTime < .7f && FVector::DotProduct(ShelfTarget-Held->Center(), ShelfDirection) > 1.8;
		if (bExtracting)
		{
			Handle->SetTargetLocationAndRotation(ShelfTarget, Held->Home.Rotator());
			return;
		}
	}
	// Mantieni un margine davanti alle superfici solide prima che il vincolo
	// prema l'oggetto contro un vetro. Il raggio è quello del lato più corto.
	const FVector Extent = Held->Body->GetStaticMesh()->GetBoundingBox().GetExtent();
	const double Margin = FMath::Clamp(Extent.GetMin(),1.8,9.);
	FHitResult Stop;
	if (Held->GetWorld()->SweepSingleByChannel(Stop,Eye,Target,FQuat::Identity,ECC_PhysicsBody,
		FCollisionShape::MakeSphere(Margin),Query) && !Stop.bStartPenetrating && !Cast<AVoxStudioProp>(Stop.GetActor()))
	{
		Target = Stop.Location + Stop.Normal*.32;
	}
	Handle->SetTargetLocationAndRotation(Target, Carry);
}
