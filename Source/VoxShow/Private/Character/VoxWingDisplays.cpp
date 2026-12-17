#include "VoxRoomDresser.h"

namespace
{
constexpr const TCHAR* WingModels[] = {
	TEXT("SM_Convocazioni"), TEXT("SM_AngoloLettura"), TEXT("SM_Guardaroba"),
	TEXT("SM_Caffetteria"), TEXT("SM_Interfono"), TEXT("SM_Rumoristi"),
	TEXT("SM_Montaggio"), TEXT("SM_Programma"), TEXT("SM_VoltaRistoro"),
	TEXT("SM_VoltaCabina"), TEXT("SM_PareteRistoro"), TEXT("SM_PareteCabina"),
	TEXT("SM_ArcoRistoro"), TEXT("SM_ArcoCabina"), TEXT("SM_DogaCorsia"),
	TEXT("SM_QuintaMostre"), TEXT("SM_FregioGiorno"), TEXT("SM_FregioNotte"),
	TEXT("SM_Segnastudio"), TEXT("SM_TestataAli"), TEXT("SM_SogliaRistoro"), TEXT("SM_SogliaCabina"),
};

// Coordinate locali in centimetri, con la profondità misurata dal retro del mobile.
// La custodia trasparente è separata dai solidi opachi Nanite.
void DressStand(FVoxRoomDresser& Set, FVector Wall, int32 Number, UMaterialInterface* Dark)
{
	const double Side = Number<=4 ? -1. : 1.;
	auto At = [&](double X, double Depth, double Z) { return Wall+FVector(X*Side,Depth*Side,Z); };
	auto Body = [&](double W, double Depth, double Low, double High)
	{
		auto* Hull = Set.Block(At(0,Depth*.5,(Low+High)*.5),{W,Depth,High-Low},Dark,true);
		Hull->SetVisibility(false);
		Hull->SetCastShadow(false);
	};
	auto Pane = [&](double X, double Depth, double Z, double W, double H)
	{
		Set.Block(At(X,Depth,Z),{W,.42,H},Set.Glass)->SetCastShadow(false);
	};
	const FColor Cream(255,235,194), Ink(11,17,21), Gold(255,189,102);
	auto Caption = [&](const TCHAR* Words, double X, double Depth, double Z, double Size, double Width, FColor Color)
	{
		auto* Label = Set.Label(Words,At(X,Depth,Z),float(Side*90.),float(Size),float(Width));
		Label->SetTextRenderColor(Color);
		Label->SetCullDistance(Size<6.f ? 795.f : 1470.f);
	};
	switch (Number)
	{
	case 1:
		Body(266.22,22.8,78,222);
		Pane(0,14.4,149,241,121);
		Caption(TEXT("CONVOCAZIONI"),11,8.2,195,12,136,Cream);
		Caption(TEXT("IL TRAGHETTO   /   RIPRESE"),0,8.8,96.6,5.9,116,Cream);
		Caption(TEXT("09.30"),-81,7.77,154.2,8.2,33,Cream);
		Caption(TEXT("LIA"),-81,7.61,141,6.6,34,Ink);
		Caption(TEXT("Capitana"),-81,7.61,132.8,4.7,36,Ink);
		Caption(TEXT("11.00"),-27,7.77,152.2,8.2,33,Cream);
		Caption(TEXT("TEO"),-27,7.61,139,6.6,34,Ink);
		Caption(TEXT("Marinaio"),-27,7.61,130.8,4.7,36,Ink);
		Caption(TEXT("14.15"),27,7.77,158.2,8.2,33,Cream);
		Caption(TEXT("ANNA"),27,7.61,145,6.6,34,Ink);
		Caption(TEXT("Marta"),27,7.61,136.8,4.7,36,Ink);
		Caption(TEXT("16.30"),81,7.77,154.2,8.2,33,Cream);
		Caption(TEXT("LUCA"),81,7.61,141,6.6,34,Ink);
		Caption(TEXT("Il faro"),81,7.61,132.8,4.7,36,Ink);
		break;
	case 2:
		Body(254,71.25,0,229);
		Caption(TEXT("LETTURA"),0,11.56,184,14.4,102,Cream);
		Caption(TEXT("COPIONI"),-99,31.8,82.4,4.7,25,Cream);
		break;
	case 3:
		Body(268.22,56,0,234);
		Caption(TEXT("GUARDAROBA"),0,50.12,212,11,97,Cream);
		Caption(TEXT("02"),-84,46.36,208,2.4,6,Ink);
		Caption(TEXT("04"),83,46.36,208,2.4,6,Ink);
		break;
	case 4:
		Body(260.38,55.94,0,230);
		Caption(TEXT("CAFFETTERIA"),0,9.56,199,13.4,123,Cream);
		Caption(TEXT("OGGI"),73,12.29,168,9.1,51,Gold);
		Caption(TEXT("Caffè con panna"),73,12.29,151,5.9,59,Cream);
		Caption(TEXT("Torta di pere"),73,12.29,140,5.9,59,Cream);
		Caption(TEXT("Frollini al miele"),73,12.29,129,5.9,59,Cream);
		break;
	case 5:
		Body(146.18,33.15,66.57,218);
		Caption(TEXT("INTERFONO"),15,11.63,192,11,81,Cream);
		Caption(TEXT("Studi"),32,13.07,169,7.3,25,Ink);
		Caption(TEXT("Regia"),32,13.07,151,7.3,25,Ink);
		Caption(TEXT("Cabina"),32,13.07,133,7.3,25,Ink);
		Caption(TEXT("FUORI SERVIZIO"),18,12.96,111,6.45,56,Gold);
		break;
	case 6:
		Body(266,55.09,76,222);
		Pane(0,49.5,149,254.5,134.5);
		Caption(TEXT("IL MESTIERE DEI RUMORISTI"),0,5.91,193,12,177,Cream);
		Caption(TEXT("Passi sul ponte"),-81,48.32,106,5.96,56,Ink);
		Caption(TEXT("Sassi del molo"),0,48.32,106,5.96,56,Ink);
		Caption(TEXT("Porta di cabina"),81,48.32,106,5.96,56,Ink);
		break;
	case 7:
		Body(262,61.96,75.2,228.5);
		Pane(0,50.55,164.75,248.5,113.5);
		Caption(TEXT("MONTAGGIO"),0,7.53,203,13.4,116,Cream);
		Caption(TEXT("Giunte"),-71,60.9,92,5.5,44,Ink);
		Caption(TEXT("Il traghetto"),0,60.9,92,5.5,44,Ink);
		Caption(TEXT("Coda"),71,60.9,92,5.5,44,Ink);
		break;
	case 8:
		Body(232.48,17.78,62,236);
		Caption(TEXT("IL TRAGHETTO"),-44,10.26,205,15.2,106,Cream);
		Caption(TEXT("UN FILM DI VOCI"),-44,10.26,81,5.48,97,Gold);
		Caption(TEXT("STASERA"),66,10.33,202,9.3,46,Cream);
		Caption(TEXT("2"),46,16.03,175,12.76,8.34,Cream);
		Caption(TEXT("0"),58,16.03,175,12.76,8.34,Cream);
		Caption(TEXT("3"),74,16.03,175,12.76,8.34,Cream);
		Caption(TEXT("0"),86,16.03,175,12.76,8.34,Cream);
		Caption(TEXT("2"),46,16.03,126,12.76,8.34,Cream);
		Caption(TEXT("1"),58,16.03,126,12.76,8.34,Cream);
		Caption(TEXT("0"),74,16.03,126,12.76,8.34,Cream);
		Caption(TEXT("0"),86,16.03,126,12.76,8.34,Cream);
		Caption(TEXT("Dietro le voci"),66,10.36,151,7,60,Cream);
		Caption(TEXT("Il traghetto"),66,10.36,103,7,61,Gold);
		break;
	default: checkNoEntry(); break;
	}
	auto* Fill = Set.Softbox(At(0,93,222),At(0,19,130),Side<0 ? FLinearColor(1.f,.72f,.48f) :
		FLinearColor(1.f,.81f,.66f),Number==5 ? 119 : 182,250,176,27);
	Fill->SetMaxDrawDistance(1480.f);
	Fill->SetMaxDistanceFadeRange(420.f);
}
}

bool DressVoxGalleries(FVoxRoomDresser& Set, FVector O, const TMap<FName,FBox>& Places)
{
	for (const TCHAR* Name : WingModels)
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Modelli/Ali/%s.%s"),Name,Name);
		UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr,*Path);
		if (!Mesh || !Mesh->HasValidNaniteData())
		{
			UE_LOG(LogVoxShow, Error, TEXT("ali: modello assente o senza Nanite %s"),*Path);
			return false;
		}
		Set.Models.Add(FName(Name),Mesh);
	}
	auto Master = [](const TCHAR* Family)
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Materiali/M_Vox%s.M_Vox%s"),Family,Family);
		return LoadObject<UMaterialInterface>(nullptr,*Path);
	};
	auto* Wood = Master(TEXT("FoyerRadica"));
	auto* Alloy = Master(TEXT("FoyerBrunito"));
	auto* Cloth = Master(TEXT("FoyerSaia"));
	auto* Felt = Master(TEXT("AliFeltro"));
	auto* Green = Master(TEXT("AliRistoro"));
	auto* Red = Master(TEXT("AliCabina"));
	if (!Wood || !Alloy || !Cloth || !Felt || !Green || !Red) { return false; }
	auto Grain = [&](UMaterialInterface* Material, FLinearColor Color, float U, float V, float Rough, float Metal=0.f)
	{
		auto* Finish = Set.Grain(Material,Color,U,V);
		Finish->SetScalarParameterValue(TEXT("Roughness"),Rough);
		Finish->SetScalarParameterValue(TEXT("Metallic"),Metal);
		return Finish;
	};
	auto* Brass = Grain(Alloy,{.83f,.477f,.162f},3,3,.32f,.73f);
	auto* Bronze = Grain(Alloy,{.147f,.09f,.056f},2.3f,2.3f,.39f,.66f);
	auto* Silver = Grain(Set.Satin,{.59f,.61f,.59f},3,4,.36f,.68f);
	auto* Oak = Grain(Wood,{.37f,.166f,.068f},.84f,2.1f,.38f);
	auto* LightOak = Grain(Wood,{.456f,.247f,.11f},1,2.24f,.4f);
	auto* Walnut = Grain(Wood,{.231f,.089f,.042f},1.13f,2.4f,.42f);
	auto* Black = Set.Finish({.011f,.023f,.031f},0,.53f);
	auto* Bottle = Set.Finish({.015f,.085f,.092f},0,.35f);
	auto* Blue = Set.Finish({.035f,.267f,.272f},0,.36f);
	auto* Terra = Set.Finish({.67f,.128f,.045f},0,.55f);
	auto* Orange = Set.Finish({.95f,.33f,.068f},0,.48f);
	auto* Ochre = Set.Finish({.88f,.454f,.105f},0,.5f);
	auto* Lacquer = Set.Finish({.64f,.026f,.014f},.18f,.31f);
	auto* Porcelain = Set.Finish({.89f,.706f,.479f},0,.29f);
	auto* Card = Set.Grain(Set.PanelFabric,{.9f,.781f,.556f},2,2);
	auto* Glow = Set.Finish({1.f,.709f,.393f},2.5f);
	auto* Line = Set.Finish({1.f,.531f,.204f},1.82f);
	auto* Rust = Grain(Cloth,{.384f,.067f,.05f},1.7f,1.7f,.89f);
	auto* Fabric = Grain(Cloth,{.031f,.113f,.13f},6.25f,6.25f,.86f);
	const FLinearColor Day(1.f,.836f,.674f), Amber(1.f,.638f,.371f);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const FColor Ivory(255,230,179);
	for (int32 I=0; I<2; ++I)
	{
		const bool bCafe = I==0;
		const double S = bCafe ? -1. : 1.;
		const FVector Lane = O+FVector(0,S*460,0);
		const FVector Mirror(1,S,1);
		auto* Runner = Grain(bCafe ? Green : Red,{.87f,.82f,.75f},1,1,.84f);
		auto* Lining = Grain(Felt,bCafe ? FLinearColor(.072f,.19f,.186f) :
			FLinearColor(.058f,.113f,.141f),.31f,.31f,.86f);
		auto* FeltBack = Grain(Felt,bCafe ? FLinearColor(.055f,.121f,.132f) :
			FLinearColor(.26f,.071f,.054f),1.26f,1.26f,.83f);
		auto* Slats = Grain(Wood,bCafe ? FLinearColor(.312f,.127f,.054f) :
			FLinearColor(.242f,.098f,.061f),.92f,2.45f,.39f);
		const TMap<FName,UMaterialInterface*> Finishes = {
			{TEXT("MI_Noce"),Walnut},{TEXT("MI_Legno"),Oak},{TEXT("MI_Ottone"),Brass},
			{TEXT("MI_Metallo"),Bronze},{TEXT("MI_Alluminio"),Silver},{TEXT("MI_Schermo"),Black},
			{TEXT("MI_Petrolio"),Bottle},{TEXT("MI_Smalto"),Blue},{TEXT("MI_Argilla"),Terra},
			{TEXT("MI_Miele"),Orange},{TEXT("MI_Ocra"),Ochre},{TEXT("MI_InOnda"),Lacquer},
			{TEXT("MI_Ceramica"),Porcelain},{TEXT("MI_Avorio"),Card},{TEXT("MI_Opale"),Glow},
			{TEXT("MI_LED"),Line},{TEXT("MI_Tela"),Fabric},{TEXT("MI_Parete"),Rust}
		};
		auto Piece = [&](FName Model, FVector At, FVector Scale, float Yaw=0.f)
		{
			auto* Mesh = Set.Prop(Model,At,Yaw,false,Scale);
			for (FName Slot : Mesh->GetMaterialSlotNames())
			{
				if (auto* Mat = Finishes.FindRef(Slot)) { Mesh->SetMaterial(Mesh->GetMaterialIndex(Slot),Mat); }
				else { UE_LOG(LogVoxShow, Warning, TEXT("ali: finitura mancante %s su %s"),*Slot.ToString(),*Model.ToString()); }
			}
			return Mesh;
		};
		auto Slot = [](UStaticMeshComponent* Mesh, FName Name, UMaterialInterface* Mat)
		{
			const int32 Index = Mesh->GetMaterialIndex(Name);
			if (Index>=0) { Mesh->SetMaterial(Index,Mat); }
		};
		Piece(bCafe ? TEXT("SM_FregioGiorno") : TEXT("SM_FregioNotte"),Lane+FVector(500,0,0),Mirror);
		Piece(bCafe ? TEXT("SM_SogliaRistoro") : TEXT("SM_SogliaCabina"),Lane,Mirror);
		for (int32 J=0; J<=4; ++J)
		{
			Piece(bCafe ? TEXT("SM_ArcoRistoro") : TEXT("SM_ArcoCabina"),Lane+FVector(50+900*J,0,0),Mirror);
			if (J==4) { break; }
			const int32 Number = I*4+J+1;
			const FBox* Room = Places.Find(FName(*FString::Printf(TEXT("stanza_%d"),Number)));
			if (!Room) { return false; }
			const double X = Room->GetCenter().X-Set.Stage->GetActorLocation().X-O.X;
			if (!FMath::IsNearlyEqual(X,500.+900.*J,.1)) { return false; }
			const FVector Axis = Lane+FVector(X,0,0);
			auto* DoorWall = Piece(bCafe ? TEXT("SM_PareteRistoro") : TEXT("SM_PareteCabina"),Axis,Mirror);
			auto* InnerWall = Piece(TEXT("SM_QuintaMostre"),Axis,Mirror);
			for (auto* Wall : {DoorWall,InnerWall})
			{
				Slot(Wall,TEXT("MI_Parete"),Lining);
				Slot(Wall,TEXT("MI_Tela"),FeltBack);
				Slot(Wall,TEXT("MI_Legno"),Slats);
			}
			Piece(bCafe ? TEXT("SM_VoltaRistoro") : TEXT("SM_VoltaCabina"),Axis+FVector(0,0,320),Mirror);
			auto* Floor = Piece(TEXT("SM_DogaCorsia"),Axis,Mirror);
			Slot(Floor,TEXT("MI_Tela"),Runner);
			Slot(Floor,TEXT("MI_Miele"),LightOak);
			Slot(Floor,TEXT("MI_Legno"),Slats);
			const FVector Stand = Axis+FVector(-185,-S*177.68,.51);
			Piece(WingModels[Number-1],Stand,FVector::OneVector,bCafe ? 180 : 0);
			DressStand(Set,Stand,Number,Black);
			const FVector Flag = Axis+FVector(-115,S*134,251);
			Piece(TEXT("SM_Segnastudio"),Flag,Mirror);
			for (double Face : {-1.,1.})
			{
				Set.Label(*FString::Printf(TEXT("%02d"),Number),Flag+FVector(Face*7.23,0,0),
					Face<0 ? 180 : 0,34,50)->SetTextRenderColor(Ivory);
			}
			for (double D : {-126.,291.})
			{
				const float T = float((X+D)/3700.);
				const FLinearColor Hue = FMath::Lerp(Day,bCafe ? Amber : FLinearColor(1.f,.657f,.54f),T);
				// Senza luce indiretta il profilo leggero riduce anche la distanza
				// delle luci al 60%. Restano visibili almeno le plafoniere fino in fondo.
				const float Flux = bCafe ? 572+T*164 : 566-T*51;
				auto* Fill = Set.Light(Axis+FVector(D,0,bLight ? 224 : 249),Hue,
					bLight ? Flux*1.25f : Flux,bLight ? 496 : 453);
				Fill->SetMaxDrawDistance(bLight ? 7050.f : 3150.f);
				Fill->SetMaxDistanceFadeRange(810.f);
			}
			auto* Wash = Set.Softbox(Axis+FVector(188,-S*54,255),Axis+FVector(188,-S*174,158),
				Day,131,255,162,28);
			Wash->SetMaxDrawDistance(1720.f);
			Wash->SetMaxDistanceFadeRange(480.f);
			for (double D : {-287.,399.})
			{
				auto* Bulb = Set.Light(Axis+FVector(D,S*142,181),Amber,49,135);
				Bulb->SetMaxDrawDistance(1490.f);
				Bulb->SetMaxDistanceFadeRange(495.f);
			}
		}
		const FVector Arrival = Lane+FVector(3574,0,267);
		Piece(TEXT("SM_TestataAli"),Arrival,Mirror);
		Set.Label(bCafe ? TEXT("RISTORO") : TEXT("CABINA"),Arrival+FVector(-7.3,25,0),180,24,112)->SetTextRenderColor(Ivory);
		Set.Label(TEXT("INGRESSO"),Arrival+FVector(7.3,0,0),0,24,157)->SetTextRenderColor(Ivory);
		Set.Prop(bCafe ? TEXT("SM_Caffe") : TEXT("SM_Pellicola"),Arrival+FVector(-7.24,-58,0),90,false,FVector(.235),Brass);
		Set.Softbox(Arrival-FVector(170,0,37),Arrival,Amber,185,291,124,39);
		Set.Light(Lane+FVector(3736,0,190),bCafe ? Amber : FLinearColor(1.f,.48f,.32f),bCafe ? 1150 : 320,363);
	}
	UE_LOG(LogVoxShow, Display, TEXT("ali: 22 modelli Nanite, 8 postazioni, due percorsi"));
	return true;
}
