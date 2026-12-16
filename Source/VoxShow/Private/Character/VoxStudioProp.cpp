#include "VoxStudioProp.h"

#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/BodySetup.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include "VoxShow.h"

namespace
{
	struct FVoxResponse
	{
		float Grip, Bounce, Drag, SpinDrag, Pitch, Decay, Noise;
	};

	FVoxResponse StudioResponse(EVoxMatter Kind)
	{
		switch (Kind)
		{
		case EVoxMatter::Fabric:  return {.87f, .046f, .62f, 2.45f, 83.f, 25.f, .75f};
		case EVoxMatter::Paper:   return {.51f, .09f, .17f, 1.12f, 175.f, 37.f, .58f};
		case EVoxMatter::Ceramic: return {.42f, .29f, .07f, .43f, 1460.f, 16.f, .14f};
		case EVoxMatter::Metal:   return {.31f, .22f, .08f, .53f, 658.f, 13.f, .23f};
		case EVoxMatter::Biscuit: return {.49f, .17f, .29f, 1.2f, 430.f, 45.f, .47f};
		default:                  return {.54f, .18f, .12f, .84f, 364.f, 31.f, .33f};
		}
	}

	// Brevi transitori mono originali. Il riverbero della stanza resta separato dalla voce.
	void PlayStudioImpact(AVoxStudioProp* Item, const FVector& Position, float Gain)
	{
		if (!Item->GetWorld()->AllowAudioPlayback()) { return; }
		const FVoxResponse R = StudioResponse(Item->Matter);
		constexpr int32 Rate = 24000;
		const int32 Count = FMath::CeilToInt(Rate*6.f/R.Decay);
		TArray<int16> Samples;
		Samples.SetNumUninitialized(Count);
		FRandomStream Random(Item->Hits * 487);
		float Rustle = 0.f;
		for (int32 I = 0; I < Count; ++I)
		{
			const float T = static_cast<float>(I)/Rate;
			const float Phase = 2.f*PI*T*R.Pitch;
			const float Tone = .66f*FMath::Sin(Phase) + .34f*FMath::Sin(Phase*2.39f);
			Rustle += (Random.FRandRange(-1.f,1.f)-Rustle)*(Item->Matter == EVoxMatter::Fabric ? .12f : .65f);
			Samples[I] = static_cast<int16>(29000.f * FMath::Min(1.f,T*1600.f) * FMath::Exp(-T*R.Decay)
				* FMath::Lerp(Tone, Rustle, R.Noise));
		}
		auto* Wave = NewObject<USoundWaveProcedural>(Item);
		Wave->SetSampleRate(Rate);
		Wave->NumChannels = 1;
		Wave->Duration = static_cast<float>(Count)/Rate;
		Wave->bLooping = false;
		Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()), Count*sizeof(int16));
		auto* Range = NewObject<USoundAttenuation>(Wave);
		Range->Attenuation.AttenuationShapeExtents = FVector(90.,0.,0.);
		Range->Attenuation.FalloffDistance = 670.f;
		if (auto* Player = UGameplayStatics::SpawnSoundAtLocation(Item, Wave, Position, FRotator::ZeroRotator,
			Gain, Random.FRandRange(.93f,1.08f), 0.f, Range))
		{
			Player->StopDelayed(Wave->Duration*1.1f+.06f);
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
	if (Matter == EVoxMatter::Fabric)
	{
		// Deformare solo il rivestimento, senza ricreare la collisione a ogni rimbalzo.
		Body->SetVisibility(false);
		Cover = NewObject<UStaticMeshComponent>(this);
		Cover->SetStaticMesh(Model);
		Cover->SetupAttachment(Body);
		Cover->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Cover->SetCanEverAffectNavigation(false);
		Cover->RegisterComponent();
	}
	PutBack();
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
	if (Cover) { Cover->SetRelativeTransform(FTransform::Identity); }
	Compression = 0.;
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

void AVoxStudioProp::Impact(UPrimitiveComponent*, AActor*, UPrimitiveComponent* Part,
	FVector Impulse, const FHitResult& Contact)
{
	const float Speed = Impulse.Size()/Mass;
	const double Now = GetWorld()->GetTimeSeconds();
	if (Speed < 58.f || Now - LastSound < .11) { return; }
	LastSound = Now;
	++Hits;
	const bool bSoft = Part && Part->ComponentHasTag(TEXT("VoxImbottito"));
	PlayStudioImpact(this, Contact.ImpactPoint, FMath::Clamp(Speed*.00085f,.045f,.51f)*(bSoft ? .28f : 1.f));
	if (Cover)
	{
		SqueezeAxis = GetActorQuat().UnrotateVector(Contact.ImpactNormal).GetAbs();
		Compression = FMath::Min(.205, Speed*.00034);
		SetActorTickEnabled(true);
	}
}

void AVoxStudioProp::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Cover)
	{
		Compression *= FMath::Exp(-DeltaSeconds*13.);
		if (Compression < .003) { Compression = 0.; SetActorTickEnabled(false); }
		const FVector Size = FVector(1.+Compression*.31) - SqueezeAxis*(Compression*1.31);
		Cover->SetRelativeScale3D(Size);
		Cover->SetRelativeLocation((FVector::OneVector-Size)*Body->GetStaticMesh()->GetBounds().Origin);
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

void FVoxStudioHands::Take(AVoxStudioProp* Item)
{
	if (!Handle.IsValid() || Held.IsValid() || !Item) { return; }
	Item->Body->WakeAllRigidBodies();
	Handle->GrabComponentAtLocationWithRotation(Item->Body, NAME_None, Item->Center(), Item->GetActorRotation());
	if (Handle->GetGrabbedComponent() != Item->Body) { return; }
	Held = Item;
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
	Reach = FMath::Clamp(Reach+Wheel*9.f, 41.f, 120.f);
	Twist += Turn*DeltaTime*108.f;
	const FQuat View = Look.Quaternion();
	const bool bBook = Held->Matter == EVoxMatter::Paper;
	// Un po' a destra, sotto la mira. La copertina si inclina verso il lettore.
	const FVector Offset(Reach - FMath::Max(0.f,Charge)*9.f, Reach*.17, -Reach*.183);
	const double Tilt = Held->Matter == EVoxMatter::Ceramic ? 0. : Look.Pitch + (bBook ? 65. : 0.);
	const FRotator Carry(0., Look.Yaw+90.+Twist, Tilt);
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
