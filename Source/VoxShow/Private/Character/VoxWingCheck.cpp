#include "VoxStudioPreview.h"
#include "VoxAuditorium.h"
#include "MediaPlayer.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Game/VoxCharacter.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "Voice/VoxVoiceSubsystem.h"
#include "VoxShow.h"
#include "World/VoxDoor.h"
#include "World/VoxStudioWindow.h"

// Tutte le quote orizzontali sono quelle dei luoghi e delle porte nella partita.
// I controlli 036 non caricano la pianta, così un errore d'importazione è visibile.
struct FVoxWingCheck
{
	struct FView
	{
		FString Name;
		FVector At;
		FRotator Look;
		bool bMeasure;
	};

	struct FStep
	{
		FVector Goal;
		FRotator Look;
		FName Space;
		bool bCheckLock;
	};

	TArray<FView> Views;
	TArray<FStep> Route;
	int32 Index = 0;
	int32 Frame = 0;
	int32 Side = 0;
	int32 ReturnIndex = INDEX_NONE;
	bool bLoungeFilm = FParse::Param(FCommandLine::Get(),TEXT("VoxFilmRistoro"));
	bool bLounge = bLoungeFilm || FParse::Param(FCommandLine::Get(),TEXT("VoxRistoro"));
	bool bDetails = FParse::Param(FCommandLine::Get(),TEXT("VoxDettagliAli"));
	bool bFilm = FParse::Param(FCommandLine::Get(),TEXT("VoxFilmAli"));
	bool bEntry = FParse::Param(FCommandLine::Get(),TEXT("VoxIngresso"));
	bool bReel = FParse::Param(FCommandLine::Get(),TEXT("VoxFilmIngresso"));
	FString Folder;
	FVector Start;
	FBox Lanes[2];
	FVector Doors[8];
	FVector Rest;
	FVector Booth;

	const TCHAR* Suffix() const { return Side ? TEXT("dx") : TEXT("sx"); }

	bool Prepare(UVoxVoiceSubsystem& Audio, AVoxCharacter& Pawn, const FVoxDemoRoom& Studio)
	{
		const auto& Graph = Audio.GetAcoustics();
		auto Place = [&](FName Id, FName Reverb, FBox& Bounds)
		{
			const auto* Space = Graph.FindSpace(Id);
			if (!Space || Space->Reverb != Reverb)
			{
				UE_LOG(LogVoxShow,Display,TEXT("ali: spazio o riverbero errato %s"),*Id.ToString());
				return false;
			}
			Bounds = Space->Bounds;
			return true;
		};
		FBox Lounge, Projector, Lobby;
		if (!Place(TEXT("foyer"),TEXT("foyer"),Lobby) ||
			!Place(TEXT("corridoio_sx"),TEXT("corridoio"),Lanes[0]) ||
			!Place(TEXT("corridoio_dx"),TEXT("corridoio"),Lanes[1]) ||
			!Place(TEXT("ristoro"),TEXT("ristoro"),Lounge) ||
			!Place(TEXT("proiettore"),TEXT("proiettore"),Projector)) { return false; }
		Start = Pawn.GetActorLocation();
		Rest = Lounge.GetCenter();
		Booth = Projector.GetCenter();
		Start.Z = Rest.Z = Booth.Z = 0;
		if (!Start.Equals(FVector(-935,0,0),1.) || !Lobby.IsInsideOrOn(Start)) { return false; }
		if (!Studio.Entrance[0].IsValid() || !Studio.Entrance[1].IsValid() ||
			Studio.EntranceTravel>0.f || !FMath::IsNearlyEqual(Lobby.Min.X,-1390.,.1)) { return false; }
		for (int32 I=0; I<2; ++I)
		{
			FHitResult Hit;
			const FVector At(-1135.45,I ? -50. : 50.,100);
			FCollisionQueryParams Params(SCENE_QUERY_STAT(VoxEntryLeaf),false,&Pawn);
			if (!Pawn.GetWorld()->LineTraceSingleByChannel(Hit,At+FVector(80,0,0),At-FVector(80,0,0),ECC_Pawn,Params)
				|| Hit.GetComponent()!=Studio.Entrance[I].Get()) { return false; }
		}

		// In mezzo alle ali la distanza geometrica consentirebbe di parlarsi.
		// La voce arriva invece soltanto dal foyer, oltre la distanza di udibilità.
		for (int32 I=0; I<2; ++I)
		{
			const FVector A = Lanes[I].GetCenter(), B = Lanes[1-I].GetCenter();
			const auto Heard = Graph.Hear({A,NAME_None,false},{B,NAME_None,false});
			if (Heard.Portals != 2 || Heard.Doors != 0 || Heard.Gain != 0.f ||
				Heard.Reason != EVoxHearingReason::ThroughPortals || Heard.PathLength < 3500.f ||
				!FMath::IsNearlyEqual(Heard.Apparent.X,Lanes[I].Min.X,12.)) { return false; }
			const auto Near = Graph.Hear({{Lanes[I].Min.X+65,A.Y,A.Z},NAME_None,false},
				{{Lanes[1-I].Min.X+65,B.Y,B.Z},NAME_None,false});
			if (Near.Portals != 2 || Near.Gain <= 0.f || Near.Doors != 0) { return false; }
			UE_LOG(LogVoxShow,Display,TEXT("ali: voce via foyer, %.1f cm, guadagno %.3f, alle imboccature %.3f"),
				Heard.PathLength,Heard.Gain,Near.Gain);
		}

		const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxWingClearance),false,&Pawn);
		const FCollisionShape Body = Pawn.GetCapsuleComponent()->GetCollisionShape();
		auto Free = [&](FVector From, FVector To)
		{
			FHitResult Hit;
			if (!Pawn.GetWorld()->SweepSingleByChannel(Hit,From,To,FQuat::Identity,ECC_Pawn,Body,Query)) { return true; }
			UE_LOG(LogVoxShow,Display,TEXT("ali: ostacolo %s/%s in %s, da %s verso %s"),
				*GetNameSafe(Hit.GetActor()),*GetNameSafe(Hit.GetComponent()),*Hit.ImpactPoint.ToString(),
				*From.ToString(),*To.ToString());
			return false;
		};
		int32 Count=0;
		for (const auto& Portal : Graph.GetPortals())
		{
			const auto* Door = Audio.FindDoor(Portal.Id);
			if (!Door || !Door->ActorHasTag(TEXT("VoxGenerato"))) { return false; }
			if (Portal.Id == TEXT("cinema"))
			{
				FBox Pit;
				if (Door->HasLeaf() || !Place(TEXT("cinema"),TEXT("cinema"),Pit) ||
					!Pit.Min.Equals(Booth+FVector(-2830,-1040,-836),.1) ||
					!Pit.Max.Equals(Booth+FVector(300,1040,0),.1)) { return false; }
				const FVector Down(0,-95,-72);
				const FVoxEar Upper{Portal.Center-Down,NAME_None,false};
				const FVoxEar Lower{Portal.Center+Down,NAME_None,false};
				if (Audio.SpaceAt(Upper.Position)!=TEXT("proiettore") || Audio.SpaceAt(Lower.Position)!=TEXT("cinema") ||
					Graph.Hear(Upper,Lower).Portals!=1 || Graph.Hear(Lower,Upper).Portals!=1) { return false; }
				// Sulla rampa la prova fisica usa il giocatore, nelle fasi 149–153.
				continue;
			}
			const FVector At = Door->GetActorLocation()+FVector(0,0,92);
			const FVector Across = Portal.Normal*95.;
			if (Audio.SpaceAt(At-Across) != Portal.SpaceA || Audio.SpaceAt(At+Across) != Portal.SpaceB ||
				!Free(At-Across,At+Across) || !Free(At+Across,At-Across))
			{
				UE_LOG(LogVoxShow,Display,TEXT("ali: varco o volume errato %s"),*Portal.Id.ToString());
				return false;
			}
			++Count;
		}
		if (Count != 12 || Studio.Windows.Num()!=8) { return false; }
		for (int32 N=0; N<8; ++N)
		{
			const FName Id(*FString::Printf(TEXT("stanza_%d"),N+1));
			const auto* Door = Audio.FindDoor(Id);
			FBox Bounds;
			if (!Door || !Door->HasLeaf() || !Place(Id,TEXT("studio"),Bounds) ||
				Door->SpaceA != (N<4 ? TEXT("corridoio_sx") : TEXT("corridoio_dx")) ||
				Door->SpaceB != Id || !Door->GetIntoRoom().Equals(FVector(0,N<4 ? -1 : 1,0),.01) ||
				!Door->GetHinge()->GetRelativeLocation().Equals(FVector(2,-53,0),.01) ||
				!FMath::IsNearlyEqual(Door->GetHinge()->GetRelativeRotation().Yaw,-90.,.1)) { return false; }
			Doors[N] = Door->GetActorLocation();
			const FVector Center = Doors[N] + FVector(213,0,178);
			const FVector Ray = Door->GetIntoRoom();
			FHitResult Glass;
			if (!Pawn.GetWorld()->LineTraceSingleByChannel(Glass,Center-Ray*60,Center+Ray*60,ECC_Pawn,Query)
				|| !Glass.ImpactPoint.Equals(Center,1.))
			{
				UE_LOG(LogVoxShow,Display,TEXT("ali: vetro %s in %s, atteso %s"),*Id.ToString(),
					*Glass.ImpactPoint.ToString(),*Center.ToString());
				return false;
			}
			bool bFound=false;
			for (const auto& Ref : Studio.Windows)
			{
				if (Ref.IsValid() && Ref->GetActorLocation().Equals(Center-FVector(0,0,61),.1))
				{
					if (!Ref->CanReachShade(Center+Ray*105,-Ray) || Ref->CanReachShade(Center-Ray*105,Ray)) { return false; }
					bFound=true;
				}
			}
			if (!bFound) { return false; }
		}

		// Due traiettorie parallele per capsule intere. Le ante da 110 cm
		// si attraversano uno alla volta, come la svolta in fondo alla scala.
		for (double Offset : {-40.,40.})
		{
			const double X = Lanes[0].Min.X-170.;
			if (!Free({Start.X,Offset,92},{X,Offset,92}) ||
				!Free({X+Offset,Lanes[0].GetCenter().Y,92},{X+Offset,Lanes[1].GetCenter().Y,92})) { return false; }
			for (const FBox& Lane : Lanes)
			{
				const double Y = Lane.GetCenter().Y+Offset;
				if (!Free({X,Y,92},{Lane.Max.X-65,Y,92})) { return false; }
			}
			if (!Free({Lanes[0].Max.X-65,Rest.Y+Offset,92},{Rest.X+286,Rest.Y+Offset,92})) { return false; }
		}
		// Dal varco si raggiungono il bar, la seduta centrale e il gioco a sinistra della porta.
		for (const FVector& End : {FVector(-275,-327,92),FVector(38,-118,92),FVector(35,163,92),FVector(-329,140,92)})
		{
			if (!Free(Rest+FVector(End.X,0,92),Rest+End)) { return false; }
		}
		UE_LOG(LogVoxShow,Display,TEXT("ali: %d varchi nei due sensi, 8 vetri, 8 tiranti interni, due capsule in foyer, ali e ingresso ristoro"),Count);
		const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
		Folder = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() /
			FString::Printf(TEXT("Foto/%s%s"),bLoungeFilm ? TEXT("FilmRistoro") : bLounge ? TEXT("Ristoro") : bDetails ? TEXT("DettagliAli") : bFilm ? TEXT("Ali") : bReel ? TEXT("Portone") : bEntry ? TEXT("Ingresso") : TEXT("Bivio"),bLight ? TEXT("Leggera") : TEXT("")));
		return IFileManager::Get().DirectoryExists(*Folder) || IFileManager::Get().MakeDirectory(*Folder,true);
	}

	// Le riprese di dettaglio usano gli stessi punti di mira delle fotografie.
	// Posizioni e mire sono locali alla parete interna, con Y verso il giocatore.
	struct FTake
	{
		const TCHAR* Name;
		int32 DoorIndex;
		FVector From, To, Aim;
	};

	// Le fotografie usano la posizione centrale della carrellata.
	void ComposeLounge()
	{
		// Le prime diciotto viste formano anche il filmato di 36 secondi.
		const FTake Takes[] = {
			{TEXT("soglia"),INDEX_NONE,{-697,5,158},{-391,-9,148},{191,0,146}},
			{TEXT("caffe"),INDEX_NONE,{-257,89,158},{29,101,166},{45,-379,138}},
			{TEXT("espresso"),INDEX_NONE,{11,-281,149},{108,-293,168},{75,-425,143}},
			{TEXT("miscele"),INDEX_NONE,{-112,-339,199},{-63,-373,210},{-86,-445,208}},
			{TEXT("bottiglieria"),INDEX_NONE,{212,-366,162},{303,-369,157},{258,-442,161}},
			{TEXT("sifoni"),INDEX_NONE,{181,-393,159},{242,-401,164},{214,-441,160}},
			{TEXT("aranciata"),INDEX_NONE,{-55,-217,134},{7,-228,129},{-17,-272,119}},
			{TEXT("torta"),INDEX_NONE,{134,-202,151},{193,-211,140},{165,-271,126}},
			{TEXT("dolci"),INDEX_NONE,{222,-187,134},{281,-192,140},{256,-269,128}},
			{TEXT("bibite"),INDEX_NONE,{-342,-188,147},{-188,-212,128},{-282,-449,112}},
			{TEXT("campo"),INDEX_NONE,{-231,223,149},{-319,228,124},{-315,300,76}},
			{TEXT("divano"),INDEX_NONE,{215,-83,147},{-148,-92,119},{35,327,133}},
			{TEXT("tavolo"),INDEX_NONE,{-39,178,132},{92,177,105},{38,282,50}},
			{TEXT("luci"),INDEX_NONE,{-227,-24,119},{168,18,113},{26,250,283}},
			{TEXT("ascolto"),INDEX_NONE,{46,-113,167},{84,88,149},{413,0,143}},
			{TEXT("dischi"),INDEX_NONE,{288,-136,139},{305,14,109},{410,-51,78}},
			{TEXT("radio"),INDEX_NONE,{310,84,117},{346,167,94},{403,124,83}},
			{TEXT("ritorno"),INDEX_NONE,{302,201,146},{304,68,169},{-192,-68,136}},
			{TEXT("insieme"),INDEX_NONE,{-392,-118,166},{-341,4,146},{62,70,130}},
			{TEXT("pavimento"),INDEX_NONE,{120,-78,212},{-67,-93,231},{3,-14,0}},
			{TEXT("poltrona"),INDEX_NONE,{18,46,133},{84,74,114},{208,210,73}},
			{TEXT("dal-bar"),INDEX_NONE,{249,-167,169},{308,-110,151},{-62,275,116}},
			{TEXT("parete"),INDEX_NONE,{-230,60,159},{-198,105,143},{69,447,159}},
			{TEXT("righe"),INDEX_NONE,{-196,-295,130},{-240,-345,130},{-295,-431,117}},
			{TEXT("scorte"),INDEX_NONE,{170,-304,171},{226,-286,153},{260,-427,178}},
			{TEXT("merenda"),INDEX_NONE,{102,-188,153},{187,-198,140},{159,-272,119}},
			{TEXT("orologio"),INDEX_NONE,{-317,268,187},{-308,353,167},{-430,326,185}},
			{TEXT("serra"),INDEX_NONE,{-248,312,145},{-161,341,139},{-198,466,123}},
			{TEXT("coppe"),INDEX_NONE,{-127,165,183},{-42,194,163},{39,279,256}},
			{TEXT("cuffie"),INDEX_NONE,{305,-8,115},{327,74,98},{403,38,82}},
			{TEXT("vinile"),INDEX_NONE,{334,-141,145},{353,-88,119},{408,-106,74}},
			{TEXT("calcio"),INDEX_NONE,{-211,138,149},{-172,243,156},{-310,309,69}},
			{TEXT("coperta"),INDEX_NONE,{-139,112,112},{-68,182,89},{-173,244,64}},
			{TEXT("intarsio"),INDEX_NONE,{-29,45,91},{82,24,71},{41,-48,0}},
			{TEXT("uscita"),INDEX_NONE,{-98,7,157},{-165,67,182},{-448,0,191}},
			{TEXT("vasi"),INDEX_NONE,{213,331,108},{264,247,76},{375,303,79}},
			{TEXT("pausa"),INDEX_NONE,{11,199,119},{82,209,87},{44,286,48}},
			{TEXT("salone"),INDEX_NONE,{274,102,144},{152,118,158},{-217,327,138}},
			{TEXT("tessuto"),INDEX_NONE,{119,282,81},{52,301,91},{55,420,72}},
			{TEXT("sciroppi"),INDEX_NONE,{247,-399,161},{288,-398,155},{266,-441,157}},
			{TEXT("elisir"),INDEX_NONE,{294,-399,168},{327,-395,155},{307,-444,160}},
			{TEXT("vetrina"),INDEX_NONE,{209,-214,128},{278,-211,133},{246,-263,126}},
			{TEXT("frutta"),INDEX_NONE,{277,-212,122},{303,-219,121},{292,-266,118}},
			{TEXT("gassosa"),INDEX_NONE,{-337,-363,141},{-256,-377,135},{-295,-429,134}},
			{TEXT("chicchi"),INDEX_NONE,{-45,-367,133},{-9,-380,129},{-25,-422,102}},
			{TEXT("macinino"),INDEX_NONE,{-133,-289,155},{-63,-321,136},{-85,-436,131}},
			{TEXT("biscotti"),INDEX_NONE,{2,-237,144},{42,-228,131},{19,-276,109}},
			{TEXT("crema"),INDEX_NONE,{18,-362,119},{69,-361,126},{46,-409,116}},
			{TEXT("cappuccino"),INDEX_NONE,{62,-201,139},{123,-209,142},{93,-262,111}},
			{TEXT("morbidi"),INDEX_NONE,{187,193,111},{240,185,109},{223,244,79}},
			{TEXT("quaderno"),INDEX_NONE,{28,223,111},{76,206,93},{42,280,42}},
			{TEXT("ampli"),INDEX_NONE,{306,-43,59},{319,34,60},{393,0,42}},
			{TEXT("legno"),INDEX_NONE,{119,-105,133},{-147,75,118},{0,0,289}},
			{TEXT("arco"),INDEX_NONE,{-33,23,148},{-324,88,157},{-292,369,151}}
		};
		for (const auto& Take : Takes)
		{
			if (bLoungeFilm)
			{
				Tracks.Add(FTake{Take.Name,INDEX_NONE,Rest+Take.From,Rest+Take.To,Rest+Take.Aim});
				if (Tracks.Num()==18) { break; }
			}
			else
			{
				const FVector Eye = Rest+(Take.From+Take.To)*.5;
				Views.Add(FView{Take.Name,Eye,(Rest+Take.Aim-Eye).Rotation(),false});
			}
		}
	}

	void ComposeDetails()
	{
		const FTake Takes[] = {
			{TEXT("centralino"),4,{-96,210,155},{31,186,148},{0,16,140}},
			{TEXT("cuffia"),4,{-127,86,168},{-86,83,151},{-101,22,157}},
			{TEXT("ricevitore"),4,{-69,79,148},{-34,89,181},{-46,23,156}},
			{TEXT("strumento"),4,{-22,58,162},{2,49,172},{-8,13,165}},
			{TEXT("griglia"),4,{9,57,131},{-17,55,147},{-8,15,137}},
			{TEXT("linee"),4,{72,84,163},{126,68,181},{102,15,165}},
			{TEXT("tasti"),4,{82,103,156},{35,98,137},{28,13,145}},
			{TEXT("doghe"),5,{-78,219,159},{58,207,146},{0,8,157}},
			{TEXT("melodia"),6,{-68,209,127},{75,214,177},{0,8,156}},
			{TEXT("microfono-storico"),0,{-425,158,174},{-299,152,134},{-359,22,150}},
			{TEXT("cinepresa"),4,{285,169,141},{452,170,165},{387,22,150}},
			{TEXT("sassofono"),2,{-439,153,167},{-291,163,138},{-359,21,149}},
			{TEXT("faro-set"),6,{303,170,172},{475,167,140},{387,23,148}}
		};
		for (const auto& Take : Takes)
		{
			const int32 I = Take.DoorIndex/4;
			const double S = I ? 1. : -1.;
			const FVector Base(Doors[Take.DoorIndex].X-185.,Lanes[I].GetCenter().Y-177.63*S,.51);
			auto At = [&](FVector P) { return Base+P*FVector(S,S,1); };
			const FVector Aim = At(Take.Aim);
			if (bDetails)
			{
				Tracks.Add(FTake{Take.Name,Take.DoorIndex,At(Take.From),At(Take.To),Aim});
			}
			else
			{
				const FVector Eye = At((Take.From+Take.To)*.5);
				Views.Add(FView{Take.Name,Eye,(Aim-Eye).Rotation(),false});
			}
		}
	}

	TArray<FTake> Tracks;

	void Compose(const FVector& Origin)
	{
		if (bLounge) { ComposeLounge(); return; }
		const double Front = Lanes[0].Min.X;
		auto Shot = [&](const TCHAR* Name, FVector At, FVector Target, bool bMeasure=false)
		{
			Views.Add(FView{Name,At,(Target-At).Rotation(),bMeasure});
		};
		Shot(TEXT("bivio"),{Front-446,0,162},{Front,0,164},true);
		Shot(TEXT("tazza"),{Front-105,-99,162},{Front,-165,166});
		Shot(TEXT("bobina"),{Front-102,108,162},{Front,166,166});
		Shot(TEXT("panca"),{-886,21,145},{-663,-222,100});
		Shot(TEXT("ritorno"),{Front-185,-12,162},Start+FVector(0,4,131));
		Shot(TEXT("ingresso"),{-486,0,162},{-1002,0,132},true);
		Shot(TEXT("portone"),{-802,0,157},{-1140,0,153},true);
		Shot(TEXT("maniglia"),{-1068,81,143},{-1127,0,111});
		Shot(TEXT("marchio"),{-154,11,166},{-1,0,166});
		Shot(TEXT("lacca"),{-79,-92,171},{-4,-10,163});
		Shot(TEXT("banco"),{-829,-31,154},{-650,225,129},true);
		Shot(TEXT("registro"),{-633,112,149},{-667,202,105});
		Shot(TEXT("tavolo"),{-682,-91,111},{-639,-179,50});
		Shot(TEXT("soffitto"),{-1025,-24,166},{-713,0,301});
		Shot(TEXT("seminato"),{-925,15,162},{-730,0,0});
		Shot(TEXT("scaglie"),{-594,123,53},{-584,152,0});
		Shot(TEXT("soglia"),{-1053,0,162},{-344,0,130},true);
		if (bEntry)
		{
			Shot(TEXT("lago"),{-682,-141,172},{-683,-308,176});
			Shot(TEXT("disco"),{-823,-196,160},{-933,-302,171});
			Shot(TEXT("felce"),{-572,-146,121},{-499,-261,80});
			Shot(TEXT("ficus"),{-825,62,132},{-962,244,110});
			Shot(TEXT("note"),{-794,147,160},{-838,308,176});
			Shot(TEXT("rientro"),{-139,-395,162},{-404,-414,157});
			Shot(TEXT("battenti"),{-966,-56,147},{-1134,-49,151});
			Shot(TEXT("ventaglio"),{-1071,-15,163},{-1133,-55,180});
			Shot(TEXT("rosetta"),{-1083,49,139},{-1127,10,151});
			Shot(TEXT("cerniera"),{-1179,-68,122},{-1140,-102,111});
			Shot(TEXT("medaglione"),{-1089,101,125},{-1131,138,111});
			Shot(TEXT("battuta"),{-1055,-57,58},{-1139,-13,15});
			Shot(TEXT("interno"),{-1343,0,139},{-1141,0,136});
			Shot(TEXT("vetrata"),{-1168,0,164},{-1389,0,156});
			Shot(TEXT("tessere"),{-1301,41,166},{-1384,-7,154});
			Shot(TEXT("trama"),{-730,-181,93},{-744,-265,65});
			Shot(TEXT("interruttore"),{-559,155,140},{-594,199,113});
			Shot(TEXT("retro"),{-765,291,142},{-673,215,78});
			Shot(TEXT("porcellana"),{-611,-134,94},{-643,-170,49});
			Shot(TEXT("sopraluce"),{-957,61,212},{-1134,0,260});
			// Quote di raccordo della cornice e verifica dal vestibolo.
			Shot(TEXT("corona"),{-757,0,172},{-1130,0,215});
			Shot(TEXT("corona-sx"),{-1001,168,242},{-1126,247,295});
			Shot(TEXT("corona-dx"),{-1001,-168,242},{-1126,-247,295});
			Shot(TEXT("corona-centro"),{-1024,0,258},{-1123,0,292});
			Shot(TEXT("corona-atrio"),{-1362,0,170},{-1163,0,240});
			Shot(TEXT("intarsio"),{-848,61,112},{-772,0,0});
			Shot(TEXT("onice"),{-605,-49,71},{-548,-72,0});
			Shot(TEXT("filo"),{-753,-39,33},{-775,4,0});
			// Una vista per ciascun montaggio. Il profilo radente mostra il giunto col soffitto.
			for (double WingSign : {-1.,1.})
			{
				const double Y = WingSign*460.;
				Shot(WingSign<0 ? TEXT("plafone-sx") : TEXT("plafone-dx"),{-207,Y-27*WingSign,224},{-120,Y,313});
				Shot(WingSign<0 ? TEXT("attacco-sx") : TEXT("attacco-dx"),{-213,Y,299},{-120,Y,313});
			}
			Shot(TEXT("sala-intera"),{-1112,0,146},{-418,0,138});
			return;
		}
		for (int32 I=0; I<2; ++I)
		{
			const double Y = Lanes[I].GetCenter().Y;
			const double End = Lanes[I].Max.X;
			const double Mid = Lanes[I].GetCenter().X;
			const double Sign = I ? 1. : -1.;
			Shot(I ? TEXT("imbocco-dx") : TEXT("imbocco-sx"),{Front-78,Y,162},{End,Y,159});
			Shot(I ? TEXT("fondo-dx") : TEXT("fondo-sx"),{End-43,Y,162},{Front,Y,156});
			Shot(I ? TEXT("ala-dx") : TEXT("ala-sx"),{Mid,Y,162},{End,Y,149},true);
			const FVector At = Doors[I*4];
			Shot(I ? TEXT("porta-dx") : TEXT("porta-sx"),At+FVector(-146,-Sign*216,162),At+FVector(-42,0,148));
			for (int32 N=I*4; N<I*4+4; ++N)
			{
				const double X = Doors[N].X-185.;
				const bool bFullHeight = N==1 || N==2 || N==3;
				const FVector Target(X,Y-Sign*156.,bFullHeight ? 115. : 147.);
				const double Center = Doors[N].X;
				const bool bOpen = N==5 || N==6;
				const FString Name = bOpen ? FString::Printf(TEXT("spazio-%02d"),N+1) : FString::Printf(TEXT("sosta-%02d"),N+1);
				Shot(*Name,{X-26,Y+Sign*((bFullHeight || bOpen) ? 109. : 52.),162},bOpen ? FVector(X,Y-Sign*173.,156.) : Target);
				Shot(*FString::Printf(TEXT("cielo-%02d"),N+1),{Center-337,Y+Sign*46,134},{Center-62,Y-Sign*16,312});
				Shot(*FString::Printf(TEXT("parete-%02d"),N+1),{Center-229,Y-Sign*88,157},{Center-103,Y+Sign*175,162});
				if (!bOpen)
				{
					const TCHAR* Details[] = { TEXT("chiamata"),TEXT("leggio"),TEXT("costumi"),TEXT("macina"),
						TEXT("jack"),nullptr,nullptr,TEXT("orario") };
					const FVector Focus[] = { {0,29,79},{91,44,82},{57,34,136},{-51,42,128},
						{-47,18,144},{},{},{62,15,149} };
					const FVector Aim(X+Sign*Focus[N].X,Y-Sign*(178.-Focus[N].Y),Focus[N].Z);
					Shot(Details[N],Aim+FVector(-Sign*39,Sign*(N==2 ? 133. : 83.),N==7 ? 14. : 33.),Aim);
				}
			}

			// Stessi punti di osservazione usati prima del rinnovo delle ali.
			const double Crossing = Doors[I*4+(I ? 2 : 0)].X-450.;
			Shot(I ? TEXT("arco-dx") : TEXT("arco-sx"),{Crossing-322,Y-Sign*19,154},{Crossing,Y,160});
			const double Bay = Doors[I*4+1].X;
			Shot(I ? TEXT("volta-dx") : TEXT("volta-sx"),{Bay-379,Y+Sign*14,147},{Bay-54,Y,304});
			// Sezione trasversale sul secondo corpo illuminante.
			const double Lamp = Bay+(I ? 271. : 284.);
			Shot(I ? TEXT("lampada-dx") : TEXT("lampada-sx"),{Lamp,Y-Sign*86,151},{Lamp,Y,302});
			const double Relief = Doors[I*4+2].X+185.;
			Shot(I ? TEXT("fregio-dx") : TEXT("fregio-sx"),{Relief-Sign*36,Y+Sign*29,159},
				{Relief,Y-Sign*180,165});
			const double Last = Doors[I*4+3].X;
			const double Seat = Doors[I*4+(I ? 2 : 1)].X-163;
			Shot(I ? TEXT("isola-dx") : TEXT("isola-sx"),{Seat-196,Y+Sign*76,152},{Seat,Y-Sign*52,22});
			const double Sound = Doors[I*4+(I ? 3 : 1)].X+188.;
			Shot(I ? TEXT("ascolto-dx") : TEXT("ascolto-sx"),{Sound-Sign*25,Y+Sign*41,168},{Sound,Y-Sign*158,144});
			Shot(I ? TEXT("mixer") : TEXT("giradischi"),{Sound-Sign*41,Y-Sign*48,157},{Sound,Y-Sign*152,98});
			const double FocusX = Sound+(I ? -24. : -55.);
			Shot(I ? TEXT("tastiera") : TEXT("piatto"),{FocusX-Sign*32,Y-Sign*77,149},{FocusX,Y-Sign*156,97});
			Shot(I ? TEXT("teca-dx") : TEXT("teca-sx"),{Doors[I*4].X+145,Y+Sign*36,166},
				{Doors[I*4].X+191,Y-Sign*178,166});
			Shot(I ? TEXT("pavimento-dx") : TEXT("pavimento-sx"),{Last-172,Y-Sign*34,134},{Last,Y,0});
			Shot(I ? TEXT("arrivo-dx") : TEXT("arrivo-sx"),{Last+27,Y+Sign*28,157},{End-126,Y,163});
		}
		ComposeDetails();
		Shot(TEXT("ristoro"),Rest+FVector(-350,0,162),Rest+FVector(38,147,114));
		Shot(TEXT("cabina"),Booth+FVector(-226,130,162),Booth+FVector(83,-60,127));
		Shot(TEXT("cinema"),Booth+FVector(221,295,159),Booth+FVector(224,-89,-117),true);
		Shot(TEXT("platea"),Booth+FVector(32,-189,-198),Booth+VoxAuditorium::Screen-VoxAuditorium::PlanBooth);
		Views.Add(FView{TEXT("stanza-1"),Origin+FVector(49,5,162),FRotator(-6,0,0),true});
	}

	// Prova contemporanea delle nove ante. Le risposte usano un punto interno
	// simulato, la chiave viene poi azionata dalla capsula entrata davvero.
	bool DoorsAt(UVoxVoiceSubsystem& Audio, AVoxCharacter& Pawn, int32 Stage)
	{
		const auto& Graph = Audio.GetAcoustics();
		int32 Checked = 0;
		for (const auto& Portal : Graph.GetPortals())
		{
			if (!Portal.bHasDoor) { continue; }
			auto* Door = Audio.FindDoor(Portal.Id);
			if (!Door) { return false; }
			const FVoxEar Inside{Portal.Center+Portal.Normal*80.,NAME_None,false};
			const FVoxEar Outside{Portal.Center-Portal.Normal*80.,NAME_None,false};
			if (Stage == 0)
			{
				if (Door->Use(&Pawn,false,false) != EVoxDoorResult::Closed) { return false; }
			}
			else if (Stage == 1)
			{
				FHitResult Hit;
				const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxDoorLeaf),false,&Pawn);
				if (!Pawn.GetWorld()->LineTraceSingleByChannel(Hit,Outside.Position,Inside.Position,ECC_Pawn,Query)
					|| Hit.GetComponent()!=Door->GetLeaf() || !Graph.Hear(Inside,Outside).bBlocked ||
					Graph.HearKnock(Inside,Portal.Id).bBlocked ||
					Door->Use(&Pawn,true,true) != EVoxDoorResult::KeyInside ||
					Door->Use(&Pawn,false,true) != EVoxDoorResult::Knocked ||
					Door->AnswerKnock(Portal.SpaceA,Outside.Position) ||
					!Door->AnswerKnock(Portal.SpaceB,Inside.Position)) { return false; }
				Door->SetState(EVoxDoorState::Locked);
				if (!Graph.HearKnock(Inside,Portal.Id).bBlocked || !Graph.Hear(Inside,Outside).bBlocked ||
					Door->Use(&Pawn,false,true) != EVoxDoorResult::IsLocked) { return false; }
				Door->SetState(EVoxDoorState::Open);
			}
			else if (Graph.Hear(Inside,Outside).Portals != 1 ||
				!FMath::IsNearlyEqual(Door->GetHinge()->GetRelativeRotation().Yaw,-90.,.1)) { return false; }
			++Checked;
		}
		return Checked == 9;
	}

	void MakeRoute()
	{
		Route.Reset();
		Index = Frame = 0;
		const FBox& Lane = Lanes[Side];
		const double Sign = Side ? 1. : -1.;
		const double Front = Lane.Min.X;
		const double Y = Lane.GetCenter().Y;
		const FName Hall(Side ? TEXT("corridoio_dx") : TEXT("corridoio_sx"));
		const FName Foyer(TEXT("foyer"));
		const FName Projector(TEXT("proiettore"));
		auto Go = [&](double X, double ToY, double Yaw, FName Space, bool bLock=false, double Pitch=-4.)
		{
			Route.Add(FStep{{X,ToY,0},FRotator(Pitch,Yaw,0),Space,bLock});
		};
		if (Side==0 && !bFilm)
		{
			// La prima tappa va oltre la soglia. Il ritorno passa di nuovo
			// dal centro del portone e ne controlla anche la richiusura.
			Go(-1296,0,180,Foyer);
			Go(-925,0,0,Foyer);
			Go(-779,0,-61,Foyer);
			if (bEntry)
			{
				Go(-636,-62,-88,Foyer,false,-23);
				Go(-675,42,90,Foyer,false,-13);
				Go(-505,50,45,Foyer);
				Go(-316,0,0,Foyer);
				Go(-157,0,0,Foyer);
				Go(-319,16,180,Foyer);
				Go(-634,0,180,Foyer);
				return;
			}
		}
		Go(Front-401,Sign*88,Sign*12,Foyer);
		Go(Front-225,Sign*192,Sign*52,Foyer);
		Go(Front-164,Sign*320,Sign*57,Foyer);
		Go(Front-91,Y-Sign*36,Sign*23,Foyer);
		Go(Front+66,Y,0,Hall);
		for (int32 N=Side*4; N<Side*4+4; ++N)
		{
			const FVector At = Doors[N];
			if (bFilm)
			{
				Go(At.X-189,Y,-Sign*30,Hall,false,-8.);
				Go(At.X,Y,0,Hall);
				Go(At.X+215,Y,Sign*25,Hall);
				continue;
			}
			Go(At.X,Y,0,Hall);
			Go(At.X,At.Y+Sign*143,Sign*90,FName(*FString::Printf(TEXT("stanza_%d"),N+1)),true);
			Go(At.X,Y,-Sign*90,Hall);
		}
		Go(Lane.Max.X-96,Y,0,Hall);
		if (Side == 0)
		{
			Go(Rest.X-249,Rest.Y,0,TEXT("ristoro"));
			Go(Rest.X-78,Rest.Y,37,TEXT("ristoro"),false,-11.);
			if (!bFilm) { Go(Lane.Max.X-96,Y,180,Hall); }
		}
		else
		{
			// Niente scorciatoie attraverso il proiettore o il tavolino.
			Go(Booth.X-163,Booth.Y,0,Projector,true);
			Go(Booth.X-145,Booth.Y+121,-30,Projector);
			Go(Booth.X+77,Booth.Y+146,-55,Projector);
			Go(Booth.X+87,Booth.Y+292,45,Projector);
			Go(Booth.X+228,Booth.Y+292,-90,Projector,false,-30.);
			if (!bFilm)
			{
				// Il collaudo del 031 scende e risale con W prima del ritorno.
				Route.Add(FStep{Booth,FRotator::ZeroRotator,NAME_None,false});
				Go(Booth.X+228,Booth.Y+292,90,Projector);
				Go(Booth.X+87,Booth.Y+292,180,Projector);
				Go(Booth.X+77,Booth.Y+146,-90,Projector);
				Go(Booth.X-145,Booth.Y+121,180,Projector);
				Go(Booth.X-163,Booth.Y,-90,Projector);
				Go(Lane.Max.X-96,Y,180,Hall);
			}
		}
		if (bFilm) { return; }
		ReturnIndex = Route.Num();
		// In terza persona il braccio sfiora le vetrine durante il ritorno.
		for (int32 I=3; I>=0; --I) { Go(Doors[Side*4+I].X,Y,180-Sign*36,Hall); }
		Go(Front-129,Y,180,Foyer);
		Go(Front-195,Sign*169,-Sign*90,Foyer);
		Go(Front-413,Sign*89,180,Foyer);
		Go(Start.X,Start.Y,180,Foyer);
	}
};

void UVoxStudioPreview::CheckWings()
{
	auto* Audio = GetWorld()->GetSubsystem<UVoxVoiceSubsystem>();
	if (!Audio) { FinishCheck(false,TEXT("manca il grafo della voce")); return; }
	auto Change = [&](int32 To) { Phase=To; CheckSeconds=0.f; };
	if (Phase == 147)
	{
		Wings = MakeShared<FVoxWingCheck>();
		if (!Wings->Prepare(*Audio,*Player.Get(),Room) || !bFirstPerson ||
			!PC->GetControlRotation().Equals(FRotator::ZeroRotator,.1) ||
			!Lens->GetComponentLocation().Equals(Wings->Start+FVector(0,0,162),1.))
		{
			UE_LOG(LogVoxShow,Display,TEXT("ali: posizione %s, occhio %s, mira %s"),
				*Player->GetActorLocation().ToString(),*Lens->GetComponentLocation().ToString(),*PC->GetControlRotation().ToString());
			FinishCheck(false,TEXT("pianta, varchi, acustica o partenza al bivio"));
			return;
		}
		BoothFloor = Wings->Booth;
		if (!CinemaScreen.IsValid() || !CinemaOrigin.Equals(BoothFloor - VoxAuditorium::PlanBooth,.1) ||
			Audio->SpaceAt(CinemaScreen->GetComponentLocation())!=TEXT("cinema"))
		{ FinishCheck(false,TEXT("schermo e volume del cinema")); return; }
		UE_LOG(LogVoxShow,Display,TEXT("raccordo: cabina %s, schermo %s"),*BoothFloor.ToString(),*CinemaScreen->GetComponentLocation().ToString());
		bShowControls = false;
		Wings->Compose(Origin);
		Change(Wings->bFilm || Wings->bReel ? 156 : 148);
		return;
	}

	auto& Run = *Wings;
	auto Save = [&](const FString& File)
	{
		PendingPhoto = Run.Folder / (File + TEXT(".png"));
		FScreenshotRequest::RequestScreenshot(PendingPhoto,false,false);
	};
	if (Phase == 148 && (Run.bDetails || Run.bLoungeFilm))
	{
		const int32 Frames = Run.bLoungeFilm ? 48 : 60, Warmup = 24;
		if (!Run.Tracks.IsValidIndex(Run.Index))
		{
			UE_LOG(LogVoxShow,Display,TEXT("dettagli: %d fotogrammi"),Run.Index*Frames);
			FinishCheck(Run.Index>0,Run.bLoungeFilm ? TEXT("ripresa della sala ristoro") : TEXT("interfono e decorazioni delle ali"));
			return;
		}
		if (Run.Frame==0 && Run.Index==0)
		{
			Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
			Lens->bUsePawnControlRotation=false;
			Lens->SetFieldOfView(85.f);
		}
		const auto& Track = Run.Tracks[Run.Index];
		const double T = FMath::Max(0.,double(Run.Frame-Warmup)/(Frames-1));
		const FVector CameraAt = FMath::Lerp(Track.From,Track.To,T*T*(3.-2.*T));
		Lens->SetWorldLocationAndRotation(CameraAt,(Track.Aim-CameraAt).Rotation());
		if (Run.Frame>=Warmup) { Save(FString::Printf(TEXT("%s-%04d"),Run.bLoungeFilm ? TEXT("sala") : TEXT("ali"),Run.Index*Frames+Run.Frame-Warmup)); }
		if (++Run.Frame==Warmup+Frames) { Run.Frame=0; ++Run.Index; }
		return;
	}
	if (Phase == 148)
	{
		// La partenza usa la camera reale. Le sole foto di dettaglio
		// staccano l'obiettivo dal personaggio fermo nel foyer.
		if (Run.Frame==0 && Run.Index==1)
		{
			SetFirstPerson(false);
			PC->SetControlRotation(FRotator(-10,0,0));
		}
		if (Run.Frame==0 && Run.Index>=2)
		{
			if (Run.Index==2)
			{
				SetFirstPerson(true);
				PC->SetControlRotation(FRotator::ZeroRotator);
				Lens->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
				Lens->bUsePawnControlRotation=false;
			}
			if (Run.Index-2 == Run.Views.Num())
			{
				SetFirstPerson(true);
				if (Run.bLounge) { FinishCheck(true,TEXT("fotografie della sala ristoro")); return; }
				if (Run.bEntry) { Change(156); return; }
				if (!Run.DoorsAt(*Audio,*Player.Get(),0)) { FinishCheck(false,TEXT("chiusura ante")); return; }
				for (const auto& Shade : Room.Windows) { Shade->ToggleShade(); }
				Change(154);
				return;
			}
			const auto& View = Run.Views[Run.Index-2];
			Lens->SetWorldLocationAndRotation(View.At,View.Look);
		}
		if (Run.Frame<47) { ++Run.Frame; return; }
		if (Run.Index==0) { Save(TEXT("partenza")); }
		else if (Run.Index==1)
		{
			if (FVector::Distance(Lens->GetComponentLocation(),Player->GetActorLocation())<70.)
			{ FinishCheck(false,TEXT("camera in terza persona all'ingresso")); return; }
			Save(TEXT("terza-persona"));
		}
		else
		{
			const auto& View = Run.Views[Run.Index-2];
			if (View.bMeasure && !SampleView(*View.Name)) { return; }
			Save(View.Name);
		}
		Run.Frame=0;
		++Run.Index;
		return;
	}
	if (Phase == 154 || Phase == 155)
	{
		if (CheckSeconds < 1.65f) { return; }
		if (!Run.DoorsAt(*Audio,*Player.Get(),Phase-153))
		{ FinishCheck(false,TEXT("anta, chiave, bussata o voce")); return; }
		for (const auto& Shade : Room.Windows)
		{
			if (!Shade.IsValid() || Shade->GetDrop() != (Phase==154 ? 1.f : 0.f))
			{ FinishCheck(false,TEXT("corsa delle otto tende")); return; }
			if (Phase==154) { Shade->ToggleShade(); }
		}
		Change(Phase+1);
		return;
	}
	auto* Movement = Player->GetCharacterMovement();
	const FVector Here = Player->GetActorLocation();
	if (Phase == 159)
	{
		const FVector P = Here-CinemaOrigin;
		auto Next = [&](){ ++CinemaFrame; CheckSeconds=0.f; };
		auto Input = [&](FKey Button,bool Down)
		{
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
		};
		auto Tap = [&](FKey Button){ Input(Button,true); Input(Button,false); };
		auto At = [&](double X, double Y, double Yaw, double Pitch)
		{
			FVector Delta(X-P.X,Y-P.Y,0.);
			const double Distance = Delta.Size();
			PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),FRotator(Pitch,Yaw,0),GetWorld()->GetDeltaSeconds(),5.f));
			if (Distance < 5.) { Movement->StopMovementImmediately(); Next(); return; }
			Movement->MaxWalkSpeed = float(FMath::Clamp(Distance*7.,55.,290.));
			Player->AddMovementInput(Delta/Distance);
		};
		if (CheckSeconds>18.f || P.Z < -780 || Audio->SpaceAt(Here)!=TEXT("cinema") ||
			Audio->SpaceAt(Lens->GetComponentLocation())!=TEXT("cinema"))
		{
			UE_LOG(LogVoxShow,Display,TEXT("raccordo: fermo %d a %s, occhio %s"),CinemaFrame,*P.ToString(),*Lens->GetComponentLocation().ToString());
			FinishCheck(false,TEXT("cammino e riverbero della platea")); return;
		}
		switch (CinemaFrame)
		{
		case 0: At(5150,-941,-90,-10); break;
		case 1: At(4450,-941,180,-11); break;
		case 2:
			PC->SetControlRotation(FRotator(-25,106,0));
			if (CheckSeconds>.45f && FilmPlayer && FilmPlayer->IsPlaying())
			{ Tap(EKeys::F); Next(); }
			break;
		case 3:
			if (CheckSeconds<.65f) { break; }
			if (!bCinemaSeat || FMath::Abs(Lens->GetComponentLocation().Y-CinemaOrigin.Y)<750.)
			{ FinishCheck(false,TEXT("poltrona laterale")); return; }
			UE_LOG(LogVoxShow,Display,TEXT("raccordo: posto laterale %s"),*Lens->GetComponentLocation().ToString());
			Save(TEXT("laterale"));
			SampledFilmTime=FilmPlayer->GetTime().GetTotalSeconds();
			Tap(EKeys::G); Next(); break;
		case 4:
			if (bWatching && FocusTime==1.f && CheckSeconds>1.6f)
			{
				if (!FilmPlayer->IsPlaying() || FMath::Abs(FilmPlayer->GetTime().GetTotalSeconds()-SampledFilmTime)<.1)
				{ FinishCheck(false,TEXT("continuità del film")); return; }
				PendingPhoto = Run.Folder / TEXT("film-laterale.png");
				FScreenshotRequest::RequestScreenshot(PendingPhoto,true,false);
				Tap(EKeys::G); Next();
			}
			break;
		case 5:
			if (!bWatching && FocusTime==0.f && CheckSeconds>1.6f)
			{
				if (!PC->GetControlRotation().Equals(BeforeFilm,.05) || PC->IsMoveInputIgnored())
				{ FinishCheck(false,TEXT("ritorno alla poltrona")); return; }
				Save(TEXT("dopo-film")); Tap(EKeys::F); Next();
			}
			break;
		case 6:
			if (bSeated) { break; }
			At(2730,-941,180,-10); break;
		case 7: At(2730,0,96,0); break;
		case 8:
			PC->SetControlRotation(FRotator(9,0,0));
			if (CheckSeconds>.6f)
			{
				UE_LOG(LogVoxShow,Display,TEXT("raccordo: ribalta %s"),*Here.ToString());
				if (P.Z > -700.) { FinishCheck(false,TEXT("quota della ribalta")); return; }
				Save(TEXT("ribalta")); Next();
			}
			break;
		case 9: At(5150,0,0,11); break;
		case 10: At(5150,-296,-90,0); break;
		case 11:
			UE_LOG(LogVoxShow,Display,TEXT("raccordo: ritorno alla scala %s"),*Here.ToString());
			PC->SetControlRotation(FRotator(0,0,0));
			Movement->MaxWalkSpeed=350.f;
			Input(EKeys::W,true);
			Change(153); break;
		}
		return;
	}
	if (Phase == 156)
	{
		if (CheckSeconds < .7f) { return; }
		Run.MakeRoute();
		if (Run.bReel) { PC->SetControlRotation(FRotator(7,180,0)); }
		Change(157);
		return;
	}
	if (Phase == 158)
	{
		if (CheckSeconds < .25f) { return; }
		Change(157);
		return;
	}

	// La direzione di marcia e la mira restano indipendenti, come su tastiera
	// e mouse. Non si sposta mai la capsula assegnandole la meta direttamente.
	if (Run.bReel && (Run.Index<Run.Route.Num() || CheckSeconds<1.f))
	{
		Save(FString::Printf(TEXT("atrio-%04d"),Run.Frame++));
		if (Run.Frame<=28) { return; }
	}
	if (Run.bFilm && (Run.Index<Run.Route.Num() || CheckSeconds<1.f))
	{
		Save(FString::Printf(TEXT("%s-%04d"),Run.Suffix(),Run.Frame++));
		if (Run.Frame<=18) { return; }
	}
	if (Run.Index == Run.Route.Num())
	{
		if (Run.bEntry)
		{
			if (CheckSeconds<1.f) { return; }
			if (Run.bReel) { UE_LOG(LogVoxShow,Display,TEXT("ingresso: %d fotogrammi"),Run.Frame); }
			FinishCheck(Room.EntranceTravel==0.f,TEXT("portone, ingresso e bivio nei due sensi"));
			return;
		}
		if (Run.bFilm) { PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Run.Route.Last().Look,GetWorld()->GetDeltaSeconds(),3.2f)); }
		if (CheckSeconds < 1.f) { return; }
		if (Run.bFilm) { UE_LOG(LogVoxShow,Display,TEXT("ali: %s %d fotogrammi"),Run.Suffix(),Run.Frame); }
		else { UE_LOG(LogVoxShow,Display,TEXT("ali: %s percorso completo e ritorno al foyer"),Run.Suffix()); }
		if (Run.Side == 1)
		{
			FinishCheck(true,Run.bFilm ? TEXT("camminate nelle due ali") : TEXT("otto studi, ristoro, cabina, scala, platea e ritorno al foyer"));
			return;
		}
		++Run.Side;
		if (Run.bFilm)
		{
			// Due riprese distinte. Ciascuna comincia all'ingresso.
			ReturnToStart();
		}
		else { SetFirstPerson(true); PC->SetControlRotation(FRotator::ZeroRotator); }
		Change(156);
		return;
	}
	if (Run.Index==Run.ReturnIndex && bFirstPerson) { SetFirstPerson(false); }
	if (!bFirstPerson && CheckSeconds>.12f)
	{
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxWingCamera),false,Player.Get());
		if (GetWorld()->OverlapBlockingTestByChannel(Lens->GetComponentLocation(),FQuat::Identity,
			ECC_Camera,FCollisionShape::MakeSphere(5.f),Query))
		{
			UE_LOG(LogVoxShow,Display,TEXT("ali: camera a %s"),*Lens->GetComponentLocation().ToString());
			FinishCheck(false,TEXT("camera dentro un ostacolo"));
			return;
		}
	}
	const auto& Step = Run.Route[Run.Index];
	if (Step.Space.IsNone())
	{
		PC->SetControlRotation(FRotator(-26,-90,0));
		++Run.Index;
		Change(149);
		return;
	}
	FVector Delta = Step.Goal-Here;
	Delta.Z = 0;
	const double Distance = Delta.Size();
	const float Dt = GetWorld()->GetDeltaSeconds();
	const bool bTurn = !Run.Side && !Run.bFilm && Run.Index==0 && CheckSeconds>=(Run.bReel ? 3.f : 1.65f);
	auto Look = bTurn ? FRotator::ZeroRotator : Step.Look;
	if (Run.bReel && !bTurn && Run.Index==0)
	{
		Look.Pitch = 7.*FMath::SmoothStep(110.,330.,Distance);
	}
	PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(),Look,Dt,Run.bReel ? 2.85f : Run.bFilm ? 3.2f : 7.f));
	if (CheckSeconds > 8.f || Here.Z<75. || Here.Z>114.)
	{
		UE_LOG(LogVoxShow,Display,TEXT("ali: %s tratto %d, da %s verso %s"),Run.Suffix(),Run.Index,*Here.ToString(),*Step.Goal.ToString());
		FinishCheck(false,TEXT("cammino nelle ali"));
		return;
	}
	const bool bCruise = Run.bFilm && Run.Index+1<Run.Route.Num();
	if (Distance > (bCruise ? 21. : 5.))
	{
		const double Limit = Run.bReel ? 178. : Run.bFilm ? 245. : 350.;
		Movement->MaxWalkSpeed = float(bCruise ? Limit : FMath::Clamp(Distance*7.,55.,Limit));
		Player->AddMovementInput(Delta/Distance);
		return;
	}
	if (!bCruise) { Movement->StopMovementImmediately(); }
	if (!Run.Side && !Run.bFilm && Run.Index==0)
	{
		if (Room.EntranceTravel!=1.f) { FinishCheck(false,TEXT("apertura del portone")); return; }
		if (CheckSeconds< (Run.bReel ? 5.3f : 2.7f)) { return; }
		if (!Run.bReel) { Save(TEXT("atrio")); }
		UE_LOG(LogVoxShow,Display,TEXT("ingresso: due ante aperte, atrio %s"),*Here.ToString());
	}
	if (!Run.Side && !Run.bFilm && Run.Index==2)
	{
		if (Room.EntranceTravel>0.f && CheckSeconds<2.f) { return; }
		if (Room.EntranceTravel!=0.f) { FinishCheck(false,TEXT("richiusura del portone")); return; }
		UE_LOG(LogVoxShow,Display,TEXT("ingresso: rientro e richiusura %s"),*Here.ToString());
	}
	if (Audio->SpaceAt(Here) != Step.Space)
	{
		UE_LOG(LogVoxShow,Display,TEXT("ali: atteso %s a %s, trovato %s"),*Step.Space.ToString(),*Here.ToString(),*Audio->SpaceAt(Here).ToString());
		FinishCheck(false,TEXT("volume all'arrivo"));
		return;
	}
	if (!Run.bFilm && Step.bCheckLock)
	{
		auto* Door = Audio->FindDoor(Step.Space);
		if (!Door || Door->Use(Player.Get(),true,false)!=EVoxDoorResult::Locked ||
			Door->Use(Player.Get(),true,false)!=EVoxDoorResult::Unlocked ||
			Door->Use(Player.Get(),false,false)!=EVoxDoorResult::Opened)
		{ FinishCheck(false,TEXT("chiave interna")); return; }
		UE_LOG(LogVoxShow,Display,TEXT("ali: entrata %s a %s, chiave e riapertura"),*Step.Space.ToString(),*Here.ToString());
	}
	++Run.Index;
	CheckSeconds=0.f;
}
