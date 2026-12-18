#include "Character/VoxLocomotion.h"
#include "Character/VoxMouth.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Game/VoxCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerState.h"
#include "Misc/AutomationTest.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "Voice/VoxVoiceSubsystem.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxRemoteLipTest, "VoxShow.Giocatori.BoccaInRete",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxRemoteLipTest::RunTest(const FString& Parameters)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaBoccaInRete"));
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	UVoxVoiceSubsystem* Voice = World->GetSubsystem<UVoxVoiceSubsystem>();
	AVoxCharacter* Player = World->SpawnActor<AVoxCharacter>();
	APlayerState* Speaker = World->SpawnActor<APlayerState>();
	APlayerState* Other = World->SpawnActor<APlayerState>();
	auto* Mouth = Player ? Player->FindComponentByClass<UVoxMouthComponent>() : nullptr;
	if (TestTrue(TEXT("voce, personaggio e due giocatori"), Voice && Mouth && Speaker && Other))
	{
		Player->DispatchBeginPlay();
		Player->SetPlayerState(Speaker);
		// Inietta la misura all'uscita del mixer, senza microfono o identità Steam.
		FVoxRemoteVoice& Sample = Voice->AddProbeVoice(FVector::ZeroVector);
		Sample.bFixedMouth = false;
		Sample.PlayerState = Speaker;
		auto Frame = [&](float Level, double Age = 0.)
		{
			Sample.SpeechLevel = Level;
			Sample.SpeechTime = FPlatformTime::Seconds() - Age;
			Player->Tick(1.f / 30.f);
			Mouth->TickComponent(1.f / 30.f, LEVELTICK_All, nullptr);
		};
		Frame(.2f, .2);
		TestEqual(TEXT("il picco prima della pausa è scaduto"), Mouth->GetOpening(), 0.f);
		Frame(.2f);
		const float Open = Mouth->GetOpening();
		TestTrue(TEXT("la sillaba apre la bocca nel primo fotogramma"), Open > .65f);
		if (Player->GetMesh()->GetSkeletalMeshAsset())
		{
			TestEqual(TEXT("la forma riceve l'apertura"), Player->GetMesh()->GetMorphTarget(TEXT("BoccaAperta")), Open);
		}
		Frame(.01f);
		TestEqual(TEXT("la voce bassa arriva senza un secondo ritardo"), Mouth->GetLevel(), .01f);
		TestTrue(TEXT("la bocca si richiude tra due sillabe"), Mouth->GetOpening() < Open - .2f);
		Frame(.2f);
		Mouth->SetLevel(0.f);
		Frame(.2f);
		TestEqual(TEXT("anche un valore identico viene rinnovato"), Mouth->GetLevel(), .2f);
		Player->SetPlayerState(Other);
		Frame(.2f);
		TestEqual(TEXT("chi subentra non eredita la voce"), Mouth->GetLevel(), 0.f);
		Sample.PlayerState = Other;
		Frame(.2f);
		TestEqual(TEXT("chi subentra ha la propria voce"), Mouth->GetLevel(), .2f);
		Frame(0.f);
		TestEqual(TEXT("il silenzio arriva subito"), Mouth->GetLevel(), 0.f);
		Sample.bFixedMouth = true;
		Voice->RemoveProbeVoice();
	}
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPlayerModelTest, "VoxShow.Giocatori.Corpo",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPlayerModelTest::RunTest(const FString& Parameters)
{
	const USkeletalMesh* Persona = LoadObject<USkeletalMesh>(nullptr,
		TEXT("/Game/VoxShow/Modelli/Personaggi/SK_Persona.SK_Persona"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Persona)
	{
		AddWarning(TEXT("SK_Persona non è in Unreal (Tools/modelli.ps1): prova saltata"));
		return true;
	}

	// Un modello presente ma incompleto deve fallire prima di campionare le pose.
	const auto& Rig = Persona->GetRefSkeleton();
	const auto& RestPose = Rig.GetRefBonePose();
	if (!TestEqual(TEXT("una posa per ciascun osso di SK_Persona"), RestPose.Num(), Rig.GetNum()))
	{
		return false;
	}
	// La posa globale risale fino alla radice. Ogni genitore deve precedere il figlio.
	for (int32 I = 0; I < RestPose.Num(); ++I)
	{
		const int32 Parent = Rig.GetParentIndex(I);
		if (I == 0 ? Parent != INDEX_NONE : (Parent < 0 || Parent >= I))
		{
			AddError(FString::Printf(TEXT("SK_Persona, genitore %d non valido per l'osso %d"), Parent, I));
			return false;
		}
	}
	const FName SampledBones[] = {
		TEXT("pelvis"), TEXT("spine_05"), TEXT("head"), TEXT("upperarm_l"), TEXT("hand_l"), TEXT("hand_r"),
		TEXT("index_02_l"), TEXT("index_02_r"), TEXT("pinky_02_r"), TEXT("thigh_l"), TEXT("thigh_r"),
		TEXT("calf_l"), TEXT("calf_r"), TEXT("foot_l"), TEXT("foot_r"), TEXT("ball_r")
	};
	TMap<FName, int32> BoneIndices;
	for (FName Name : SampledBones)
	{
		const int32 Index = Rig.FindBoneIndex(Name);
		if (!RestPose.IsValidIndex(Index))
		{
			AddError(FString::Printf(TEXT("SK_Persona, manca la posa di riferimento di %s"), *Name.ToString()));
			return false;
		}
		BoneIndices.Add(Name, Index);
	}

	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaGiocatori"));
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	TArray<AVoxCharacter*> Players;
	for (int32 Index = 0; Index < 8; ++Index)
	{
		AVoxCharacter* Player = World->SpawnActor<AVoxCharacter>(FVector(0, Index * 150, 90), FRotator::ZeroRotator);
		if (!TestNotNull(TEXT("giocatore"), Player))
		{
			break;
		}
		Player->DispatchBeginPlay();
		USkeletalMeshComponent* Mesh = Player->GetMesh();
		const UTextRenderComponent* Tag = Player->FindComponentByClass<UTextRenderComponent>();
		const UVoxLocomotion* Anim = Cast<UVoxLocomotion>(Mesh->GetAnimInstance());
		if (!TestTrue(TEXT("modello e istanza di animazione disponibili"), Mesh->GetSkeletalMeshAsset() == Persona && Anim))
		{
			break;
		}
		TestTrue(TEXT("corpo e nome nascosti solo al proprietario"), Tag && Tag->bOwnerNoSee && Mesh->bOwnerNoSee);
		TestTrue(TEXT("il viso guarda avanti"), Mesh->GetRightVector().Equals(Player->GetActorForwardVector(), .01));
		TestTrue(TEXT("piedi a terra"), FMath::Abs(Mesh->GetComponentLocation().Z) < 1.f);
		TestNotNull(TEXT("bocca"), Player->FindComponentByClass<UVoxMouthComponent>());
		TestTrue(TEXT("il corpo in partita aggiorna la posa solo se visibile"),
			Mesh->VisibilityBasedAnimTickOption == EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered);
		Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		Players.Add(Player);
	}

	if (Players.Num() == 8)
	{
		// In questo mondo senza pavimento mandiamo alla capsula la traiettoria nota, come nella ripresa.
		// L'animazione rimane quella di AVoxCharacter e campioniamo le ossa dopo ogni valutazione.
		constexpr double Step = 1. / 30.;
		auto Move = [&](AVoxCharacter* Player, const FVector& Velocity, double Height = 0., bool bAir = false)
		{
			auto* Movement = Player->GetCharacterMovement();
			Movement->SetMovementMode(bAir ? MOVE_Falling : MOVE_Walking);
			FVector Location = Player->GetActorLocation() + Velocity * Step;
			Location.Z = Height - Player->GetMesh()->GetRelativeLocation().Z;
			Player->SetActorLocation(Location);
			Movement->Velocity = Velocity;
		};
		auto Evaluate = [&](USkeletalMeshComponent* Mesh)
		{
			Mesh->TickAnimation(float(Step), false);
			Mesh->RefreshBoneTransforms();
		};
		for (AVoxCharacter* Player : Players)
		{
			Player->SetActorEnableCollision(false);
			Player->GetCharacterMovement()->SetComponentTickEnabled(false);
			for (int32 Frame = 0; Frame < 30; ++Frame)
			{
				Move(Player, FVector::ZeroVector);
				Evaluate(Player->GetMesh());
			}
		}

		// Sul confine fra +180° e -180° due velocità quasi identiche devono dare la stessa
		// posa allo stesso istante. Confrontare due fotogrammi successivi includerebbe il passo.
		double MaxAngle = 0.;
		for (int32 Frame = 0; Frame < 60; ++Frame)
		{
			for (int32 Index : { 0, 1 })
			{
				Move(Players[Index], FVector(-155., Index == 0 ? .001 : -.001, 0.));
				Evaluate(Players[Index]->GetMesh());
			}
			for (FName Bone : { FName(TEXT("thigh_l")), FName(TEXT("thigh_r")), FName(TEXT("calf_l")),
				FName(TEXT("calf_r")), FName(TEXT("foot_l")), FName(TEXT("foot_r")) })
			{
				const FQuat A = Players[0]->GetMesh()->GetBoneQuaternion(Bone, EBoneSpaces::ComponentSpace);
				const FQuat B = Players[1]->GetMesh()->GetBoneQuaternion(Bone, EBoneSpaces::ComponentSpace);
				MaxAngle = FMath::Max(MaxAngle, FMath::RadiansToDegrees(A.AngularDistance(B)));
			}
		}
		TestTrue(FString::Printf(TEXT("retro a ±0,001 cm/s laterali, scarto massimo %.4f gradi"), MaxAngle), MaxAngle < .5);

		const TCHAR* Labels[] = { TEXT("Cammino"), TEXT("Destra"), TEXT("Indietro"), TEXT("Sinistra"),
			TEXT("Corsa"), TEXT("Corsa a destra"), TEXT("Corsa indietro"), TEXT("Corsa a sinistra") };
		const FVector Directions[] = { FVector::ForwardVector, FVector::RightVector, -FVector::ForwardVector, -FVector::RightVector };
		for (int32 Index = 0; Index < Players.Num(); ++Index)
		{
			auto* Player = Players[Index];
			auto* Mesh = Player->GetMesh();
			const FVector Travel = Directions[Index % 4];
			const FVector Velocity = Travel * (Index < 4 ? 155. : 350.);
			double MinReach = 1e6, MaxReach = -1e6, Advance = 0.;
			double LastReach = 0., LastHeight = 0.;
			int32 LastSide = 0, Changes = 0;
			for (int32 Frame = 0; Frame < 90; ++Frame)
			{
				Move(Player, Velocity);
				Evaluate(Mesh);
				const FVector Feet = Mesh->GetBoneLocation(TEXT("foot_l")) - Mesh->GetBoneLocation(TEXT("foot_r"));
				const double Reach = FVector::DotProduct(Feet, Travel);
				if (Frame >= 15)
				{
					// Di lato non è necessario incrociare le gambe. Il piede alto avanza rispetto
					// al piede basso. A parità di ampiezza un passo nel verso sbagliato cambia il segno.
					MinReach = FMath::Min(MinReach, Reach);
					MaxReach = FMath::Max(MaxReach, Reach);
					Advance += (Reach - LastReach) * (Feet.Z + LastHeight) * .5;
					if (FMath::Abs(Feet.Z) > 2.)
					{
						const int32 Side = Feet.Z > 0. ? 1 : -1;
						if (LastSide && LastSide != Side) { ++Changes; }
						LastSide = Side;
					}
				}
				LastHeight = Feet.Z;
				LastReach = Reach;
			}
			AddInfo(FString::Printf(TEXT("%s, escursione %.1f cm, %d cambi, area orientata %.1f cm²"),
				Labels[Index], MaxReach - MinReach, Changes, Advance));
			TestTrue(FString::Printf(TEXT("%s, alternanza e verso del passo"), Labels[Index]),
				Changes >= 2 && MaxReach - MinReach > 12. && Advance > 0.);

			FVector Stopped[2];
			for (int32 Frame = 0; Frame < 36; ++Frame)
			{
				Move(Player, FVector::ZeroVector);
				Evaluate(Mesh);
				if (Frame == 24)
				{
					Stopped[0] = Mesh->GetBoneLocation(TEXT("foot_l"));
					Stopped[1] = Mesh->GetBoneLocation(TEXT("foot_r"));
				}
			}
			TestTrue(FString::Printf(TEXT("%s, piedi fermi dopo la frenata"), Labels[Index]),
				FVector::Dist(Stopped[0], Mesh->GetBoneLocation(TEXT("foot_l"))) < 3. &&
				FVector::Dist(Stopped[1], Mesh->GetBoneLocation(TEXT("foot_r"))) < 3.);
		}

		// In silenzio lo slancio e la frenata muovono il sopracciglio, mai la mandibola.
		auto* Runner = Players[4];
		if (auto* Mouth = Runner->FindComponentByClass<UVoxMouthComponent>())
		{
			auto React = [&](double Speed, int32 Frames)
			{
				for (int32 Frame = 0; Frame < Frames; ++Frame)
				{
					Move(Runner, FVector(Speed,0.,0.));
					Evaluate(Runner->GetMesh());
					Mouth->TickComponent(float(Step), LEVELTICK_All, nullptr);
				}
				return Runner->GetMesh()->GetMorphTarget(TEXT("SopracciglioAlto_L"));
			};
			const float Running = React(350., 30);
			auto Shape = [&](FName Name) { return Runner->GetMesh()->GetMorphTarget(Name); };
			TestTrue(TEXT("nello scatto il 03 gonfia le guance e sorride a destra"),
				Shape(TEXT("GuanceGonfie")) > .25f && Shape(TEXT("Sorriso_R")) > Shape(TEXT("Sorriso_L")));
			const float Braking = React(0., 3);
			TestTrue(TEXT("lo sguardo reagisce alla frenata"), Running > .25f && Braking > Running + .15f);
			TestTrue(TEXT("la frenata lascia la bocca chiusa"), Runner->GetMesh()->GetMorphTarget(TEXT("BoccaAperta")) < .001f);
			// Il primo fotogramma a zero è l'inizio della frenata.
			React(0., 5);
			TestTrue(TEXT("nell'allarme spalanca gli occhi sui piedi"),
				Shape(TEXT("OcchioSpalancato_L")) > .8f && Shape(TEXT("SguardoGiu")) > .8f);
			React(0., 5);
			TestTrue(TEXT("il contraccolpo stringe occhi e naso"),
				Shape(TEXT("OcchiChiusi")) > .85f && Shape(TEXT("NasoArricciato")) > .25f);
			React(0., 10);
			TestTrue(TEXT("dopo lo scatto breve ricontrolla i piedi senza sorridere"),
				Shape(TEXT("SguardoGiu")) > .65f && Shape(TEXT("GuanceGonfie")) < .05f &&
				Shape(TEXT("Sorriso_L")) < .02f && Shape(TEXT("Sorriso_R")) < .02f);
			auto AtRest = [&]()
			{
				return Shape(TEXT("SopracciglioAlto_L")) < .02f && Shape(TEXT("SopracciglioAlto_R")) < .02f &&
					Shape(TEXT("Sorriso_L")) < .02f && Shape(TEXT("Sorriso_R")) < .02f &&
					Shape(TEXT("GuanceGonfie")) < .02f && Shape(TEXT("BoccaAperta")) < .001f;
			};
			React(0., 10);
			TestTrue(TEXT("dopo un secondo è pronto a ripartire"), AtRest() && Shape(TEXT("SguardoGiu")) < .05f);
			React(0., 21);
			TestTrue(TEXT("lo scatto breve non ha un sorriso tardivo"), AtRest());

			React(350., 60);
			React(0., 23);
			TestTrue(TEXT("alla stessa fase dopo due secondi di corsa riprende fiato"),
				Shape(TEXT("GuanceGonfie")) > .35f && Shape(TEXT("OcchiChiusi")) < .35f &&
				Shape(TEXT("SguardoGiu")) < .35f && Shape(TEXT("BoccaAperta")) < .001f);
			React(0., 4);
			TestTrue(TEXT("chiude gli occhi mentre butta fuori il fiato"), Shape(TEXT("OcchiChiusi")) > .88f);
			React(0., 9);
			TestTrue(TEXT("segue la mano destra sul cardigan"),
				Shape(TEXT("Sguardo_R")) > .45f && Shape(TEXT("SguardoGiu")) > .6f);
			React(0., 9);
			TestTrue(TEXT("prima controlla se qualcuno lo guarda"),
				Shape(TEXT("Sguardo_L")) > .65f && Shape(TEXT("SopracciglioAlto_R")) > .6f &&
				Shape(TEXT("Sorriso_R")) < .02f);
			React(0., 9);
			TestTrue(TEXT("solo ora accenna un sorriso asimmetrico"),
				Shape(TEXT("Sorriso_R")) > .38f && Shape(TEXT("Sorriso_R")) > Shape(TEXT("Sorriso_L")) &&
				Shape(TEXT("OcchiChiusi")) < .02f && Shape(TEXT("BoccaAperta")) < .001f);
			React(0., 12);
			TestTrue(TEXT("il viso si rilassa dopo il recupero lungo"), AtRest());
		}

		auto* Jumper = Players[0];
		auto* Body = Jumper->GetMesh();
		auto HeightOf = [&](FName Bone) { return Body->GetBoneLocation(Bone, EBoneSpaces::ComponentSpace).Z; };
		auto Joint = [&](FName Bone) { return Body->GetBoneTransform(Bone, RTS_ParentBoneSpace).GetRotation(); };
		const double Standing = HeightOf(TEXT("pelvis"));
		const double Width = FVector::Dist(Body->GetBoneLocation(TEXT("hand_l")), Body->GetBoneLocation(TEXT("hand_r")));
		TestTrue(FString::Printf(TEXT("riposo con braccia raccolte, polsi a %.1f cm fra loro"), Width), Width < 94.);
		const FVector HandAtRest = Body->GetBoneLocation(TEXT("hand_l"));
		Body->TickAnimation(0.f, false);
		Body->RefreshBoneTransforms();
		TestTrue(TEXT("il corpo mantiene la posa a tempo fermo"), HandAtRest.Equals(Body->GetBoneLocation(TEXT("hand_l")), .1));
		const FQuat Knees[] = {Joint(TEXT("calf_l")), Joint(TEXT("calf_r"))};
		const FQuat Ankles[] = {Joint(TEXT("foot_l")), Joint(TEXT("foot_r"))};
		// Stesso arco verticale di 0,8 s della ripresa, da fermo e con la rincorsa.
		// Il secondo giocatore conserva la velocità orizzontale anche al contatto.
		auto* MovingJumper = Players[1];
		const FVector Approach(155., 0., 0.);
		for (int32 Frame = 0; Frame < 30; ++Frame)
		{
			Move(MovingJumper, Approach);
			Evaluate(MovingJumper->GetMesh());
		}
		double Hand = -1e6, Knee = 0., Ankle = 0.;
		for (int32 Frame = 0; Frame < 24; ++Frame)
		{
			const double Time = Frame * Step;
			const FVector Vertical(0., 0., 392.-980.*Time);
			const double Height = 490.*Time*(.8-Time);
			Move(Jumper, Vertical, Height, true);
			Evaluate(Body);
			Move(MovingJumper, Approach + Vertical, Height, true);
			Evaluate(MovingJumper->GetMesh());
			Hand = FMath::Max(Hand, FMath::Max(HeightOf(TEXT("hand_l")), HeightOf(TEXT("hand_r"))) - HeightOf(TEXT("spine_05")));
			for (int32 Side : { 0, 1 })
			{
				Knee = FMath::Max(Knee, FMath::RadiansToDegrees(Knees[Side].AngularDistance(Joint(Side ? TEXT("calf_r") : TEXT("calf_l")))));
				Ankle = FMath::Max(Ankle, FMath::RadiansToDegrees(Ankles[Side].AngularDistance(Joint(Side ? TEXT("foot_r") : TEXT("foot_l")))));
			}
		}
		TestTrue(FString::Printf(TEXT("salto, polso %.1f cm sopra il petto"), Hand), Hand > 0.);
		TestTrue(FString::Printf(TEXT("salto, flessione ginocchio %.1f° e caviglia %.1f°"), Knee, Ankle), Knee > 20. && Ankle > 8.);
		// Il metatarso destro si trova circa 4 cm sopra il pavimento a piede piatto.
		// Deve continuare a scendere nel mondo, senza ripartire nella posa dello stacco.
		auto TouchDown = [&](AVoxCharacter* Player, const FVector& Velocity)
		{
			auto* Mesh = Player->GetMesh();
			const double Before = Mesh->GetBoneLocation(TEXT("ball_r")).Z;
			Move(Player, Velocity);
			Evaluate(Mesh);
			const double After = Mesh->GetBoneLocation(TEXT("ball_r")).Z;
			TestTrue(FString::Printf(TEXT("primo contatto a %.0f cm/s, metatarso destro da %.1f a %.1f cm da terra"),
				Velocity.Size2D(), Before, After), After < Before && After > 0. && After < 12.);
		};
		TouchDown(Jumper, FVector::ZeroVector);
		TouchDown(MovingJumper, Approach);
		double Lowest = Standing;
		for (int32 Frame = 1; Frame < 36; ++Frame)
		{
			Move(Jumper, FVector::ZeroVector);
			Evaluate(Body);
			Move(MovingJumper, FVector::ZeroVector);
			Evaluate(MovingJumper->GetMesh());
			Lowest = FMath::Min(Lowest, HeightOf(TEXT("pelvis")));
		}
		const double Restored = HeightOf(TEXT("pelvis"));
		TestTrue(FString::Printf(TEXT("atterraggio, bacino da %.1f a %.1f e ritorno a %.1f cm"), Standing, Lowest, Restored),
			Standing - Lowest > 2. && FMath::Abs(Restored - Standing) < 3.);

		const FSkeletalMeshRenderData* Render = Players[0]->GetMesh()->GetSkeletalMeshAsset()->GetResourceForRendering();
		if (Render)
		{
			for (int32 LOD = 0; LOD < Render->LODRenderData.Num(); ++LOD)
			{
				int32 Triangles = 0;
				for (const FSkelMeshRenderSection& Section : Render->LODRenderData[LOD].RenderSections)
				{
					Triangles += Section.NumTriangles;
				}
				AddInfo(FString::Printf(TEXT("LOD %d, %d triangoli per corpo, %d per sette visibili"), LOD, Triangles, Triangles * 7));
			}
		}

		// Isola il costo di otto pose. Anche qui i corpi percorrono la distanza effettiva,
		// ma il cronometro esclude lo spostamento delle capsule e la lettura delle ossa.
		constexpr int32 Frames = 60;
		for (float Speed : { 0.f, 155.f, 350.f })
		{
			double Low = 1e6, High = -1e6, Elapsed = 0.;
			for (int32 Frame = 0; Frame < Frames; ++Frame)
			{
				for (AVoxCharacter* Player : Players) { Move(Player, FVector(Speed, 0., 0.)); }
				const double Start = FPlatformTime::Seconds();
				for (AVoxCharacter* Player : Players) { Evaluate(Player->GetMesh()); }
				Elapsed += FPlatformTime::Seconds() - Start;
				if (Frame >= 10)
				{
					for (AVoxCharacter* Player : Players)
					{
						const auto* Mesh = Player->GetMesh();
						const double Reach = Mesh->GetBoneLocation(TEXT("foot_l")).X - Mesh->GetBoneLocation(TEXT("foot_r")).X;
						Low = FMath::Min(Low, Reach);
						High = FMath::Max(High, Reach);
					}
				}
			}
			AddInfo(FString::Printf(TEXT("Velocità %.0f cm/s, passo %.1f..%.1f cm, otto pose %.3f ms medi di CPU senza rendering"),
				Speed, Low, High, Elapsed * 1000 / Frames));
			TestTrue(TEXT("piedi stabili a riposo e alternati in moto"), Speed == 0 ? High - Low < 10 : Low < -10 && High > 10);
		}

		// Dopo la misura di costo tutti corrono a 350 cm/s. Distingui la frenata
		// dal semplice ritorno a riposo osservando l'intero gesto e il contraccolpo.
		auto Reference = [&](FName Bone)
		{
			FTransform T = FTransform::Identity;
			for (int32 I = BoneIndices.FindChecked(Bone); I != INDEX_NONE; I = Rig.GetParentIndex(I))
			{
				T = T * RestPose[I];
			}
			return T;
		};
		const FVector FaceAxis = Reference(TEXT("head")).InverseTransformVectorNoScale(FVector::RightVector);
		auto LookSide = [&]() { return Body->GetBoneQuaternion(TEXT("head")).RotateVector(FaceAxis).Y; };
		double Forward = -1e6, Backward = 1e6, Crouch = 1e6, LeftLook = 1., RightLook = -1.;
		for (int32 Frame = 0; Frame < 45; ++Frame)
		{
			Move(Jumper, FVector::ZeroVector);
			Evaluate(Body);
			const double Wrists = .5 * (Body->GetBoneLocation(TEXT("hand_l")).X + Body->GetBoneLocation(TEXT("hand_r")).X)
				- Body->GetBoneLocation(TEXT("spine_05")).X;
			if (Frame < 12) { Forward = FMath::Max(Forward, Wrists); }
			else { Backward = FMath::Min(Backward, Wrists); }
			Crouch = FMath::Min(Crouch, HeightOf(TEXT("pelvis")));
			LeftLook = FMath::Min(LeftLook, LookSide());
			RightLook = FMath::Max(RightLook, LookSide());
		}
		TestTrue(TEXT("frenata, le mani passano da davanti al petto a dietro"), Forward > 12. && Backward < -12.);
		TestTrue(TEXT("frenata, il corpo si raccoglie e lo sguardo cambia direzione"),
			HeightOf(TEXT("pelvis")) - Crouch > 6. && RightLook - LeftLook > .25);

		// Il centro della suola sotto la caviglia è solidale con il piede. Misura
		// lo stesso punto nel mondo soltanto se resta basso per entrambi i campioni.
		const FName AnklesToTrack[] = { TEXT("foot_l"), TEXT("foot_r") };
		FVector Pads[2], Previous[2];
		for (int32 I : {0, 1})
		{
			const FTransform Rest = Reference(AnklesToTrack[I]);
			Pads[I] = Rest.InverseTransformPosition(FVector(Rest.GetLocation().X, Rest.GetLocation().Y, 0.));
			Previous[I] = Body->GetBoneTransform(AnklesToTrack[I]).TransformPosition(Pads[I]);
		}
		for (int32 Sign : {1, -1})
		{
			double Gaze = 0., Drift = 0.;
			int32 Contacts = 0;
			const FVector Diagonal = FVector(1., Sign, 0.).GetSafeNormal() * 155.;
			// Una sola lettura a zero fra i due tratti, senza riavviare l'animazione.
			for (int32 Frame = Sign > 0 ? 0 : -1; Frame < 48; ++Frame)
			{
				Move(Jumper, Frame < 0 ? FVector::ZeroVector : Diagonal);
				Evaluate(Body);
				if (Frame >= 8) { Gaze += Sign * LookSide(); }
				for (int32 I : {0, 1})
				{
					const FVector Now = Body->GetBoneTransform(AnklesToTrack[I]).TransformPosition(Pads[I]);
					if (FMath::Max(Now.Z, Previous[I].Z) < 1.5)
					{
						Drift += (Now - Previous[I]).Size2D();
						++Contacts;
					}
					Previous[I] = Now;
				}
			}
			TestTrue(FString::Printf(TEXT("diagonale %d, il viso segue il lato di marcia"), Sign), Gaze / 40. > .2);
			TestTrue(FString::Printf(TEXT("diagonale %d, %.1f cm su %d intervalli di appoggio"), Sign, Drift, Contacts),
				Contacts >= 15 && Drift < Contacts * 1.25);
		}

		// In un secondo a 120 Hz il braccio espone 24 pose. La gamba sotto
		// carico continua invece ad accompagnare la capsula a ogni valutazione.
		constexpr float FastStep = 1.f/120.f;
		const FVector Travel(155.,0.,0.);
		Jumper->GetCharacterMovement()->Velocity = Travel;
		int32 ArmChanges = 0, LegChanges = 0, FingerChanges = 0;
		for (int32 Frame = -60; Frame < 120; ++Frame)
		{
			const FQuat Arm = Joint(TEXT("upperarm_l")), Shin = Joint(TEXT("calf_l"));
			const FQuat Index = Joint(TEXT("index_02_l"));
			Jumper->SetActorLocation(Jumper->GetActorLocation() + Travel*FastStep);
			Body->TickAnimation(FastStep,false);
			Body->RefreshBoneTransforms();
			if (Frame >= 0)
			{
				if (Arm.AngularDistance(Joint(TEXT("upperarm_l"))) > .0001) { ++ArmChanges; }
				if (Shin.AngularDistance(Joint(TEXT("calf_l"))) > .0001) { ++LegChanges; }
				if (Index.AngularDistance(Joint(TEXT("index_02_l"))) > .0001) { ++FingerChanges; }
			}
		}
		TestTrue(FString::Printf(TEXT("a 120 Hz, %d cambi al braccio e %d al polpaccio"), ArmChanges, LegChanges),
			ArmChanges == 24 && LegChanges > 100);
		TestTrue(TEXT("le dita seguono la cadenza del braccio"), FingerChanges >= 18 && FingerChanges <= ArmChanges);

		// Distanze dalla posa locale a riposo. Misuriamo anche la differenza di
		// flessione fra due dita per escludere una mano che si chiude in blocco.
		auto Angle = [&](FName Name)
		{
			const auto& Rest = RestPose[BoneIndices.FindChecked(Name)];
			return FMath::RadiansToDegrees(Joint(Name).AngularDistance(Rest.GetRotation()));
		};
		for (double Speed : {155.,350.})
		{
			double Low = 180., High = 0., Spread = 0., Wrist = 0.;
			double MinCrest = 1., MaxCrest = -1., Separation = 0.;
			for (int32 Frame = 0; Frame < 56; ++Frame)
			{
				Move(Jumper,FVector(Speed,0.,0.));
				Evaluate(Body);
				if (Frame < 12) { continue; }
				const double Pinky = Angle(TEXT("pinky_02_r"));
				const double Crest = Body->GetMorphTarget(TEXT("HairCrest"));
				MinCrest = FMath::Min(MinCrest,Crest);
				MaxCrest = FMath::Max(MaxCrest,Crest);
				Separation = FMath::Max(Separation,FMath::Abs(Crest-Body->GetMorphTarget(TEXT("HairFringe"))));
				Low = FMath::Min(Low,Pinky);
				High = FMath::Max(High,Pinky);
				Spread = FMath::Max(Spread,FMath::Abs(Pinky-Angle(TEXT("index_02_r"))));
				Wrist = FMath::Max3(Wrist,Angle(TEXT("hand_r")),Angle(TEXT("hand_l")));
			}
			TestTrue(FString::Printf(TEXT("%.0f cm/s, escursione mignolo %.1f°, differenza indice %.1f°"),Speed,High-Low,Spread),
				High-Low > 17. && Spread > 12.);
			TestTrue(FString::Printf(TEXT("%.0f cm/s, polsi entro 38° dalla posa di riferimento, picco %.1f°"),Speed,Wrist), Wrist < 38.);
			if (Speed > 300.)
			{
				TestTrue(FString::Printf(TEXT("ciuffo in corsa da %.2f a %.2f, scarto dalla frangia %.2f"),MinCrest,MaxCrest,Separation),
					MaxCrest-MinCrest > .04 && Separation > .1 && MaxCrest <= 1. && MinCrest >= -.681);
			}
		}
		double Reach = -100., WristPeak = 0.;
		for (int32 Frame = 0; Frame < 100; ++Frame)
		{
			Move(Jumper,FVector::ZeroVector);
			Evaluate(Body);
			if (Frame >= 18 && Frame <= 50)
			{
				const FVector Palm = Body->GetBoneLocation(TEXT("hand_r"));
				Reach = FMath::Max(Reach,Palm.Z-Body->GetBoneLocation(TEXT("spine_05")).Z);
				WristPeak = FMath::Max(WristPeak,Angle(TEXT("hand_r")));
			}
		}
		TestTrue(FString::Printf(TEXT("dopo lo sprint la mano sale al bavero (%.1f cm, polso %.1f°)"),Reach,WristPeak),
			Reach > -8. && WristPeak < 39.);
		for (FName Name : {FName(TEXT("HairCrest")),FName(TEXT("HairFringe")),FName(TEXT("HairNape")),FName(TEXT("HairSide"))})
		{
			TestTrue(FString::Printf(TEXT("%s torna a riposo"),*Name.ToString()), FMath::Abs(Body->GetMorphTarget(Name)) < .09f);
		}

		// Misura i tasselli nel mondo. In una piccola oscillazione la somma
		// degli angoli percorsi cresce, ma non occorre spostare l'appoggio.
		auto Pad = [&](int32 I) { return Body->GetBoneTransform(AnklesToTrack[I]).TransformPosition(Pads[I]); };
		auto TurnTo = [&](double Yaw)
		{
			Jumper->SetActorRotation(FRotator(0., Yaw, 0.));
			Evaluate(Body);
		};
		const FVector StartPads[] = {Pad(0), Pad(1)};
		const FTransform StartPose = Jumper->GetActorTransform();
		double Sway = 0.;
		for (int32 Frame = 1; Frame <= 120; ++Frame)
		{
			TurnTo(2. * FMath::Sin(2. * UE_DOUBLE_PI * Frame * Step));
			for (int32 I : {0, 1})
			{
				Sway = FMath::Max(Sway, FVector::Dist(Pad(I), StartPads[I]));
			}
		}
		TestTrue(FString::Printf(TEXT("oscillazione di ±2°, spostamento massimo delle suole %.2f cm"), Sway), Sway < 1.);

		// A 12°/s si rimane sotto la vecchia soglia istantanea per dieci
		// secondi. Ciascun piede deve staccarsi e ritrovare il proprio lato.
		for (int32 Sign : {1, -1})
		{
			const double StartYaw = Jumper->GetActorRotation().Yaw;
			double Lift[2] = {};
			for (int32 Frame = 1; Frame <= 300; ++Frame)
			{
				TurnTo(StartYaw + Sign * 12. * Frame * Step);
				for (int32 I : {0, 1}) { Lift[I] = FMath::Max(Lift[I], Pad(I).Z); }
			}
			// Dopo un secondo di assestamento osserva tutto il mezzo secondo
			// successivo, anche se il piede scivola e poi torna al punto iniziale.
			for (int32 Frame = 0; Frame < 30; ++Frame) { Evaluate(Body); }
			const FVector Planted[] = {Pad(0), Pad(1)};
			double Drift[2] = {};
			for (int32 Frame = 0; Frame < 15; ++Frame)
			{
				Evaluate(Body);
				for (int32 I : {0, 1}) { Drift[I] = FMath::Max(Drift[I], FVector::Dist(Pad(I), Planted[I])); }
			}
			for (int32 I : {0, 1})
			{
				const FVector Local = StartPose.InverseTransformPosition(StartPads[I]);
				const FVector Target = Jumper->GetActorTransform().TransformPosition(Local);
				const double Error = (Target - Planted[I]).Size2D();
				TestTrue(FString::Printf(TEXT("rotazione %d°, %s, alzata %.1f cm, quota finale %.2f cm, scarto %.1f cm, deriva %.2f cm"),
					Sign * 120, *AnklesToTrack[I].ToString(), Lift[I], Planted[I].Z, Error, Drift[I]),
					Lift[I] > 2. && FMath::Abs(Planted[I].Z) < 1.5 && Error < 9. && Drift[I] < 1.);
			}
		}

		// In questo mondo senza renderer riproduciamo il segnale di visibilità
		// del componente base. Il tempo del mondo avanza anche a posa sospesa.
		Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		auto VisibleFrame = [&](bool bVisible)
		{
			World->TimeSeconds += Step;
			Body->bRecentlyRendered = bVisible;
			if (!Body->USkinnedMeshComponent::ShouldTickPose()) { return false; }
			Evaluate(Body);
			return true;
		};
		for (bool bJump : {false,true})
		{
			for (int32 Frame = 0; Frame < 60; ++Frame)
			{
				const double T = (Frame-47)*Step;
				if (bJump && T > 0.) { Move(Jumper,FVector(0.,0.,392.-980.*T),490.*T*(.8-T),true); }
				else { Move(Jumper,bJump ? FVector::ZeroVector : FVector(350.,0.,0.)); }
				VisibleFrame(true);
			}
			const FVector Before = Jumper->GetActorLocation();
			Jumper->SetActorLocation(Before+FVector(40.,0.,0.));
			Move(Jumper,FVector::ZeroVector);
			int32 Skipped = 0;
			for (int32 Frame = 0; Frame < 60; ++Frame) { if (!VisibleFrame(false)) { ++Skipped; } }
			TestTrue(TEXT("due secondi fuori vista senza teletrasporto"),
				Skipped == 60 && FVector::Dist(Before,Jumper->GetActorLocation()) < 110.);
			double FootHeight = 0., HipError = 0., AnchorError = 0., HairImpulse = 0.;
			int32 Rendered = 0;
			for (int32 Frame = 0; Frame < 20; ++Frame)
			{
				if (VisibleFrame(true)) { ++Rendered; }
				HipError = FMath::Max(HipError,FMath::Abs(HeightOf(TEXT("pelvis"))-Standing));
				HairImpulse = FMath::Max(HairImpulse,double(FMath::Abs(Body->GetMorphTarget(TEXT("HairCrest")))));
				for (int32 I : {0, 1})
				{
					const FVector Now = Pad(I);
					FootHeight = FMath::Max(FootHeight,FMath::Abs(Now.Z));
					AnchorError = FMath::Max(AnchorError,(Now-Jumper->GetActorLocation()).Size2D());
				}
			}
			TestTrue(FString::Printf(TEXT("rientro dopo %s, quota suole %.2f, scarto bacino %.2f, distanza dalla capsula %.2f, ciuffo %.2f"),
				bJump ? TEXT("salto") : TEXT("corsa"),FootHeight,HipError,AnchorError,HairImpulse),
				Rendered == 20 && FootHeight < 1.5 && HipError < 3. && AnchorError < 20. && HairImpulse < .09);
		}
	}
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}
