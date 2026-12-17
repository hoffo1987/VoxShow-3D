#include "VoxRoomDresser.h"

// Coordinate in cm rispetto al piede del setto.
// I due corridoi e la regia mantengono le proprie finiture.
void DressVoxFoyer(FVoxRoomDresser& Set, FVector O, double Entry, double Portal, UMaterialInterface* Stone)
{
	const double Back = Entry+250.;
	const double Mid = (Back+Portal-10.)*.5;
	const double Length = Portal-10.-Back;
	const FLinearColor Day(1.f,.827f,.65f), Warm(1.f,.55f,.267f);
	auto* Felt = Set.Grain(Set.Wool,{.042f,.086f,.11f},1,1);
	auto* Velvet = Set.Grain(Set.Wool,{.46f,.099f,.041f},1,1);
	auto* Gold = Set.Grain(Set.Wool,{.64f,.30f,.067f},3,3);
	auto* Accent = Set.Grain(Set.Wool,{.023f,.126f,.13f},1,1);
	auto* Oak = Set.Grain(Set.Timber,{.28f,.111f,.048f},1.24f,1.4f);
	auto* Walnut = Set.Grain(Set.Timber,{.155f,.062f,.031f},1.1f,1.32f);
	auto* Brass = Set.Grain(Set.Satin,{.59f,.301f,.086f},2.4f,2.4f);
	Brass->SetScalarParameterValue(TEXT("Roughness"),.36f);
	Brass->SetScalarParameterValue(TEXT("Metallic"),.63f);
	auto* Chalk = Set.Finish({.88f,.773f,.584f},.39f,.39f);
	auto* Amber = Set.Finish({.88f,.338f,.033f},.65f,.4f);
	auto* Red = Set.Finish({.80f,.031f,.012f},.85f,.28f);
	auto* Tungsten = Set.Finish({1.f,.615f,.316f},2.75f);
	auto* Milk = Set.Finish({.91f,.721f,.502f},1.64f);
	auto* Edge = Set.Finish({.924f,.525f,.289f},1.24f);
	auto* Black = Set.Finish({.011f,.023f,.027f},0,.53f);
	auto* Ink = Set.Grain(Set.PanelFabric,{.021f,.046f,.06f},1,1);
	auto* Reveal = Set.Grain(Set.PanelFabric,{.056f,.118f,.137f},1,1);

	auto Slot = [](UStaticMeshComponent* Piece, FName Name, UMaterialInterface* Mat)
	{
		const int32 N = Piece->GetMaterialIndex(Name);
		if (N >= 0) { Piece->SetMaterial(N,Mat); }
	};
	auto Box = [&](FVector At,FVector Size,UMaterialInterface* Material)
	{
		return Set.Block(O+At,Size,Material);
	};
	auto Item = [&](FName Model,FVector At,float Yaw=0.f,bool bBody=false,FVector Scale=FVector::OneVector)
	{
		auto* Part = Set.Prop(Model,O+At,Yaw,bBody,Scale);
		Slot(Part,TEXT("MI_Noce"),Walnut);
		Slot(Part,TEXT("MI_Legno"),Oak);
		Slot(Part,TEXT("MI_Ottone"),Brass);
		Slot(Part,TEXT("MI_Opale"),Milk);
		Slot(Part,TEXT("MI_Tela"),Felt);
		Slot(Part,TEXT("MI_Parete"),Felt);
		Slot(Part,TEXT("MI_Petrolio"),Accent);
		return Part;
	};
	auto Logo = [&](FVector At, float Yaw, double Scale)
	{
		auto* Mark = Item(TEXT("SM_VoxShow"),At,Yaw,false,FVector(Scale));
		Slot(Mark,TEXT("MI_Avorio"),Chalk);
		Slot(Mark,TEXT("MI_Ceramica"),Chalk);
		Slot(Mark,TEXT("MI_InOnda"),Red);
		Slot(Mark,TEXT("MI_Ocra"),Amber);
	};
	auto Polish = [&](FLinearColor Color,float Rate)
	{
		auto* Material = Set.Grain(Stone,Color,Rate,Rate);
		Material->SetScalarParameterValue(TEXT("Roughness"),.318f);
		return Material;
	};

	// Il seminato gira attorno al nastro color ruggine del tappeto dello studio.
	// Le facce hanno UV in metri, salvo la trama da 24 cm del rivestimento.
	auto* Inlay = Item(TEXT("SM_Seminato"),{Mid,0,0});
	Slot(Inlay,TEXT("MI_Petrolio"),Polish({.042f,.114f,.15f},.2f));
	Slot(Inlay,TEXT("MI_Ocra"),Polish({.99f,.505f,.098f},.2f));
	Slot(Inlay,TEXT("MI_Argilla"),Polish({.694f,.145f,.065f},.833f));
	Slot(Inlay,TEXT("MI_Avorio"),Polish({.99f,.98f,.95f},.833f));
	Slot(Inlay,TEXT("MI_InOnda"),Set.Grain(Set.Wool,{.317f,.074f,.034f},1,1));
	Inlay->SetCastShadow(false);
	Box({Portal,0,.1},{4,496,.2},Brass);
	// La volta a spigoli raggiati copre il bordo del vano. Le spalle e
	// l'architrave in legno riempiono anche gli angoli dietro al raccordo.
	auto* Arch = Item(TEXT("SM_Imbotte"),{Portal,0,0},90);
	Slot(Arch,TEXT("MI_Opale"),Edge);
	Box({Portal,0,293},{20.5,540,54},Walnut);
	Box({Portal-10.7,0,284},{1.4,540,1.5},Brass);
	Box({Portal-10.7,0,301},{1.4,540,1.5},Brass);
	Box({Mid,0,318},{Length,620,3.8},Ink);
	auto* Cloud = Item(TEXT("SM_NuvolaIngresso"),{Mid+38,0,315});
	Slot(Cloud,TEXT("MI_Petrolio"),Felt);
	// La falegnameria, i due diffusori laterali e i rilievi sono dimensionati
	// sulle pareti del foyer e condividono l'origine del seminato.
	auto* Joinery = Item(TEXT("SM_Quinte"),{Mid,0,0});
	Slot(Joinery,TEXT("MI_Opale"),Edge);
	auto* Record = Item(TEXT("SM_Solchi"),{Mid,0,0});
	Slot(Record,TEXT("MI_Metallo"),Black);
	Slot(Record,TEXT("MI_Opale"),Chalk);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	for (double S : {-1.,1.})
	{
		// Battiscopa, giunto scuro, taglio luminoso e fianchi a doghe.
		Box({Mid,S*308,7},{Length,4,14},Walnut);
		Box({Mid,S*305.8,12},{Length,.65,1.24},Brass);
		Box({Mid,S*302,309},{Length,16,14},Walnut);
		Box({Mid,S*293.5,304},{Length,1.2,1.36},Edge);
		Box({Mid,S*294.,298},{Length,3.6,2},Black);
		for (int32 I=1; I<=8; ++I)
		{
			Box({Back+I*Length/9.,S*309.8,158},{.48,.46,288},Black);
		}
		Box({Portal-11,S*289,155},{3,41,306},Oak);
		Box({Portal-13,S*285,158},{1.5,2.2,291},Brass);
		Box({Portal-14,S*297,158},{2.5,3.6,291},Walnut);
		// I due imbocchi mantengono lo spazio utile anche a braccio esteso.
		Box({-4,S*232,153},{7.,2.2,276},Brass);
		Box({-5,S*226,159},{5.,1.26,212},Edge);
		Box({-3.1,S*108,160},{3.,1.,118},Brass);
		// Al rientro la sagoma del portone indica il passaggio centrale.
		Box({Portal+11.5,S*455,161},{3,247,153},Ink);
		Set.Softbox(O+FVector(Portal+124,S*455,250),O+FVector(Portal+15,S*455,147),Day,147,251,151,38);
	}
	// Insegna sospesa sul fondale di feltro, con la O a mirino del gioco 2D.
	Box({-1.6,0,6},{3.2,520,12},Walnut);
	Box({-3.3,0,11.2},{.55,520,1},Brass);
	Box({-2.,0,311},{4.,520,18},Walnut);
	Box({-3.,0,300},{3.,465,1.3},Edge);
	Box({-1.,0,159},{2.,446,282},Reveal);
	Logo({-2.2,0,165},90,1.03);
	Item(TEXT("SM_Caffe"),{-2.19,-169,166},90,false,FVector(.571));
	Item(TEXT("SM_Pellicola"),{-2.19,169,166},90,false,FVector(.571));

	// Salotto e tavola da lettura, fuori dal passaggio tra portone e bivio.
	auto* Sofa = Item(TEXT("SM_Salotto"),{-677,-265,0},0,true);
	Slot(Sofa,TEXT("MI_Ocra"),Velvet);
	Slot(Sofa,TEXT("MI_Tela"),Gold);
	Item(TEXT("SM_TavoloLettura"),{-642,-171,0},-12,true);
	Item(TEXT("SM_Felce"),{-499,-261,0},-35,true);
	// Il lago visto dallo studio diventa un trittico in legno intarsiato.
	auto* Lake = Item(TEXT("SM_Tramonto"),{-683,-308,176});
	Slot(Lake,TEXT("MI_Avorio"),Set.Finish({.99f,.832f,.56f},.12f));
	Slot(Lake,TEXT("MI_Argilla"),Set.Finish({.60f,.12f,.069f}));
	Slot(Lake,TEXT("MI_Miele"),Set.Finish({.94f,.288f,.067f}));
	Slot(Lake,TEXT("MI_Ocra"),Set.Finish({.99f,.55f,.108f}));
	Slot(Lake,TEXT("MI_Schermo"),Black);
	Slot(Lake,TEXT("MI_Parete"),Set.Finish({.102f,.093f,.163f}));
	Slot(Lake,TEXT("MI_Petrolio"),Set.Finish({.021f,.10f,.121f}));
	Slot(Lake,TEXT("MI_Smalto"),Set.Finish({.057f,.287f,.281f}));
	// Banco. Spazio per passare dietro e vedere le finiture anche da vicino.
	auto* Counter = Item(TEXT("SM_BancoIngresso"),{-652,197,0},180,true);
	Slot(Counter,TEXT("MI_Ceramica"),Polish({.84f,.783f,.661f},1.43f));
	auto* Lamp = Item(TEXT("SM_LampadaIngresso"),{-591,197,104},180);
	Slot(Lamp,TEXT("MI_Opale"),Tungsten);
	Set.Light(O+FVector(-591,197,141),Warm,107,195);
	Item(TEXT("SM_Accordo"),{-648,309,191},180);
	auto* Music = Item(TEXT("SM_Partitura"),{-842,308,176},180);
	Slot(Music,TEXT("MI_Petrolio"),Felt);
	Item(TEXT("SM_Ficus"),{-962,244,0},148,true);
	Set.Softbox(O+FVector(-670,-191,263),O+FVector(-672,-293,125),Warm,244,320,246,61);
	Set.Softbox(O+FVector(-638,158,279),O+FVector(-648,297,171),Warm,177,278,206,49);
	for (double X : {Mid-155,Mid+169})
	{
		Set.Softbox(O+FVector(X,0,285),O+FVector(X,0,10),Day,bLight ? 590 : 475,611,328,241,true);
	}

	// Il perno di ciascuna anta resta sulla soglia, anche quella specchiata.
	const double Pivot = Back+4.55;
	auto* Frame = Item(TEXT("SM_Portone"),{Pivot,0,0},-90);
	// La lastra cannettata è opalina. A luce radente si devono ancora
	// distinguere le coste dal fermavetro e dai traversi in ottone.
	auto* Glass = Set.Finish({.137f,.272f,.288f},.24f,.225f);
	Glass->SetScalarParameterValue(TEXT("Metallic"),.15f);
	Slot(Frame,TEXT("MI_Opale"),Glass);
	Slot(Frame,TEXT("MI_Schermo"),Black);
	Logo({Pivot+7.61,0,260},-90,.664);
	for (int32 I=0; I<2; ++I)
	{
		const double S = I ? -1. : 1.;
		auto* Leaf = Item(TEXT("SM_AntaIngresso"),{Pivot,S*102.18,0},-90,true,{S,1,1});
		Slot(Leaf,TEXT("MI_Opale"),Glass);
		Set.Entrance[I] = Leaf;
		Box({Back+7.9,S*233,161},{2.4,5.3,159},Walnut);
		Box({Back+9.7,S*233,161},{2.3,2.4,144},Edge);
	}
	Box({Back+3,0,.05},{15.,205,.1},Brass);
	Set.Softbox(O+FVector(Back+139,0,256),O+FVector(Back,0,139),Day,244,354,274,96);

	// Vestibolo chiuso, con parete di vetro diffusore e pedana scanalata.
	Box({Entry+125,0,315},{250,422,10},Ink);
	Box({Entry+124,0,309},{156,278,3},Milk);
	Box({Back-21,0,265},{3,421,86},Walnut);
	Box({Back-23,0,226},{1.4,421,2.4},Brass);
	Box({Back-23,0,233},{1.4,421,1.3},Edge);
	Box({Entry+1,0,153},{2,395,267},Walnut);
	auto* Sky = Set.Finish({.256f,.357f,.495f},.8f,.42f);
	for (int32 I=-3; I<=3; ++I)
	{
		Box({Entry+2.6,54.*I,156},{2,51,249},Sky);
		Box({Entry+4,54.*I,117},{2,54,4},Walnut);
	}
	for (double S : {-1.,1.})
	{
		Box({Back-21,S*157,111},{3,106,222},Walnut);
		Box({Back-23,S*109,111},{1.4,2.4,222},Brass);
		Box({Entry+121,S*206,8},{232,7,16},Walnut);
	}
	Box({Entry+126,0,.12},{157,242,.23},Black);
	for (int32 I=-12; I<=12; ++I)
	{
		Box({Entry+126+6.*I,0,.29},{2.5,238,.18},Felt);
	}
	Set.Softbox(O+FVector(Entry+115,0,285),O+FVector(Entry+115,0,0),Day,445,321,163,165);
}
