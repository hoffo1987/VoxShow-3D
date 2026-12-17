#include "VoxRoomDresser.h"

namespace
{
// Una sola posa per sorgente. In ordine di studio, arredi, cieli e pareti.
// Seguono le due pavimentazioni, le due gallerie sonore e i due raccordi.
constexpr const TCHAR* WingModels[] = {
	TEXT("SM_Convocazioni"), TEXT("SM_AngoloLettura"), TEXT("SM_Guardaroba"), TEXT("SM_Caffetteria"),
	TEXT("SM_Interfono"), TEXT("SM_Programma"),
	TEXT("SM_VoltaRistoro"), TEXT("SM_Cielo02"), TEXT("SM_Cielo03"), TEXT("SM_Cielo04"),
	TEXT("SM_VoltaCabina"), TEXT("SM_Cielo06"), TEXT("SM_Cielo07"), TEXT("SM_Cielo08"),
	TEXT("SM_StudioAla01"), TEXT("SM_StudioAla02"), TEXT("SM_StudioAla03"), TEXT("SM_StudioAla04"),
	TEXT("SM_StudioAla05"), TEXT("SM_StudioAla06"), TEXT("SM_StudioAla07"), TEXT("SM_StudioAla08"),
	TEXT("SM_ParquetGiorno"), TEXT("SM_ParquetNotte"), TEXT("SM_FregioGiorno"), TEXT("SM_FregioNotte"),
	TEXT("SM_SogliaRistoro"), TEXT("SM_SogliaCabina"),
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
		Body(258,40.33,60.69,225.92);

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
		Body(259,70.38,0,227.38);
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
		Body(258,35.25,61.66,206.5);
		Caption(TEXT("INTERFONO"),15,13.42,192,9.1,57,Cream);
		Caption(TEXT("Studi"),32,13.07,169,7.3,25,Ink);
		Caption(TEXT("Regia"),32,13.07,151,7.3,25,Ink);
		Caption(TEXT("Cabina"),32,13.07,133,7.3,25,Ink);
		Caption(TEXT("FUORI SERVIZIO"),21.5,14.39,111,5.3,44,Ink);
		Caption(TEXT("VU"),-8,13.19,161.8,3.8,7.7,Ink);
		Caption(TEXT("-20"),-19.15,13.19,165.1,2.13,3.85,Ink);
		Caption(TEXT("-10"),-14.9,13.19,168.12,2.13,3.8,Ink);
		Caption(TEXT("-5"),-9.78,13.19,169.6,2.13,3.1,Ink);
		Caption(TEXT("0"),-3.98,13.19,169.2,2.18,2,Ink);
		Caption(TEXT("+3"),2.8,13.19,165.53,2.3,3.6,FColor(170,32,14));
		Caption(TEXT("A"),87,10.94,182.73,3.15,5,Ink);
		Caption(TEXT("B"),97,10.94,182.73,3.15,5,Ink);
		Caption(TEXT("C"),107,10.94,182.73,3.15,5,Ink);
		Caption(TEXT("D"),117,10.94,182.73,3.15,5,Ink);
		Caption(TEXT("LINEE"),102,11.09,154.6,3.25,15,Cream);
		Caption(TEXT("05"),102,19.14,93,4.2,11,Cream);
		break;
	case 8:
		Body(256,28.05,62.5,237.57);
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
	auto* Fill = Set.Softbox(At(0,82,254),At(0,19,115),Side<0 ? FLinearColor(1.f,.856f,.684f) :
		FLinearColor(.909f,.962f,1.f),Number==5 ? 144 : 224,322,148,42,true);
	Fill->SetSpecularScale(Number==5 ? .34f : .19f);
	Fill->SetMaxDrawDistance(1480.f);
	Fill->SetMaxDistanceFadeRange(420.f);
}
}

bool DressVoxGalleries(FVoxRoomDresser& Set, FVector O, const TMap<FName,FBox>& Places, UMaterialInterface* Tally)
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
	auto* Wood = Master(TEXT("AliFrassino"));
	auto* Alloy = Master(TEXT("AliAnodizzato"));
	auto* Cloth = Master(TEXT("AliLino"));
	auto* Perforated = Master(TEXT("AliMaglia"));
	auto* Enamel = Master(TEXT("AliLacca"));
	auto* Felt = Master(TEXT("AliFeltro"));
	auto* Green = Master(TEXT("AliRistoro"));
	auto* Red = Master(TEXT("AliCabina"));
	auto* Planks = Master(TEXT("AliRovere"));
	if (!Perforated || !Enamel || !Wood || !Alloy || !Cloth || !Felt || !Green || !Red || !Planks) { return false; }
	auto Grain = [&](UMaterialInterface* Material, FLinearColor Color, float U, float V, float Rough, float Metal=0.f)
	{
		auto* Finish = Set.Grain(Material,Color,U,V);
		Finish->SetScalarParameterValue(TEXT("Roughness"),Rough);
		Finish->SetScalarParameterValue(TEXT("Metallic"),Metal);
		return Finish;
	};
	auto* Brass = Grain(Alloy,{.524f,.377f,.211f},3,3,.32f,.73f);
	auto* Bronze = Grain(Alloy,{.061f,.073f,.081f},2.3f,2.3f,.44f,.56f);
	auto* Silver = Grain(Alloy,{.59f,.61f,.59f},3,4,.36f,.68f);
	auto* Oak = Grain(Wood,{.406f,.221f,.114f},.84f,2.1f,.38f);
	auto* LightOak = Grain(Wood,{.456f,.247f,.11f},1,2.24f,.4f);
	auto* Walnut = Grain(Wood,{.233f,.113f,.059f},1.13f,2.4f,.42f);
	auto* Black = Grain(Enamel,{.009f,.016f,.022f},1.82f,1.82f,.47f,.12f);
	auto* Bottle = Grain(Enamel,{.021f,.112f,.106f},2,2,.37f,.14f);
	auto* Blue = Grain(Enamel,{.052f,.229f,.237f},2,2,.33f,.2f);
	auto* Terra = Grain(Enamel,{.535f,.14f,.069f},2,2,.51f);
	auto* Orange = Set.Finish({.95f,.33f,.068f},0,.48f);
	auto* Ochre = Set.Finish({.88f,.454f,.105f},0,.5f);
	auto* Lacquer = Grain(Enamel,{.64f,.026f,.014f},2,2,.31f,.18f);
	auto* Porcelain = Grain(Enamel,{.89f,.706f,.479f},1,1,.28f);
	auto* Card = Set.Grain(Cloth,{.9f,.781f,.556f},2,2);
	auto* Glow = Set.Finish({1.f,.819f,.618f},2.06f);
	auto* Standby = Grain(Enamel,{.019f,.007f,.009f},1,1,.31f);
	auto* Line = Set.Finish({.789f,.924f,1.f},1.54f);
	auto* Rust = Grain(Cloth,{.357f,.088f,.061f},1.7f,1.7f,.89f);
	auto* Fabric = Grain(Cloth,{.031f,.113f,.13f},6.25f,6.25f,.86f);
	auto* Acoustic = Grain(Perforated,{.044f,.058f,.069f},1.6f,1.6f,.87f);
	auto* Timber = Grain(Planks,{.755f,.72f,.684f},1,1,.435f);
	auto* Leaves = Set.Finish({.038f,.185f,.095f},0,.53f);
	auto* Blade = Set.Finish({.024f,.119f,.079f},0,.43f);
	auto* Shoot = Set.Finish({.095f,.267f,.119f},0,.57f);
	auto* Midrib = Set.Finish({.126f,.277f,.12f},0,.5f);
	auto* Compost = Set.Finish({.049f,.026f,.018f},0,.95f);
	const FLinearColor Day(1.f,.853f,.697f), Amber(1.f,.721f,.472f);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const FColor Ivory(255,246,225);
	for (int32 I=0; I<2; ++I)
	{
		const bool bCafe = I==0;
		const double S = bCafe ? -1. : 1.;
		const FVector Lane = O+FVector(0,S*460,0);
		const FVector Mirror(1,S,1);
		auto* Rug = Grain(bCafe ? Green : Red,{.86f,.86f,.85f},1,1,.84f);
		auto* Lining = Grain(Felt,bCafe ? FLinearColor(.09f,.201f,.19f) :
			FLinearColor(.071f,.159f,.173f),.31f,.31f,.86f);
		auto* FeltBack = Grain(Felt,bCafe ? FLinearColor(.068f,.093f,.101f) :
			FLinearColor(.053f,.079f,.086f),1.26f,1.26f,.83f);
		auto* Slats = Grain(Wood,bCafe ? FLinearColor(.312f,.127f,.054f) :
			FLinearColor(.242f,.098f,.061f),.92f,2.45f,.39f);
		auto* Pale = Grain(Cloth,{.223f,.285f,.23f},.51f,.51f,.84f);
		auto* Deep = Grain(Cloth,{.054f,.106f,.135f},.68f,.68f,.88f);
		const TMap<FName,UMaterialInterface*> Finishes = {
			{TEXT("MI_Noce"),Walnut},{TEXT("MI_Legno"),Oak},{TEXT("MI_Ottone"),Brass},
			{TEXT("MI_Metallo"),Bronze},{TEXT("MI_Alluminio"),Silver},{TEXT("MI_Schermo"),Black},
			{TEXT("MI_Petrolio"),Bottle},{TEXT("MI_Smalto"),Blue},{TEXT("MI_Argilla"),Terra},
			{TEXT("MI_Miele"),Orange},{TEXT("MI_Ocra"),Ochre},{TEXT("MI_InOnda"),Lacquer},
			{TEXT("MI_Ceramica"),Porcelain},{TEXT("MI_Avorio"),Card},{TEXT("MI_Opale"),Glow},
			{TEXT("MI_Risvolto"),Acoustic},{TEXT("MI_Foglia"),Leaves},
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
		auto* Floor = Piece(WingModels[22+I],Lane,Mirror);
		Slot(Floor,TEXT("MI_Legno"),Timber);
		Slot(Floor,TEXT("MI_Tela"),Rug);
		auto* Gallery = Piece(WingModels[24+I],Lane+FVector(500,0,0),Mirror);
		Slot(Gallery,TEXT("MI_Miele"),LightOak);
		// Due teche per ala. Il piano aggettante e la pensilina rientrano nello stesso volume.
		for (int32 J : {0,2})
		{
			const int32 Type = J+(bCafe ? 1 : 0);
			const double Widths[] = {215.,162.,187.,170.};
			const double CenterX = 688.+900.*J+14.*S;
			auto* CaseBody = Set.Block(Lane+FVector(CenterX,-S*157.5,160.),{Widths[Type],45.,185.},Black,true);
			CaseBody->SetVisibility(false);
			CaseBody->SetCastShadow(false);
			auto* Key = Set.Softbox(Lane+FVector(CenterX+S*31.,-S*103.,227.),
				Lane+FVector(CenterX,-S*155.,142.),FLinearColor(1.f,.796f,.566f),104,175,71,22,true);
			Key->SetMaxDrawDistance(1740.f);
			Key->SetMaxDistanceFadeRange(395.f);
			Key->SetSpecularScale(.45f);
		}
		// Ingombro dei ripiani, del piano di ascolto e dei diffusori.
		for (int32 J : {1,3})
		{
			const bool bDesk = J==(bCafe ? 1 : 3);
			const FVector Center(688.+900.*J,-S*151.,bDesk ? 105. : 153.);
			auto* Cabinet = Set.Block(Lane+Center,{bDesk ? 308. : 263.,bDesk ? 57. : 40.,bDesk ? 205. : 185.},Black,true);
			Cabinet->SetVisibility(false);
			Cabinet->SetCastShadow(false);
		}
		auto* End = Piece(WingModels[26+I],Lane,Mirror);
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
			auto* Wall = Piece(WingModels[14+Number-1],Axis,Mirror);
			Slot(Wall,TEXT("MI_Parete"),J==1 ? Pale : Lining);
			Slot(Wall,TEXT("MI_Tela"),J==2 ? Deep : FeltBack);
			Slot(Wall,TEXT("MI_Legno"),Slats);
			Slot(Wall,TEXT("MI_Miele"),LightOak);
			Slot(Wall,TEXT("MI_InOnda"),Number==1 ? Tally : Standby);
			Set.Label(TEXT("ON AIR"),Axis+FVector(-115,S*170.61,225),float(-90*S),10.5,53)->SetTextRenderColor(Ivory);
			Piece(WingModels[6+Number-1],Axis+FVector(0,0,320),Mirror);
			if (Number!=3 && Number!=6)
			{
				auto* Base = Set.Block(Axis+FVector(J%2 ? 394 : -298,S*129,22),{44,39,44},Black,true);
				Base->SetVisibility(false);
				Base->SetCastShadow(false);
			}
			if (Number!=6 && Number!=7)
			{
				const FVector Stand = Axis+FVector(-185,-S*177.63,.51);
				auto* Furniture = Piece(WingModels[Number==8 ? 5 : Number-1],Stand,FVector::OneVector,bCafe ? 180 : 0);
				if (Number==5)
				{
					// Bachelite lucida, ottone satinato e smalto vetrificato dell'interfono.
					Slot(Furniture,TEXT("MI_Schermo"),Grain(Enamel,{.008f,.013f,.017f},1.6f,1.6f,.29f,.08f));
					Slot(Furniture,TEXT("MI_Ottone"),Grain(Alloy,{.68f,.396f,.159f},3,4,.28f,.8f));
					Slot(Furniture,TEXT("MI_Petrolio"),Grain(Enamel,{.014f,.099f,.102f},2,2,.28f,.21f));
				}
				else if (Number==8)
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
			}
			else
			{
				auto* Graze = Set.Softbox(Axis+FVector(-182,-S*125,249),Axis+FVector(-175,-S*173,132),
					Number==6 ? Day : Amber,88,228,163,26);
				Graze->SetMaxDrawDistance(1740.f);
				Graze->SetMaxDistanceFadeRange(395.f);
			}
			// Centri effettivi delle sospensioni. La quota arretrata riduce gli abbagli sui metalli.
			const FVector2D Centers[8][2] = {
				{{-151,-4},{225,18}}, {{-128,-11},{284,-1}}, {{-125,-25},{263,7}}, {{-163,-12},{247,-10}},
				{{-136,-8},{239,14}}, {{-141,-20},{271,3}}, {{-154,2},{244,-3}}, {{-145,-13},{260,0}}
			};
			for (const FVector2D& D : Centers[Number-1])
			{
				const FLinearColor Hue = D.X<0 ? Day : (bCafe ? FLinearColor(1.f,.815f,.652f) : FLinearColor(.84f,.925f,1.f));
				const float Flux = D.X<0 ? 491.f : 533.f;
				auto* Fill = Set.Light(Axis+FVector(D.X,-S*D.Y,bLight ? 224 : 248),Hue,
					bLight ? Flux*1.25f : Flux,bLight ? 499 : 469);
				Fill->SetMaxDrawDistance(bLight ? 7050.f : 3980.f);
				Fill->SetMaxDistanceFadeRange(810.f);
			}
			auto* Wash = Set.Softbox(Axis+FVector(188,-S*64,257),Axis+FVector(188,-S*172,147),
				bCafe ? Day : FLinearColor(.874f,.946f,1.f),176,278,168,39);
			Wash->SetMaxDrawDistance(2030.f);
			Wash->SetMaxDistanceFadeRange(472.f);
			auto* Bounce = Set.Softbox(Axis+FVector(-298,S*78,250),Axis+FVector(-312,S*168,127),
				bCafe ? Day : FLinearColor(.677f,.837f,1.f),161,281,84,38,true);
			Bounce->SetMaxDrawDistance(1480.f);
			Bounce->SetMaxDistanceFadeRange(464.f);
		}
		const FVector Arrival = Lane+FVector(3695,0,bCafe ? 292 : 259);

		Set.Label(bCafe ? TEXT("RISTORO") : TEXT("CABINA"),Arrival+FVector(-5.18,0,-1),180,21,141)->SetTextRenderColor(Ivory);
		Set.Softbox(Arrival-FVector(167,0,44),Arrival,Day,157,273,120,36);
		Set.Light(Lane+FVector(3642,0,177),bCafe ? Amber : Day,bCafe ? 456 : 352,298);
	}
	UE_LOG(LogVoxShow, Display, TEXT("ali: 28 modelli Nanite unici, 6 postazioni, 8 soffitti"));
	return true;
}
