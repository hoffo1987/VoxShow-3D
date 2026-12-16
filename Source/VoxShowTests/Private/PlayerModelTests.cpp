#include "Character/VoxLocomotion.h"
#include "Character/VoxMouth.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Game/VoxCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/AutomationTest.h"
#include "Rendering/SkeletalMeshRenderData.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxRemoteLipTest, "VoxShow.Giocatori.BoccaInRete",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxRemoteLipTest::RunTest(const FString& Parameters)
{
	FVoxRemoteLipSync Sync;
	TestFalse(TEXT("silenzio iniziale"), Sync.Poll(0, .1f, 0).IsSet());
	TestFalse(TEXT("il pacchetto aspetta il suono"), Sync.Poll(.01, .1f, .4f).IsSet());
	TestFalse(TEXT("secondo pacchetto in coda"), Sync.Poll(.06, .1f, .2f).IsSet());
	TestEqual(TEXT("arriva il primo"), Sync.Poll(.12, .1f, .2f).Get(-1.f), .4f);
	TestEqual(TEXT("arriva il secondo"), Sync.Poll(.17, .1f, .2f).Get(-1.f), .2f);
	TestFalse(TEXT("il dato vecchio di VOIP non tiene la bocca aperta"), Sync.Poll(.8, .1f, .2f).IsSet());
	TestFalse(TEXT("anche lo zero segue il ritardo"), Sync.Poll(.85, .1f, 0).IsSet());
	TestEqual(TEXT("il segnale è tornato a zero"), Sync.Poll(.96, .1f, 0).Get(-1.f), 0.f);
	Sync.Poll(1, .1f, .1f);
	TestEqual(TEXT("ripresa dopo una pausa lunga"), Sync.Poll(1.7, .1f, .1f).Get(-1.f), 0.f);
	Sync.Poll(2, .1f, .2f);
	Sync = FVoxRemoteLipSync();
	TestFalse(TEXT("cambio di giocatore, coda azzerata"), Sync.Poll(2.12, .1f, 0).IsSet());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPlayerModelTest, "VoxShow.Giocatori.Corpo",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPlayerModelTest::RunTest(const FString& Parameters)
{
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
		if (!TestTrue(TEXT("modello, passi nelle quattro direzioni e fasi del salto disponibili"), Mesh->GetSkeletalMeshAsset() && Anim && Anim->HasClips()))
		{
			break;
		}
		TestTrue(TEXT("corpo e nome nascosti solo al proprietario"), Tag && Tag->bOwnerNoSee && Mesh->bOwnerNoSee);
		TestTrue(TEXT("il viso guarda avanti"), Mesh->GetRightVector().Equals(Player->GetActorForwardVector(), .01));
		TestTrue(TEXT("piedi a terra"), FMath::Abs(Mesh->GetComponentLocation().Z) < 1.f);
		TestNotNull(TEXT("bocca"), Player->FindComponentByClass<UVoxMouthComponent>());
		Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		Players.Add(Player);
	}

	if (Players.Num() == 8)
	{
		// Confronta la posa valutata dal proxy con le ossa della clip attesa.
		// Una clip presente ma scambiata con quella opposta deve far fallire il test.
		auto CheckPose = [&](AVoxCharacter* Player, FVector Velocity, float Step, const TCHAR* Label, float Time, float ClipOffset = 0.f)
		{
			USkeletalMeshComponent* Mesh = Player->GetMesh();
			Player->GetCharacterMovement()->Velocity = Velocity;
			Mesh->TickAnimation(Step, false);
			Mesh->RefreshBoneTransforms();
			const FString Path = FString::Printf(
				TEXT("/Game/VoxShow/Modelli/Personaggi/Animazioni/SK_Persona/SK_Persona_%s.SK_Persona_%s"), Label, Label);
			const UAnimSequence* Clip = LoadObject<UAnimSequence>(nullptr, *Path);
			if (!TestNotNull(Label, Clip)) { return; }
			const TArray<FTransform> Pose = Mesh->GetBoneSpaceTransforms();
			for (FName Bone : { FName(TEXT("thigh_l")), FName(TEXT("thigh_r")), FName(TEXT("calf_l")), FName(TEXT("calf_r")) })
			{
				const int32 Index = Mesh->GetBoneIndex(Bone);
				const int32 Track = Clip->GetSkeleton()->GetReferenceSkeleton().FindBoneIndex(Bone);
				if (!TestTrue(TEXT("osso della gamba disponibile"), Pose.IsValidIndex(Index) && Track != INDEX_NONE)) { return; }
				FTransform Expected = FTransform::Identity;
				Clip->GetBoneTransform(Expected, FSkeletonPoseBoneIndex(Track), FAnimExtractContext(Time + ClipOffset * Clip->GetPlayLength()), false);
				const double Error = FMath::RadiansToDegrees(Pose[Index].GetRotation().AngularDistance(Expected.GetRotation()));
				TestTrue(FString::Printf(TEXT("%s, %s, scarto %.2f gradi"), Label, *Bone.ToString(), Error), Error < 1.);
			}
		};

		// Salto verticale da fermo. Nessun avanzamento del ciclo dei passi in aria.
		AVoxCharacter* Jumper = Players[0];
		Jumper->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
		CheckPose(Jumper, FVector(0, 0, 300), .12f, TEXT("Salto"), .12f);
		CheckPose(Jumper, FVector(0, 0, -250), .12f, TEXT("Caduta"), .24f);
		Jumper->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		CheckPose(Jumper, FVector::ZeroVector, .11f, TEXT("Atterraggio"), .11f);

		// Una direzione per giocatore, partendo con la fase a zero. Il primo deve
		// aver abbandonato l'atterraggio dopo 400 ms ed essere tornato al passo.
		const TCHAR* Labels[] = { TEXT("Cammina"), TEXT("Destra"), TEXT("Indietro"), TEXT("Sinistra"),
			TEXT("Corsa"), TEXT("CorsaDestra"), TEXT("CorsaIndietro"), TEXT("CorsaSinistra") };
		const FVector Directions[] = { FVector::ForwardVector, FVector::RightVector, -FVector::ForwardVector, -FVector::RightVector };
		for (int32 Index = 0; Index < Players.Num(); ++Index)
		{
			// Frazione iniziale di ciascuna clip alla stessa fase di appoggio di Cammina.
			constexpr float Start[] = {0.f, .2605f, .2400f, .4160f, .0200f, .176333f, .224667f, .065333f};
			const float Step = Index == 0 ? .4f : .12f;
			const FVector Velocity = Directions[Index % 4] * (Index < 4 ? 155.f : 350.f);
			const float Rate = Index < 4 ? 155.f / 204.f : 350.f / 410.f;
			CheckPose(Players[Index], Velocity, Step, Labels[Index], Step * Rate, Start[Index]);
		}

		// In prossimità di 180° il cambio di settore non deve cambiare la durata del passo.
		// Lo scarto laterale è di appena 0,001 cm/s rispetto alla marcia all'indietro.
		CheckPose(Players[2], FVector(-155., .001, 0), .26f, TEXT("Indietro"), .38f * 155.f / 204.f, .24f);
		CheckPose(Players[2], FVector(-155., -.001, 0), .26f, TEXT("Indietro"), .64f * 155.f / 204.f, .24f);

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

		// Animazione reale con moto orizzontale, anche quando il test gira senza disegnare.
		constexpr int32 Frames = 60;
		for (float Speed : { 0.f, 155.f, 350.f })
		{
			double Low = 1e6, High = -1e6;
			const double Start = FPlatformTime::Seconds();
			for (int32 Frame = 0; Frame < Frames; ++Frame)
			{
				for (AVoxCharacter* Player : Players)
				{
					Player->GetCharacterMovement()->Velocity = FVector(Speed, 0.f, 0.f);
					USkeletalMeshComponent* Mesh = Player->GetMesh();
					Mesh->TickAnimation(1.f / 30.f, false);
					Mesh->RefreshBoneTransforms();
					if (Frame >= 10)
					{
						const double Reach = Mesh->GetBoneLocation(TEXT("foot_l")).X - Mesh->GetBoneLocation(TEXT("foot_r")).X;
						Low = FMath::Min(Low, Reach);
						High = FMath::Max(High, Reach);
					}
				}
			}
			AddInfo(FString::Printf(TEXT("Velocità %.0f cm/s, passo %.1f..%.1f cm, otto pose %.3f ms medi di CPU senza rendering"),
				Speed, Low, High, (FPlatformTime::Seconds() - Start) * 1000 / Frames));
			TestTrue(TEXT("piedi stabili a riposo e alternati in moto"), Speed == 0 ? High - Low < 10 : Low < -10 && High > 10);
		}
	}
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}
