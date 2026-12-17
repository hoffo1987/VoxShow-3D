// Ripresa locale del doppiatore 03 in L_Casa. Un campione della posa per ogni fotogramma disegnato.
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Character/VoxLocomotion.h"
#include "Character/VoxMouth.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxCharacter.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ShaderCompiler.h"
#include "Sound/SoundWave.h"
#include "UnrealClient.h"
#include "VoxShow.h"
#include "VoxShoe.h"
#include "World/VoxRoom.h"

namespace VoxGaitProbe
{
	const FName Bones[] = { TEXT("pelvis"), TEXT("thigh_l"), TEXT("thigh_r"), TEXT("calf_l"),
		TEXT("calf_r"), TEXT("foot_l"), TEXT("foot_r"), TEXT("ball_l"), TEXT("ball_r") };

	struct FSession
	{
		struct FJoint { int32 Index; bool bFinger; };
		TArray<FJoint> Gestures;
		TWeakObjectPtr<AVoxCharacter> Subject;
		TWeakObjectPtr<ACameraActor> Camera;
		FVoxMouthTrack Speech;
		FString View, Folder, Csv;
		FVector Base = FVector::ZeroVector;
		int32 Hz = 30;
		int32 Frame = -60;
		double MinMargin = 360.;
		int32 ClosestFrame = 0;
		bool bPortrait = false;
		bool bPlay = false;
		bool bActing = false;
		bool bLocks = false;
		bool bFinished = false;
		bool bWarm = false;
		const TCHAR* Phase = TEXT("idle");
		FDelegateHandle Before, After;

		void Finish(UWorld* World, const TCHAR* Reason = nullptr)
		{
			if (Reason) { UE_LOG(LogVoxShow, Error, TEXT("passo: ERRORE, %s (%s)"), Reason, *Folder); }
			else { UE_LOG(LogVoxShow, Display, TEXT("passo: OK, %d fotogrammi in %s"), Frame, *Folder); }
			bFinished = true;
			UKismetSystemLibrary::QuitGame(World, nullptr, EQuitPreference::Quit, false);
		}

		void Start(UWorld* World, APlayerController* PC)
		{
			FString Name;
			const TCHAR* Args = FCommandLine::Get();
			FParse::Value(Args, TEXT("VoxGait="), Name);
			FParse::Value(Args, TEXT("VoxView="), View);
			bPortrait = View == TEXT("face") || View == TEXT("cloth") || View == TEXT("stage");
			bActing = View == TEXT("acting24");
			bLocks = View == TEXT("locks24");
			Hz = View == TEXT("play24") || bActing || bLocks ? 24 : 30;
			bPlay = View == TEXT("play") || Hz == 24;
			Frame = -2 * Hz;
			if (Name.IsEmpty() || (!bPortrait && !bPlay && View != TEXT("side") && View != TEXT("feet")
				&& View != TEXT("front") && View != TEXT("back") && View != TEXT("track")))
			{
				return Finish(World, TEXT("indicare -VoxGait=nome e -VoxView=side|front|back|feet|face|cloth|stage|track|play|play24|acting24|locks24"));
			}
			for (TCHAR C : Name)
			{
				if (!FChar::IsAlnum(C) && C != '-' && C != '_') { return Finish(World, TEXT("nome non valido")); }
			}
			Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("ProveAstra") / Name / View);
			if (IFileManager::Get().DirectoryExists(*Folder) || !IFileManager::Get().MakeDirectory(*Folder, true))
			{
				return Finish(World, TEXT("cartella già esistente o non scrivibile"));
			}

			// Il corridoio misura 360 cm. Il percorso evita le piante sul lato opposto agli studi.
			Base = bPlay ? FVector(480, -91, 0) : FVector(355, -114, 0);
			for (TActorIterator<AVoxRoom> It(World); It; ++It)
			{
				if (It->RoomId != TEXT("corridoio_sx")) { continue; }
				const FBox Lane = It->GetSpaceBounds();
				Base += FVector(Lane.Min.X,Lane.GetCenter().Y,Lane.Min.Z);
				break;
			}
			if (bPortrait)
			{
				FBox Bounds(ForceInit);
				for (TActorIterator<AVoxRoom> It(World); It; ++It)
				{
					if (It->RoomId == TEXT("stanza_1")) { Bounds = It->GetSpaceBounds(); break; }
				}
				if (!Bounds.IsValid) { return Finish(World, TEXT("manca lo studio")); }
				Base = Bounds.GetCenter() + FVector(-38, 60, 0);
				Base.Z = Bounds.Min.Z + .9;
				Speech.BuildFromWave(LoadObject<USoundWave>(nullptr, TEXT("/Game/VoxShow/Modelli/Prova/S_ProvaVoce.S_ProvaVoce")));
				if (Speech.GetDuration() <= 0.) { return Finish(World, TEXT("manca la voce di prova")); }
			}

			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Subject = World->SpawnActor<AVoxCharacter>(Base + FVector(0,0,90), FRotator::ZeroRotator, Params);
			Camera = World->SpawnActor<ACameraActor>();
			auto* Mesh = Subject.IsValid() ? Subject->GetMesh() : nullptr;
			auto* Anim = Mesh ? Cast<UVoxLocomotion>(Mesh->GetAnimInstance()) : nullptr;
			if (!Camera.IsValid() || !Anim || !Mesh->GetSkeletalMeshAsset()) { return Finish(World, TEXT("personaggio incompleto")); }
			for (FName Bone : Bones)
			{
				if (Mesh->GetBoneIndex(Bone) == INDEX_NONE) { return Finish(World, TEXT("scheletro incompleto")); }
			}
			auto* Movement = Subject->GetCharacterMovement();
			if (bPlay)
			{
				// Una seconda capsula senza possesso locale. La camera segue anche lo spostamento
				// che avviene fra l'invio dell'input e il disegno di questo stesso fotogramma.
				Movement->bRunPhysicsWithNoController = true;
				Movement->SetMovementMode(MOVE_Walking);
				if (!Camera->AttachToActor(Subject.Get(), FAttachmentTransformRules::KeepWorldTransform))
				{
					return Finish(World, TEXT("camera non agganciata alla capsula"));
				}
			}
			else
			{
				Subject->SetActorEnableCollision(false);
				Movement->SetComponentTickEnabled(false);
			}
			Subject->SetNameLabel(FText::GetEmpty());
			if (auto* HUD = PC->GetHUD()) { HUD->bShowHUD = false; }
			Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
			PC->GetPawn()->SetActorHiddenInGame(true);
			auto* Lens = Camera->GetCameraComponent();
			Lens->SetConstraintAspectRatio(false);
			if (bPortrait || View == TEXT("track") || bPlay)
			{
				if (const auto* Studio = PC->GetPawn()->FindComponentByClass<UCameraComponent>())
				{
					Lens->PostProcessSettings = Studio->PostProcessSettings;
				}
			}
			// Solo per la ripresa in movimento, compensiamo il controluce iniziale
			// con la stessa esposizione della foto di gruppo.
			if (View == TEXT("track") || bPlay)
			{
				Lens->PostProcessSettings.bOverride_AutoExposureBias = true;
				Lens->PostProcessSettings.AutoExposureBias = -.35f;
			}
			Lens->PostProcessSettings.bOverride_MotionBlurAmount = true;
			Lens->PostProcessSettings.MotionBlurAmount = 0.f;
			PC->SetViewTarget(Camera.Get());

			Csv = TEXT("frame,time,phase,speed,yaw,root_x,root_y,root_z");
			for (const TCHAR* Label : { TEXT("pelvis"), TEXT("foot_l"), TEXT("foot_r"), TEXT("ball_l"), TEXT("ball_r"),
				TEXT("heel_l"), TEXT("heel_r"), TEXT("toe_l"), TEXT("toe_r"), TEXT("sole_l"), TEXT("sole_r"), TEXT("rear_l"), TEXT("rear_r") })
			{
				Csv += FString::Printf(TEXT(",%s_x,%s_y,%s_z"), Label, Label, Label);
			}
			for (FName Bone : Bones)
			{
				const FString Label = Bone.ToString();
				Csv += FString::Printf(TEXT(",%s_qx,%s_qy,%s_qz,%s_qw"), *Label, *Label, *Label, *Label);
			}
			// Indici e nomi sono risolti una sola volta, fuori dalla ripresa.
			auto Joint = [&](const FString& Label, bool bFinger)
			{
				Gestures.Add(FJoint{Mesh->GetBoneIndex(FName(*Label)), bFinger});
				Csv += FString::Printf(TEXT(",%s_qx,%s_qy,%s_qz,%s_qw,%s_%s_deg"),
					*Label, *Label, *Label, *Label, *Label, bFinger ? TEXT("curl") : TEXT("angle"));
			};
			for (const TCHAR* Side : {TEXT("_l"), TEXT("_r")})
			{
				for (const TCHAR* Arm : {TEXT("clavicle"), TEXT("upperarm"), TEXT("lowerarm"), TEXT("hand")})
				{
					Joint(FString(Arm) + Side, false);
				}
				for (const TCHAR* Digit : {TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky"), TEXT("thumb")})
				{
					for (int32 I = 1; I <= 3; ++I) { Joint(FString::Printf(TEXT("%s_0%d%s"), Digit, I, Side), true); }
				}
			}
			for (const auto& J : Gestures)
			{
				if (J.Index == INDEX_NONE) { return Finish(World, TEXT("catena del braccio o delle dita incompleta")); }
			}
			Csv += TEXT(",elbow_l_deg,elbow_r_deg,mouth,blink,gaze,smile_l,brow_l,smile_r,brow_r,brow_down_r,gaze_y,wide_l,wide_r,cheek_l,cheek_r");
			Csv += TEXT(",hair_fringe,hair_crest,hair_nape,hair_side\n");
		}

		// Camera solidale alla capsula. Cambiano solo gli obiettivi e il lato di osservazione.
		void Acting(int32 N)
		{
			// Quote rispetto al centro della capsula, semilarghezza in cm sul piano del soggetto.
			// Fino alla prima frenata la camera resta fra il muro a sinistra e le piante a destra.
			struct FShot { int32 First; FVector Aim, Offset; double HalfWidth; };
			static const FShot Shots[] = {
				{  0, FVector( 4,0,29), FVector( 46,135, 8), 131.}, // cammino, profilo destro
				{ 56, FVector(10,0,31), FVector(193,-57, 0), 139.}, // corsa, dal lato sinistro
				{ 84, FVector( 0,0,40), FVector(241, 26,-9), 138.}, // prima frenata, mani di fronte
				{114, FVector( 0,0,34), FVector(183,139,14), 143.}, // diagonali, contrappeso
				{178, FVector( 9,0,30), FVector( 69,185, 7), 137.}, // corsa, arco del braccio
				{230, FVector( 0,0,40), FVector(208,151,-7), 138.}, // seconda frenata, tre quarti
				{256, FVector( 2,0,63), FVector(142,-44, 8),  62.}  // primo piano, reazione
			};
			// Il dettaglio resta ancorato alla capsula, così non assorbe il movimento
			// della testa. Nella seconda corsa guardiamo le ciocche anche dall'alto.
			static const FShot HairShots[] = {
				{  0, FVector( 5,0,50), FVector(103,114,14),  91.}, // cammino, tre quarti
				{ 32, FVector( 2,0,10), FVector( 20,136, 8),  78.}, // manica e polsino
				{ 56, FVector(17,0,56), FVector( 21,134,12),  68.}, // corsa, profilo
				{ 84, FVector( 0,0,46), FVector(154, 71,32),  91.}, // primo contraccolpo
				{114, FVector( 3,0,34), FVector(192, 69,12), 127.}, // mani e maniche in diagonale
				{178, FVector(15,0,60), FVector( 46,142,82),  54.}, // corsa, dettaglio alto
				{230, FVector( 0,0,41), FVector(179,113, 9), 128.}, // seconda frenata
				{247, FVector( 2,0,48), FVector(157, 26, 6),  84.}, // mano e cardigan
				{264, FVector( 2,0,60), FVector(149,  8, 1),  53.}  // sosta, sguardo
			};
			const auto Cuts = bLocks ? MakeArrayView(HairShots) : MakeArrayView(Shots);
			for (const FShot& Shot : Cuts)
			{
				if (N != Shot.First) { continue; }
				Camera->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(
					2.*FMath::Atan(Shot.HalfWidth / Shot.Offset.Size2D()))));
				Camera->SetActorLocationAndRotation(Subject->GetActorLocation() + Shot.Aim + Shot.Offset, (-Shot.Offset).Rotation());
				if (N > 0)
				{
					if (auto* PC = Subject->GetWorld()->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
					{
						PC->PlayerCameraManager->SetGameCameraCutThisFrame();
					}
				}
				break;
			}
		}

		// In questa vista inviamo solo input. Velocità, attrito, frenata e contatto
		// col pavimento sono quelli di CharacterMovement nel gioco.
		void Play(int32 N)
		{
			// A 24 Hz lasciamo oltre due secondi al cammino. Si simulano tutti i passi,
			// senza saltare fotogrammi della ripresa a 30 Hz usata per i confronti.
			struct FCues { int32 Walk, Run, Brake, Hold, Zigzag, LegFrames, Stop, Rest; };
			const FCues Cue = Hz == 24 ? FCues{6,56,84,101,114,16,230,247} : FCues{18,42,87,108,132,21,288,309};
			const int32 Sprint = Cue.Zigzag + 4 * Cue.LegFrames;
			Phase = N < Cue.Walk ? TEXT("idle") : N < Cue.Run ? TEXT("walk") : N < Cue.Brake ? TEXT("run") :
				N < Cue.Hold ? TEXT("brake") : N < Cue.Zigzag ? TEXT("hold") : N < Cue.Zigzag + 2 * Cue.LegFrames ? TEXT("diagonal") :
				N < Sprint ? TEXT("reverse") : N < Cue.Stop ? TEXT("run") : N < Cue.Rest ? TEXT("brake") : TEXT("hold");
			const bool bDiagonal = N >= Cue.Zigzag && N < Sprint;
			Subject->GetCharacterMovement()->MaxWalkSpeed = bDiagonal || N < Cue.Run ? 155.f : 350.f;
			if (bDiagonal)
			{
				const int32 Leg = (N - Cue.Zigzag) / Cue.LegFrames;
				const FVector Input(Leg < 2 ? 1. : -1., Leg % 2 == 0 ? 1. : -1., 0.);
				Subject->AddMovementInput(Input.GetSafeNormal(), 1.f, true);
			}
			else if ((N >= Cue.Walk && N < Cue.Brake) || (N >= Sprint && N < Cue.Stop))
			{
				Subject->AddMovementInput(FVector::ForwardVector, 1.f, true);
			}

			if (bActing || bLocks) { Acting(N); return; }
			// Si allarga il campo per le falcate e i gesti, poi si stringe sulle due pose.
			// Fino alla prima frenata la camera passa fra le piante e il doppiatore.
			auto Ramp = [N](int32 A, int32 B) { return FMath::SmoothStep(double(A), double(B), double(N)); };
			const double Run = Hz == 24 ? Ramp(6,54) - Ramp(90,112) + Ramp(167,197) - Ramp(236,279)
				: Ramp(18,55) - Ramp(93,124) + Ramp(202,235) - Ramp(294,347);
			const double Cross = Hz == 24 ? Ramp(85,112) : Ramp(90,129);
			const FVector Offset(215.-76.*Run, 140.+17.*Cross, -13.);
			const double HalfWidth = Hz == 24 ? 226.+19.*Run : 204.+31.*Run;
			const FVector Aim = Subject->GetActorLocation() + FVector(0.,0.,1.);
			Camera->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(
				2.*FMath::Atan(HalfWidth/Offset.Size2D()))));
			Camera->SetActorLocationAndRotation(Aim + Offset, (-Offset).Rotation());
		}

		void Pose()
		{
			const int32 N = FMath::Max(0, Frame);
			if (bPlay) { Play(N); return; }
			auto Ramp = [N](int32 A, int32 B) { return FMath::SmoothStep(double(A), double(B), double(N)); };
			double Yaw = 0.;
			double Height = 0.;
			FVector Velocity = FVector::ZeroVector;
			if (!bPortrait)
			{
				Phase = N < 24 ? TEXT("idle") : N < 33 ? TEXT("start") : N < 85 ? TEXT("walk") :
					N < 98 ? TEXT("accelerate") : N < 132 ? TEXT("run") : N < 145 ? TEXT("brake") :
					N < 180 ? TEXT("turn") : N < 198 ? TEXT("diagonal") : N < 216 ? TEXT("reverse") :
					N < 240 ? TEXT("jump") : TEXT("land");
				Velocity.X = (155.*Ramp(23,33) + 195.*Ramp(84,98)) * (1.-Ramp(131,144));
				Yaw = 180.*Ramp(150,176);
				const double Diagonal = Ramp(179,185) - 2.*Ramp(194,202) + Ramp(211,217);
				Velocity += FVector(-108.,108.,0.) * Diagonal;
				Base += Velocity / 30.;
				const bool bAir = N >= 216 && N < 240;
				if (bAir)
				{
					const double Time = (N-216)/30.;
					Height = 490.*Time*(.8-Time);
					Velocity.Z = 392.-980.*Time;
				}
				Subject->GetCharacterMovement()->SetMovementMode(bAir ? MOVE_Falling : MOVE_Walking);
			}
			else
			{
				auto* Mouth = Subject->FindComponentByClass<UVoxMouthComponent>();
				if (Frame == 0) { Mouth->SetFace(Subject->GetMesh()); }
				Mouth->SetLevel(Frame < 0 ? 0.f : Speech.LevelAt(N/30., true));
			}
			const FVector Ground = Base + FVector(0,0,Height);
			Subject->SetActorLocationAndRotation(Ground - Subject->GetMesh()->GetRelativeLocation(), FRotator(0,Yaw,0));
			Subject->GetCharacterMovement()->Velocity = Velocity;
			FVector Aim = Ground + FVector(0,0,89);
			FVector Offset(0,196,18);
			float Fov = 92.f;
			if (View == TEXT("front") || View == TEXT("back"))
			{
				Offset = FVector(View == TEXT("front") ? 315. : -315., 0, 16);
				Fov = 65.f;
			}
			else if (View == TEXT("feet"))
			{
				Aim.Z = Ground.Z + 25.;
				Offset = FVector(0,176,3);
				Fov = 48.f;
			}
			else if (View == TEXT("track"))
			{
				// Tre quarti. L'attore può sorpassare la camera e saltare dentro il campo.
				// La fila delle piante inizia prima del bordo del corridoio.
				const double Travel = 219. - 113.*Ramp(2,89) - 302.*Ramp(116,188);
				const double Ahead = 14.*(Ramp(26,62)-Ramp(125,144));
				Aim.X += Ahead;
				Aim.Z = 90.+.74*Height;
				Offset = FVector(Travel, 148.-46.*Ramp(172,192)+46.*Ramp(196,216), -16.);
				const double HalfWidth = 191.+74.*Ramp(205,222)-61.*Ramp(232,254);
				Fov = float(FMath::RadiansToDegrees(2.*FMath::Atan(HalfWidth/Offset.Size2D())));
			}
			else if (View == TEXT("stage"))
			{
				// Resta a lato del microfono anche quando l'attore allarga le braccia.
				const double Angle = FMath::DegreesToRadians(-31.+17.*Ramp(0,89));
				Aim.Z = Ground.Z + 129. + 11.*Ramp(22,80);
				Offset = FVector(FMath::Cos(Angle), FMath::Sin(Angle), .07) * (154.-30.*Ramp(20,86));
				Fov = 76.f;
			}
			else if (bPortrait)
			{
				const bool bFace = View == TEXT("face");
				const double Angle = FMath::DegreesToRadians(-8. - 80.*Ramp(20,73));
				Aim.Z = Ground.Z + (bFace ? 157. : 108.);
				Offset = FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.) * (bFace ? 92. : 121.);
				Fov = bFace ? 52.f : 69.f;
			}
			Camera->GetCameraComponent()->SetFieldOfView(Fov);
			Camera->SetActorLocationAndRotation(Aim + Offset, (-Offset).Rotation());
		}

		void Sample()
		{
			auto* Mesh = Subject->GetMesh();
			const FVector Root = Mesh->GetComponentLocation();
			Csv += FString::Printf(TEXT("%d,%.7f,%s,%.5f,%.5f,%.5f,%.5f,%.5f"), Frame, double(Frame)/Hz, Phase,
				Subject->GetVelocity().Size2D(), Subject->GetActorRotation().Yaw, Root.X, Root.Y, Root.Z);
			auto Point = [this](const FVector& P) { Csv += FString::Printf(TEXT(",%.5f,%.5f,%.5f"), P.X, P.Y, P.Z); };
			for (int32 Index : { 0, 5, 6, 7, 8 }) { Point(Mesh->GetBoneLocation(Bones[Index])); }

			// Ricalca i tasselli di shoe_parts da SK_Persona.py (cm) nella posa di riferimento.
			// La punta segue il metatarso. A metà della piega pesano entrambi gli ossi.
			const auto& Rig = Mesh->GetSkeletalMeshAsset()->GetRefSkeleton();
			auto Reference = [&](FName Bone)
			{
				FTransform T = FTransform::Identity;
				for (int32 I = Rig.FindBoneIndex(Bone); I != INDEX_NONE; I = Rig.GetParentIndex(I))
				{
					T = T * Rig.GetRefBonePose()[I];
				}
				return T;
			};
			FVector Samples[4][2];
			for (int32 Side : {0, 1})
			{
				const FName Foot = Bones[5+Side], Ball = Bones[7+Side];
				const FTransform Ankle = Reference(Foot), Joint = Reference(Ball);
				FVoxShoe Shoe;
				Shoe.Bind(Ankle, Joint);
				const auto Points = Shoe.Sample(Mesh->GetBoneTransform(Foot), Mesh->GetBoneTransform(Ball));
				Samples[0][Side] = Points.Heel;
				Samples[1][Side] = Points.Toe;
				Samples[2][Side] = Points.Sole;
				Samples[3][Side] = Points.Rear;
			}
			for (const auto& Pair : Samples) { Point(Pair[0]); Point(Pair[1]); }
			if (View == TEXT("play24"))
			{
				// Margine dal bordo a 1280 × 720, sulle suole e sulle falangi distali.
				const FTransform Eye = Camera->GetActorTransform();
				const double Focal = 640. / FMath::Tan(FMath::DegreesToRadians(Camera->GetCameraComponent()->FieldOfView * .5));
				auto Measure = [&](const FVector& Position)
				{
					const FVector P = Eye.InverseTransformPosition(Position);
					const double Margin = P.X <= 0. ? -1. : FMath::Min(640.-Focal*FMath::Abs(P.Y)/P.X, 360.-Focal*FMath::Abs(P.Z)/P.X);
					if (Margin < MinMargin) { MinMargin = Margin; ClosestFrame = Frame; }
				};
				for (const auto& Pair : Samples) { Measure(Pair[0]); Measure(Pair[1]); }
				for (const TCHAR* Tip : {TEXT("index_03_l"), TEXT("middle_03_l"), TEXT("ring_03_l"), TEXT("pinky_03_l"), TEXT("thumb_03_l"),
					TEXT("index_03_r"), TEXT("middle_03_r"), TEXT("ring_03_r"), TEXT("pinky_03_r"), TEXT("thumb_03_r")})
				{
					Measure(Mesh->GetBoneLocation(FName(Tip)));
				}
			}
			const auto Local = Mesh->GetBoneSpaceTransformsView();
			for (FName Bone : Bones)
			{
				const FQuat Q = Local[Mesh->GetBoneIndex(Bone)].GetRotation();
				Csv += FString::Printf(TEXT(",%.8f,%.8f,%.8f,%.8f"), Q.X, Q.Y, Q.Z, Q.W);
			}
			// Quaternioni locali UE. Per il braccio misuriamo la distanza angolare dalla
			// posa di riferimento, per le falangi la chiusura con segno attorno a -X locale.
			for (const auto& J : Gestures)
			{
				const FQuat Q = Local[J.Index].GetRotation();
				const FQuat Ref = Rig.GetRefBonePose()[J.Index].GetRotation();
				const double Radians = J.bFinger ? (Ref.Inverse() * Q).GetTwistAngle(-FVector::ForwardVector) : Q.AngularDistance(Ref);
				Csv += FString::Printf(TEXT(",%.8f,%.8f,%.8f,%.8f,%.4f"), Q.X, Q.Y, Q.Z, Q.W, FMath::RadiansToDegrees(Radians));
			}
			// Flessione geometrica del gomito, indipendente dalla torsione del braccio.
			for (bool Left : {true, false})
			{
				const FVector Shoulder = Mesh->GetBoneLocation(Left ? TEXT("upperarm_l") : TEXT("upperarm_r"));
				const FVector Elbow = Mesh->GetBoneLocation(Left ? TEXT("lowerarm_l") : TEXT("lowerarm_r"));
				const FVector Wrist = Mesh->GetBoneLocation(Left ? TEXT("hand_l") : TEXT("hand_r"));
				const double Cosine = FVector::DotProduct((Elbow-Shoulder).GetSafeNormal(), (Wrist-Elbow).GetSafeNormal());
				Csv += FString::Printf(TEXT(",%.4f"), FMath::RadiansToDegrees(FMath::Acos(Cosine)));
			}
			Csv += FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f"),
				Mesh->GetMorphTarget(TEXT("BoccaAperta")), Mesh->GetMorphTarget(TEXT("OcchiChiusi")),
				Mesh->GetMorphTarget(TEXT("Sguardo_L")) - Mesh->GetMorphTarget(TEXT("Sguardo_R")),
				Mesh->GetMorphTarget(TEXT("Sorriso_L")), Mesh->GetMorphTarget(TEXT("SopracciglioAlto_L")),
				Mesh->GetMorphTarget(TEXT("Sorriso_R")), Mesh->GetMorphTarget(TEXT("SopracciglioAlto_R")),
				Mesh->GetMorphTarget(TEXT("SopracciglioBasso_R")),
				Mesh->GetMorphTarget(TEXT("SguardoSu")) - Mesh->GetMorphTarget(TEXT("SguardoGiu")),
				Mesh->GetMorphTarget(TEXT("OcchioSpalancato_L")), Mesh->GetMorphTarget(TEXT("OcchioSpalancato_R")),
				Mesh->GetMorphTarget(TEXT("Zigomo_L")), Mesh->GetMorphTarget(TEXT("Zigomo_R")));
			Csv += FString::Printf(TEXT(",%.5f,%.5f,%.5f,%.5f\n"),
				Mesh->GetMorphTarget(TEXT("HairFringe")), Mesh->GetMorphTarget(TEXT("HairCrest")),
				Mesh->GetMorphTarget(TEXT("HairNape")), Mesh->GetMorphTarget(TEXT("HairSide")));
		}

		FString Image(int32 Index) const { return Folder / FString::Printf(TEXT("frame-%03d.png"), Index); }

		void Prepare(UWorld* World, ELevelTick, float DeltaSeconds)
		{
			if (bFinished || World->WorldType != EWorldType::Game || !World->HasBegunPlay() ||
				World->GetNetMode() != NM_Standalone || World->GetTimeSeconds() < .5f) { return; }
			if (Folder.IsEmpty())
			{
				auto* PC = World->GetFirstPlayerController();
				if (!PC || !PC->GetPawn()) { return; }
				Start(World, PC);
				if (bFinished) { return; }
			}
			if (!Subject.IsValid() || !Camera.IsValid()) { return Finish(World, TEXT("soggetto o camera assente")); }
			if (!FMath::IsNearlyEqual(DeltaSeconds, 1.f/Hz, .0001f))
			{
				return Finish(World, Hz == 24 ? TEXT("usare -UseFixedTimeStep -FPS=24") : TEXT("usare -UseFixedTimeStep -FPS=30"));
			}
			if (Frame == (bPortrait ? 90 : bPlay ? 12 * Hz : 255))
			{
				if (View == TEXT("play24"))
				{
					UE_LOG(LogVoxShow, Display, TEXT("passo: margine minimo suole e dita %.1f px al fotogramma %d"), MinMargin, ClosestFrame);
					if (MinMargin < 8.) { return Finish(World, TEXT("suole o dita troppo vicine al bordo")); }
				}
				for (int32 Index = 0; Index < Frame; ++Index)
				{
					if (IFileManager::Get().FileSize(*Image(Index)) <= 0) { return Finish(World, TEXT("fotogramma mancante")); }
				}
				const bool bSaved = FFileHelper::SaveStringToFile(Csv, *(Folder / TEXT("gait.csv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
				return Finish(World, bSaved ? nullptr : TEXT("scrittura CSV fallita"));
			}
			Pose();
			if (!bWarm && Frame == -2 * Hz && (!GShaderCompilingManager || !GShaderCompilingManager->GetNumRemainingJobs())
				&& !FAssetCompilingManager::Get().GetNumRemainingAssets())
			{
				Subject->GetMesh()->InitAnim(true);
				bWarm = true;
			}
		}

		void Capture(UWorld* World, ELevelTick, float)
		{
			if (!bWarm || bFinished || !Subject.IsValid() || Subject->GetWorld() != World) { return; }
			if (Frame < 0 && ((GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs())
				|| FAssetCompilingManager::Get().GetNumRemainingAssets()))
			{
				bWarm = false;
				Frame = -2 * Hz;
				return;
			}
			if (Frame >= 0)
			{
				Sample();
				FScreenshotRequest::RequestScreenshot(Image(Frame), false, false);
			}
			++Frame;
		}

		FSession()
		{
			if (FCommandLine::IsInitialized() && FParse::Param(FCommandLine::Get(), TEXT("VoxDemo"))
				&& FParse::Value(FCommandLine::Get(), TEXT("VoxGait="), Folder))
			{
				Folder.Reset();
				Before = FWorldDelegates::OnWorldPreActorTick.AddRaw(this, &FSession::Prepare);
				After = FWorldDelegates::OnWorldPostActorTick.AddRaw(this, &FSession::Capture);
			}
		}

		~FSession()
		{
			if (Before.IsValid()) { FWorldDelegates::OnWorldPreActorTick.Remove(Before); }
			if (After.IsValid()) { FWorldDelegates::OnWorldPostActorTick.Remove(After); }
		}
	};

	static FSession Session;
}
#endif
