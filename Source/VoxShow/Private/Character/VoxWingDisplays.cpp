#include "VoxRoomDresser.h"

namespace
{
constexpr const TCHAR* WingModels[] = {
	TEXT("SM_Convocazioni"), TEXT("SM_AngoloLettura"), TEXT("SM_Guardaroba"),
	TEXT("SM_Caffetteria"), TEXT("SM_Interfono"), TEXT("SM_Rumoristi"),
	TEXT("SM_Montaggio"), TEXT("SM_Programma"), TEXT("SM_VoltaRistoro"),
	TEXT("SM_VoltaCabina"), TEXT("SM_PareteRistoro"), TEXT("SM_PareteCabina"),
	TEXT("SM_VerdeRistoro"), TEXT("SM_VerdeCabina"), TEXT("SM_DogaCorsia"), TEXT("SM_IsolaLana"),
	TEXT("SM_QuintaMostre"), TEXT("SM_FregioGiorno"), TEXT("SM_FregioNotte"),
	TEXT("SM_Segnastudio"), TEXT("SM_TestataAli"), TEXT("SM_SogliaRistoro"), TEXT("SM_SogliaCabina"),
};

// Coordinate locali in centimetri, con la profondità misurata dal retro del mobile.
// Il volume del banco lascia spazio sul lato opposto per due giocatori.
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
		Body(258,21.59,77.54,216.52);

		Caption(TEXT("CONVOCAZIONI"),11,8.2,197,12,124,Cream);
		Caption(TEXT("IL TRAGHETTO   /   RIPRESE"),0,8.8,95,5.9,116,Cream);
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
		Body(256.74,70.75,0,228.5);
		Caption(TEXT("LETTURA"),0,11.56,184,14.4,102,Cream);
		Caption(TEXT("COPIONI"),-103,31.8,82.4,4.7,25,Cream);
		break;
	case 3:
		Body(263,57,0,224);
		Caption(TEXT("GUARDAROBA"),0,50.12,212,11,97,Cream);
		Caption(TEXT("02"),-84,46.36,208,2.4,6,Ink);
		Caption(TEXT("04"),83,46.36,208,2.4,6,Ink);
		break;
	case 4:
		Body(270,64,0,223.33);
		Caption(TEXT("CAFFETTERIA"),-50,9.56,199,13.4,123,Cream);
		Caption(TEXT("OGGI"),73,12.29,168,9.1,51,Gold);
		Caption(TEXT("Caffè con panna"),73,12.29,151,5.9,59,Cream);
		Caption(TEXT("Torta di pere"),73,12.29,140,5.9,59,Cream);
		Caption(TEXT("Frollini al miele"),73,12.29,129,5.9,59,Cream);
		break;
	case 5:
		Body(243,33.72,66.32,206.5);
		Caption(TEXT("INTERFONO"),15,11.63,192,11,81,Cream);
		Caption(TEXT("Studi"),32,13.07,169,7.3,25,Ink);
		Caption(TEXT("Regia"),32,13.07,151,7.3,25,Ink);
		Caption(TEXT("Cabina"),32,13.07,133,7.3,25,Ink);
		Caption(TEXT("FUORI SERVIZIO"),18,12.96,111,6.45,56,Gold);
		break;
	case 6:
		Body(266,51.5,0,224.5);

		Caption(TEXT("IL MESTIERE DEI RUMORISTI"),0,5.91,193,12,177,Cream);
		Caption(TEXT("Passi sul legno"),-81,48.32,106,5.96,56,Ink);
		Caption(TEXT("Ghiaia"),0,48.32,106,5.96,56,Ink);
		Caption(TEXT("Porta del rifugio"),81,48.32,106,5.96,56,Ink);
		break;
	case 7:
		Body(270,65,0,229.5);

		Caption(TEXT("MONTAGGIO"),0,7.53,203,13.4,116,Cream);
		Caption(TEXT("Giunte"),-71,60.9,92,5.5,44,Ink);
		Caption(TEXT("Controluce"),0,60.9,92,5.5,44,Ink);
		Caption(TEXT("Coda"),71,60.9,92,5.5,44,Ink);
		break;
	case 8:
		Body(235,27,62.5,237.57);
		Caption(TEXT("CONTROLUCE"),-44,10.26,205,15.2,106,Cream);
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
		Caption(TEXT("Controluce"),66,10.36,103,7,61,Gold);
		break;
	default: checkNoEntry(); break;
	}
	auto* Fill = Set.Softbox(At(0,108,235),At(0,19,115),Side<0 ? FLinearColor(1.f,.856f,.684f) :
		FLinearColor(.909f,.962f,1.f),Number==5 ? 102 : 192,284,138,39,true);
	Fill->SetSpecularScale(.19f);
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
	auto* Planks = Master(TEXT("AliRovere"));
	auto* Atlas = Master(TEXT("AliStampe"));
	if (!Wood || !Alloy || !Cloth || !Felt || !Green || !Red || !Planks || !Atlas) { return false; }
	auto Grain = [&](UMaterialInterface* Material, FLinearColor Color, float U, float V, float Rough, float Metal=0.f)
	{
		auto* Finish = Set.Grain(Material,Color,U,V);
		Finish->SetScalarParameterValue(TEXT("Roughness"),Rough);
		Finish->SetScalarParameterValue(TEXT("Metallic"),Metal);
		return Finish;
	};
	auto* Brass = Grain(Alloy,{.524f,.377f,.211f},3,3,.32f,.73f);
	auto* Bronze = Grain(Alloy,{.061f,.073f,.081f},2.3f,2.3f,.44f,.56f);
	auto* Silver = Grain(Set.Satin,{.59f,.61f,.59f},3,4,.36f,.68f);
	auto* Oak = Grain(Wood,{.406f,.221f,.114f},.84f,2.1f,.38f);
	auto* LightOak = Grain(Wood,{.456f,.247f,.11f},1,2.24f,.4f);
	auto* Walnut = Grain(Wood,{.233f,.113f,.059f},1.13f,2.4f,.42f);
	auto* Black = Set.Finish({.011f,.023f,.031f},0,.53f);
	auto* Bottle = Set.Finish({.022f,.096f,.095f},0,.35f);
	auto* Blue = Set.Finish({.047f,.201f,.206f},0,.36f);
	auto* Terra = Set.Finish({.493f,.116f,.063f},0,.55f);
	auto* Orange = Set.Finish({.95f,.33f,.068f},0,.48f);
	auto* Ochre = Set.Finish({.88f,.454f,.105f},0,.5f);
	auto* Lacquer = Set.Finish({.64f,.026f,.014f},.18f,.31f);
	auto* Porcelain = Set.Finish({.89f,.706f,.479f},0,.29f);
	auto* Card = Set.Grain(Set.PanelFabric,{.9f,.781f,.556f},2,2);
	auto* Glow = Set.Finish({1.f,.819f,.618f},2.06f);
	auto* Line = Set.Finish({.789f,.924f,1.f},1.54f);
	auto* Rust = Grain(Cloth,{.357f,.088f,.061f},1.7f,1.7f,.89f);
	auto* Fabric = Grain(Cloth,{.031f,.113f,.13f},6.25f,6.25f,.86f);
	auto* Acoustic = Grain(Cloth,{.031f,.045f,.055f},2.5f,2.5f,.91f);
	auto* Timber = Grain(Planks,{.72f,.68f,.65f},1,1,.46f);
	auto* Prints = Grain(Atlas,{.99f,.98f,.97f},1,1,.78f);
	auto* Leaves = Set.Finish({.038f,.185f,.095f},0,.53f);
	auto* Blade = Set.Finish({.024f,.119f,.079f},0,.43f);
	auto* Shoot = Set.Finish({.095f,.267f,.119f},0,.57f);
	auto* Midrib = Set.Finish({.126f,.277f,.12f},0,.5f);
	auto* Compost = Set.Finish({.049f,.026f,.018f},0,.95f);
	const FLinearColor Day(1.f,.887f,.774f), Amber(1.f,.721f,.472f);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const FColor Ivory(255,246,225);
	for (int32 I=0; I<2; ++I)
	{
		const bool bCafe = I==0;
		const double S = bCafe ? -1. : 1.;
		const FVector Lane = O+FVector(0,S*460,0);
		const FVector Mirror(1,S,1);
		auto* Rug = Grain(bCafe ? Green : Red,{.86f,.86f,.85f},1,1,.84f);
		auto* Lining = Grain(Felt,bCafe ? FLinearColor(.079f,.168f,.17f) :
			FLinearColor(.069f,.159f,.181f),.31f,.31f,.86f);
		auto* FeltBack = Grain(Felt,bCafe ? FLinearColor(.068f,.093f,.101f) :
			FLinearColor(.053f,.079f,.086f),1.26f,1.26f,.83f);
		auto* Slats = Grain(Wood,bCafe ? FLinearColor(.312f,.127f,.054f) :
			FLinearColor(.242f,.098f,.061f),.92f,2.45f,.39f);
		auto* Pale = Grain(Felt,{.152f,.228f,.216f},.31f,.31f,.86f);
		auto* Deep = Grain(Felt,{.038f,.079f,.097f},.31f,.31f,.89f);
		const TMap<FName,UMaterialInterface*> Finishes = {
			{TEXT("MI_Noce"),Walnut},{TEXT("MI_Legno"),Oak},{TEXT("MI_Ottone"),Brass},
			{TEXT("MI_Metallo"),Bronze},{TEXT("MI_Alluminio"),Silver},{TEXT("MI_Schermo"),Black},
			{TEXT("MI_Petrolio"),Bottle},{TEXT("MI_Smalto"),Blue},{TEXT("MI_Argilla"),Terra},
			{TEXT("MI_Miele"),Orange},{TEXT("MI_Ocra"),Ochre},{TEXT("MI_InOnda"),Lacquer},
			{TEXT("MI_Ceramica"),Porcelain},{TEXT("MI_Avorio"),Card},{TEXT("MI_Opale"),Glow},
			{TEXT("MI_Indaco"),Prints},{TEXT("MI_Risvolto"),Acoustic},{TEXT("MI_Foglia"),Leaves},
			{TEXT("MI_Lamina"),Blade},{TEXT("MI_Germoglio"),Shoot},{TEXT("MI_Costa"),Midrib},
			{TEXT("MI_Stelo"),Blade},{TEXT("MI_Torba"),Compost},{TEXT("MI_LED"),Line},{TEXT("MI_Tela"),Fabric},{TEXT("MI_Parete"),Rust}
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
		auto* Gallery = Piece(bCafe ? TEXT("SM_FregioGiorno") : TEXT("SM_FregioNotte"),Lane+FVector(500,0,0),Mirror);
		Slot(Gallery,TEXT("MI_Miele"),LightOak);
		// Ingombro dei ripiani, del piano di ascolto e dei diffusori.
		for (int32 J : {1,3})
		{
			const bool bDesk = J==(bCafe ? 1 : 3);
			const FVector Center(688.+900.*J,-S*155.,bDesk ? 132. : 164.);
			auto* Cabinet = Set.Block(Lane+Center,{bDesk ? 308. : 263.,bDesk ? 36. : 32.,bDesk ? 142. : 160.},Black,true);
			Cabinet->SetVisibility(false);
			Cabinet->SetCastShadow(false);
		}
		auto* End = Piece(bCafe ? TEXT("SM_SogliaRistoro") : TEXT("SM_SogliaCabina"),Lane,Mirror);
		Slot(End,TEXT("MI_Parete"),Lining);
		Slot(End,TEXT("MI_Tela"),FeltBack);
		for (int32 J=0; J<4; ++J)
		{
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
				const bool bNear = Wall==DoorWall;
				Slot(Wall,TEXT("MI_Parete"),bNear ? (J==1 ? Pale : Lining) : (J==2 ? Deep : Lining));
				Slot(Wall,TEXT("MI_Tela"),J==3 && bNear ? Fabric : FeltBack);
				Slot(Wall,TEXT("MI_Legno"),Slats);
				Slot(Wall,TEXT("MI_Miele"),LightOak);
			}
			Piece(bCafe ? TEXT("SM_VoltaRistoro") : TEXT("SM_VoltaCabina"),Axis+FVector(0,0,320),Mirror);
			auto* Floor = Piece(TEXT("SM_DogaCorsia"),Axis,{J%2 ? -1. : 1.,S,1});
			Slot(Floor,TEXT("MI_Legno"),Timber);
			if (J%2!=I)
			{
				auto* Wool = Piece(TEXT("SM_IsolaLana"),Axis+FVector(-163,-S*52,.52),Mirror);
				Slot(Wool,TEXT("MI_Tela"),Rug);
			}
			if (Number!=3 && Number!=6)
			{
				const bool bFan = Number==1 || Number==7 || Number==4;
				const FVector Pot = Axis+FVector(J%2 ? 394 : -298,S*(bFan ? 129 : 131),.52);
				const double Scale = Number==1 ? .72 : (Number==8 ? .78 : (Number==5 ? .89 : 1.));
				auto* Plant = Piece(bFan ? TEXT("SM_VerdeCabina") : TEXT("SM_VerdeRistoro"),Pot,FVector(Scale),J%2 ? 180 : 0);
				Slot(Plant,bFan ? TEXT("MI_Petrolio") : TEXT("MI_Argilla"),J==3 ? Porcelain : (bFan ? Bottle : Terra));
				auto* Base = Set.Block(Pot+FVector(0,0,22*Scale),{46*Scale,34*Scale,44*Scale},Black,true);
				Base->SetVisibility(false);
				Base->SetCastShadow(false);
			}
			const FVector Stand = Axis+FVector(-185,-S*177.63,.51);
			auto* Furniture = Piece(WingModels[Number-1],Stand,FVector::OneVector,bCafe ? 180 : 0);
			if (Number==8)
			{
				Slot(Furniture,TEXT("MI_Schermo"),Set.Finish({.003f,.005f,.018f}));
				Slot(Furniture,TEXT("MI_Tela"),Set.Finish({.018f,.031f,.144f}));
				Slot(Furniture,TEXT("MI_Parete"),Set.Finish({.239f,.089f,.249f}));
				Slot(Furniture,TEXT("MI_Argilla"),Set.Finish({.846f,.249f,.189f}));
				Slot(Furniture,TEXT("MI_Miele"),Set.Finish({1.f,.239f,.016f}));
				Slot(Furniture,TEXT("MI_Petrolio"),Set.Finish({.006f,.03f,.133f}));
				Slot(Furniture,TEXT("MI_Smalto"),Set.Finish({.031f,.148f,.296f}));
			}
			DressStand(Set,Stand,Number,Black);
			auto* ID = Piece(TEXT("SM_Segnastudio"),Axis,Mirror);
			Slot(ID,TEXT("MI_Petrolio"),J%2==0 ? Bottle : Bronze);
			Slot(ID,TEXT("MI_Smalto"),bCafe ? Terra : Blue);
			for (double D : {-126.,291.})
			{
				const FLinearColor Hue = D<0 ? Day : (bCafe ? FLinearColor(1.f,.815f,.652f) : FLinearColor(.84f,.925f,1.f));
				const float Flux = D<0 ? 481.f : 562.f;
				auto* Fill = Set.Light(Axis+FVector(D,0,bLight ? 224 : 248),Hue,
					bLight ? Flux*1.25f : Flux,bLight ? 499 : 469);
				Fill->SetMaxDrawDistance(bLight ? 7050.f : 3980.f);
				Fill->SetMaxDistanceFadeRange(810.f);
			}
			auto* Wash = Set.Softbox(Axis+FVector(188,-S*64,257),Axis+FVector(188,-S*172,147),
				Day,154,257,148,34);
			Wash->SetMaxDrawDistance(2030.f);
			Wash->SetMaxDistanceFadeRange(472.f);
			auto* Bounce = Set.Softbox(Axis+FVector(-298,S*78,250),Axis+FVector(-312,S*168,127),
				bCafe ? Day : FLinearColor(.677f,.837f,1.f),161,281,84,38,true);
			Bounce->SetMaxDrawDistance(1480.f);
			Bounce->SetMaxDistanceFadeRange(464.f);
		}
		const FVector Arrival = Lane+FVector(3695,0,bCafe ? 292 : 259);
		Piece(TEXT("SM_TestataAli"),Arrival,Mirror);
		Set.Label(bCafe ? TEXT("RISTORO") : TEXT("CABINA"),Arrival+FVector(-4.3,0,-1),180,21,141)->SetTextRenderColor(Ivory);
		Set.Softbox(Arrival-FVector(167,0,44),Arrival,Day,157,273,120,36);
		Set.Light(Lane+FVector(3642,0,177),bCafe ? Amber : Day,bCafe ? 456 : 352,298);
	}
	UE_LOG(LogVoxShow, Display, TEXT("ali: 23 modelli Nanite, 8 postazioni, due percorsi"));
	return true;
}
