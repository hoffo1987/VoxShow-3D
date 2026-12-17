#include "VoxStudioPreview.h"
#include "VoxAuditorium.h"
#include "MediaPlayer.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/RectLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"
#include "World/VoxDoor.h"
#include "VoxViewTimings.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "VoxShow.h"
#include "Widgets/SWidget.h"
#include "VoxCushionComponent.h"
#include "World/VoxStudioWindow.h"
#include "Voice/VoxVoiceSubsystem.h"

// Il contatore viene rimosso prima di richiedere lo scatto, anche al bivio.
bool UVoxStudioPreview::SampleView(const TCHAR* Name)
{
	if (!MicSamples)
	{
		FVector2D Size;
		GetWorld()->GetGameViewport()->GetViewportSize(Size);
		if (Size != FVector2D(1920,1080)) { FinishCheck(false,TEXT("risoluzione della casa")); return false; }
		MicFrame = 0;
		MicSamples = MakeShared<FVoxViewTimings>(Name);
		GEngine->AddPerformanceDataConsumer(MicSamples);
		return false;
	}
	if (++MicFrame < 180) { return false; }
	GEngine->RemovePerformanceDataConsumer(MicSamples);
	MicSamples.Reset();
	return true;
}
// Dopo l'avvicinamento e la prova con V, ripete F in prima persona e ritrova la vista 6.
void UVoxStudioPreview::CheckMicrophone()
{
	auto Next = [&]() { ++Phase; CheckSeconds = 0.f; };
	auto Toggle = [&]()
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Pressed, 1.f));
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Released, 0.f));
		Next();
	};
	auto Photo = [&](const FString& File)
	{
		PendingPhoto = MicFolder / File;
		FScreenshotRequest::RequestScreenshot(PendingPhoto, false, false);
	};
	auto Look = [&](FVector View, FVector Target, float Angle)
	{
		Lens->SetFieldOfView(Angle);
		Lens->SetWorldLocationAndRotation(Origin + View, (Target - View).Rotation());
	};
	switch (Phase)
	{
	case 6:
	{
		if (CheckSeconds < 1.f) { return; }
		FVector2D Size;
		GetWorld()->GetGameViewport()->GetViewportSize(Size);
		const FHitResult Hit = Aim();
		UE_LOG(LogVoxShow, Display, TEXT("microfono: %.0fx%.0f, camera %s, mira %s a %.2f cm"),
			Size.X, Size.Y, *(Lens->GetComponentLocation() - Origin).ToString(), *GetNameSafe(Hit.GetComponent()), Hit.Distance);
		if (!bFirstPerson || Room.ControlAt(Hit.GetComponent()) != EVoxControl::Mic ||
			FVector::Dist2D(Lens->GetComponentLocation(), Origin + FVector(49, 5, 0)) > 1.)
		{ FinishCheck(false,TEXT("mira sul microfono in prima persona")); return; }
		if (Size != FVector2D(1920,1080)) { FinishCheck(false,TEXT("risoluzione della prova microfono")); return; }
		Toggle();
		break;
	}
	case 7:
		if (CheckSeconds < .35f) { return; }
		if (!bSpeaking || Mouth->GetOpening() <= .35f)
		{
			if (CheckSeconds > 2.f) { FinishCheck(false,TEXT("voce simulata in prima persona")); }
			return;
		}
		Toggle();
		break;
	case 8:
		if (CheckSeconds < 1.5f) { return; }
		if (bSpeaking) { FinishCheck(false,TEXT("arresto voce al microfono")); return; }
		// Inquadratura ferma prima dei PNG, a luci stabili e senza interfaccia.
		MicSamples = MakeShared<FVoxViewTimings>(TEXT("microfono"));
		GEngine->AddPerformanceDataConsumer(MicSamples);
		Next();
		break;
	case 9:
		if (++MicFrame < 180) { return; }
		GEngine->RemovePerformanceDataConsumer(MicSamples);
		MicSamples.Reset();
		MicFrame = 0;
		Photo(TEXT("6-microfono.png"));
		Next();
		break;
	case 10:
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation = false;
		Next();
		break;
	case 11:
	case 12:
	case 13:
	case 14:
	case 15:
	{
		struct FView { FVector From, Target; float Angle; const TCHAR* File; };
		static const FView Views[] = {
			{{73,-24,162},{135,-28,143},90,TEXT("lettura.png")},
			{{72,.9,155},{110.5,.9,154.5},55,TEXT("antipop.png")},
			{{94,-24,159},{110.5,.9,156},47,TEXT("capsula.png")},
			{{91,-28,140},{110.5,.9,143.5},47,TEXT("sospensione.png")},
			{{100,35,160},{110.5,.9,152},67,TEXT("lato.png")}
		};
		const auto& Shot = Views[Phase-11];
		Look(Shot.From, Shot.Target, Shot.Angle);
		if (CheckSeconds < 1.f) { return; }
		Photo(Shot.File);
		Next();
		break;
	}
	case 16:
		if (bFilmMic && MicFrame <= 90)
		{
			const double Shift = FMath::SmoothStep(0.,90.,double(MicFrame));
			Look({73,-30 + Shift*62,158},{107,.9,152.5},64.f);
			if (CheckSeconds < 1.f) { return; }
			Photo(FString::Printf(TEXT("microfono-%03d.png"),MicFrame++));
			return;
		}
		if (!FParse::Param(FCommandLine::Get(),TEXT("VoxFilmBraccio")))
		{
			FinishCheck(true,TEXT("microfono, mire, voce simulata e arresto in prima persona"));
			return;
		}
		// Riaggancia la camera del giocatore dopo i dettagli della capsula.
		SetFirstPerson(true);
		bShowControls = true;
		PC->SetControlRotation((Origin + FVector(110.5,25.4,147) - Lens->GetComponentLocation()).Rotation());
		MicFrame = 0;
		Next();
		break;
	case 17:
	{
		if (CheckSeconds < 1.f) { return; }
		const auto& Arm = Room.Arm;
		const FVector2D Pose = Arm.Setting();
		const FVector Base = Origin + FVector(110.5,60.9,114.5);
		const FVector Elbow = Arm.Elbow();
		const FVector Head = Arm.VoiceTarget();
		const FVector Wrist = Head + FVector(0,5,-14);
		const int32 Frame = MicFrame++;
		auto Key = [&](const FKey& Button, bool Down)
		{
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, Down ? IE_Pressed : IE_Released, Down ? 1.f : 0.f));
		};
		auto Tap = [&](const FKey& Button) { Key(Button,true); Key(Button,false); };
		auto Fail = [&](const TCHAR* Why)
		{
			UE_LOG(LogVoxShow, Display, TEXT("braccio: fotogramma %d, mira %s, presa %d, voce %d, posa %s, gomito %s, testa %s, cavo %.4f"),
				Frame, *GetNameSafe(Aim().GetComponent()), Arm.IsAdjusting(), bSpeaking, *Pose.ToString(),
				*(Elbow-Origin).ToString(), *(Head-Origin).ToString(), Arm.CableLength());
			FinishCheck(false,Why);
		};
		// Le sonde usano le vere collisioni, senza rimediare a una mira mancata con la vicinanza.
		auto Hits = [&](FVector To, EVoxControl Control)
		{
			FHitResult Hit;
			const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxArmCheck), false, Player.Get());
			GetWorld()->LineTraceSingleByChannel(Hit, To - FVector(25,0,0), To, ECC_PhysicsBody, Query);
			if (Room.ControlAt(Hit.GetComponent()) == Control) { return true; }
			UE_LOG(LogVoxShow, Display, TEXT("braccio: sonda %s, colpito %s"),
				*(To-Origin).ToString(), *GetNameSafe(Hit.GetComponent()));
			return false;
		};
		// Distanze fra i tre perni del modello e sviluppo della linea fra le due prese.
		if (Pose.ContainsNaN() || Pose.X < 45.999 || Pose.X > 62.001 || Pose.Y < 15.999 || Pose.Y > 36.001 ||
			!Head.Equals(Origin + FVector(110.5,55.9-Pose.X,128.5+Pose.Y),.02) ||
			!FMath::IsNearlyEqual(FVector::Dist(Base,Elbow),FMath::Sqrt(1777.),.02) ||
			!FMath::IsNearlyEqual(FVector::Dist(Elbow,Wrist),FMath::Sqrt(1690.),.02) ||
			!FMath::IsNearlyEqual(Arm.CableLength(),133.33,.01))
		{ Fail(TEXT("limiti, fulcri o lunghezza del cavo")); return; }
		const FVector Grip = (Elbow+Wrist)*.5;
		if (!Hits((Base+Elbow)*.5,EVoxControl::Arm) || !Hits(Grip,EVoxControl::Arm) || !Hits(Head,EVoxControl::Mic))
		{ Fail(TEXT("collisioni delle bielle o della testata")); return; }

		// A 30 fotogrammi al secondo, seguire l'avambraccio fino al blocco col destro.
		// Si insiste oltre i fermi per provare il limite, poi si lascia smorzare il moto.
		const bool bVoiceTest = Frame >= 126 && Frame < 156;
		PC->SetControlRotation(((bVoiceTest ? Head : Grip) - Lens->GetComponentLocation()).Rotation());
		if (bSpeaking && !bVoiceTest) { Fail(TEXT("voce durante la regolazione")); return; }
		if (Frame == 0 && !Pose.Equals(FVector2D(55,26),.01)) { Fail(TEXT("posa di partenza")); return; }
		if (Frame == 0 || Frame == 57 || Frame == 162)
		{
			if (Arm.IsAdjusting() || Room.ControlAt(Aim().GetComponent()) != EVoxControl::Arm)
			{ Fail(TEXT("presa del braccio")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 6 || Frame == 63)
		{
			if (!Arm.IsAdjusting()) { Fail(TEXT("F sulle bielle")); return; }
			Key(Frame == 6 ? EKeys::X : EKeys::Z,true);
		}
		if (Frame >= 6 && Frame <= 21 && Frame%3 == 0) { Tap(EKeys::MouseScrollUp); }
		if (Frame >= 63 && Frame <= 96 && Frame%3 == 0) { Tap(EKeys::MouseScrollDown); }
		if (Frame == 27) { Key(EKeys::X,false); }
		if (Frame == 99) { Key(EKeys::Z,false); }
		if (Frame == 43 || Frame == 116)
		{
			const bool bHigh = Frame == 43;
			UE_LOG(LogVoxShow, Display, TEXT("braccio: estremo %s, posa %s, gomito %s, testa %s, cavo %.4f cm"),
				bHigh ? TEXT("alto") : TEXT("basso"), *Pose.ToString(), *(Elbow-Origin).ToString(), *(Head-Origin).ToString(), Arm.CableLength());
			if (!Arm.IsAdjusting() || !Pose.Equals(bHigh ? FVector2D(62,36) : FVector2D(46,16),.1))
			{ Fail(TEXT("estremo della corsa")); return; }
			Tap(bHigh ? EKeys::F : EKeys::RightMouseButton);
		}
		// Fuori dalla regolazione gli stessi tasti devono lasciare immobile il braccio.
		if (Frame == 47) { Key(EKeys::Z,true); Tap(EKeys::MouseScrollDown); }
		if (Frame == 52) { Key(EKeys::Z,false); }
		if (Frame == 56 && (Arm.IsAdjusting() || !Pose.Equals(FVector2D(62,36),.1)))
		{ Fail(TEXT("blocco con F")); return; }
		if (Frame >= 123 && Frame <= 162 && (Arm.IsAdjusting() || !Pose.Equals(FVector2D(46,16),.1)))
		{ Fail(TEXT("blocco col destro o stabilità durante la voce")); return; }
		if (Frame == 132)
		{
			if (Room.ControlAt(Aim().GetComponent()) != EVoxControl::Mic) { Fail(TEXT("mira sulla testata spostata")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 148)
		{
			if (!bSpeaking) { Fail(TEXT("voce sulla testata spostata")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 168)
		{
			if (!Arm.IsAdjusting()) { Fail(TEXT("presa prima del riordino")); return; }
			Tap(EKeys::BackSpace);
		}
		if (Frame == 186)
		{
			if (Arm.IsAdjusting() || !Pose.Equals(FVector2D(55,26),.01) ||
				!Elbow.Equals(Origin+FVector(110.5,44.9,153.5),.01) || Room.ControlAt(Aim().GetComponent()) != EVoxControl::Arm)
			{ Fail(TEXT("ripristino di fulcri, collisioni e presa")); return; }
		}
		if (Frame <= 125 || Frame == 147 || Frame == 186)
		{
			const FString File = Frame <= 125 ? FString::Printf(TEXT("braccio-%03d.png"),Frame)
				: FString(Frame == 147 ? TEXT("braccio-voce.png") : TEXT("braccio-ripristino.png"));
			PendingPhoto = MicFolder / File;
			FScreenshotRequest::RequestScreenshot(PendingPhoto,true,false);
		}
		if (Frame > 186) { FinishCheck(true,TEXT("braccio, estremi, cavo, collisioni, blocchi, voce e ripristino")); }
		break;
	}
	}
}

void UVoxStudioPreview::CheckCinema()
{
	using namespace VoxAuditorium;
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const bool bMovie = FParse::Param(FCommandLine::Get(),TEXT("VoxFilmCinema"));
	const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
		(bLight ? TEXT("Foto/CinemaLeggera") : TEXT("Foto/Cinema")));
	auto Photo = [&](const FString& File,bool UI=false)
	{
		PendingPhoto = Folder / (File+TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(PendingPhoto,UI,false);
	};
	auto Key = [&](FKey Button,bool Down)
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
	};
	auto Tap = [&](FKey KeyCode){ Key(KeyCode,true); Key(KeyCode,false); };
	auto Step = [&](){ ++Phase; CheckSeconds=0; CinemaFrame=0; };
	auto Fail = [&](const TCHAR* Reason)
	{
		UE_LOG(LogVoxShow,Display,TEXT("cinema: fase %d, posizione %s, tempo %.3f"),Phase,*Player->GetActorLocation().ToString(),FocusTime);
		FinishCheck(false,Reason);
	};
	switch (Phase)
	{
	case 160:
		if (CheckSeconds>22.f) { Fail(TEXT("lettore o luce di proiezione")); return; }
		if (LightSurfaces.Num()!=6 || !ProjectionLight.IsValid() || !FilmWings[0].IsValid() || !FilmWings[1].IsValid())
		{ Fail(TEXT("circuiti del cinema")); return; }
		if (bProjectorRunning && CinemaFade<.96f) { Fail(TEXT("proiezione anticipata")); return; }
		if (!CinemaFrame) { IFileManager::Get().MakeDirectory(*Folder,true); }
		if (bMovie && CinemaFrame<212)
		{
			Photo(FString::Printf(TEXT("luci-%03d"),CinemaFrame++));
			return;
		}
		if (!bMovie && !CinemaFrame && CheckSeconds>.72f) { Photo(TEXT("accesa")); ++CinemaFrame; return; }
		if (!bMovie && CinemaFrame==1 && CinemaFade>=.57f) { Photo(TEXT("transizione")); ++CinemaFrame; return; }
		if (!FilmMaterial || !FilmPlayer || !FilmPlayer->IsPlaying() || Ignition<1.f || MeterCount<6) { return; }
		if (MotorSpeed<.99f || FilmTravel<=0.) { Fail(TEXT("trascinamento durante il film")); return; }
		if (!bMovie && CinemaFrame==2) { Photo(TEXT("buio")); ++CinemaFrame; return; }
		if (bMovie)
		{
			// Per la ripresa campione parti con l'idrovolante già nel quadro.
			if (FilmPlayer->GetDuration().GetTotalSeconds()>14) { FilmPlayer->Seek(FTimespan::FromSeconds(6.6)); }
			Phase=162;
			break;
		}
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation=false;
		bHouseLights=true;
		Step();
		break;
	case 161:
	{
		if (bHouseLights && CinemaFade>0.f) { return; }
		struct FView { const TCHAR* File; FVector From; FVector To; float FOV; };
		static const FView Views[]={
			{TEXT("platea"),{4620,0,-288},{2400,0,-395},88},
			{TEXT("ingresso"),{5196,-345,-198},{3110,89,-430},88},
			{TEXT("schermo"),{3614,-184,-510},{2390,0,-421},81},
			{TEXT("palco"),{2716,121,-660},{4800,0,-337},93},
			{TEXT("balconata"),{4840,906,-192},{2980,-316,-472},86},
			{TEXT("poltrone"),{3850,-6,-510},{4160,384,-460},68},
			{TEXT("popcorn"),{4588,53,-337},{4676,130,-366},40},
			{TEXT("applique"),{3692,480,-337},{3840,1011,-302},55},
			{TEXT("volta"),{3430,136,-540},{4118,0,-52},102},
			{TEXT("passatoia"),{3790,0,-542},{4190,10,-565},83},
			{TEXT("retro"),{4467,-74,-315},{5220,0,-177},72},
			{TEXT("sipario"),{2954,385,-587},{2438,638,-523},58},
			{TEXT("fila"),{4670,103,-323},{4528,211,-390},63},
			{TEXT("diffusione"),{3300,471,-333},{3526,1011,-346},61},
			{TEXT("sospensione"),{4353,105,-413},{3964,0,-104},62},
			{TEXT("uscita"),{2803,608,-662},{2626,987,-702},66},
			{TEXT("uscita-frontale"),{2682,628,-691},{2682,1040,-691},72},
			{TEXT("uscita-palco"),{2556,712,-673},{2682,1040,-692},83},
			{TEXT("uscita-opposta"),{2930,-730,-684},{2682,-1040,-692},80},
			{TEXT("maniglione"),{2713,912,-691},{2636,1038,-713},57},
			{TEXT("cerniera"),{2640,953,-629},{2593,1039,-618},47},
			{TEXT("cuscini"),{4404,144,-348},{4529,207,-394},60},
			{TEXT("scocca"),{4638,54,-355},{4556,135,-402},57},
			{TEXT("bracciolo"),{4462,143,-366},{4517,173,-400},47},
			{TEXT("poggiatesta"),{4456,103,-352},{4536,132,-369},52},
			{TEXT("numero"),{4620,102,-381},{4558,130,-389},49},
			{TEXT("rivestimento"),{3927,42,-546},{3980,129,-581},55},
			{TEXT("targa"),{4031,17,-530},{4071,89,-541},53},
			{TEXT("gradino"),{3919,19,-553},{3992,64,-584},58},
			{TEXT("scala-laterale"),{3124,-911,-665},{3541,-936,-700},79},
			{TEXT("cassa"),{3194,733,-610},{3004,976,-647},47},
			{TEXT("ribalta"),{2864,-292,-685},{2504,-588,-765},68},
			{TEXT("palcoscenico"),{3193,0,-593},{2400,0,-502},97},
			{TEXT("intradosso"),{3170,-581,-373},{3550,-107,-63},92},
			{TEXT("traversa"),{2700,-732,-695},{2770,-341,-815},87},
			{TEXT("ripresa-aria"),{2747,-343,-743},{2860,-232,-834},64},
			{TEXT("quinta"),{3680,-668,-451},{3320,-998,-424},81},
			{TEXT("gradinata"),{3122,-922,-583},{3943,-916,-507},76},
			{TEXT("laterale"),{4968,795,-236},{2400,0,-448},75}
		};
		const int32 N = CinemaFrame/44;
		if (N>=int32(UE_ARRAY_COUNT(Views)))
		{
			if (bHouseLights)
			{
				bHouseLights=false;
				Lens->SetWorldLocationAndRotation(CinemaOrigin+FVector(3892,3,-508),FRotator(-19,6,0));
				Lens->SetFieldOfView(77);
				return;
			}
			if (CinemaFade<1.f) { return; }
			if (CinemaFrame==44*int32(UE_ARRAY_COUNT(Views)))
			{
				Photo(TEXT("passi-buio"));
				++CinemaFrame;
				return;
			}
			SetFirstPerson(true);
			Step();
			break;
		}
		const auto& Shot=Views[N];
		Lens->SetWorldLocationAndRotation(CinemaOrigin+Shot.From,(Shot.To-Shot.From).Rotation());
		Lens->SetFieldOfView(Shot.FOV);
		if (CinemaFrame%44!=43) { ++CinemaFrame; return; }
		if (N==0 || N==3)
		{
			if (!MicSamples)
			{
				MicFrame=0;
				MicSamples=MakeShared<FVoxViewTimings>(Shot.File);
				GEngine->AddPerformanceDataConsumer(MicSamples);
				return;
			}
			if (++MicFrame<180) { return; }
			GEngine->RemovePerformanceDataConsumer(MicSamples);
			MicSamples.Reset();
		}
		Photo(Shot.File);
		++CinemaFrame;
		break;
	}
	case 162:
		if (CinemaFade<1.f) { return; }
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(CinemaOrigin+FVector(4450,0,-406),false,nullptr,ETeleportType::TeleportPhysics);
		PC->SetControlRotation(FRotator(-25,58,0));
		Step();
		break;
	case 163:
		if (CheckSeconds>.45f) { Tap(EKeys::F); Step(); }
		break;
	case 164:
	{
		if (!bCinemaSeat && CheckSeconds>.2f) { Fail(TEXT("seduta del cinema")); return; }
		if (!bCinemaSeat) { return; }
		const int32 Frame=CinemaFrame++;
		if (Frame==15) { SampledFilmTime=FilmPlayer->GetTime().GetTotalSeconds(); Tap(EKeys::G); }
		if (Frame==15 && !bMovie) { Photo(TEXT("seduto")); }
		if (bMovie && Frame<=132) { Photo(FString::Printf(TEXT("focus-%03d"),Frame),true); }
		if (!bMovie && FocusTime>.53f && bWatching && PropFrame==0) { Photo(TEXT("sfocatura"),true); PropFrame=1; }
		if ((bMovie && Frame==80) || (!bMovie && bWatching && FocusTime==1.f))
		{
			if (!bWatching || FocusTime<.999f || !FilmPlayer->IsPlaying()
				|| FMath::Abs(FilmPlayer->GetTime().GetTotalSeconds()-SampledFilmTime)<.1)
			{
				Fail(TEXT("continuità del film durante il focus")); return;
			}
			if (!bMovie) { Photo(TEXT("film"),true); }
			Tap(EKeys::G);
		}
		if (Frame>(bMovie ? 132 : 16) && FocusTime==0 && !bWatching)
		{
			if (!PC->GetControlRotation().Equals(BeforeFilm,.05) || PC->IsMoveInputIgnored())
			{ Fail(TEXT("ritorno dalla proiezione")); return; }
			if (bMovie) { FinishCheck(true,TEXT("cinema, 212 fotogrammi delle luci e 133 del focus")); return; }
			if (PropFrame!=1) { Fail(TEXT("comando di focus")); return; }
			Photo(TEXT("ritorno"));
			Tap(EKeys::F); Step();
		}
		break;
	}
	case 165:
		if (bSeated) { Fail(TEXT("ritorno in piedi")); return; }
		PC->SetControlRotation(FRotator(-10,180,0));
		Key(EKeys::W,true); Step();
		break;
	case 166:
	case 167:
	{
		const FVector P=Player->GetActorLocation()-CinemaOrigin;
		if (CheckSeconds>21 || P.Z < -780)
		{ Key(EKeys::W,false); Key(EKeys::LeftShift,false); Fail(TEXT("percorrenza corsia")); return; }
		if (Phase==166 && P.X<2800 && P.Z< -700)
		{
			UE_LOG(LogVoxShow,Display,TEXT("cinema: in ribalta %s"),*P.ToString());
			PC->SetControlRotation(FRotator(14,0,0));
			Phase=167;
			CheckSeconds=0;
		}
		else if (Phase==167 && P.X>5100 && P.Z> -303)
		{
			UE_LOG(LogVoxShow,Display,TEXT("cinema: risalita %d in %.2f s, %s"),CinemaFrame+1,CheckSeconds,*P.ToString());
			if (CinemaFrame++==0)
			{
				Key(EKeys::LeftShift,true);
				PC->SetControlRotation(FRotator(-10,180,0));
				Phase=166;
				CheckSeconds=0;
				break;
			}
			Key(EKeys::LeftShift,false);
			Key(EKeys::W,false);
			Tap(EKeys::I);
			Step();
		}
		break;
	}
	case 168:
		if (CheckSeconds>2.2f)
		{
			if (!bHouseLights || CinemaFade>.01f) { Fail(TEXT("accensione sala")); return; }
			PC->SetControlRotation(FRotator(-6,146,0));
			Tap(EKeys::I);
			Tap(EKeys::G);
			Step();
		}
		break;
	case 169:
		if (FocusTime>.4f)
		{
			Tap(EKeys::G);
			Step();
		}
		else if (CheckSeconds>2.) { Fail(TEXT("inizio focus in piedi")); }
		break;
	case 170:
		if (CheckSeconds>2.85f)
		{
			if (bWatching || FocusTime>0.f || PC->IsMoveInputIgnored() || bHouseLights || CinemaFade<.99f ||
				!PC->GetControlRotation().Equals(FRotator(-6,146,0),.1f))
			{ Fail(TEXT("inversione del focus in piedi o luci")); return; }
			Tap(EKeys::P);
			Step();
		}
		break;
	case 171:
		if (CheckSeconds>2.f)
		{
			if (!bCinemaPaused || CinemaFade>0.f || Ignition>0.f || FilmPlayer->IsPlaying())
			{ Fail(TEXT("pausa e accensione")); return; }
			Photo(TEXT("pausa"));
			bShowControls=true;
			Tap(EKeys::P);
			Step();
		}
		break;
	case 172:
		if (CheckSeconds>3.7f)
		{
			if (bCinemaPaused || CinemaFade<1.f || Ignition<1.f || !FilmPlayer->IsPlaying())
			{ Fail(TEXT("ripartenza nel buio")); return; }
			if (Overlay->GetRenderOpacity()>0.f) { Fail(TEXT("guida sopra il film")); return; }
			Tap(EKeys::H);
			Step();
		}
		break;
	case 173:
		if (CheckSeconds>.2f)
		{
			if (!bCinemaGuide || Overlay->GetRenderOpacity()!=1.f) { Fail(TEXT("richiamo guida in sala")); return; }
			Tap(EKeys::H);
			Step();
		}
		break;
	case 174:
		if (CheckSeconds>.2f)
		{
			if (bCinemaGuide || Overlay->GetRenderOpacity()>0.f) { Fail(TEXT("chiusura guida in sala")); return; }
			FinishCheck(true,TEXT("cinema, proiezione, poltrona, platea nei due sensi, luci, focus, pausa, ripresa e guida"));
		}
		break;
	}
}

// Prova nella stessa sala e con gli stessi tasti del giocatore. Tempi di simulazione
// per la fisica, anche quando il salvataggio dei fotogrammi rallenta la macchina.
void UVoxStudioPreview::CheckProps()
{
	// La visita del 036 usa il percorso del 031 per scala e platea.
	if ((Phase == 147 && FParse::Param(FCommandLine::Get(),TEXT("VoxBivio"))) ||
		(Wings && (Phase == 148 || Phase >= 154)))
	{
		CheckWings();
		return;
	}
	auto Key = [&](const FKey& Button, bool Down)
	{
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, Down ? IE_Pressed : IE_Released, Down ? 1.f : 0.f));
	};
	auto Tap = [&](const FKey& Button) { Key(Button, true); Key(Button, false); };
	auto Next = [&]() { ++Phase; CheckSeconds = 0.f; };
	auto Place = [&](double X, double Y, FVector Target)
	{
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(Origin + FVector(X,Y,90), false, nullptr, ETeleportType::TeleportPhysics);
		PC->SetControlRotation((Target-FVector(X,Y,162)).Rotation());
	};
	auto Foto = [&](const TCHAR* Name)
	{
		const bool Light = FParse::Param(FCommandLine::Get(), TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(Light ? TEXT("Foto/SalaLeggera") : TEXT("Foto/Sala")));
		PendingPhoto = Folder / Name;
		FScreenshotRequest::RequestScreenshot(PendingPhoto,true,false);
	};
	auto Fail = [&](const TCHAR* Why)
	{
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: fase %d, mira %s, centro %s, mano %d"), Phase,
			*GetNameSafe(Aim().GetActor()), TestItem.IsValid() ? *(TestItem->Center()-Origin).ToString() : TEXT("-"), Hands.IsHolding());
		FinishCheck(false,Why);
	};
	if (bFilmProps && ((Phase >= 68 && Phase <= 72) || (Phase >= 74 && Phase <= 78) || (Phase >= 109 && Phase <= 113)
		|| Phase == 117 || Phase == 118))
	{
		const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			TEXT("Foto/Oggetti") / FString::Printf(TEXT("presa-%03d.png"), PropFrame++));
		if (PropFrame == 1) { IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true); }
		FScreenshotRequest::RequestScreenshot(Path,true,false);
	}
	const bool Paper = Phase >= 73 && Phase <= 78;
	const bool Round = Phase >= 108;
	const FVector StartEye = Paper ? FVector(190,72,162) : (Round ? FVector(138,205,162) : FVector(294,207,162));
	const FVector LocalAim = Paper ? FVector(0,0,.6) : (Round ? FVector(-5,0,10) : FVector(9,0,23));
	switch (Phase)
	{
	case 154:
	{
		if (!BoothReturn.IsValid() || !BoothSpill.IsValid() || !Reels[0].IsValid() || !Reels[1].IsValid() || !BoothLens)
		{ Fail(TEXT("gruppi del proiettore")); return; }
		for (auto& Pointer : ClockHands)
		{
			if (!Pointer.IsValid()) { Fail(TEXT("lancette dell'orologio")); return; }
		}
		for (int32 I=0;I<2;++I)
		{
			if (!Needles[I].IsValid() || !Pilots[I].IsValid()) { Fail(TEXT("strumenti della consolle")); return; }
		}
		bool bAttached=false;
		for (TActorIterator<AVoxDoor> It(GetWorld()); It; ++It)
		{
			if (It->DoorId!=TEXT("proiettore") || !It->GetLeaf()) { continue; }
			for (const USceneComponent* Part : It->GetLeaf()->GetAttachChildren())
			{
				if (Part && Part->ComponentHasTag(TEXT("BoothDoorFacing")) &&
					Part->GetRelativeTransform().Equals(FTransform::Identity,.001))
				{
					bAttached=true;
				}
			}
		}
		if (!bAttached) { Fail(TEXT("rivestimento dell'anta della cabina")); return; }
		SetFirstPerson(true);
		Player->GetCharacterMovement()->StopMovementImmediately();
		Player->SetActorLocation(CinemaOrigin+VoxAuditorium::PlanBooth+FVector(-164,-126,90),false,nullptr,ETeleportType::TeleportPhysics);
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation=false;
		PropFrame=0;
		Next();
		break;
	}
	case 155:
		if (!InBooth()) { Fail(TEXT("arrivo in cabina")); return; }
		if (CheckSeconds>.3f) { Tap(EKeys::P); Next(); }
		break;
	case 156:
	{
		if (!bBenchPreview || !FeedMaterial || MotorSpeed<1.f || MeterCount<1)
		{
			if (CheckSeconds>18.f) { Fail(TEXT("ritorno video in cabina")); }
			return;
		}
		for (int32 I=0;I<2;++I)
		{
			const auto Transform=Reels[I]->GetComponentTransform();
			const double Roll=Needles[I]->GetRelativeRotation().Roll;
			if (!FMath::IsNearlyEqual(Roll,54.-108.*VideoLevel[I],.01) || FMath::Abs(Roll)>54.01)
			{ Fail(TEXT("indice fuori dalla scala del controllo video")); return; }
			if (!Transform.TransformPosition(FVector(0,0,23)).Equals(Hubs[I],.01))
			{ Fail(TEXT("centro della bobina fuori asse")); return; }
			const FQuat Turn(FVector::RightVector,FilmTravel/(I ? 13. : 18.));
			if (!Transform.GetRotation().Equals(Turn,.0001))
			{
				UE_LOG(LogVoxShow,Display,TEXT("bobina %d, scarto di %.6f gradi dopo %.3f cm"),
					I,FMath::RadiansToDegrees(Transform.GetRotation().AngularDistance(Turn)),FilmTravel);
				Fail(TEXT("rotazione della bobina incoerente con il trascinamento"));
				return;
			}
		}
		const bool bMovie=FParse::Param(FCommandLine::Get(),TEXT("VoxFilmCabina"));
		if (PropFrame%180==0)
		{
			UE_LOG(LogVoxShow,Display,TEXT("cabina: livelli video %.3f %.3f, riflesso %.2f lm"),
				VideoLevel[0],VideoLevel[1],BoothSpill->Intensity);
		}
		const bool bBenchFilm=bMovie && FParse::Param(FCommandLine::Get(),TEXT("VoxFilmBanco"));
		const bool bDetailFilm=bBenchFilm && FParse::Param(FCommandLine::Get(),TEXT("VoxFilmDettagli"));
		const bool bLight=FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight?TEXT("Foto/CabinaLeggera"):TEXT("Foto/Cabina")));
		if (PropFrame==0) { IFileManager::Get().MakeDirectory(*Folder,true); }
		const FVector Base=VoxAuditorium::PlanBooth+CinemaOrigin;
		struct FView { const TCHAR* File; FVector From; FVector To; float Fov; };
		static const FView Views[]={
			{TEXT("salita"),{225,-312,-210},{228,94,-6},85},
			{TEXT("passaggio"),{-55,-228,-189},{225,-296,-189},75},
			{TEXT("discesa"),{222,306,159},{228,-86,-124},85},
			{TEXT("corrimano"),{236,-43,-34},{159,-138,-193},72},
			{TEXT("sbarco"),{226,144,72},{142,297,138},84},
			{TEXT("cabina"),{-195,-112,153},{12,31,116},95},
			{TEXT("proiettore"),{101,-226,126},{-8,-6,111},79},
			{TEXT("trasporto"),{23,-118,151},{5,-30,139},63},
			{TEXT("ottica"),{102,-74,151},{63,-3,135},52},
			{TEXT("bobina"),{-44,-127,197},{-4,-35,178},67},
			{TEXT("pannello"),{-149,-37,153},{-74,14,140},67},
			{TEXT("banco"),{-86,-84,145},{-69,-302,114},95},
			{TEXT("giuntatrice"),{22,-222,148},{9,-301,99},61},
			{TEXT("riavvolgitore"),{-155,-202,148},{-164,-300,115},75},
			{TEXT("archivio"),{50,100,162},{-100,295,122},88},
			{TEXT("ritorno"),{-84,142,151},{-274,174,144},74},
			{TEXT("insieme"),{101,-229,171},{-102,117,112},93},
			{TEXT("macchina"),{-183,-202,146},{13,5,106},81},
			{TEXT("pavimento"),{-192,93,144},{-55,-81,7},85},
			{TEXT("orologio"),{-103,-129,157},{-295,-99,166},83},
			{TEXT("binari"),{-178,-194,178},{-22,53,298},92},
			{TEXT("parete-scala"),{207,-159,-136},{222,91,5},91},
			{TEXT("alzata"),{223,-171,-201},{208,-86,-234},72},
			{TEXT("ingranaggi"),{21,-97,143},{-12,-28,148},49},
			{TEXT("plancia"),{-158,128,134},{-239,172,102},61},
			{TEXT("strumenti"),{-92,-132,154},{-69,-323,185},90},
			{TEXT("tavolo"),{-55,-167,202},{-63,-303,97},92},
			{TEXT("visore"),{90,-235,141},{50,-306,108},60},
			{TEXT("quadranti"),{-190,174,124},{-269,174,117},69},
			{TEXT("mixer"),{-186,204,154},{-246,194,99},61},
			{TEXT("tastiera"),{-177,123,136},{-244,136,97},50},
			{TEXT("mobile"),{-93,117,131},{-267,174,115},80},
			{TEXT("volta-cabina"),{-159,33,160},{-48,-15,300},97},
			{TEXT("aspirazione"),{-91,-80,207},{-62,0,296},86},
			{TEXT("interruttori"),{-159,-164,175},{-290,-189,164},79},
			{TEXT("pedana"),{-88,73,111},{-164,146,11},78},
			{TEXT("documenti"),{-148,-232,157},{-147,-281,91},60},
			{TEXT("raccoglitori"),{-136,169,160},{-153,309,151},72},
			{TEXT("cassetti"),{-147,-152,81},{-210,-278,59},65},
			{TEXT("pannelli"),{-5,-213,178},{31,-326,188},61},
			{TEXT("rastrelliera"),{-94,-189,172},{-73,-320,188},59},
			{TEXT("lame"),{-55,-229,184},{-73,-319,190},59},
			{TEXT("nastri"),{-148,-207,179},{-184,-317,185},58},
			{TEXT("molle"),{58,-246,191},{44,-325,207},57},
			{TEXT("intradosso-cabina"),{-127,-183,148},{-57,26,295},90},
			{TEXT("sospensione"),{-118,-118,205},{-66,-211,263},88},
			{TEXT("raccordi"),{-202,-22,215},{-157,-64,298},72},
			{TEXT("diffusori-cabina"),{-55,79,213},{-63,0,295},84},
		};
		const FIntPoint Size=FilmPlayer->GetVideoTrackDimensions(INDEX_NONE,INDEX_NONE);
		const FVector Display=BoothReturn->GetRelativeScale3D();
		if (Size.Y>0 && !FMath::IsNearlyEqual(Display.X/Display.Y,double(Size.X)/Size.Y,.001))
		{ Fail(TEXT("proporzioni del ritorno video")); return; }
		const int32 N=PropFrame/38;
		if ((bMovie && PropFrame>=405) || (!bMovie && N>=int32(UE_ARRAY_COUNT(Views))))
		{
			Tap(EKeys::P);
			Next();
			break;
		}
		FView V=Views[bMovie ? 0 : N];
		if (bMovie)
		{
			// Una carrellata continua all'altezza degli occhi segue le due svolte
			// dei pianerottoli. Due stacchi mostrano il trascinamento e il ritorno.
			const int32 F=PropFrame-30;
			const auto Ease=[&](int32 A,int32 B){ return FMath::SmoothStep(double(A),double(B),double(F)); };
			if (bBenchFilm)
			{
				auto Dolly=[&](int32 A,int32 B,FVector Eye,FVector End,FVector Aim,FVector Final,float Fov)
				{
					const double T=Ease(A,B);
					V.From=FMath::Lerp(Eye,End,T);
					V.To=FMath::Lerp(Aim,Final,T);
					V.Fov=Fov;
				};
				if (bDetailFilm)
				{
					// Cinque passaggi dal piano del banco alle sospensioni e sopra la lanterna.
					if (F<75) { Dolly(0,75,{-131,-80,144},{-89,-134,166},{-65,-300,136},{-72,-309,160},90); }
					else if (F<158) { Dolly(75,158,{-179,-203,175},{-60,-204,183},{-184,-316,183},{-70,-323,189},66); }
					else if (F<226) { Dolly(158,226,{-88,-217,189},{13,-218,174},{-84,-318,186},{36,-322,189},59); }
					else if (F<299) { Dolly(226,299,{-166,-96,171},{-37,-128,181},{-82,-201,255},{-29,-209,269},84); }
					else { Dolly(299,375,{-148,-118,201},{-14,-120,187},{-89,0,295},{-37,0,293},82); }
				}
				else if (F<81) { Dolly(0,81,{-147,-75,143},{-62,-133,167},{-73,-305,133},{-66,-307,151},90); }
				else if (F<165) { Dolly(81,165,{-120,-210,151},{7,-220,150},{-149,-311,103},{20,-305,105},68); }
				else if (F<235) { Dolly(165,235,{-186,206,151},{-182,137,123},{-248,189,102},{-269,171,122},64); }
				else if (F<297) { Dolly(235,297,{-88,92,118},{-84,141,166},{-223,168,62},{-273,174,154},73); }
				else { Dolly(297,375,{-188,-133,161},{-97,-148,142},{-44,0,243},{-8,-22,145},82); }
			}
			else if (F<246)
			{
				const double X=FMath::Lerp(-93.,225.,Ease(0,60))-286.*Ease(192,249);
				const double Y=-296.+567.*Ease(42,206)-127.*Ease(217,253);
				const double Height=F>=206 ? 0. : FMath::Clamp(.75*Y-180.,-360.,0.);
				const double Yaw=90.*Ease(28,78)+90.*Ease(170,215)+76.*Ease(211,250);
				const double Pitch=2.+24.*Ease(30,71)-32.*Ease(148,205)-3.*Ease(210,247);
				V.From=FVector(X,Y,Height+159.);
				V.To=V.From+FRotator(Pitch,Yaw,0).Vector()*168.;
				V.Fov=83;
			}
			else if (F<334)
			{
				const double T=Ease(246,334);
				V.From=FMath::Lerp(FVector(97,-206,133),FVector(-43,-125,167),T);
				V.To=FMath::Lerp(FVector(1,-8,120),FVector(3,-34,141),T);
				V.Fov=68.f-15.f*T;
			}
			else
			{
				V=Views[15];
				V.From.Y+=36.*Ease(334,375);
			}
		}
		Lens->SetWorldLocationAndRotation(Base+V.From,(V.To-V.From).Rotation());
		Lens->SetFieldOfView(V.Fov);
		const bool bSave=bMovie ? PropFrame>=30 : PropFrame%38==37;
		if (bSave)
		{
			const TCHAR* Prefix=bDetailFilm ? TEXT("dettagli") : (bBenchFilm ? TEXT("banco") : TEXT("visita"));
			PendingPhoto=Folder/(bMovie ? FString::Printf(TEXT("%s-%03d.png"),Prefix,PropFrame-30) : FString(V.File)+TEXT(".png"));
			FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		}
		++PropFrame;
		break;
	}
	case 157:
		if (CheckSeconds>.94f)
		{
			if (bBenchPreview || MotorSpeed>0.f || FilmTravel<30. || FilmPlayer->IsPlaying() || BoothSpill->Intensity>0.f)
			{ Fail(TEXT("arresto motore in cabina")); return; }
			for (int32 I=0;I<2;++I)
			{
				if (!FMath::IsNearlyEqual(Needles[I]->GetRelativeRotation().Roll,54.,.01))
				{ Fail(TEXT("ritorno a zero degli strumenti")); return; }
			}
			FinishCheck(true,TEXT("cabina, strumenti, ritorno video e due bobine in asse, avvio e arresto"));
		}
		break;
	case 147:
	{
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxDoorClearance),false,Player.Get());
		const FCollisionShape Body = Player->GetCapsuleComponent()->GetCollisionShape();
		int32 Thresholds = 0;
		for (TActorIterator<AVoxDoor> It(GetWorld()); It; ++It)
		{
			// Nel confronto senza arredi la scala non è ancora montata.
			if (!It->ActorHasTag(TEXT("VoxGenerato")) || It->SpaceB==TEXT("cinema")) { continue; }
			const FVector Crossing = It->GetActorForwardVector()*95.;
			const FVector At = It->GetActorLocation()+FVector(0,0,92);
			FHitResult Hit;
			if (GetWorld()->SweepSingleByChannel(Hit,At-Crossing,At+Crossing,FQuat::Identity,ECC_Pawn,Body,Query))
			{
				UE_LOG(LogVoxShow,Display,TEXT("casa: %s passaggio ostruito da %s a %s"),
					*GetNameSafe(*It),*GetNameSafe(Hit.GetComponent()),*Hit.ImpactPoint.ToString());
				Fail(TEXT("varco della casa")); return;
			}
			++Thresholds;
		}
		UE_LOG(LogVoxShow,Display,TEXT("casa: %d varchi attraversabili"),Thresholds);
		if (Thresholds != 12) { Fail(TEXT("numero di passaggi nella casa")); return; }
		bShowControls = false;
		PropFrame = 0;
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation = false;
		Next();
		break;
	}
	case 148:
	{
		// Inquadrature del confronto senza arredi al piano terra.
		struct FHouseView { const TCHAR* File; FVector From; FVector To; };
		static const FHouseView Views[] = {
			{TEXT("corridoio"), {690,-448,162}, {2650,-460,138}},
			{TEXT("targa"), {474,-497,160}, {509,-640,163}},
			{TEXT("ingresso"), {-802,0,157}, {-1140,0,153}},
			{TEXT("foyer"), {-935,0,162}, {-10,0,148}},
			{TEXT("accoglienza"), {-808,12,162}, {-652,197,122}},
			{TEXT("ristoro"), {3820,-460,162}, {4208,-313,114}},
			{TEXT("ristoro-tavolo"), {4046,-554,162}, {3977,-724,90}},
			{TEXT("stanza-2"), {1256,-772,162}, {1549,-1000,131}},
			{TEXT("stanza-3"), {2444,-772,162}, {2151,-1000,131}},
			{TEXT("stanza-4"), {3056,-772,162}, {3349,-1000,131}},
			{TEXT("stanza-5"), {644,772,162}, {351,1000,131}},
			{TEXT("stanza-6"), {1256,772,162}, {1549,1000,131}},
			{TEXT("stanza-7"), {2444,772,162}, {2151,1000,131}},
			{TEXT("stanza-8"), {3056,772,162}, {3349,1000,131}},
			{TEXT("cabina"), {3794,590,162}, {4103,400,127}},
			{TEXT("rampa"), {5341,295,159}, {5344,-89,-117}},
			{TEXT("platea"), {5080,-617,-185}, {2750,125,-447}},
			{TEXT("proiezione"), {4394,0,-344}, {2400,0,-450}},
			{TEXT("poltrone"), {2705,-574,-675}, {4664,113,-358}},
		};
		const bool bBefore = FParse::Param(FCommandLine::Get(),TEXT("VoxCasaPrima"));
		const int32 Shot = PropFrame/48;
		if (Shot >= int32(UE_ARRAY_COUNT(Views)) - (bBefore ? 4 : 0))
		{
			if (bBefore) { FinishCheck(true,TEXT("casa prima degli arredi")); return; }
			SetFirstPerson(true);
			// Il collaudo usa il normale movimento della capsula, compresa la risalita.
			Player->GetCharacterMovement()->StopMovementImmediately();
			Player->SetActorLocation(FVector(5340,294,90),false,nullptr,ETeleportType::TeleportPhysics);
			PC->SetControlRotation(FRotator(-26,-90,0));
			Next();
			break;
		}
		const auto& View = Views[Shot];
		Lens->SetWorldLocationAndRotation(View.From,(View.To-View.From).Rotation());
		if (PropFrame%48 != 47) { ++PropFrame; return; }
		// 47 fotogrammi di assestamento e 180 campioni in tempo reale. Salva
		// il PNG solo quando il motore ha smesso di misurare questa vista.
		if ((Shot==0 || Shot==3 || Shot==5 || Shot==7 || Shot==17) && !SampleView(View.File)) { return; }
		++PropFrame;
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			FString::Printf(TEXT("Foto/Casa%s%s"),bLight ? TEXT("Leggera") : TEXT(""),bBefore ? TEXT("Prima") : TEXT("")));
		IFileManager::Get().MakeDirectory(*Folder,true);
		PendingPhoto = Folder / (FString(View.File)+TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		break;
	}
	case 149:
		if (CheckSeconds>.45f) { Key(EKeys::W,true); Next(); }
		break;
	case 150:
	case 151:
	{
		const FVector Pos = Player->GetActorLocation() - BoothFloor;
		const bool bDown = Phase == 150;
		if (CheckSeconds>7.f || Pos.Z < -328.)
		{
			Key(EKeys::W,false);
			UE_LOG(LogVoxShow,Display,TEXT("scala: fase %d, posizione %s"),Phase,*Pos.ToString());
			Fail(TEXT("percorrenza della scala"));
			return;
		}
		if ((bDown && Pos.Y < -272. && Pos.Z < -249.) || (!bDown && Pos.Y > 266. && Pos.Z > 80.))
		{
			if (Wings)
			{
				const auto* Audio = GetWorld()->GetSubsystem<UVoxVoiceSubsystem>();
				const FName Expected(bDown ? TEXT("cinema") : TEXT("proiettore"));
				if (!Audio || Audio->SpaceAt(Lens->GetComponentLocation())!=Expected)
				{
					Key(EKeys::W,false);
					Fail(TEXT("riverbero sulla scala"));
					return;
				}
			}
			UE_LOG(LogVoxShow,Display,TEXT("scala: fase %d, tempo %.2f s, posizione %s"),Phase,CheckSeconds,*Pos.ToString());
			if (bDown)
			{
				PC->SetControlRotation(FRotator(0,180,0));
				Phase = 152;
				CheckSeconds = 0.f;
			}
			else
			{
				Key(EKeys::W,false);
				if (Wings)
				{
					Player->GetCharacterMovement()->StopMovementImmediately();
					Phase = 158;
					CheckSeconds = 0.f;
				}
				else if (++StairTrips < 2)
				{
					// Riparti dal punto raggiunto, senza riposizionare la capsula.
					Player->GetCharacterMovement()->StopMovementImmediately();
					PC->SetControlRotation(FRotator(-26,-90,0));
					Phase = 149;
					CheckSeconds = 0.f;
					break;
				}
				else { FinishCheck(true,TEXT("casa, cinema e due giri della scala nei due sensi")); }
			}
		}
		break;
	}
	case 152:
	case 153:
	{
		const FVector Pos = Player->GetActorLocation() - BoothFloor;
		if (CheckSeconds>4.f || Pos.Z < -328.)
		{
			Key(EKeys::W,false);
			UE_LOG(LogVoxShow,Display,TEXT("scala: fase %d, posizione %s"),Phase,*Pos.ToString());
			Fail(TEXT("accesso alla platea")); return;
		}
		if (Phase==152 && Pos.X < 0.)
		{
			UE_LOG(LogVoxShow,Display,TEXT("scala: in platea %s"),*Pos.ToString());
			if (Wings)
			{
				Key(EKeys::W,false);
				Player->GetCharacterMovement()->StopMovementImmediately();
				Phase = 159;
				CinemaFrame = 0;
				CheckSeconds = 0.f;
				break;
			}
			PC->SetControlRotation(FRotator(0,0,0));
			Next();
		}
		if (Phase==153 && Pos.X > 213.)
		{
			PC->SetControlRotation(FRotator(24,90,0));
			Phase = 151;
			CheckSeconds = 0.f;
		}
		break;
	}
	case 145:
		bShowControls = false;
		PropFrame = 0;
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation = false;
		Lens->SetWorldLocationAndRotation(Origin + FVector(199,213,70),FVector(8,67,-25).Rotation());
		Room.ResetItems();
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Libro")) { TestItem = Ref; }
		}
		if (!TestItem.IsValid()) { Fail(TEXT("libro per la prova della seduta")); return; }
		Next();
		break;
	case 146:
	{
		const int32 Frame = PropFrame++;
		const double Sink = Room.SeatDrop();
		if (Frame == 12) { Room.LoadSeat(true); }
		if (Frame == 44) { Room.LoadSeat(false); }
		if (!FMath::IsNearlyEqual(Sink,18.-Room.SeatHeight(),.005) || Sink < 0. || Sink > 5.
			|| (Frame == 42 && Sink < 3.32) || (Frame == 49 && (Sink < 1. || Sink > 3.25))
			|| (Frame == 83 && Sink > .03))
		{ Fail(TEXT("abbassamento e ritorno della seduta")); return; }
		if (Frame == 84)
		{
			Room.SeatImpact = 0.;
			TestItem->SetActorLocationAndRotation(Origin+FVector(222,286,108),FRotator(0,8,0),false,nullptr,ETeleportType::ResetPhysics);
			TestItem->Body->SetPhysicsLinearVelocity(FVector(0,0,-262));
		}
		if (Frame >= 85 && TestItem->Center().Z-1.5 < Room.SeatTop(0)-.5)
		{
			UE_LOG(LogVoxShow,Display,TEXT("seduta: %d, fondo libro %.2f cm, superficie %.2f cm"),
				Frame,TestItem->Center().Z-1.5,Room.SeatTop(0));
			Fail(TEXT("libro dentro la seduta")); return;
		}
		if (Frame%5 == 0 || Frame == 42 || Frame == 49 || Frame == 83)
		{
			UE_LOG(LogVoxShow, Display,TEXT("seduta: fotogramma %d, cedimento %.3f cm, impulso %.3f cm/s, libro %.2f cm"),
				Frame,Sink,Room.SeatImpact,TestItem->Center().Z-Origin.Z);
		}
		if (Frame >= 135)
		{
			if (Room.SeatImpact < 1. || Sink > .05 || TestItem->Center().Z < Origin.Z+41.)
			{ Fail(TEXT("impatto del libro sulla seduta")); return; }
			Room.ResetItems();
			FinishCheck(true,TEXT("carico, urto e recupero dei due posti"));
			return;
		}
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight ? TEXT("Foto/SedutaLeggera") : TEXT("Foto/Seduta")));
		if (Frame == 0) { IFileManager::Get().MakeDirectory(*Folder,true); }
		PendingPhoto = Folder / FString::Printf(TEXT("seduta-%03d.png"),Frame);
		FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		break;
	}
	case 143:
		bShowControls = false;
		PropFrame = 0;
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Next();
		break;
	case 144:
	{
		// La stessa lente della demo, avvicinata alle finiture senza spostare gli oggetti.
		struct FCloseUp { const TCHAR* File; FVector From; FVector To; };
		static const FCloseUp Details[] = {
			{TEXT("seduta"), {182,210,82}, {204,285,44}},
			{TEXT("bottone"), {210,241,89}, {189,299,69}},
			{TEXT("plaid"), {74,215,97}, {124,291,54}},
			{TEXT("lampada"), {302,239,130}, {347,298,124}},
			{TEXT("mixer"), {-158,-384,123}, {-168,-425,80}},
			{TEXT("jack"), {120,-370,138}, {144,-425,110}},
			{TEXT("banco"), {-1,-350,110}, {2,-417,76}},
			{TEXT("pannello"), {194,-405,187}, {202,-501,193}},
			{TEXT("vetro"), {155,-291,149}, {204,-231,119}},
			{TEXT("noce"), {342,188,109}, {429,206,96}},
		};
		const int32 Shot = PropFrame/42;
		if (Shot >= int32(UE_ARRAY_COUNT(Details))) { FinishCheck(true,TEXT("dettagli degli arredi")); return; }
		const auto& Detail = Details[Shot];
		Lens->SetWorldLocation(Origin + Detail.From);
		PC->SetControlRotation((Detail.To-Detail.From).Rotation());
		if (PropFrame++%42 != 41) { return; }
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight ? TEXT("Foto/ArrediLeggera") : TEXT("Foto/Arredi")));
		IFileManager::Get().MakeDirectory(*Folder,true);
		PendingPhoto = Folder / (FString(Detail.File) + TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		break;
	}
	case 140:
		Place(132,186,{213,389,177});
		bShowControls = false;
		PropFrame = 0;
		Next();
		break;
	case 141:
	{
		if (CheckSeconds < 1.f) { return; }
		TestWindow = AimedWindow();
		if (!TestWindow.IsValid()) { Fail(TEXT("mira per le prove di luce")); return; }
		Next();
		break;
	}
	case 142:
	{
		const int32 PhaseFrame = PropFrame++;
		const int32 Shot = PhaseFrame/60;
		const int32 Frame = PhaseFrame%60;
		if (Shot >= 18) { FinishCheck(true,TEXT("tre atmosfere, tenda aperta e chiusa")); return; }
		const bool bClosed = Shot >= 9;
		const int32 Scene = Shot%9/3;
		const int32 View = Shot%3;
		if (Frame == 0)
		{
			if (Shot == 9) { TestWindow->ToggleShade(); }
			Lighting = Paint = Scene;
			Room.SetLighting(Scene);
			if (View == 0) { Place(132,186,{213,389,177}); }
			if (View == 1) { Place(39,-369,{144,-161,137}); }
			if (View == 2) { Place(73,-24,{135,-28,143}); }
		}
		// Coppie appena arrivati e a camera ferma per misurare l'adattamento.
		const bool bArrival = Scene == 0 && !bClosed && View != 0 && Frame == 3;
		if (Frame < 59 && !bArrival) { return; }
		if (!FMath::IsNearlyEqual(TestWindow->GetDrop(),bClosed ? 1.f : 0.f,.001f))
		{ Fail(TEXT("tenda ferma durante il confronto delle luci")); return; }
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight ? TEXT("Foto/LuciLeggera") : TEXT("Foto/Luci")));
		IFileManager::Get().MakeDirectory(*Folder,true);
		const TCHAR* Moods[] = { TEXT("lavanda"), TEXT("laguna"), TEXT("tramonto") };
		const TCHAR* Views[] = { TEXT("divano"), TEXT("regia"), TEXT("lettura") };
		PendingPhoto = Folder / FString::Printf(TEXT("%s-%s-%s.png"),Moods[Scene],bClosed ? TEXT("chiusa") : TEXT("aperta"),Views[View]);
		if (bArrival) { PendingPhoto = Folder / FString::Printf(TEXT("arrivo-%s.png"),Views[View]); }
		FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		break;
	}
	case 138:
		for (const auto& Ref : Room.Items)
		{
			if (Room.Cable.IsHeadset(Ref.Get())) { TestItem = Ref; break; }
		}
		if (!TestItem.IsValid()) { Fail(TEXT("cuffie assenti")); return; }
		Place(134,-354,TestItem->Home.TransformPosition(FVector(7.45,5.82,5.32))-Origin);
		PropFrame = 0;
		Next();
		break;
	case 139:
	{
		if (CheckSeconds < 1.f) { return; }
		const int32 Frame = PropFrame++;
		auto& Cable = Room.Cable;
		auto* Phones = TestItem.Get();
		const double Flex = Phones->Spread;
		const FVector Expected = Phones->GetActorTransform().TransformPosition({7.36+Flex,10.29367,8.86374});
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			(bLight ? TEXT("Foto/CuffieLeggera") : TEXT("Foto/Cuffie")));
		auto Shot = [&](const FString& File)
		{
			PendingPhoto = Folder / File;
			FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		};
		if (Frame == 0 || Frame == 25 || Frame == 50 || Frame == 77 || Frame == 94 || Frame == 153 || Frame == 241)
		{
			UE_LOG(LogVoxShow, Display, TEXT("cuffie: fotogramma %d, centro %s, flessione %.3f cm, cavo %.2f cm, presa %d, urti %d"),
				Frame, *(Phones->Center()-Origin).ToString(), Flex, Cable.Length(), Cable.IsConnected(), Phones->Hits);
		}
		if (!(Cable.ContactError() < .02) || !(Flex >= -.351 && Flex <= .551) || (Cable.IsConnected() &&
			(!Expected.Equals(Cable.CupSocket(),.02) || !FMath::IsFinite(Cable.Length()) || Cable.Length() < 135. || Cable.Length() > 166.)))
		{ Fail(TEXT("flessione o punto di attacco del cavo")); return; }
		if (Frame == 0)
		{
			IFileManager::Get().MakeDirectory(*Folder,true);
			if (Aim().GetActor() != Phones || Cable.IsConnected() || Cable.TargetJack() != EVoxJack::Rack ||
				!FMath::IsNearlyEqual(Phones->Body->GetMass(),.32f,.005f))
			{ Fail(TEXT("mira, massa o presa sul rack")); return; }
			Tap(EKeys::C);
		}
		if (Frame == 16)
		{
			if (!Cable.IsConnected() || !Cable.Socket().Equals(Origin+FVector(144.49383,-428.65305,113.3),.02))
			{ Fail(TEXT("attacco al rack")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 40)
		{
			if (Hands.Held != TestItem || !Cable.IsConnected() || Flex < .32)
			{ Fail(TEXT("allargamento alla presa")); return; }
			Tap(EKeys::C);
		}
		if (Frame == 42 && Cable.IsConnected()) { Fail(TEXT("sgancio con C")); return; }
		if (Frame >= 43 && Frame <= 47 && Frame%2) { Tap(EKeys::MouseScrollDown); }
		if (Frame == 52) { Key(EKeys::X,true); }
		if (Frame == 65) { Key(EKeys::X,false); }
		if (Frame == 68) { Key(EKeys::LeftMouseButton,true); }
		if (Frame == 90)
		{
			if (Hands.Held != TestItem || Hands.Charge < .65 || Flex >= 0. || Cable.IsConnected())
			{ Fail(TEXT("compressione alla carica")); return; }
			Key(EKeys::LeftMouseButton,false);
		}
		if (Frame == 94 && (Hands.IsHolding() || Cable.IsConnected() || (Phones->Hits == 0 &&
			Phones->Body->GetPhysicsLinearVelocity().Size() < 90.)))
		{ Fail(TEXT("lancio a cavo staccato")); return; }
		if (Frame <= 104) { Shot(FString::Printf(TEXT("cuffie-%03d.png"),Frame)); }
		if (Frame == 133)
		{
			if (Phones->Hits == 0) { Fail(TEXT("urto dopo il lancio delle cuffie")); return; }
			Tap(EKeys::BackSpace);
		}
		if (Frame == 139)
		{
			if (Cable.IsConnected() || Hands.IsHolding() || Flex != 0. || !Phones->GetActorTransform().Equals(Phones->Home,.05))
			{ Fail(TEXT("riordino delle cuffie")); return; }
			// Posa di taglio sopra la corsia. Lasciare a Chaos la scelta dell'appoggio finale.
			Place(15,100,{92,100,10});
			Phones->SetActorLocationAndRotation(Origin+FVector(92,100,12),FRotator(90.,0.,0.),false,nullptr,ETeleportType::ResetPhysics);
			Phones->Body->WakeAllRigidBodies();
		}
		if (Frame == 145) { Shot(TEXT("taglio.png")); }
		if (Frame == 241)
		{
			const double Height = Phones->Center().Z-Origin.Z;
			if (Height < 2. || Height > 18. || Phones->Body->GetPhysicsLinearVelocity().Size() > 5. || FMath::Abs(Flex) > .01)
			{ Fail(TEXT("appoggio di taglio o ritorno elastico")); return; }
			Shot(TEXT("appoggio.png"));
			Tap(EKeys::BackSpace);
		}
		if (Frame == 247)
		{
			if (!Phones->GetActorTransform().Equals(Phones->Home,.05)) { Fail(TEXT("ritorno sul rack")); return; }
			// Presa sull'asta e sgancio per trazione, senza trascinare il corpo Chaos.
			Phones->SetActorLocation(Origin+FVector(80,96,81),false,nullptr,ETeleportType::ResetPhysics);
			Phones->Body->PutRigidBodyToSleep();
			if (Cable.TargetJack() != EVoxJack::Stand) { Fail(TEXT("jack dell'asta")); return; }
			Cable.Toggle();
		}
		if (Frame == 252)
		{
			if (!Cable.IsConnected() || Cable.TargetJack() != EVoxJack::Stand)
			{ Fail(TEXT("collegamento all'asta")); return; }
			Phones->SetActorLocation(Origin+FVector(-90,96,81),false,nullptr,ETeleportType::ResetPhysics);
		}
		if (Frame == 255)
		{
			if (Cable.IsConnected()) { Fail(TEXT("sgancio delle cuffie in trazione")); return; }
			Tap(EKeys::BackSpace);
		}
		if (Frame == 260)
		{
			if (!Phones->GetActorTransform().Equals(Phones->Home,.05)) { Fail(TEXT("riordino dopo trazione")); return; }
			FinishCheck(true,TEXT("cuffie, cavo, archetto, presa, lancio, appoggio e riordino"));
		}
		break;
	}
	case 136:
		bShowControls = false;
		Lighting = 2;
		Room.SetLighting(Lighting);
		Place(75,-46,{135,-46,113.412});
		PropFrame = 0;
		Next();
		break;
	case 137:
	{
		if (CheckSeconds < 1.f) { return; }
		const int32 Frame = PropFrame++ - 31;
		const auto& Stand = Room.Lectern;
		const FVector2D Pose = Stand.Setting();
		const double Turn = Stand.PageAngle();
		const double Error = Stand.TextError();
		auto Shot = [&](const FString& File)
		{
			const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
			const FString Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
				(bLight ? TEXT("Foto/LeggioLeggera") : TEXT("Foto/Leggio")));
			if (Frame == -31) { IFileManager::Get().MakeDirectory(*Folder,true); }
			PendingPhoto = Folder / File;
			FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
		};
		// Riscontro indipendente dalle trasformazioni della mesh. Il centro della
		// pagina destra si trova 15,6 cm sotto il perno e 5,5 mm dietro il suo asse.
		const double A = FMath::DegreesToRadians(Pose.Y);
		const double B = FMath::DegreesToRadians(Pose.Y-Turn);
		const FVector Expected = Origin + FVector(
			135. + 12.4*FMath::Cos(A) - 6.18*FMath::Sin(A) - 15.6*FMath::Cos(B) + .55*FMath::Sin(B), -34.,
			113.9 + Pose.X + 12.4*FMath::Sin(A) + 6.18*FMath::Cos(A) - 15.6*FMath::Sin(B) - .55*FMath::Cos(B));
		const double Shift = FVector::Dist(Expected,Stand.PaperPoint(11,-3.2,5.63));
		if (Frame == 0 || Frame == 42 || Frame == 57 || Frame == 78 || Frame == 164 || Frame == 211 || Frame == 236)
		{
			UE_LOG(LogVoxShow, Display, TEXT("leggio: fotogramma %d, posa %s, giro %.2f gradi, scarto carta %.5f cm, testo %.5f cm"),
				Frame, *Pose.ToString(), Turn, Shift, Error);
		}
		if (!(Shift < .02 && Error >= 0. && Error < .01 && Turn >= 0. && Turn <= 108.01) ||
			Pose.ContainsNaN() || Pose.X < -9.01 || Pose.X > 12.01 || Pose.Y < 31.99 || Pose.Y > 56.01 || bSpeaking)
		{ Fail(TEXT("asse della pagina, testo, limiti o voce")); return; }

		// Una sola ripresa della salita e del voltapagina. La camera resta ferma
		// durante il giro, senza seguire la carta né alterare la posizione del lettore.
		if (Frame == -31) { Shot(TEXT("5-leggio.png")); }
		if (Frame == -30 || Frame == 87) { Place(50,-45,{135,-45,53}); }
		if (Frame == 0 || Frame == 94)
		{
			if (Room.ControlAt(Aim().GetComponent()) != EVoxControl::Lectern)
			{ Fail(TEXT("mira sulla colonna del leggio")); return; }
			Key(Frame == 0 ? EKeys::X : EKeys::Z,true);
		}
		if (Frame >= 0 && Frame <= 16 && Frame%2 == 0) { Tap(EKeys::MouseScrollUp); }
		if (Frame >= 94 && Frame <= 122 && Frame%2 == 0) { Tap(EKeys::MouseScrollDown); }
		if (Frame == 22) { Key(EKeys::X,false); }
		if (Frame == 128) { Key(EKeys::Z,false); }
		if (Frame >= 23 && Frame <= 39)
		{
			const double T = FMath::SmoothStep(23.,39.,double(Frame));
			const FVector Target = FMath::Lerp(Origin+FVector(135,-45,53),Stand.PaperPoint(11,2,5.63),T);
			PC->SetControlRotation((Target-Lens->GetComponentLocation()).Rotation());
		}
		if (Frame == 42)
		{
			if (!Pose.Equals(FVector2D(12,56),.03) || Room.ControlAt(Aim().GetComponent()) != EVoxControl::Script ||
				Room.bSecondPage || Stand.IsTurning() || Stand.IsSecondPrinted())
			{ Fail(TEXT("fine corsa alto o mira sul copione")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 57 && (!Stand.IsTurning() || Turn < 100.)) { Fail(TEXT("apertura del foglio")); return; }
		if (Frame == 78 && (Stand.IsTurning() || Turn > .01 || !Room.bSecondPage || !Stand.IsSecondPrinted()))
		{ Fail(TEXT("seconda scena dopo la rotazione")); return; }
		if (Frame >= 0 && Frame <= 86) { Shot(FString::Printf(TEXT("leggio-%03d.png"),Frame)); }
		if (Frame == 147) { Place(85,-45,Stand.PaperPoint(0,-3.2,5.63)-Origin); }
		if (Frame == 164)
		{
			if (!Pose.Equals(FVector2D(-9,32),.03) || !Stand.IsSecondPrinted() ||
				Room.ControlAt(Aim().GetComponent()) != EVoxControl::Script)
			{ Fail(TEXT("fine corsa basso o seconda stampa")); return; }
			Shot(TEXT("leggio-basso.png"));
			Tap(EKeys::F);
		}
		if (Frame == 176)
		{
			if (!Stand.IsTurning() || Room.bSecondPage) { Fail(TEXT("ritorno alla prima scena")); return; }
			Tap(EKeys::MouseScrollUp);
			Tap(EKeys::F);
		}
		if (Frame == 199)
		{
			if (Stand.IsTurning() || Stand.IsSecondPrinted() || Room.bSecondPage || !Pose.Equals(FVector2D(-9,32),.03))
			{ Fail(TEXT("blocco della regolazione e del doppio comando durante il giro")); return; }
			Tap(EKeys::F);
		}
		if (Frame == 211)
		{
			if (!Stand.IsTurning() || Turn < 50. || !Room.bSecondPage) { Fail(TEXT("ripristino a metà corsa")); return; }
			Tap(EKeys::BackSpace);
		}
		if (Frame == 212) { Place(75,-46,{135,-46,113.412}); }
		if (Frame == 236)
		{
			if (!Pose.Equals(FVector2D(0,42),.01) || Stand.IsTurning() || Turn > .01 || Room.bSecondPage || Stand.IsSecondPrinted())
			{ Fail(TEXT("ripristino del leggio e della stampa")); return; }
			Shot(TEXT("leggio-ripristino.png"));
		}
		if (Frame > 236) { FinishCheck(true,TEXT("leggio, altezza, inclinazione, voltapagina, testi e ripristino")); }
		break;
	}
	case 67:
	case 73:
	case 108:
	{
		if (Room.Items.Num() != 19) { Fail(TEXT("numero di oggetti")); return; }
		TestItem.Reset();
		for (const auto& Ref : Room.Items)
		{
			if (!Ref.IsValid() || !Ref->Body->IsSimulatingPhysics() || Ref->Center().Z < Origin.Z)
			{ Fail(TEXT("oggetto non simulato o sotto il pavimento")); return; }
			if (Ref->Body->GetStaticMesh()->GetFName() == (Paper ? TEXT("SM_Rivista") : (Round ? TEXT("SM_Guanciale") : TEXT("SM_Cuscino")))
				&& Ref->Home.GetLocation().Y > Origin.Y) { TestItem = Ref; }
		}
		if (!TestItem.IsValid()) { Fail(TEXT("manca oggetto nella zona divano")); return; }
		bShowControls = true;
		Place(StartEye.X, StartEye.Y, TestItem->Home.TransformPosition(LocalAim)-Origin);
		Next();
		break;
	}
	case 68:
	case 74:
	case 109:
		if (CheckSeconds < .72f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sull'oggetto")); return; }
		if (!bFilmProps) { Foto(Paper ? TEXT("32-rivista.png") : (Round ? TEXT("41-guanciale.png") : TEXT("30-cuscino.png"))); }
		Tap(EKeys::F);
		Next();
		break;
	case 69:
	case 75:
	case 110:
	{
		const float T = FMath::SmoothStep(.33f,1.51f,CheckSeconds);
		const FRotator Initial = (TestItem->Home.TransformPosition(LocalAim)-Origin-StartEye).Rotation();
		PC->SetControlRotation(FRotator(FMath::Lerp(Initial.Pitch,-9.,T),
			FMath::Lerp(Initial.Yaw, Paper ? 78. : (Round ? 157. : 184.),T),0));
		if (CheckSeconds < 1.94f) { return; }
		if (Hands.Held != TestItem || FVector::Dist(TestItem->Center(), Lens->GetComponentLocation()) > 112.
			|| TestItem->Center().Z < Origin.Z + 105.) { Fail(TEXT("presa e sollevamento")); return; }
		if (!Paper)
		{
			const auto* Fabric = TestItem->Cover.Get();
			if (!Fabric || Fabric->Dent < .85 || !Fabric->GetRelativeScale3D().Equals(FVector::OneVector))
			{ Fail(TEXT("impronta locale sulla fodera")); return; }
			UE_LOG(LogVoxShow, Display, TEXT("imbottitura: %s presa %.2f cm"),*TestItem->Label,Fabric->Dent);
		}
		if (!bFilmProps) { Foto(Paper ? TEXT("33-lettura.png") : (Round ? TEXT("42-stretta.png") : TEXT("31-presa.png"))); }
		Key(EKeys::LeftMouseButton,true);
		Next();
		break;
	}
	case 70:
	case 76:
	case 111:
		if (CheckSeconds < (Paper ? .36f : .76f)) { return; }
		// In tempo reale il salvataggio del PNG può ritardare la pressione simulata.
		// Aspetta l'accumulo effettivo, lasciando invariata la soglia e il limite.
		if (Hands.Charge <= .15f)
		{
			if (CheckSeconds > 1.15f) { Fail(TEXT("carica del lancio")); }
			return;
		}
		if (!Paper)
		{
			UE_LOG(LogVoxShow, Display, TEXT("imbottitura: %s carica %.2f cm"),*TestItem->Label,TestItem->Cover->Dent);
			if (!bFilmProps) { Foto(Round ? TEXT("44-carica-rullo.png") : TEXT("43-carica.png")); }
		}
		PriorHits = TestItem->Hits;
		Key(EKeys::LeftMouseButton,false);
		Next();
		break;
	case 71:
	case 77:
	case 112:
		// Il salvataggio del PNG può consumare un frame intero prima del primo passo di Chaos.
		if (CheckSeconds < .17f) { return; }
		if (Hands.IsHolding() || FVector::Distance(TestItem->Center(), Lens->GetComponentLocation()) < 112.)
		{
			if (CheckSeconds > .65f) { Fail(TEXT("rilascio e volo")); }
			return;
		}
		Next();
		break;
	case 72:
	case 78:
	case 113:
	{
		const FVector Point = TestItem->Center()-Origin;
		auto Look = (TestItem->Center()-Lens->GetComponentLocation()).Rotation();
		PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Look,GetWorld()->GetDeltaSeconds(),6.));
		if (CheckSeconds < 2.15f) { return; }
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: %s %.3f kg, %d urti, fine %s, velocità %.1f cm/s"),
			*TestItem->Label,TestItem->Body->GetMass(),TestItem->Hits-PriorHits,*Point.ToString(),
			TestItem->Body->GetPhysicsLinearVelocity().Size());
		if (TestItem->Hits <= PriorHits || Point.Z < -.5 || Point.Z > 92. || Point.ContainsNaN()
			|| TestItem->Body->GetPhysicsLinearVelocity().Size() > 70.)
		{ Fail(TEXT("urto o assestamento")); return; }
		if (!Paper)
		{
			const auto* Fabric = TestItem->Cover.Get();
			UE_LOG(LogVoxShow, Display, TEXT("imbottitura: %s urto %.2f cm, appoggio %.2f cm"),
				*TestItem->Label,Fabric->ImpactPeak,Fabric->Deflection);
			if (Fabric->ImpactPeak < .8 || Fabric->Deflection > 3. || Fabric->Deflection >= Fabric->ImpactPeak) { Fail(TEXT("rientro della fodera")); return; }
		}
		Next();
		break;
	}
	case 79:
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 80:
		if (CheckSeconds < .4f) { return; }
		for (const auto& Ref : Room.Items)
		{
			if (!Ref.IsValid() || !Ref->GetActorLocation().Equals(Ref->Home.GetLocation(),2.))
			{ Fail(TEXT("riordino della stanza")); return; }
		}
		// In questa direzione la piantana si sovrappone alla tenda.
		Place(385,180,{347,298,140});
		Next();
		break;
	case 81:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 82:
		if (CheckSeconds < .5f) { return; }
		if (Room.bLampOn) { Fail(TEXT("piantana")); return; }
		Foto(TEXT("34-piantana.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 83:
		if (CheckSeconds < .25f) { return; }
		if (!Room.bLampOn) { Fail(TEXT("riaccensione piantana")); return; }
		Place(85,-45,{135,-45,118});
		Next();
		break;
	case 84:
		if (CheckSeconds < .35f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 85:
		if (CheckSeconds < .4f || (Room.Lectern.IsTurning() && CheckSeconds < 2.f)) { return; }
		if (!Room.bSecondPage || Room.Lectern.IsTurning() || !Room.Lectern.IsSecondPrinted() || Room.Lectern.TextError() > .01)
		{ Fail(TEXT("seconda scena sul leggio")); return; }
		Foto(TEXT("35-copione.png"));
		Next();
		break;
	case 86:
		Place(-130,-342,{-132,-445,83});
		Next();
		break;
	case 87:
		if (CheckSeconds < .42f) { return; }
		Tap(EKeys::MouseScrollDown);
		Tap(EKeys::F);
		Next();
		break;
	case 88:
		if (CheckSeconds < .56f) { return; }
		if (Room.Master != 2 || !bSpeaking) { Fail(TEXT("volume o ascolto al banco")); return; }
		Foto(TEXT("36-ascolto.png"));
		Next();
		break;
	case 89:
		Place(130,-350,{137,-454,91});
		Next();
		break;
	case 90:
		if (CheckSeconds < .45f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 91:
		if (CheckSeconds < .35f) { return; }
		if (!Room.bRadioFilter) { Fail(TEXT("filtro radio")); return; }
		SetPlayback(false);
		Place(175,237,{208,312,51});
		Next();
		break;
	case 92:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 93:
		if (CheckSeconds < .65f) { return; }
		if (!bSeated || !bOnCouch || Room.SeatDrop() < 3.2 ||
			!FMath::IsNearlyEqual(Lens->GetComponentLocation().Z-Origin.Z,121.-Room.SeatDrop(),.05))
		{ Fail(TEXT("seduta sul divano")); return; }
		Foto(TEXT("37-divano.png"));
		Next();
		break;
	case 94:
		PC->SetControlRotation((TestItem->Center()-Lens->GetComponentLocation()).Rotation());
		Next();
		break;
	case 95:
		if (CheckSeconds < .4f) { return; }
		Tap(EKeys::F);
		Next();
		break;
	case 96:
		if (CheckSeconds < .35f) { return; }
		if (Hands.Held != TestItem || !bSeated) { Fail(TEXT("presa della rivista da seduti")); return; }
		Tap(EKeys::MouseScrollDown);
		Key(EKeys::Z,true);
		Next();
		break;
	case 97:
		if (CheckSeconds < .35f) { return; }
		if (!Hands.IsHolding() || Hands.Reach != 55.f || Hands.Twist > -16.f)
		{ Fail(TEXT("distanza e rotazione da seduti")); return; }
		Key(EKeys::Z,false);
		Tap(EKeys::RightMouseButton);
		Next();
		break;
	case 98:
		if (CheckSeconds < .18f) { return; }
		if (Hands.IsHolding() || !bSeated) { Fail(TEXT("rilascio da seduti")); return; }
		Tap(EKeys::SpaceBar);
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 99:
		if (CheckSeconds < .45f) { return; }
		if (bSeated || Hands.IsHolding() || !bFirstPerson || Room.SeatDrop() > .36) { Fail(TEXT("ritorno in piedi")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Piattino")) { TestItem = Ref; }
		}
		Place(180,93,TestItem->Home.TransformPosition(FVector(0,-5,1.7))-Origin);
		Next();
		break;
	case 100:
		if (CheckSeconds < .55f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sul bordo del piattino")); return; }
		Foto(TEXT("38-piattino.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 101:
		if (CheckSeconds < .56f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().Z < Origin.Z+78.) { Fail(TEXT("sollevamento piattino")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Matter == EVoxMatter::Biscuit && (Ref->Center().Z < Origin.Z-1.
				|| Ref->GetActorLocation().Equals(Ref->Home.GetLocation(),.05)))
			{ Fail(TEXT("biscotto sospeso o sotto il pavimento")); return; }
		}
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 102:
		if (CheckSeconds < .24f) { return; }
		if (Hands.IsHolding()) { Fail(TEXT("riordino con un oggetto in mano")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Cuffie")) { TestItem = Ref; }
		}
		Place(134,-354,TestItem->Home.TransformPosition(FVector(7.45,5.82,5.32))-Origin);
		Next();
		break;
	case 103:
		if (CheckSeconds < .55f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("padiglione delle cuffie")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 104:
		if (CheckSeconds < .6f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().Z < Origin.Z+122.) { Fail(TEXT("presa delle cuffie")); return; }
		Foto(TEXT("39-cuffie.png"));
		Tap(EKeys::F);
		Next();
		break;
	case 105:
		if (CheckSeconds < .36f) { return; }
		if (Hands.IsHolding()) { Fail(TEXT("rilascio delle cuffie")); return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Matter == EVoxMatter::Metal && Ref->Center().X > Origin.X && Ref->Center().Z < Origin.Z+110.)
			{ TestItem = Ref; break; }
		}
		Place(260,-371,TestItem->Center()-Origin);
		Next();
		break;
	case 106:
		if (CheckSeconds < .4f) { return; }
		if (Aim().GetActor() != TestItem.Get()) { Fail(TEXT("mira sulla bobina")); return; }
		Tap(EKeys::F);
		Next();
		break;
	case 107:
		if (CheckSeconds < .94f) { return; }
		if (Hands.Held != TestItem || TestItem->Center().X > Origin.X+345.)
		{ Fail(TEXT("estrazione della bobina dal ripiano")); return; }
		Foto(TEXT("40-bobina.png"));
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 114:
		Tap(EKeys::BackSpace);
		Next();
		break;
	case 115:
	{
		if (CheckSeconds < .25f) { return; }
		// Inquadratura di controllo a livello del pavimento. Nessun movimento
		// imposto alla fodera, né al corpo dopo il rilascio da 95 cm.
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Cuscino")) { TestItem = Ref; break; }
		}
		const FVector Landing = Origin+FVector(285,-55,0);
		const FQuat Turn = FRotator(0,-14,-90).Quaternion();
		const FVector Pivot = Turn.RotateVector(FVector(0,0,19));
		TestItem->SetActorLocationAndRotation(Landing+FVector(0,0,95)-Pivot,Turn,false,nullptr,ETeleportType::ResetPhysics);
		TestItem->Body->PutRigidBodyToSleep();
		TestItem->Cover->Restore();
		bShowControls = false;
		Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
		Lens->bUsePawnControlRotation = false;
		Lens->SetFieldOfView(53.f);
		const FVector Camera = Landing+FVector(0,-80,24);
		Lens->SetWorldLocationAndRotation(Camera,(Landing+FVector(0,0,16)-Camera).Rotation());
		PriorHits = TestItem->Hits;
		MinThickness = TestItem->Cover->Thickness();
		Next();
		break;
	}
	case 116:
		if (CheckSeconds < .55f) { return; }
		Next();
		break;
	case 117:
		if (CheckSeconds < .16f) { return; }
		TestItem->Body->WakeAllRigidBodies();
		TestItem->SetActorTickEnabled(true);
		UE_LOG(LogVoxShow, Display, TEXT("caduta: partenza al fotogramma %d, quota %.2f cm"),
			PropFrame,TestItem->Center().Z-Origin.Z);
		Next();
		break;
	case 118:
	{
		const auto* Fabric = TestItem->Cover.Get();
		const double Width = Fabric->Thickness();
		if (TestItem->Hits > PriorHits && Width < MinThickness)
		{
			MinThickness = Width;
			UE_LOG(LogVoxShow, Display, TEXT("caduta: fotogramma %d, spessore %.2f cm, quota %.2f cm"),
				PropFrame,Width,TestItem->Center().Z-Origin.Z);
		}
		if (CheckSeconds < 1.65f) { return; }
		UE_LOG(LogVoxShow, Display, TEXT("caduta: minimo %.2f cm, assestato %.2f cm"),MinThickness,Width);
		if (TestItem->Hits <= PriorHits || MinThickness > 16.9 || Width < MinThickness+.5 || Width > 18.5)
		{ Fail(TEXT("compressione e recupero dopo la caduta di piatto")); return; }
		if (!bFilmProps) { Foto(TEXT("45-appoggio.png")); }
		Tap(EKeys::BackSpace);
		Next();
		break;
	}
	case 119:
		if (CheckSeconds < .25f) { return; }
		for (const auto& Ref : Room.Items)
		{
			if (Ref->Cover && Ref->Cover->Deflection > .01) { Fail(TEXT("ripristino dell'imbottitura")); return; }
		}
		Next();
		break;
	case 120:
	case 121:
	case 122:
	case 123:
	case 124:
	case 125:
	case 126:
	case 127:
	{
		// Punti fissi per confrontare densità delle trame e riflessi tra i due profili.
		struct FView { FVector Eye, Target; float Fov; const TCHAR* File; };
		static const FView Views[] = {
			{{236,126,104},{375,212,77},86,TEXT("46-pianta.png")},
			{{294,187,115},{366,212,104},54,TEXT("47-foglia.png")},
			{{303,190,43},{375,212,18},54,TEXT("48-vaso.png")},
			{{332,199,62},{366,211,28},47,TEXT("49-terra.png")},
			{{-182,24,106},{-89,68,0},76,TEXT("50-rovere.png")},
			{{-24,564,151},{881,591,101},85,TEXT("51-corsia.png")},
			{{1800,844,154},{1912,1364,101},87,TEXT("52-foyer.png")},
			{{343,201,41},{366,209,29.3},39,TEXT("53-innesti.png")}
		};
		FView Shot = Views[Phase-120];
		if (Phase == 126)
		{
			Shot.Eye = FVector(-585,0,162)-Origin;
			Shot.Target = FVector(0,0,168)-Origin;
		}
		Lens->SetFieldOfView(Shot.Fov);
		Lens->SetWorldLocationAndRotation(Origin+Shot.Eye,(Shot.Target-Shot.Eye).Rotation());
		if (CheckSeconds < .84f) { return; }
		Foto(Shot.File);
		Next();
		break;
	}
	case 128:
	case 131:
	{
		// Inquadrature ripetibili prima del lancio, senza la rivista in campo.
		if (bFilmLeaves && Phase == 128)
		{
			struct FPlantView { FVector Eye, Target; float Fov; const TCHAR* File; };
			static const FPlantView Shots[] = {
				{{174,210,100},{375,212,77},72,TEXT("strelitzia.png")},
				{{285,227,139},{375,235,126},33,TEXT("strelitzia-fiore.png")},
				{{284,115,157},{375,212,106},55,TEXT("strelitzia-profilo.png")}
			};
			if (PlantView < int32(UE_ARRAY_COUNT(Shots)))
			{
				const auto& Shot = Shots[PlantView];
				Lens->SetFieldOfView(Shot.Fov);
				Lens->SetWorldLocationAndRotation(Origin+Shot.Eye,(Shot.Target-Shot.Eye).Rotation());
				if (CheckSeconds >= 1.2f)
				{
					Foto(Shot.File);
					++PlantView;
					CheckSeconds = 0.f;
				}
				return;
			}
		}
		// Due voli paralleli della stessa rivista, uno a un metro dalla pianta e uno nella chioma.
		// La camera è ancora staccata dal giocatore dopo le viste di dettaglio.
		Room.ResetItems();
		TestItem.Reset();
		for (const auto& Ref : Room.Items)
		{
			if (Ref.IsValid() && Ref->Body->GetStaticMesh()->GetFName() == TEXT("SM_Rivista")
				&& Ref->Home.GetLocation().Y > Origin.Y) { TestItem = Ref; break; }
		}
		if (!TestItem.IsValid()) { Fail(TEXT("rivista per il lancio nella chioma")); return; }
		const FVector Camera(207,220,112);
		Lens->SetFieldOfView(80.f);
		Lens->SetWorldLocationAndRotation(Origin+Camera,(FVector(375,212,90)-Camera).Rotation());
		const FVector Launch(Phase == 128 ? 274. : 369.,112,110);
		// Copertina orientata verso l'obiettivo in entrambi i lanci.
		TestItem->SetActorLocationAndRotation(Origin+Launch,FRotator(57,0,-12),false,nullptr,ETeleportType::ResetPhysics);
		TestItem->Body->PutRigidBodyToSleep();
		PeakLeafBend = 0.;
		bPassedPlant = false;
		Next();
		break;
	}
	case 129:
	case 132:
		// Lasciare campionare la posizione ferma per più passi prima di impartire la velocità.
		if (CheckSeconds < .32f) { return; }
		if (Room.LeafHits() != 0 || !FMath::IsNearlyZero(Room.LeafBend(),.01))
		{ Fail(TEXT("movimento della chioma prima del lancio")); return; }
		TestItem->Body->WakeAllRigidBodies();
		TestItem->Throw(FVector::RightVector,FVector::ZeroVector,.14f);
		Next();
		break;
	case 130:
	case 133:
	{
		const bool bThroughLeaves = Phase == 133;
		const double Bend = Room.LeafBend();
		if (!FMath::IsFinite(Bend)) { Fail(TEXT("spostamento delle foglie non valido")); return; }
		PeakLeafBend = FMath::Max(PeakLeafBend,Bend);
		if (TestItem->Center().Y >= Origin.Y+212.) { bPassedPlant = true; }
		if (bThroughLeaves && bFilmLeaves && LeafFrame < 97)
		{
			const FString Path = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
				TEXT("Foto/Foglie") / FString::Printf(TEXT("foglie-%03d.png"),LeafFrame++));
			if (LeafFrame == 1) { IFileManager::Get().MakeDirectory(*FPaths::GetPath(Path),true); }
			FScreenshotRequest::RequestScreenshot(Path,false,false);
		}
		if (CheckSeconds < (bThroughLeaves ? 3.25f : .45f)) { return; }
		UE_LOG(LogVoxShow,Display,TEXT("chioma: %d scambi fra lamine"),Room.LeafTransfers());
		UE_LOG(LogVoxShow, Display, TEXT("foglie: %s, %d contatti, picco %.3f cm, residuo %.3f cm a %.2f s, %d fotogrammi"),
			bThroughLeaves ? TEXT("chioma") : TEXT("a vuoto"),Room.LeafHits(),PeakLeafBend,Bend,CheckSeconds,LeafFrame);
		if (!bPassedPlant) { Fail(TEXT("volo interrotto prima della pianta")); return; }
		if (!bThroughLeaves && (Room.LeafHits() != 0 || PeakLeafBend > .01))
		{ Fail(TEXT("le foglie reagiscono al lancio a vuoto")); return; }
		if (bThroughLeaves)
		{
			if (Room.LeafHits() < 1 || PeakLeafBend < .5 || Bend > .2*PeakLeafBend)
			{ Fail(TEXT("urto e smorzamento delle foglie")); return; }
			Room.ResetItems();
			if (Room.LeafHits() != 0 || Room.LeafBend() != 0.)
			{ Fail(TEXT("riordino delle foglie")); return; }
		}
		Next();
		break;
	}
	case 134:
	{
		if (CheckSeconds < .15f) { return; }
		if (Room.LeafHits() != 0 || Room.LeafBend() != 0.) { Fail(TEXT("ripresa del moto dopo il riordino")); return; }
		// La portata si arresta al primo ostacolo, come nella mira in prima persona.
		const FVector Hand = Origin+FVector(280,212,87);
		Lens->SetWorldLocationAndRotation(Hand,FRotator::ZeroRotator);
		PC->SetControlRotation(FRotator::ZeroRotator);
		if (Room.TouchLeaf(Hand,FVector::ForwardVector,25.,false) || !AimLeaf(Aim(),false))
		{ Fail(TEXT("portata della mano sulle foglie")); return; }
		Tap(EKeys::F);
		Next();
		break;
	}
	case 135:
		if (CheckSeconds < .16f || (Room.LeafBend() < .25 && CheckSeconds < .45f)) { return; }
		UE_LOG(LogVoxShow, Display, TEXT("foglie: sfioramento %.2f cm"),Room.LeafBend());
		if (Room.LeafBend() < .25) { Fail(TEXT("flessione al tocco")); return; }
		Room.ResetItems();
		UE_LOG(LogVoxShow, Display, TEXT("oggetti: %d corpi, %d fotogrammi"), Room.Items.Num(),PropFrame);
		FinishCheck(true,TEXT("sala, oggetti, lanci, imbottiture, riordino, luce, copione, banco, rack, seduta, piattino, cuffie, bobina e foglie"));
		break;
	}
}
