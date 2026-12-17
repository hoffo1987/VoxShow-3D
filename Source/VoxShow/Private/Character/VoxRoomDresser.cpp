#include "VoxRoomDresser.h"
#include "VoxBoom.h"
#include "VoxLectern.h"
#include "World/VoxRoom.h"

bool DressVoxHouse(FVoxRoomDresser& Set, UWorld* World, UMaterialInterface* Tally)
{
	// Le origini arrivano dai volumi della mappa. Le coordinate dei singoli
	// allestimenti partono dal centro del pavimento, tranne il corridoio.
	const FVector Base = Set.Stage->GetActorLocation();
	TMap<FName,FBox> Places;
	for (TActorIterator<AVoxRoom> It(World); It; ++It)
	{
		Places.Add(It->RoomId,It->GetSpaceBounds());
	}
	const bool bWings = FParse::Param(FCommandLine::Get(),TEXT("VoxBivio"));
	for (const TCHAR* Name : {TEXT("foyer"),TEXT("ristoro"),TEXT("proiettore")})
	{
		if (!Places.Contains(Name)) { return false; }
	}
	if (bWings ? !DressVoxWings(Set,World,Places,Tally) : !Places.Contains(TEXT("corridoio"))) { return false; }
	auto Floor = [&](FName Id)
	{
		const auto& Space = Places.FindChecked(Id);
		return FVector(Space.GetCenter().X,Space.GetCenter().Y,Space.Min.Z)-Base;
	};
	const FColor Cream(255,221,158);
	const FLinearColor Amber(1.f,.55f,.26f);
	const FLinearColor Blue(.29f,.56f,1.f);
	auto* Dark = Set.Finish({.016f,.026f,.034f});
	auto* Edge = Set.Grain(Set.Satin,{.546f,.284f,.105f},2,2);
	Edge->SetScalarParameterValue(TEXT("Metallic"),.68f);
	auto* Glow = Set.Finish({1.f,.586f,.261f},1.7f);
	auto* Grain = Set.Grain(Set.Timber,{.265f,.102f,.043f},1.1f,1.08f);
	auto* Oak = Set.Grain(Set.Timber,{.124f,.045f,.021f},1.24f,1.18f);
	auto* Felt = Set.Grain(Set.Wool,{.027f,.078f,.087f},1,1);
	auto* Wine = Set.Grain(Set.Wool,{.327f,.043f,.044f},1,1);
	auto* Lamp = Set.Finish({1.f,.654f,.327f},2.f);
	auto* Standby = Set.Finish({.014f,.006f,.006f});
	auto* Black = Set.Finish({.004f,.007f,.009f},0,.92f);
	auto Slot = [](UStaticMeshComponent* Piece, FName Name, UMaterialInterface* Mat)
	{
		const int32 N = Piece->GetMaterialIndex(Name);
		if (N >= 0) { Piece->SetMaterial(N,Mat); }
	};
	auto Furniture = [&](FName Model, FVector At, double Yaw=0., bool bSolid=false, double Scale=1.)
	{
		auto* P = Set.Prop(Model, At, float(Yaw), bSolid, FVector(Scale));
		Slot(P,TEXT("MI_Legno"),Grain);
		Slot(P,TEXT("MI_Noce"),Oak);
		Slot(P,TEXT("MI_Ottone"),Edge);
		Slot(P,TEXT("MI_Opale"),Lamp);
		Slot(P,TEXT("MI_Parete"),Felt);
		if (Model==TEXT("SM_Stampe")) { Slot(P,TEXT("MI_Schermo"),Set.Print); }
		if (Model==TEXT("SM_Schermo")) { Slot(P,TEXT("MI_Schermo"),Set.Film); }
		if (Model==TEXT("SM_Computer")) { Slot(P,TEXT("MI_Schermo"),Set.ScreenUI); }
		return P;
	};
	auto Text = [&](const TCHAR* Caption,FVector At,float Yaw,float Size,float Width)
	{
		Set.Label(Caption,At,Yaw,Size,Width)->SetTextRenderColor(Cream);
	};
	auto Ring = [&](FVector At,double Radius)
	{
		const double Length = 320.-At.Z;
		Set.Prop(TEXT("Cylinder"),At+FVector(0,0,Length*.5),0,false,{.073,.073,Length*.01},Edge);
		Set.Prop(TEXT("Cylinder"),At,0,false,{Radius/50.,Radius/50.,.052},Oak);
		Set.Prop(TEXT("Cylinder"),At-FVector(0,0,2.8),0,false,{Radius/51.,Radius/51.,.017},Edge);
		Set.Prop(TEXT("Cylinder"),At-FVector(0,0,3.8),0,false,{Radius/55.,Radius/55.,.013},Glow);
		Set.Light(At-FVector(0,0,15),Amber,68,263);
	};
	// Corridoio. Soglie e finestre libere, luce concentrata sui numeri e sulle stampe.
	const FVector Hall = bWings ? Floor(TEXT("foyer")) :
		Floor(TEXT("corridoio")) - FVector(Places.FindChecked(TEXT("corridoio")).GetExtent().X,0,0);
	// Le luci puntiformi di servizio delle stanze proiettano sei ombre ciascuna.
	// Dal corridoio si vedono solo attraverso le porte e le finestre vicine.
	for (TActorIterator<APointLight> It(World); It; ++It)
	{
		if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
		const FVector P = It->GetActorLocation();
		if ((!bWings && Places.FindChecked(TEXT("corridoio")).IsInside(P)) || Places.FindChecked(TEXT("foyer")).IsInside(P)) { continue; }
		if (bWings && Places.FindChecked(TEXT("ristoro")).IsInside(P))
		{
			// Le vele del ristoro hanno luci proprie. Riduciamo il punto di servizio della pianta.
			It->PointLightComponent->SetIntensity(454.f);
			It->PointLightComponent->SetSpecularScale(.018f);
		}
		It->PointLightComponent->SetMaxDrawDistance(1740.f);
		It->PointLightComponent->SetMaxDistanceFadeRange(480.f);
	}
	for (int32 I=0; !bWings && I<8; ++I)
	{
		const double X = 300.+600.*I;
		Ring(Hall+FVector(X,0,315),35);
		for (double Side : {-1.,1.})
		{
			Set.Block(Hall+FVector(X,Side*132,315), {112,58,8},Oak);
			for (int32 J=-3;J<=3;++J)
			{
				Set.Block(Hall+FVector(X+J*14.,Side*132,308),{7,55,7},Grain);
			}
		}
	}
	const FLinearColor Palette[] = {{.92f,.38f,.16f},{.16f,.74f,.79f},{.82f,.42f,.57f},{.51f,.53f,1.f},
		{1.f,.49f,.12f},{.42f,.81f,.46f},{.98f,.35f,.26f},{.36f,.61f,.93f}};
	for (int32 N=1;N<=8;++N)
	{
		const FName Id(*FString::Printf(TEXT("stanza_%d"),N));
		if (!Places.Contains(Id)) { return false; }
		const FVector Center = Floor(Id);
		const double Sign = Center.Y > Hall.Y ? 1. : -1.;
		const double Facing = Sign > 0. ? 180. : 0.;
		const auto Tone = Palette[N-1];
		auto* Mark = Set.Finish(Tone,1.28f);
		const double AxisY = bWings ? Floor(Sign < 0 ? TEXT("corridoio_sx") : TEXT("corridoio_dx")).Y : Hall.Y;
		const FVector Door(Center.X,AxisY+Sign*178,Hall.Z);
		if (!bWings)
		{
			Set.Block(Door+FVector(-115,0,159),{67,4,91},Oak);
			Set.Block(Door+FVector(-115,-Sign*2.35,159),{59,1.25,83},Dark);
			Set.Block(Door+FVector(-115,-Sign*3.1,198),{58,1,1.9},Mark);
		}
		const double PlaqueDepth = bWings ? 6.46 : 3.7;
		Text(*FString::Printf(TEXT("%02d"),N),Door+FVector(-115,-Sign*PlaqueDepth,167),-90*Sign,bWings ? 54 : 45,49);
		Text(TEXT("STUDIO"),Door+FVector(bWings ? -109 : -115,-Sign*PlaqueDepth,bWings ? 121 : 132),-90*Sign,9,47);
		Set.Light(Door+FVector(-115,-Sign*65,191),bWings ? Amber : Tone,47,172);
		if (!bWings) { Slot(Furniture(TEXT("SM_OnAir"),Door+FVector(-115,-Sign*2,213),Facing),TEXT("MI_InOnda"),N==1 ? Tally : Standby); }
		if (N==1) { continue; }
		Set.StudioBounds = Places.FindChecked(Id);
		const bool bEven = N%2==0;
		const double Side = bEven ? 1. : -1.;
		// Il tavolo occupa una nicchia sul fondo. Il lettore guarda trasversalmente,
		// lasciando libera la fascia che collega la porta al centro della stanza.
		const FVector Back(0,Sign*296,0);
		const FVector Desk = Center+FVector(-Side*221,Sign*252,0);
		Furniture(TEXT("SM_Scrivania"),Desk,Facing,true);
		Furniture(TEXT("SM_Computer"),Desk+FVector(0,12*Sign,75),Facing);
		Furniture(TEXT("SM_Sedia"),Desk+FVector(0,-Sign*81,.2),Facing+167,true);
		Furniture(TEXT("SM_Stampe"),Center+Back+FVector(-Side*221,0,192),Facing);
		Furniture(TEXT("SM_Archivio"),Center+FVector(Side*242,Sign*273,.2),Facing,true);
		if (N==3 || N==6)
		{
			for (double Offset : {-59.,59.})
			{
				Furniture(TEXT("SM_Diffrazione"),Center+Back+FVector(Offset,0,95),Facing);
			}
		}
		else
		{
			for (double Offset : {-1.,0.,1.})
			{
				const FVector At = Center+Back+FVector(Offset*65,-Sign*2,N>=5 ? 63. : 104.);
				auto* Panel = Furniture(TEXT("SM_Pannello"),At,Facing);
				if (N>=5) { Panel->SetRelativeScale3D(FVector(1,1,1.77)); }
				if (Offset==0 && N%2==0) { Slot(Panel,TEXT("MI_Parete"),Wine); }
			}
		}
		if (N==2 || N==5 || N==7)
		{
			Furniture(TEXT("SM_Pianta"),Center+FVector(-Side*94,Sign*216,.1),N*37,true,.91);
		}
		if (N==3 || N==4 || N==8)
		{
			const FVector Corner = Center+FVector(Side*356.4,Sign*181.,.2);
			Furniture(TEXT("SM_Lettura"),Corner,-Side*90,true);
			Set.Light(Corner+FVector(0,0,143),Amber,164,293);
		}
		const FVector Wall = Center + FVector(Side*429,0,54);
		Furniture(TEXT("SM_Schermo"),Wall,Side*90,false,1.43);
		Slot(Furniture(TEXT("SM_OnAir"),Wall+FVector(0,0,208),Side*90,false,1.36),TEXT("MI_InOnda"),Standby);
		for (double End : {-1.,1.})
		{
			Furniture(TEXT("SM_Listelli"),Center+FVector(434*Side,End*234,18),Side*90);
			Furniture(TEXT("SM_Diffrazione"),Center+FVector(-428*Side,End*115,124),-Side*90);
		}
		Furniture(TEXT("SM_Poltrona"),Center+FVector(-Side*349,0,0),-Side*90,true);
		Furniture(TEXT("SM_Tavolino"),Center+FVector(-Side*250,0,0),12*Side,true);
		Furniture(TEXT("SM_Libro"),Center+FVector(-Side*250,0,42.15),-12);
		const FVector Work = Center + FVector(94*Side,0,.7);
		auto* Rug = Furniture(TEXT("SM_Tappeto"),Center+FVector(42*Side,0,.1),N*90.,false,.89);
		Slot(Rug,TEXT("MI_Petrolio"),Set.Grain(Set.Wool,Tone*.109f,1,1));
		Slot(Rug,TEXT("MI_Parete"),N<=4 ? Wine : Felt);
		const double Yaw = Side*90.;
		const FVector Stand = Work+FVector(0,Side*81,0);
		const FVector Top = Stand+FVector(-2.5*Side,-51*Side,67.7);
		Furniture(TEXT("SM_Asta"),Stand,bEven ? 0. : 180.,true);
		auto* Mic = Furniture(TEXT("SM_Microfono"),Top,Yaw);
		if (!AddVoxPopScreen(Mic)) { return false; }
		FVoxBoom Support;
		Support.Assemble(*Furniture(TEXT("SM_Morsetto"),Top,Yaw),*Furniture(TEXT("SM_Bilanciere"),Top,Yaw),
			*Furniture(TEXT("SM_Avambraccio"),Top,Yaw),*Mic,*Dark);
		const FVector Foot = Work+FVector(24.5*Side,-45.*Side,.1);
		Furniture(TEXT("SM_BaseLeggio"),Foot,Yaw,true);
		FVoxLectern Script;
		if (!Script.Assemble(*Furniture(TEXT("SM_SteloLeggio"),Foot,Yaw,true),
			*Furniture(TEXT("SM_Leggio"),Foot,Yaw,true),*Furniture(TEXT("SM_Fogli"),Foot,Yaw))) { return false; }
		auto Line = [&](double X, double Y, const TCHAR* Words,float Size)
		{
			auto* Front = Set.Label(Words,Foot,0,Size,17.8f);
			auto* BackPage = Set.Label(Words,Foot,0,Size,17.8f);
			Front->SetTextRenderColor(FColor(5,4,3));
			Script.AddLine(X,Y,*Front,*BackPage);
		};
		Line(-11,6,*FString::Printf(TEXT("VOXSHOW    /    %02d"),N),1.15f);
		Line(-11,2.1,TEXT("Il traghetto"),2.35f);
		Line(-11,-1.4,TEXT("EST.  PORTO    -    SERA"),1.15f);
		Line(-11,-6.3,TEXT("Un fischio nella nebbia."),1.24f);
		Line(-11,-8.5,TEXT("La luce si allontana."),1.24f);
		Line(11,6,TEXT("SCENA    01"),1.15f);
		Line(11,2.5,TEXT("MARTA"),1.24f);
		Line(11,.3,TEXT("Ci sei ancora?"),1.9f);
		Line(11,-4,TEXT("LEO"),1.24f);
		Line(11,-6.2,TEXT("Guarda il molo."),1.71f);
		Line(11,-8.5,TEXT("Sono qui."),1.71f);
		Furniture(TEXT("SM_Nuvola"),Center+FVector(0,0,316));
		Set.Block(Center+Back+FVector(0,-2*Sign,283),{865,7,9},Oak);
		Set.Block(Center+Back+FVector(0,-6*Sign,281),{858,2,2},Mark);
		Set.Softbox(Center+FVector(0,Sign*75,245),Center+Back+FVector(0,0,144),Tone,219,225,224,68);
		Set.Light(Desk+FVector(0,-Sign*29,160),Amber,85,236);
		Set.Softbox(Center+FVector(Side*212,0,190),Center+FVector(Side*110,0,138),
			{1.f,.66f,.49f},202,228,206,132);
		Set.Light(Center+FVector(Side*322,0,264),Tone,84,266);
		Set.Softbox(Center+FVector(0,-Sign*92,220),Center+FVector(Side*116,0,143),
			Amber,132,208,116,76);
		Set.StudioBounds.Init();
	}

	// Il foyer si legge dal centro del corridoio attraverso l'intero varco da 4 m.
	auto* Teal = Set.Finish({.032f,.181f,.168f});
	if (!bWings)
	{
		const FVector Lobby = Floor(TEXT("foyer"));
		auto* SignLight = Set.Finish({.144f,.84f,.72f},1.7f);
		Set.Block(Lobby+FVector(0,346,155),{580,8,288},Oak);
		Set.Block(Lobby+FVector(0,338,168),{480,12,168},Teal);
		for (double EdgeZ : {89.,247.})
		{
			Set.Block(Lobby+FVector(0,331,EdgeZ),{475,2,2},Edge);
		}
		Text(TEXT("V O X S H O W"),Lobby+FVector(0,330,203),-90,56,399);
		Text(TEXT("S T U D I   D I   D O P P I A G G I O"),Lobby+FVector(0,330,154),-90,13,363);
		for (int32 I=-16;I<=16;++I)
		{
			const double Length = 6.+25.*FMath::Square(FMath::Sin(I*.61))*FMath::Exp(-.006*I*I);
			Set.Block(Lobby+FVector(I*8.,330,111),{4,1.7,Length},SignLight);
		}
		// Bancone con il computer dell'accoglienza e frontale a doghe.
		Set.Block(Lobby+FVector(0,141,49),{279,68,98},Oak,true);
		for (int32 I=-19; I<=19; ++I)
		{
			Set.Block(Lobby+FVector(7.*I,105,47),{4.6,6,79},Grain);
		}
		Set.Block(Lobby+FVector(0,141,100),{296,78,6},Grain,true);
		Set.Block(Lobby+FVector(0,101,93),{277,1.6,2},Glow);
		Furniture(TEXT("SM_Computer"),Lobby+FVector(-103,143,103),-12);
		Furniture(TEXT("SM_Libro"),Lobby+FVector(73,132,103),14);
		Furniture(TEXT("SM_Occhiali"),Lobby+FVector(72,134,106),27);
		Furniture(TEXT("SM_Tappeto"),Lobby+FVector(0,-100,.1),0,false,.89);
		Set.Softbox(Lobby+FVector(0,142,276),Lobby+FVector(0,338,174),Amber,324,462,290,78);
		for (double Side : {-1.,1.})
		{
			Furniture(TEXT("SM_Archivio"),Lobby+FVector(Side*349,308,0),180,true);
			Furniture(TEXT("SM_Pianta"),Lobby+FVector(Side*208,176,.3),-Side*21,true,.91);
			Furniture(TEXT("SM_Stampe"),Lobby+FVector(Side*435,-44,178),Side*90);
			Furniture(TEXT("SM_Tavolino"),Lobby+FVector(Side*292,-43,.1),90,true);
			Furniture(TEXT("SM_Rivista"),Lobby+FVector(Side*292,-48,42.22),-76*Side);
			for (double End : {-1.,1.})
			{
				Slot(Furniture(TEXT("SM_Poltrona"),Lobby+FVector(Side*369,-43+End*86,0),Side*(90+End*19),true),
					TEXT("MI_Petrolio"),End > 0. ? Wine : Felt);
			}
			Furniture(TEXT("SM_Lettura"),Lobby+FVector(Side*356.4,-237,.3),-Side*90,true);
			Set.Light(Lobby+FVector(Side*356.4,-237,137),Amber,124,319);
			Ring(Lobby+FVector(149*Side,84,310),54);
		}
	}
	if (bWings)
	{
		if (!DressVoxLounge(Set,Floor(TEXT("ristoro")),Tally)) { return false; }
	}
	else
	{
		// Una sala ristoro più luminosa, con isole basse e poltrone contrapposte.
		const FVector Rest = Floor(TEXT("ristoro"));
		Furniture(TEXT("SM_Schermo"),Rest+FVector(-444,0,91),-90,false,1.19);
		for (double Side : {-1.,1.})
		{
			const FVector Island = Rest + FVector(-73,239*Side,0);
			Set.Softbox(Rest+FVector(194,126*Side,187),Island+FVector(88,0,61),Amber,164,361,144,82);
			Furniture(TEXT("SM_Tappeto"),Island+FVector(0,0,.1),0,false,.96);
			Furniture(TEXT("SM_Tavolino"),Island+FVector(0,0,.91),5*Side,true);
			Furniture(TEXT("SM_Libro"),Island+FVector(0,8,43.04),-8);
			for (double End : {-1.,1.})
			{
				if (End > 0.)
				{
					Furniture(TEXT("SM_Divano"),Island+FVector(124,0,1),90,true);
					for (double Place : {-36.,36.})
					{
						Furniture(TEXT("SM_Seduta"),Island+FVector(113.5,Place,27),90,true);
					}
				}
				else { Furniture(TEXT("SM_Poltrona"),Island+FVector(-119,18*Side,1),-90,true); }
				Furniture(TEXT("SM_Piattino"),Island+FVector(30*End, -8,43.05));
				Furniture(TEXT("SM_Tazza"),Island+FVector(30*End,-8,44.82),End*78);
			}
			Ring(Island+FVector(0,0,292),64);
			Furniture(TEXT("SM_Archivio"),Rest+FVector(-411,271*Side,0),-90,true);
			Furniture(TEXT("SM_Lettura"),Rest+FVector(-216,416.4*Side,.3),Side>0 ? 0 : 180,true);
			Set.Light(Rest+FVector(-216,416.4*Side,141),Amber,182,368);
			Set.Block(Rest+FVector(269,459*Side,48),{265,72,96},Oak,true);
			Set.Block(Rest+FVector(269,457*Side,98),{287,78,6},Grain,true);
			Furniture(TEXT("SM_Stampe"),Rest+FVector(244,495*Side,199),Side>0 ? 180 : 0);
			for (int32 I=0;I<3;++I)
			{
				Furniture(TEXT("SM_Tazza"),Rest+FVector(202.+I*32.,447*Side,101.1),I*48);
			}
			// Distributore sul piano. Il comando e le tazze sono scenografici.
			const FVector Bar = Rest+FVector(339,458*Side,101);
			Set.Block(Bar+FVector(0,0,28),{59,40,56},Dark,true);
			Set.Block(Bar+FVector(0,-Side*21,44),{61,7,23},Teal);
			Set.Block(Bar+FVector(0,-Side*26,33),{38,9,3},Edge);
			Set.Block(Bar+FVector(0,-Side*25,1),{57,15,2},Edge);
			Text(TEXT("CAFFÈ"),Bar+FVector(0,-Side*25,45),-90*Side,7,39);
			for (double X : {-12.,12.})
			{
				Set.Prop(TEXT("Cylinder"),Bar+FVector(X,-Side*26,28),0,false,{.039,.039,.079},Edge);
				Furniture(TEXT("SM_Tazza"),Bar+FVector(X,-Side*26,2),90);
			}
			Set.Softbox(Rest+FVector(270,330*Side,277),Rest+FVector(270,428*Side,112),Amber,212,340,220,72);
		}
	}

	// Sotto la cabina. Sostituiamo soltanto nella demo il cubo del pavimento
	// con tre porzioni dello stesso materiale e il vano delle scale.
	const FBox& Studio = Places.FindChecked(TEXT("proiettore"));
	const FVector Booth = Floor(TEXT("proiettore"));
	if (!Studio.GetSize().Equals(FVector(600,700,320),.1)) { return false; }
	AStaticMeshActor* Slab = nullptr;
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		if (It->ActorHasTag(TEXT("VoxGenerato")) && It->GetActorLocation().Equals(Base+Booth-FVector(0,0,5),.1)
			&& It->GetStaticMeshComponent()->Bounds.BoxExtent.Equals(FVector(300,350,5),1.))
		{
			Slab = *It;
			break;
		}
	}
	if (!Slab) { UE_LOG(LogVoxShow,Error,TEXT("casa: pavimento della cabina non trovato")); return false; }
	auto* FloorMat = Slab->GetStaticMeshComponent()->GetMaterial(0);
	Slab->SetActorHiddenInGame(true);
	Slab->SetActorEnableCollision(false);
	Set.Block(Booth+FVector(-72,0,-5),{456,700,10},FloorMat,true)->CanCharacterStepUpOn = ECB_Yes;
	for (double End : {-295.,295.})
	{
		Set.Block(Booth+FVector(228,End,-5),{144,110,10},FloorMat,true)->CanCharacterStepUpOn = ECB_Yes;
	}
	Furniture(TEXT("SM_Proiettore"),Booth+FVector(-11,0,0),90,true);
	Furniture(TEXT("SM_Rullo"),Booth+FVector(-11,27.5,119),0);
	Set.Softbox(Booth+FVector(-160,119,212),Booth+FVector(-11,0,109),Amber,235,345,93,105);
	Furniture(TEXT("SM_Pianta"),Booth+FVector(-29,270,.1),145,true,.89);
	Furniture(TEXT("SM_Archivio"),Booth+FVector(-128,-324,0),0,true);
	Furniture(TEXT("SM_Tavolino"),Booth+FVector(-129,245,.1),0,true);
	Furniture(TEXT("SM_Libro"),Booth+FVector(-125,245,42.22),-15);
	Furniture(TEXT("SM_Stampe"),Booth+FVector(-121,345,173),180);
	Set.Block(Booth+FVector(148,0,48),{16,480,96},Oak,true);
	Set.Block(Booth+FVector(148,0,98),{19,480,5},Grain,true);
	Set.Block(Booth+FVector(148,0,94),{17,476,2},Glow);
	Set.Block(Booth+FVector(219,-245,53),{162,10,106},Oak,true);
	Set.Block(Booth+FVector(295,188,171),{8,210,66},Dark);
	Text(TEXT("CINEMA"),Booth+FVector(290,188,174),180,29,170);
	Set.Light(Booth+FVector(169,227,144),Amber,144,326);
	Furniture(TEXT("SM_Stampe"),Booth+FVector(295,-82,151),90);

	const FVector Pit = Booth-FVector(0,0,360);
	auto* Carpet = Set.Grain(Set.Wool,{.068f,.027f,.035f},21,24);
	Set.Block(Pit-FVector(0,0,5),{600,700,10},Carpet,true)->CanCharacterStepUpOn = ECB_Yes;
	for (double Side : {-1.,1.})
	{
		Set.Block(Pit+FVector(305*Side,0,180),{10,720,360},Dark,true);
		Set.Block(Pit+FVector(0,355*Side,180),{600,10,360},Dark,true);
		for (int32 I=0;I<5;++I)
		{
			const double X = -251.+I*88.;
			Set.Prop(TEXT("SM_Pannello"),Pit+FVector(X,Side*345,52),Side>0 ? 180 : 0,false,{1.27,1.,2.36});
			Set.Block(Pit+FVector(X,Side*344,25),{75,7,3},Edge);
		}
		Set.Block(Pit+FVector(-75,347*Side,16),{430,6,2},Glow);
		Set.Light(Pit+FVector(-67,298*Side,39),Amber,39,234);
	}
	Set.Block(Pit+FVector(148,56,175),{16,588,350},Dark,true);
	for (int32 I=0; I<20; ++I)
	{
		const double Y = 228.-24.*I;
		const double Z = -18.*(I+1);
		auto* Step = Set.Block(Booth+FVector(228,Y,Z-9.),{144,24,18},Oak,true);
		Step->CanCharacterStepUpOn = ECB_Yes;
		Set.Block(Booth+FVector(228,Y-10.9,Z+.05),{142,1.7,.14},Edge);
		for (double Side : {-1.,1.})
		{
			Set.Block(Booth+FVector(228+Side*55,Y-10.9,Z+.14),{26,1.4,.08},Glow);
		}
		if (I%5==1)
		{
			Set.Light(Booth+FVector(180,Y,Z+64),Amber,72,194);
			Set.Block(Booth+FVector(158,Y,Z+62),{4,24,10},Edge);
			Set.Block(Booth+FVector(160.1,Y,Z+62),{.4,20,6},Glow);
		}
	}
	Set.Light(Pit+FVector(222,-289,165),Amber,168,315);
	Text(TEXT("PLATEA"),Pit+FVector(225,-349,154),90,22,123);
	// Parete opaca tra il palcoscenico e la rampa. Passaggio di 112 cm ai piedi.
	Set.Block(Pit+FVector(-279,0,180),{11,557,320},Black,true);
	auto* Screen = Furniture(TEXT("SM_Schermo"),Pit+FVector(-267,0,61),-90,false,1.8);
	Slot(Screen,TEXT("MI_Schermo"),Set.Film);
	for (int32 Row=0;Row<2;++Row)
	{
		for (int32 Chair=0;Chair<4;++Chair)
		{
			const FVector At = Pit+FVector(-88.+Row*134.,(Chair-1.5)*92.+Row*17,0.);
			auto* Seat = Furniture(TEXT("SM_Poltrona"),At,90,true);
			Slot(Seat,TEXT("MI_Petrolio"),Wine);
		}
	}
	Set.Softbox(Pit+FVector(-245,0,195),Pit+FVector(38,0,105),Blue,156,502,330,160);
	Set.Softbox(Pit+FVector(80,0,298),Pit+FVector(-100,0,73),Amber,105,446,240,98,true);
	// Il 021 di Claude cerca questo tag, con X orientato verso il pubblico
	// e la larghezza in metri nella scala X. Nessun lettore o flusso di rete qui.
	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	auto* Anchor = World->SpawnActor<AActor>(Base+Pit+FVector(-259,0,187),FRotator::ZeroRotator,Params);
	if (!Anchor) { return false; }
	auto* Root = NewObject<USceneComponent>(Anchor,NAME_None,RF_Transient);
	Anchor->SetRootComponent(Root);
	Root->RegisterComponent();
	Anchor->SetActorLocation(Base+Pit+FVector(-259,0,187));
	Anchor->SetActorScale3D(FVector(4.32,1,1));
	Anchor->Tags.Add(TEXT("VoxCinemaSchermo"));
	UE_LOG(LogVoxShow,Display,TEXT("casa: 7 studi aggiuntivi, foyer, ristoro, cabina, 20 gradini, 8 poltrone, schermo %.2f m"),Anchor->GetActorScale3D().X);
	return true;
}
