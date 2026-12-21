#include "VoxRoomDresser.h"

// Coordinate in cm rispetto al piede del setto.
// I due corridoi e la regia mantengono le proprie finiture.
bool DressVoxFoyer(FVoxRoomDresser& Set, FVector O, double Entry, double Portal, UMaterialInterface* Stone)
{
	auto FinishMap = [](const TCHAR* Family)
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Materiali/M_VoxFoyer%s.M_VoxFoyer%s"), Family, Family);
		return LoadObject<UMaterialInterface>(nullptr,*Path);
	};
	auto* Wood = FinishMap(TEXT("Radica"));
	auto* Alloy = FinishMap(TEXT("Brunito"));
	auto* Diffuser = FinishMap(TEXT("Opalina"));
	auto* Twill = FinishMap(TEXT("Saia"));
	auto* Serpentine = FinishMap(TEXT("Verde"));
	auto* Limestone = FinishMap(TEXT("Rosso"));
	auto* Onyx = FinishMap(TEXT("Onice"));
	if (!Wood || !Alloy || !Diffuser || !Twill || !Serpentine || !Limestone || !Onyx) { return false; }
	const double Back = Entry+250.;
	const double Mid = (Back+Portal-10.)*.5;
	const double Length = Portal-10.-Back;
	const FLinearColor Day(1.f,.827f,.65f), Warm(1.f,.55f,.267f);
	auto* Felt = Set.Grain(Set.Wool,{.042f,.086f,.11f},1,1);
	auto* Velvet = Set.Grain(Twill,{.56f,.114f,.049f},1.5f,1.5f);
	Velvet->SetScalarParameterValue(TEXT("Roughness"),.83f);
	auto* Gold = Set.Grain(Twill,{.76f,.37f,.089f},6.25f,6.25f);
	Gold->SetScalarParameterValue(TEXT("Roughness"),.79f);
	auto* Accent = Set.Grain(Set.Wool,{.023f,.126f,.13f},1,1);
	auto* Oak = Set.Grain(Wood,{.442f,.218f,.107f},.91f,2.22f);
	auto* Walnut = Set.Grain(Wood,{.264f,.117f,.057f},.91f,2.22f);
	Walnut->SetScalarParameterValue(TEXT("Roughness"),.375f);
	auto* Brass = Set.Grain(Alloy,{.81f,.476f,.17f},3.12f,3.12f);
	Brass->SetScalarParameterValue(TEXT("Roughness"),.33f);
	Brass->SetScalarParameterValue(TEXT("Metallic"),.72f);
	auto* Bronze = Set.Grain(Alloy,{.145f,.086f,.056f},2.65f,2.65f);
	Bronze->SetScalarParameterValue(TEXT("Roughness"),.39f);
	Bronze->SetScalarParameterValue(TEXT("Metallic"),.74f);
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
	auto Polish = [&](UMaterialInterface* Surface,FLinearColor Color,float Span,float Roughness)
	{
		auto* Material = Set.Grain(Surface,Color,1.f/Span,1.f/Span);
		Material->SetScalarParameterValue(TEXT("Roughness"),Roughness);
		Material->SetScalarParameterValue(TEXT("Specular"),.393f);
		return Material;
	};

	// UV in metri. Il verde è tagliato in pianta, il rosso e l'onice seguono
	// lo sviluppo dei nastri e il bordo. Ogni pietra ha una lucidatura propria.
	auto* Inlay = Item(TEXT("SM_Seminato"),{Mid,0,0});
	// Un solo taglio da 672 × 312 cm sopra un'impronta di 662 × 298 cm.
	auto* Slab = Set.Grain(Serpentine,{.79f,.77f,.81f},1.f/6.72f,1.f/3.12f);
	Slab->SetScalarParameterValue(TEXT("Roughness"),.307f);
	Slab->SetScalarParameterValue(TEXT("Specular"),.393f);
	Slot(Inlay,TEXT("MI_Petrolio"),Slab);
	Slot(Inlay,TEXT("MI_Ocra"),Polish(Onyx,{.83f,.445f,.14f},.76f,.264f));
	Slot(Inlay,TEXT("MI_Argilla"),Polish(Limestone,{.91f,.86f,.86f},1.28f,.352f));
	Slot(Inlay,TEXT("MI_Avorio"),Polish(Onyx,{.881f,.921f,.998f},.57f,.312f));
	Slot(Inlay,TEXT("MI_InOnda"),Set.Grain(Set.Wool,{.317f,.074f,.034f},1,1));
	Inlay->SetCastShadow(false);
	Box({Portal,0,.1},{4,496,.2},Brass);
	// Il fregio di SM_Imbotte posa sulle due facce del muro. Alla quota
	// dell'opale (304 cm) il raccordo con i profili laterali è a X Portal-16.
	auto* Arch = Item(TEXT("SM_Imbotte"),{Portal,0,0},90);
	Slot(Arch,TEXT("MI_Opale"),Edge);
	// Ogni estremità segue il taglio della sua traversa. Il vetro sporge
	// di 11 mm dal noce a entrambi gli angoli. Quote dal muro grezzo.
	auto Rail = [&](double Side, double Y, double Z, double Width, double Height,
	                UMaterialInterface* Material, bool bLip)
	{
		const double Start = Back + (bLip ? 17. : 15.9);
		const double End = Portal - (bLip ? 16. : 14.9);
		Box({(Start+End)*.5,Side*Y,Z},{End-Start,Width,Height},Material);
	};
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
		// Battiscopa a filo del rovere e cornici a filo della nuova traversa.
		Box({Mid-1.25,S*308,7},{Length-2.5,4,14},Walnut);
		Box({Mid-1.25,S*305.675,12},{Length-2.5,.65,1.24},Brass);
		Rail(S,302,309,16,14,Walnut,false);
		Rail(S,293.45,304,1.1,1.36,Edge,true);
		Rail(S,294.9,300.5,1.8,3,Walnut,false);
		Rail(S,294.,298,3.6,2,Black,true);
		for (int32 I=1; I<=8; ++I)
		{
			Box({Back+I*Length/9.,S*309.8,158},{.48,.46,288},Black);
		}
		Box({Portal-11.25,S*289.25,136.5},{2.5,41.5,273},Oak);
		Box({Portal-13.125,S*285,142.75},{1.25,2.2,260.5},Brass);
		Box({Portal-13.875,S*297,142.75},{2.75,3.6,260.5},Walnut);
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
	auto* Pillow = Set.Grain(Twill,{.028f,.16f,.164f},1.5f,1.5f);
	Pillow->SetScalarParameterValue(TEXT("Roughness"),.82f);
	Slot(Sofa,TEXT("MI_Petrolio"),Pillow);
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
	Slot(Counter,TEXT("MI_Ceramica"),Polish(Stone,{.84f,.783f,.661f},1.4f,.318f));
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
	auto* Glass = Set.Grain(Diffuser,{.068f,.174f,.181f},1,1);
	Glass->SetScalarParameterValue(TEXT("Roughness"),.293f);
	Glass->SetScalarParameterValue(TEXT("Glow"),.135f);
	Glass->SetScalarParameterValue(TEXT("Specular"),.395f);
	// Le lettere sono parte del sopraluce. Sul fondo fumé la O resta una
	// gemma di lacca rossa, con il resto del disegno in ottone chiaro.
	auto* Smoke = Set.Grain(Diffuser,{.025f,.071f,.082f},.93f,1);
	Smoke->SetScalarParameterValue(TEXT("Roughness"),.352f);
	Smoke->SetScalarParameterValue(TEXT("Glow"),.10f);
	auto* Lettering = Set.Grain(Alloy,{.98f,.716f,.391f},3.12f,3.12f);
	Lettering->SetScalarParameterValue(TEXT("Metallic"),.55f);
	Lettering->SetScalarParameterValue(TEXT("Roughness"),.365f);
	Slot(Frame,TEXT("MI_Smalto"),Smoke);
	Slot(Frame,TEXT("MI_Avorio"),Lettering);
	Slot(Frame,TEXT("MI_Ocra"),Lettering);
	Slot(Frame,TEXT("MI_InOnda"),Set.Finish({.638f,.067f,.018f},.195f,.26f));
	Slot(Frame,TEXT("MI_Opale"),Glass);
	Slot(Frame,TEXT("MI_Schermo"),Black);
	Slot(Frame,TEXT("MI_Metallo"),Bronze);
	Slot(Frame,TEXT("MI_Miele"),Edge);
	for (int32 I=0; I<2; ++I)
	{
		const double S = I ? -1. : 1.;
		// Distanza dal piano mediano al perno delle boccole, in cm.
		auto* Leaf = Item(TEXT("SM_AntaIngresso"),{Pivot-6.1,S*102.18,0},-90,true,{S,1,1});
		Slot(Leaf,TEXT("MI_Opale"),Glass);
		Slot(Leaf,TEXT("MI_Schermo"),Black);
		Slot(Leaf,TEXT("MI_Metallo"),Bronze);
		Set.Entrance[I] = Leaf;
		Box({Back+7.9,S*233,161},{2.4,5.3,159},Walnut);
		Box({Back+9.7,S*233,161},{2.3,2.4,144},Edge);
	}
	Set.Softbox(O+FVector(Back+139,0,256),O+FVector(Back,0,139),Day,183,354,274,96);

	// Vestibolo chiuso, con parete di vetro diffusore e pedana scanalata.
	// L'intradosso termina sul muro. Il fregio sopra le ante appartiene
	// al telaio fisso. I pannelli inferiori si attestano alla sua base.
	Box({Entry+115,0,315},{230,422,10},Ink);
	Box({Entry+124,0,308.75},{156,278,2.5},Milk);
	// La lastra piombata è retroilluminata, con una tinta diversa per
	// ogni famiglia di tessere. Il sole resta visibile dietro alle ante.
	auto* Dawn = Item(TEXT("SM_Bussola"),{Entry+.1,0,0},-90);
	auto Pane = [&](FName Name,FLinearColor Hue,float Power)
	{
		Slot(Dawn,Name,Set.Finish(Hue,Power,.3f));
	};
	Pane(TEXT("MI_Metallo"),{.013f,.021f,.028f},0);
	Pane(TEXT("MI_Schermo"),{.017f,.044f,.094f},.24f);
	Pane(TEXT("MI_Petrolio"),{.018f,.154f,.181f},.4f);
	Pane(TEXT("MI_Smalto"),{.047f,.394f,.425f},.54f);
	Pane(TEXT("MI_Parete"),{.18f,.44f,.61f},.65f);
	Pane(TEXT("MI_Argilla"),{.63f,.114f,.064f},.51f);
	Pane(TEXT("MI_Miele"),{1.f,.335f,.072f},.76f);
	Pane(TEXT("MI_Ocra"),{.99f,.625f,.135f},.98f);
	Pane(TEXT("MI_Avorio"),{.99f,.814f,.495f},1.01f);
	Pane(TEXT("MI_Opale"),{1.f,.825f,.432f},2.05f);
	for (double S : {-1.,1.})
	{
		Box({Back-21.25,S*157.5,111},{2.5,107,222},Walnut);
		Box({Back-23.1,S*109,111},{1.2,2.4,222},Brass);
		Box({Entry+116.25,S*206,8},{222.5,7,16},Walnut);
	}
	Box({Entry+126,0,.12},{157,242,.23},Black);
	for (int32 I=-12; I<=12; ++I)
	{
		Box({Entry+126+6.*I,0,.29},{2.5,238,.18},Felt);
	}
	Set.Softbox(O+FVector(Entry+115,0,285),O+FVector(Entry+115,0,0),Day,287,321,163,165);
	return true;
}
