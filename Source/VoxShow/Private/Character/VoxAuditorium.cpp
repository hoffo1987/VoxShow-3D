#include "VoxAuditorium.h"
#include "VoxRoomDresser.h"
#include "VoxStudioProp.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Math/RotationMatrix.h"
#include "Scene/VoxCinema.h"
#include "Scene/VoxScreen.h"

bool DressVoxCinema(FVoxRoomDresser& Set, UWorld* World, const FVector& Booth)
{
	using namespace VoxAuditorium;
	const FVector Delta = Booth - PlanBooth;
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	TGuardValue<bool> TagCinema(Set.bCinemaLighting,true);
	const FLinearColor Honey(1.f,.68f,.44f), Sky(.53f,.68f,1.f);
	auto Load = [](const TCHAR* Name)
	{
		return LoadObject<UMaterialInterface>(nullptr,*FString::Printf(TEXT("/Game/VoxShow/Materiali/%s.%s"),Name,Name));
	};
	auto* Velour = Load(TEXT("M_VoxVelluto"));
	auto* Weave = Load(TEXT("M_VoxDamasco"));
	auto* ScreenBase = Load(TEXT("M_VoxTelaCinema"));
	if (!Velour || !Weave || !ScreenBase) { return false; }
	auto* Steel = Set.Grain(Set.Satin,{.145f,.156f,.164f},2,2);
	Steel->SetScalarParameterValue(TEXT("Metallic"),.68f);
	Steel->SetScalarParameterValue(TEXT("Roughness"),.42f);
	auto* Brushed = Set.Grain(Set.Satin,{.46f,.48f,.5f},1,2);
	Brushed->SetScalarParameterValue(TEXT("Metallic"),.74f);
	Brushed->SetScalarParameterValue(TEXT("Roughness"),.32f);
	// Lo stesso tono di metallo caldo sulle minuterie, lasciando in acciaio
	// i profili lunghi, le porte e le parti strutturali del soffitto.
	auto* SatinTrim = Set.Grain(Set.Satin,{.273f,.225f,.165f},1.6f,2.4f);
	SatinTrim->SetScalarParameterValue(TEXT("Metallic"),.68f);
	SatinTrim->SetScalarParameterValue(TEXT("Roughness"),.395f);
	auto* Smoked = Set.Finish({.004f,.007f,.011f},0,.22f);
	auto* Glass = UMaterialInstanceDynamic::Create(Set.Glass,Set.Stage);
	Glass->SetVectorParameterValue(TEXT("Tint"),FLinearColor(.059f,.089f,.108f));
	Glass->SetScalarParameterValue(TEXT("Roughness"),.088f);
	auto* Veneer = Set.Grain(Set.CinemaWood,{.141f,.077f,.044f},.8f,1.23f);
	auto* Walnut = Set.Grain(Set.CinemaWood,{.094f,.046f,.024f},.94f,1.1f);
	auto* Oak = Set.Grain(Set.CinemaWood,{.189f,.094f,.05f},1,1);
	auto* Drape = Set.Grain(Velour,{.033f,.042f,.048f},.61f,.61f);
	// Il petrolio compare nel risvolto della fodera e sul bordo della corsia.
	auto* CartonPrint = Set.Finish({.178f,.0345f,.014f},0,.71f);
	const FLinearColor SeatColor(.152f,.033f,.0178f);
	auto* FacingCloth = Set.Grain(Set.Wool,{.025f,.047f,.055f},1.16f,1.16f);
	auto* Felt = Set.Grain(Set.Wool,{.029f,.045f,.050f},1,1);
	auto* Inset = Set.Grain(Weave,{.081f,.106f,.112f},.21f,.21f);
	auto* Graphite = Set.Grain(Set.CinemaFibre,{.054f,.075f,.081f},.37f,.37f);
	// Il cubo del pavimento ha una UV intera per faccia. Su forme e
	// dimensioni diverse manteniamo sempre 72 cm per campione di bouclé.
	auto Carpet = [&](float Length,float Depth)
	{
		auto* Mat=Set.Grain(Set.CinemaCarpet,{.031f,.039f,.046f},Length/72.f,Depth/72.f);
		Mat->SetScalarParameterValue(TEXT("Roughness"),.92f);
		return Mat;
	};
	auto* RowCarpet=Carpet(Pitch,774.f);
	auto* Runner = Set.Grain(Set.CinemaCarpet,{.026f,.047f,.058f},.334f,.334f);
	for (auto* Cloth : {Drape,Inset,Runner}) { Cloth->SetScalarParameterValue(TEXT("Roughness"),.92f); }
	auto* Binding = Set.Grain(Set.Wool,{.058f,.088f,.112f},.72f,.72f);
	auto* Canopy = Set.Grain(Set.CinemaFibre,{.074f,.09f,.099f},.29f,.29f);
	for (auto* Panel : {Graphite,Canopy}) { Panel->SetScalarParameterValue(TEXT("Roughness"),.837f); }
	auto* Seam = Set.Grain(Set.Wool,{.265f,.078f,.037f},1,1);
	auto* Rubber = Set.Grain(Set.CinemaPaint,{.019f,.023f,.026f},1.88f,1.88f);
	Rubber->SetScalarParameterValue(TEXT("Roughness"),.62f);
	auto* Night = Set.Finish({.024f,.03f,.043f});
	auto* Ink = Set.Finish({.005f,.006f,.009f});
	auto* Milk = Set.Finish({1.f,.80f,.58f},2.1f,.55f,TEXT("HouseDiffuser"));
	auto* Indirect = Set.Finish({.779f,.844f,.881f},.68f,.65f,TEXT("HouseCove"));
	auto* SideLamp = Set.Finish({1.f,.59f,.315f},2.f,.62f,TEXT("HouseSconce"));
	auto* Guide = Set.Finish({1.f,.57f,.30f},.83f,.68f,TEXT("HouseStep"));
	auto* Ice = Set.Finish({.65f,.80f,1.f},.03f,.4f,TEXT("HouseOptic"));
	auto* Teal = Set.Finish({.018f,.155f,.083f},.5f,.7f,TEXT("HouseExit"));
	// Telo a riposo color perla, senza immagini o marchi.
	auto* Standby = Set.Finish({.34f,.351f,.366f},.52f,.96f);
	auto Box = [&](FVector P,FVector Size,UMaterialInterface* Material,bool Solid=false)
	{
		return Set.Block(Delta+P,Size,Material,Solid);
	};
	auto Floor = [&](double X,double Y,double Z,double L,double W,UMaterialInterface* Mat)
	{
		auto* Part = Box({X,Y,Z-12},{L,W,24},Mat,true);
		Part->CanCharacterStepUpOn = ECB_Yes;
	};
	auto Label = [&](const FString& Caption,FVector P,double Angle,double Height,double Max)
	{
		auto* T = Set.Label(*Caption,Delta+P,Angle,Height,Max);
		T->SetTextRenderColor(FColor(226,219,201));
		T->ComponentTags.Add(TEXT("CinemaLabel"));
		T->SetCullDistance(Height<9 ? 840 : 2600);
		return T;
	};
	auto Finish = [&](UStaticMeshComponent* Item, UMaterialInterface* Cloth)
	{
		Item->SetMaterialByName(TEXT("MI_Petrolio"),Cloth);
		Item->SetMaterialByName(TEXT("MI_Parete"),Felt);
		Item->SetMaterialByName(TEXT("MI_Noce"),Walnut);
		Item->SetMaterialByName(TEXT("MI_Legno"),Oak);
		Item->SetMaterialByName(TEXT("MI_Ottone"),Steel);
		Item->SetMaterialByName(TEXT("MI_Ocra"),Seam);
		Item->SetMaterialByName(TEXT("MI_Tela"),Ink);
		Item->SetMaterialByName(TEXT("MI_Metallo"),Rubber);
		Item->SetMaterialByName(TEXT("MI_Opale"),Milk);
	};
	auto Detail = [&](FName Model,FVector P,float Yaw,UMaterialInterface* Fabric)
	{
		auto* Item = Set.Prop(Model,Delta+P,Yaw);
		Finish(Item,Fabric);
		return Item;
	};
	// Un gruppo per modello, compresa la collisione semplice delle sedute.
	auto Group = [&](FName Model,bool Solid,UMaterialInterface* Fabric)
	{
		auto* Batch = NewObject<UInstancedStaticMeshComponent>(Set.Stage,NAME_None,RF_Transient);
		Batch->SetupAttachment(Set.Stage->GetRootComponent());
		Batch->SetRelativeLocation(Delta);
		Batch->SetStaticMesh(Set.Models.FindChecked(Model));
		Batch->SetCanEverAffectNavigation(false);
		Batch->SetGenerateOverlapEvents(false);
		Batch->SetCollisionEnabled(Solid ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
		Batch->SetCollisionResponseToAllChannels(ECR_Ignore);
		if (Solid)
		{
			for (auto C : {ECC_Pawn,ECC_Camera,ECC_PhysicsBody}) { Batch->SetCollisionResponseToChannel(C,ECR_Block); }
			Batch->CanCharacterStepUpOn = ECB_No;
		}
		Finish(Batch,Fabric);
		return Batch;
	};
	// Quattro tagli della stessa impiallacciatura. La distribuzione è fissa,
	// così le venature rimangono identiche anche nel profilo leggero.
	UInstancedStaticMeshComponent* Chairs[4];
	for (int32 I=0;I<4;++I)
	{
		auto* Velvet=Set.Grain(Velour,SeatColor,.59f+.029f*I,.635f-.013f*I);
		Velvet->SetScalarParameterValue(TEXT("Roughness"),.92f);
		auto* ChairBack=Set.Grain(Set.CinemaWood,{.187f,.094f,.054f},.94f,1.14f);
		auto* Ply=Set.Grain(Set.CinemaWood,{.083f,.043f,.025f},1.14f,.95f);
		ChairBack->SetVectorParameterValue(TEXT("OffsetUV"),FLinearColor(.29f*I,.417f*I,0));
		Ply->SetVectorParameterValue(TEXT("OffsetUV"),FLinearColor(.15f*I,.321f*I,0));
		auto* Batch=Group(TEXT("SM_Fauteuil"),true,Velvet);
		Batch->SetMaterialByName(TEXT("MI_Legno"),ChairBack);
		Batch->SetMaterialByName(TEXT("MI_Noce"),Ply);
		Batch->SetMaterialByName(TEXT("MI_Alluminio"),SatinTrim);
		Batch->SetMaterialByName(TEXT("MI_Parete"),FacingCloth);
		Chairs[I]=Batch;
	}
	auto* Aprons = Group(TEXT("SM_FronteFila"),false,FacingCloth);
	auto* Markers = Group(TEXT("SM_FilaSala"),false,FacingCloth);
	Markers->SetMaterialByName(TEXT("MI_Ottone"),SatinTrim);
	Markers->SetMaterialByName(TEXT("MI_Opale"),Guide);
	// Il singolo UCX del gradino serve a camera e oggetti. Solo la capsula usa la rampa.
	auto* Treads = Group(TEXT("SM_Corsia"),true,Runner);
	Treads->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
	Treads->SetMaterialByName(TEXT("MI_Opale"),Guide);
	Treads->SetMaterialByName(TEXT("MI_Ocra"),Binding);
	// Involucro sotto la casa e raccordo alla scala del proiettore.
	Box({2270,0,-434},{40,2120,850},Ink,true);
	Box({3775,0,-12},{2970,2080,10},Night,true);
	Floor(2596.5,0,-836,613,2080,Carpet(613,2080));
	Floor(5167.5,0,-360,217,2080,Carpet(217,2080));
	auto* Crossing=Detail(TEXT("SM_PassatoiaSala"),{2352,0,-836},0,Runner);
	Crossing->SetMaterialByName(TEXT("MI_Ocra"),Binding);
	Crossing->SetMaterialByName(TEXT("MI_Metallo"),Steel);
	Crossing->SetMaterialByName(TEXT("MI_Alluminio"),SatinTrim);
	Box({5266,-696,-186},{20,688,348},Felt,true);
	Box({5266,402,-186},{20,1284,348},Felt,true);
	Box({5266,-296,-55},{20,112,92},Walnut,true);
	// La capsula può incastrarsi tra spigoli durante la risalita. Come per la scala
	// della cabina, per il solo passo raccordiamo i centri delle pedate. La camera
	// e gli oggetti continuano a incontrare il singolo gradino.
	auto Walkway = [&](FVector A,FVector B,double HalfWidth)
	{
		auto* Ramp=NewObject<UBoxComponent>(Set.Stage,NAME_None,RF_Transient);
		Ramp->SetupAttachment(Set.Stage->GetRootComponent());
		Ramp->SetCanEverAffectNavigation(false);
		Ramp->SetGenerateOverlapEvents(false);
		const FRotator Slope=(B-A).Rotation();
		Ramp->InitBoxExtent(FVector((B-A).Size()*.5,HalfWidth,8));
		Ramp->SetRelativeLocationAndRotation(Delta+(A+B)*.5-Slope.RotateVector(FVector(0,0,8)),Slope);
		Ramp->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Ramp->SetCollisionResponseToAllChannels(ECR_Ignore);
		Ramp->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
		Ramp->CanCharacterStepUpOn=ECB_Yes;
		Ramp->RegisterComponent();
	};
	// Il rivestimento della parete arriva fino a 9,90 m dall'asse. La scala
	// finisce allo zoccolo, così le due file di luci restano interamente a vista.
	constexpr double SideWidth=990.-862.;
	constexpr double SideY=862.+SideWidth*.5;
	for (double Y : {-SideY,0.,SideY})
	{
		Walkway({2903.-Pitch*.25,Y,-836},{5059.-Pitch*.25,Y,-360},Y==0 ? 88 : SideWidth*.5);
	}
	Walkway({5059.-Pitch*.25,0,-360},{5059.,0,-360},1040);
	// Gradoni. Ogni fila poggia su una pedana unica. Tre scale con due alzate da 17 cm.
	for (int32 Row=0;Row<Rows;++Row)
	{
		const double X = 2980.+Row*Pitch;
		const double Z = Chair(Row,0).Z;
		for (double S : {-1.,1.})
		{
			Floor(X,475*S,Z,Pitch,774,RowCarpet);
			Aprons->AddInstance(FTransform(FRotator(0,90,0),FVector(X-77.,475*S,Z)));
			for (int32 Step=0;Step<2;++Step)
			{
				const double SX=X-38.5+77*Step, H=Z-17.+17*Step;
				Treads->AddInstance(FTransform(FRotator(0,90,0),FVector(SX,SideY*S,H),FVector(SideWidth/176.,1,1)));
				Box({SX,1011*S,H-7.5},{77,42,19},Rubber,true);
				if (S>0) { Treads->AddInstance(FTransform(FRotator(0,90,0),FVector(SX,0,H))); }
			}
			const FString Letter = FString::Chr(TCHAR('A'+Row));
			Markers->AddInstance(FTransform(FRotator(0,S>0 ? 180. : 0.,0),FVector(X+13.,92.*S,Z)));
			Label(Letter,{X+13.,88.45*S,Z+28.},-90*S,13,16);
		}
		for (int32 N=0;N<Seats;++N)
		{
			const FVector At = Chair(Row,N);
			const int32 Cut=(N*3+Row+(N/3)*2+(Row/2)*2)%4;
			Chairs[Cut]->AddInstance(FTransform(FRotator(0,90,0),At));
			auto* Number = Label(FString::Printf(TEXT("%c%02d"),'A'+Row,N+1),At+FVector(28.69,0,73),0,4.6,12.7);
			Number->SetRelativeRotation(FRotator(-10,0,0));
			if (HasSnack(Row,N))
			{
				auto* Snack = Detail(TEXT("SM_Popcorn"),At+FVector(-8,0,49.68),N%2 ? 72 : 98,CartonPrint);
				Snack->SetRelativeRotation(FRotator(2.4,N%2 ? 72 : 98,-3.6));
				// Il secchiello pieno si prende diritto, senza l'inclinazione di lettura dei fogli.
				if (!Set.MakeLoose(Snack,TEXT("i popcorn"),EVoxMatter::Plastic,.175f)) { return false; }
			}
		}
	}
	int32 SeatCount=0;
	for (auto* Batch : Chairs)
	{
		Batch->RegisterComponent();
		SeatCount+=Batch->GetInstanceCount();
	}
	Aprons->RegisterComponent();
	Treads->RegisterComponent();
	Markers->RegisterComponent();
	// Pedana leggermente arcuata in due alzate, con battuta antiscivolo.
	Box({2325,0,-431},{65,1830,782},Ink,true);
	for (int32 Band=0;Band<3;++Band)
	{
		const double H=-828+Band*16.;
		auto* Edge=Set.Prop(TEXT("Cylinder"),Delta+FVector(2352,0,H),0,true,
			FVector(5.3-Band*.58,18.3-Band*.6,.16),Walnut);
		Edge->CanCharacterStepUpOn=ECB_Yes;
		Set.Prop(TEXT("Cylinder"),Delta+FVector(2352,0,H+7),0,false,
			FVector(5.309-Band*.58,18.309-Band*.6,.021),Band==2 ? Carpet(415,1710) : Rubber);
	}
	auto* Apron=Detail(TEXT("SM_Ribalta"),{2352,0,-836},-90,Felt);
	Apron->SetMaterialByName(TEXT("MI_Opale"),Guide);
	Apron->SetMaterialByName(TEXT("MI_Alluminio"),SatinTrim);
	auto* Curtain=Detail(TEXT("SM_TendaSala"),{2404,0,-788},-90,Drape);
	Curtain->SetRelativeScale3D(FVector(1,1,.985));
	auto* Portal=Detail(TEXT("SM_PortaleSala"),{2488,0,-788},-90,Felt);
	Portal->SetRelativeScale3D(FVector(1,1,1.055));
	Portal->SetMaterialByName(TEXT("MI_Opale"),Indirect);
	Detail(TEXT("SM_MascheraSala"),Screen,-90,Drape);
	Box(Screen-FVector(2,0,0),{1,Width,ScreenHeight},Ink);
	if (!Set.bPreview)
	{
		// Fra la parete del palco e il telo restano 42,5 cm. Chiudiamo il vano
		// fino alle quinte, perché un oggetto lanciato non finisca dietro la tela.
		const FBox Backing(FVector(2290,-915,-836),FVector(Screen.X,915,-17));
		auto* Stop = NewObject<UBoxComponent>(Set.Stage,NAME_None,RF_Transient);
		Stop->SetupAttachment(Set.Stage->GetRootComponent());
		Stop->SetCanEverAffectNavigation(false);
		Stop->SetGenerateOverlapEvents(false);
		Stop->InitBoxExtent(Backing.GetExtent());
		Stop->SetRelativeLocation(Delta+Backing.GetCenter());
		Stop->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Stop->SetCollisionResponseToAllChannels(ECR_Ignore);
		Stop->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
		Stop->RegisterComponent();
	}
	for (double S : {-1.,1.})
	{
		// Luce radente dal binario, con una seconda sorgente alla base del sipario.
		auto* Pleats=Set.Softbox(Delta+FVector(2536,584*S,-312),Delta+FVector(2430,811*S,-376),
			{1.f,.763f,.547f},275,508,41,343);
		Pleats->ComponentTags.Add(TEXT("CinemaFrontal"));
		auto* Skirt=Set.Softbox(Delta+FVector(2555,589*S,-712),Delta+FVector(2441,807*S,-615),
			{1.f,.641f,.409f},116,412,95,49);
		Skirt->ComponentTags.Add(TEXT("CinemaFrontal"));
	}
	// L'unica luce di proiezione viene dal rettangolo del telo. Il suo colore
	// viene campionato dal fotogramma, senza leggere il buffer della camera.
	auto* Spill = Set.Softbox(Delta+Screen+FVector(21,0,0),Delta+FVector(3960,0,-557),Sky,0,2860,1090,585,!bLight);
	Spill->ComponentTags.Add(TEXT("CinemaBounce"));
	Spill->SetSpecularScale(.29f);
	// Il margine sinistro del quadro è verso Y positivo. Sorgenti strette,
	// fuori dall'asse visivo, con la tinta del rispettivo terzo del fotogramma.
	for (double S : {-1.,1.})
	{
		auto* Wing=Set.Softbox(Delta+Screen+FVector(29,434*S,0),Delta+FVector(3020,907*S,-568),
			Sky,0,1420,246,511);
		Wing->ComponentTags.Add(S>0 ? TEXT("CinemaLeft") : TEXT("CinemaRight"));
		Wing->SetSpecularScale(.14f);
	}
	// Le campate seguono il dislivello della platea fino alla gola perimetrale.
	for (double S : {-1.,1.})
	{
		// Fra la spalla del portale (X <= 2541) e il montante (X >= 2822)
		// restano 281 cm per 225 cm di coprifilo. Il vano ha pareti e architrave
		// propri. L'UCX dei battenti chiusi blocca il passaggio a filo del muro.
		constexpr double DoorX=2682., HalfOpening=106., Lintel=-836.+247.;
		auto Wall = [&](double Left, double Right, double Bottom)
		{
			const double WidthCm=Right-Left, HeightCm=-17-Bottom;
			auto* Lining=Set.Grain(Set.Wool,{.035f,.043f,.054f},WidthCm/28.,HeightCm/28.);
			Box({(Left+Right)*.5,1050*S,(Bottom-17)*.5},{WidthCm,20,HeightCm},Lining,true);
		};
		Wall(2290,DoorX-HalfOpening,-845);
		Wall(DoorX-HalfOpening,DoorX+HalfOpening,Lintel);
		Wall(DoorX+HalfOpening,5260,-845);
		Box({DoorX,1061*S,-712.5},{2*HalfOpening,2,247},Ink);
		const double ClearLeft=DoorX-112.5, ClearRight=DoorX+112.5;
		for (const FVector2D Edge : {FVector2D(2538,ClearLeft),FVector2D(ClearRight,2822)})
		{
			Box({(Edge.X+Edge.Y)*.5,1038*S,-831},{Edge.Y-Edge.X,4,10},Walnut);
		}
		const double Facing=S>0 ? 180 : 0;
		double FirstJamb=0;
		for (int32 J=0;J<8;++J)
		{
			const double Bay=J==0 ? 236. : 308.;
			const double X=3064.+J*308.-Bay*.5;
			const double Z=-836.+J*68.;
			const double H=-83.-Z;
			Box({X,1037*S,Z+H*.5},{Bay-3,10,H},Felt);
			const double Skirt=FMath::Clamp(.12*H,32.,79.);
			Box({X,1012*S,Z+Skirt*.5},{Bay-4,40,Skirt},Walnut);
			Box({X,992*S,Z+Skirt-3},{Bay-4,3.8,5},Steel);
			Box({X,990.07*S,Z+Skirt-2.15},{Bay-12,.12,.58},SatinTrim);
			Box({X,995*S,Z-1},{Bay-4,9,34},Rubber);
			const bool bPanel = J%2==0;
			const double Base=Z+Skirt;
			const double Span=H-Skirt;
			auto* Treatment=Detail(bPanel ? TEXT("SM_PannelloSala") : TEXT("SM_AppliqueSala"),{X,1023*S,Base},Facing,Inset);
			Treatment->SetRelativeScale3D(FVector(S*Bay/308.,1,Span/405.));
			Treatment->SetMaterialByName(TEXT("MI_Opale"),SideLamp);
			Treatment->SetMaterialByName(TEXT("MI_Metallo"),Steel);
			Treatment->SetMaterialByName(TEXT("MI_Parete"),Graphite);
			const FVector Source(X+S*(bPanel?86.:-24.),(bPanel?905.:926.)*S,Base+Span*.58);
			auto* Wash=Set.Softbox(Delta+Source,Delta+FVector(X,1010*S,Base+Span*.52),
				bPanel ? FLinearColor(.755f,.884f,.911f) : Honey,bPanel ? 142 : 251,468,
				bPanel?81:25,FMath::Clamp(Span*.51,93.,253.));
			Wash->SetSpecularScale(.12f);
			if (!bPanel) { Wash->ComponentTags.Add(TEXT("CinemaSide")); }
			if (J==0 || J==2 || J==4 || J==6)
			{
				const double Stand=FMath::Min(205.,H*.54);
				auto* Speaker=Detail(TEXT("SM_DiffusoreSala"),{X+58,973*S,Z+Stand},Facing,Ink);
				Speaker->SetMaterialByName(TEXT("MI_Parete"),Inset);
				Set.Light(Delta+FVector(X-27,832*S,Z+Stand+29),{.854f,.914f,.949f},185,448);
			}
			const double Pillar=X-Bay*.5;
			auto* Post=Box({Pillar,1015*S,Z+H*.5},{12,43,H+111},Rubber);
			if (J==0) { FirstJamb=Post->Bounds.GetBox().Min.X; }
			Box({Pillar,993*S,Z+H*.5},{5,5,H+83},Steel);
			if (J%2==0)
			{
				Set.Softbox(Delta+FVector(Pillar,873*S,Z+187),Delta+FVector(X,610*S,Z+42),Honey,269,626,142,120);
			}
		}
		auto* Door=Set.Prop(TEXT("SM_PortaSala"),Delta+FVector(DoorX,1040*S,-836),Facing,true);
		const FBox Trim=Door->Bounds.GetBox();
		const double PortalGap=Trim.Min.X-Portal->Bounds.GetBox().Max.X;
		const double PanelGap=FirstJamb-Trim.Max.X;
		UE_LOG(LogVoxShow,Display,TEXT("cinema: uscita %.0f, distanze da portale e montante %.1f e %.1f cm"),
			S,PortalGap,PanelGap);
		if (PortalGap<=0 || PanelGap<=0) { return false; }
		Finish(Door,Felt);
		Door->SetMaterialByName(TEXT("MI_Opale"),Teal);
		Door->SetMaterialByName(TEXT("MI_Legno"),Veneer);
		Door->SetMaterialByName(TEXT("MI_Alluminio"),Brushed);
		Door->SetMaterialByName(TEXT("MI_Smalto"),Smoked);
		// Vetri traslucidi separati dal telaio Nanite. Gli angoli sono nascosti
		// dietro il fermavetro e la seconda lastra è integrata nel battente.
		for (double DX : {-50.,50.})
		{
			Box({DoorX+DX,1042.7*S,-670},{25.7,.74,77.7},Glass)->SetCastShadow(false);
		}
		Label(TEXT("USCITA"),{DoorX,1031.42*S,-560},-S*90,15.8,84);
		auto* DoorWash=Set.Softbox(Delta+FVector(DoorX+16,875*S,-581),
			Delta+FVector(DoorX,1040*S,-697),{1.f,.826f,.701f},154,410,111,63,!bLight);
		DoorWash->SetSpecularScale(.48f);
		// Battuta in legno sotto la gola perimetrale, con luce rientrata.
		Box({3810,947*S,-52},{2880,192,69},Rubber);
		Box({3810,959*S,-84},{2880,86,13},Felt);
		Box({3810,914*S,-49},{2879,8,66},Rubber);
		Box({3810,911*S,-83},{2878,5,5},Indirect);
		Box({3810,911*S,-91},{2880,21,9},Steel);
	}
	for (int32 K=0;K<3;++K)
	{
		const double X = 3010.+K*839.;
		auto* Shell=Detail(TEXT("SM_CieloSala"),{X,0,-18},0,Canopy);
		Shell->SetMaterialByName(TEXT("MI_Opale"),Indirect);
		if (K==1)
		{
			// Il bordo dell'anello resta sopra la linea dall'ultima fila al bordo alto dello schermo.
			auto* Pendant=Detail(TEXT("SM_Rosone"),{X+115,0,-18},0,Felt);
			Pendant->SetRelativeScale3D(FVector(.79,.79,.79));
			Pendant->SetMaterialByName(TEXT("MI_Ottone"),SatinTrim);
		}
		// Luce indiretta sull'intradosso, spenta durante la proiezione.
		auto* Vault=Set.Softbox(Delta+FVector(X-113,0,-202),Delta+FVector(X+92,0,-24),{.94f,.875f,.799f},
			K==1?793:582,914,608,521);
		Vault->ComponentTags.Add(TEXT("CinemaVault"));
		auto* Downlight=Set.Softbox(Delta+FVector(X,0,-193),Delta+FVector(X,0,-730),{1.f,.799f,.622f},
			K==2?861:1615,1050,457,236,!bLight || K==1);
		// Rimbalzo diffuso fra le file per ammorbidire le ombre sul velluto.
		Downlight->ContactShadowLength=0.f;
		Set.Softbox(Delta+FVector(X-240,0,-277),Delta+FVector(X,0,-588),
			{1.f,.844f,.72f},K==2?116:181,742,312,166);
		for (double S : {-1.,1.})
		{
			auto* Side=Set.Light(Delta+FVector(X,660*S,-152),{.689f,.814f,.874f},268,578);
			Side->ComponentTags.Add(TEXT("CinemaVault"));
		}
	}
	// Vetri della cabina, schermi oscuranti, obiettivo e passaggio di ritorno.
	auto* BoothFront=Detail(TEXT("SM_LanternaSala"),{5250,0,-135},90,Inset);
	BoothFront->SetMaterialByName(TEXT("MI_Opale"),Ice);
	Set.Light(Delta+FVector(5165,0,-136),Sky,143,431);
	Set.Softbox(Delta+FVector(5184,0,-172),Delta+FVector(4371,0,-399),Honey,bLight ? 635 : 467,1170,619,91);
	Box({5252,-296,-87},{12,152,36},Rubber);
	Label(TEXT("CABINA"),{5244,-296,-86},180,20,120);
	for (double S : {-1.,1.})
	{
		for (double Y : {549.,862.})
		{
			auto* Return=Detail(Y<600 ? TEXT("SM_AppliqueSala") : TEXT("SM_PannelloSala"),{5245,Y*S,-323},90,Inset);
			Return->SetRelativeScale3D(FVector(S,1,.59));
			Return->SetMaterialByName(TEXT("MI_Opale"),SideLamp);
			Return->SetMaterialByName(TEXT("MI_Metallo"),Steel);
			Return->SetMaterialByName(TEXT("MI_Parete"),Graphite);
			Set.Light(Delta+FVector(5120,Y*S,-198),Honey,232,395);
		}
	}
	Set.Light(Delta+FVector(5110,-298,-201),Honey,141,314);
	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	const FVector Center = Set.Stage->GetActorLocation()+Delta+Screen;
	if (Set.bPreview)
	{
		// La visita autonoma ha il suo lettore e la dissolvenza a tutto schermo.
		auto* Film = Set.Prop(TEXT("Plane"),Delta+Screen,0,false,{Width/100.,ScreenHeight/100.,1},Standby);
		Film->SetRelativeRotation(FRotationMatrix::MakeFromXY(FVector(0,-1,0),FVector(0,0,-1)).Rotator());
		Film->ComponentTags.Add(TEXT("VoxDemoCinema"));
		auto* Anchor = World->SpawnActor<AActor>(Params);
		if (!Anchor) { return false; }
		auto* Root = NewObject<USceneComponent>(Anchor,NAME_None,RF_Transient);
		Anchor->SetRootComponent(Root);
		Root->RegisterComponent();
		Anchor->SetActorLocation(Center);
		Anchor->SetActorScale3D(FVector(Width/100.,1,1));
		Anchor->Tags.Add(TEXT("VoxCinemaSchermo"));
	}
	else
	{
		// Sul server e su ogni ospite il riferimento del 021 è la tela stessa.
		// Il lettore è locale, solo i tempi della serata arrivano dalla rete.
		auto* Cinema = World->GetSubsystem<UVoxCinema>();
		if (!Cinema) { return false; }
		Params.Owner = Set.Stage;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		auto* Canvas = World->SpawnActor<AVoxScreen>(Center,FRotator::ZeroRotator,Params);
		if (!Canvas) { return false; }
		Canvas->Tags.Add(TEXT("VoxCinemaSchermo"));
		Canvas->SetCinemaCanvas(Width,ScreenHeight,Standby,ScreenBase);
		Cinema->MountAuditorium(*Canvas,*Set.Stage,*Standby);
	}
	UE_LOG(LogVoxShow,Display,TEXT("cinema: %d file, %d posti, telo %.2f m"),Rows,SeatCount,Width/100.);
	return true;
}
