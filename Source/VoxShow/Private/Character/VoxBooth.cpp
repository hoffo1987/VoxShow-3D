#include "VoxRoomDresser.h"
#include "Components/BoxComponent.h"
#include "Math/RotationMatrix.h"
#include "World/VoxDoor.h"

// La cabina e il pianerottolo sono riferiti allo stesso vano del 031.
// Il punto zero della macchina è il centro del suo basamento.
void DressVoxBooth(FVoxRoomDresser& Set,const FVector& Booth)
{
	const bool bLight=FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const FLinearColor Warm(1.f,.728f,.502f),Neutral(.805f,.921f,1.f);
	auto Metal=[&](FLinearColor Color,float Rough,float Weight)
	{
		auto* Mat=Set.Grain(Set.Satin,Color,1.58f,1.86f);
		Mat->SetScalarParameterValue(TEXT("Metallic"),Weight);
		Mat->SetScalarParameterValue(TEXT("Roughness"),Rough);
		return Mat;
	};
	auto* Enamel=Set.Grain(Set.CinemaPaint,{.032f,.079f,.088f},.72f,.72f);
	Enamel->SetScalarParameterValue(TEXT("Roughness"),.357f);
	Enamel->SetScalarParameterValue(TEXT("Metallic"),.29f);
	auto* Silver=Metal({.41f,.452f,.468f},.346f,.742f);
	auto* Brass=Metal({.437f,.318f,.196f},.367f,.71f);
	auto* Shell=Metal({.222f,.249f,.248f},.426f,.29f);
	auto* Iron=Metal({.036f,.042f,.048f},.49f,.541f);
	auto* Rubber=Set.Finish({.006f,.009f,.012f},0,.699f);
	auto* Optic=Set.Finish({.012f,.056f,.092f},.068f,.093f);
	auto* LED=Set.Finish({.194f,.73f,.729f},1.26f,.3f);
	auto* Cue=Set.Finish({.771f,.093f,.031f},1.09f,.48f);
	auto* Milk=Set.Finish({1.f,.806f,.567f},1.48f,.63f);
	auto* Pilot=Set.Finish({1.f,.596f,.302f},.82f,.7f);
	auto* Walnut=Set.Grain(Set.CinemaWood,{.123f,.062f,.034f},.81f,1.06f);
	auto* Oak=Set.Grain(Set.CinemaWood,{.229f,.128f,.071f},.89f,.94f);
	Oak->SetVectorParameterValue(TEXT("OffsetUV"),FLinearColor(.318f,.063f,0));
	auto* Fabric=Set.Grain(Set.Wool,{.037f,.068f,.077f},.98f,.97f);
	auto* Liner=Set.Grain(Set.Wool,{.079f,.105f,.11f},.85f,.85f);
	auto* Baffle=Set.Grain(Set.CinemaFibre,{.082f,.112f,.118f},.38f,.38f);
	Baffle->SetScalarParameterValue(TEXT("Roughness"),.84f);
	auto* Wool=Set.Grain(Set.CinemaCarpet,{.039f,.066f,.077f},.334f,.334f);
	Wool->SetScalarParameterValue(TEXT("Roughness"),.92f);

	auto Part=[&](FName Name,FVector Pos,float Yaw,bool Solid=false)
	{
		auto* M=Set.Prop(Name,Booth+Pos,Yaw,Solid);
		auto Slot=[&](FName Id,UMaterialInterface* Material)
		{
			const int32 N=M->GetMaterialIndex(Id);
			if (N>=0) { M->SetMaterial(N,Material); }
		};
		Slot(TEXT("MI_Petrolio"),Enamel);
		Slot(TEXT("MI_Parete"),Shell);
		Slot(TEXT("MI_Legno"),Oak);
		Slot(TEXT("MI_Noce"),Walnut);
		Slot(TEXT("MI_Metallo"),Iron);
		Slot(TEXT("MI_Alluminio"),Silver);
		Slot(TEXT("MI_Ottone"),Brass);
		Slot(TEXT("MI_Opale"),Milk);
		Slot(TEXT("MI_Smalto"),Optic);
		Slot(TEXT("MI_InOnda"),Cue);
		Slot(TEXT("MI_Schermo"),LED);
		Slot(TEXT("MI_Tela"),Rubber);
		return M;
	};
	auto Block=[&](FVector Pos,FVector Size,UMaterialInterface* Mat,bool Solid=false)
	{
		return Set.Block(Booth+Pos,Size,Mat,Solid);
	};
	auto Sign=[&](const TCHAR* Caption,FVector Pos,float Yaw,float Size,float Width)
	{
		auto* Text=Set.Label(Caption,Booth+Pos,Yaw,Size,Width);
		Text->SetTextRenderColor(FColor(244,232,210));
		Text->SetCullDistance(920);
		return Text;
	};
	// I piani di cammino restano indipendenti dalla falegnameria. Il fondo del
	// vano è arretrato rispetto all'ultima pedata. Sulla soglia resta a quota -360.
	auto* Under=Block({228,0,-367},{144,700,10},Fabric,true);
	Under->CanCharacterStepUpOn=ECB_Yes;
	Block({228,-295,-361},{144,110,2},Wool,true)->CanCharacterStepUpOn=ECB_Yes;
	Block({305,0,-180},{10,720,360},Rubber,true);
	for (double S : {-1.,1.}) { Block({228,355*S,-180},{144,10,360},Fabric,true); }
	Block({148,56,-185},{16,588,350},Iron,true);
	Block({148,0,49},{16,480,98},Iron,true);
	Block({223,-245,50},{149,10,100},Iron,true)->SetVisibility(false);
	Block({118,0,83},{38,55,166},Iron,true)->SetVisibility(false);
	auto* Flight=Part(TEXT("SM_ScalaCabina"),FVector::ZeroVector,0);
	Flight->SetMaterialByName(TEXT("MI_Petrolio"),Wool);
	Flight->SetMaterialByName(TEXT("MI_Parete"),Liner);
	Flight->SetMaterialByName(TEXT("MI_Opale"),Pilot);
	auto* Stairwell=Part(TEXT("SM_VanoScala"),FVector::ZeroVector,0);
	Stairwell->SetMaterialByName(TEXT("MI_Petrolio"),Fabric);
	Stairwell->SetMaterialByName(TEXT("MI_Parete"),Baffle);
	Stairwell->SetMaterialByName(TEXT("MI_Opale"),Pilot);
	Sign(TEXT("PLATEA"),{238,-340.09,-204},90,15,79);
	Sign(TEXT("CABINA"),{238,340.09,159},-90,15,79);
	// Il passo della capsula ha una sola pendenza. L'altezza di appoggio
	// include il raggio di 34 cm alla base del personaggio.
	const FVector Run(0,480,360);
	const FRotator Slope=FRotationMatrix::MakeFromXY(FVector::ForwardVector,Run).Rotator();
	auto* Ramp=NewObject<UBoxComponent>(Set.Stage,NAME_None,RF_Transient);
	Ramp->SetupAttachment(Set.Stage->GetRootComponent());
	Ramp->SetCanEverAffectNavigation(false);
	Ramp->SetGenerateOverlapEvents(false);
	Ramp->InitBoxExtent(FVector(72,Run.Size()*.5,8));
	Ramp->SetRelativeLocationAndRotation(Booth+FVector(228,0,-188.5)-Slope.RotateVector(FVector(0,0,8)),Slope);
	Ramp->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Ramp->SetCollisionResponseToAllChannels(ECR_Ignore);
	Ramp->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
	Ramp->CanCharacterStepUpOn=ECB_Yes;
	Ramp->RegisterComponent();
	for (int32 I=0;I<20;++I)
	{
		const double Y=228.-24.*I,Z=-18.*(I+1);
		auto* Step=Block({228,Y,Z-9.},{144,24,18},Iron,true);
		Step->SetVisibility(false);
		Step->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
		if (I%5==1) { Set.Light(Booth+FVector(188,Y,Z+54),Warm,23,121); }
	}
	for (double Y : {-209.4,-69.8,69.8,209.4})
	{
		const FVector P(258,Y,.75*Y+25);
		Set.Softbox(Booth+P,Booth+P+FVector(-115,0,-46),Warm,58,272,32,144);
		Set.Light(Booth+P,Neutral,42,158);
	}
	Set.Softbox(Booth+FVector(225,-296,-32),Booth+FVector(223,-295,-317),Warm,144,357,104,72,true);
	Set.Light(Booth+FVector(225,-290,-173),Warm,53,144);
	Set.Light(Booth+FVector(226,246,209),Warm,83,242);


	// Pannelli in panno, basamenti e piano di servizio. Dietro al banco
	// rimane lo spazio per la lampada, le bobine e il carter del riavvolgitore.
	auto* Ceiling=Part(TEXT("SM_SoffittoCabina"),FVector::ZeroVector,0);
	Ceiling->SetMaterialByName(TEXT("MI_Parete"),Baffle);
	Ceiling->SetMaterialByName(TEXT("MI_Petrolio"),Fabric);
	auto* Joinery=Part(TEXT("SM_BoiserieCabina"),FVector::ZeroVector,0);
	Joinery->SetMaterialByName(TEXT("MI_Petrolio"),Fabric);
	Joinery->SetMaterialByName(TEXT("MI_Parete"),Baffle);
	Joinery->SetMaterialByName(TEXT("MI_Avorio"),Set.Finish({.689f,.579f,.418f},0,.53f));
	auto* Floor=Part(TEXT("SM_ParquetCabina"),FVector::ZeroVector,0);
	// Lo stesso noce con due diversi tagli del durame, a scala metrica.
	auto* Board=Set.Grain(Set.CinemaWood,{.221f,.12f,.067f},1,1);
	Board->SetScalarParameterValue(TEXT("Roughness"),.436f);
	auto* Heartwood=Set.Grain(Set.CinemaWood,{.174f,.088f,.046f},1,1);
	Heartwood->SetScalarParameterValue(TEXT("Roughness"),.461f);
	Floor->SetMaterialByName(TEXT("MI_Legno"),Board);
	Floor->SetMaterialByName(TEXT("MI_Noce"),Heartwood);
	// Il telaio e la serratura della porta 012 conservano le proprie
	// collisioni. I due pannelli seguono rigidamente la sola anta della cabina.
	for (TActorIterator<AVoxDoor> It(Set.Stage->GetWorld()); It; ++It)
	{
		if (It->DoorId!=TEXT("proiettore") || !It->HasLeaf()) { continue; }
		auto* Leaf=It->GetLeaf();
		if (!Leaf || !Leaf->GetStaticMesh() || Leaf->GetStaticMesh()->GetFName()!=TEXT("SM_Porta")) { continue; }
		auto* Facing=Part(TEXT("SM_FoderaCabina"),FVector::ZeroVector,0);
		if (Facing->AttachToComponent(Leaf,FAttachmentTransformRules::SnapToTargetIncludingScale))
		{
			Leaf->SetMaterialByName(TEXT("MI_Legno"),Walnut);
			Leaf->SetMaterialByName(TEXT("MI_Metallo"),Iron);
			Facing->SetMaterialByName(TEXT("MI_Parete"),Baffle);
			Facing->ComponentTags.Add(TEXT("BoothDoorFacing"));
		}
		else { Facing->DestroyComponent(); }
		break;
	}
	for (double S : {-1.,1.})
	{
		Block({-80,S*348,154},{438,3,308},Iron);
		for (int32 J=0;J<6;++J)
		{
			const double X=-262.5+73*J;
			Block({X,S*345.1,151},{72.37,3.8,301},J%3==2 ? Fabric : Liner);
			Block({X-36.5,S*343.1,151},{.61,.62,301},Iron);
		}
		Block({-80,S*342,7},{438,5,14},Walnut);
		Block({-80,S*339,13.3},{438,1,1.3},Brass);
		Block({-80,S*341,288},{438,8,15},Iron);
		Block({-80,S*336.8,284},{432,1.2,1.62},Pilot);
	}
	// Parete degli strumenti. Gli avvolgitori e il piano luminoso restano sgombri.
	Block({-69,-340,197},{343,6,137},Walnut);
	Block({-69,-336,197},{336,4,131},Iron);
	for (int32 K=0;K<29;++K)
	{
		Block({-230+11.5*K,-332,196},{10.81,4.7,126},K%5==1?Oak:Walnut);
	}
	Block({-69,-322,245},{348,30,7},Iron);
	Block({-69,-314,241},{334,9,1.66},Milk);
	Block({-69,-320,207},{251,13,39},Enamel);
	Block({-69,-313.06,207},{249,1.42,37},Brass);
	Block({-69,-312.13,207},{248,1.39,35.9},Iron);
	Sign(TEXT("PREPARAZIONE   ·   35 mm"),{-69,-311.3,207},90,13.2f,209);
	auto* Bench=Part(TEXT("SM_BancoCabina"),{-69,-302,0},0,true);
	Bench->SetMaterialByName(TEXT("MI_Ocra"),Set.Grain(Set.Wool,{.138f,.045f,.025f},.84f,.84f));
	auto* Archive=Part(TEXT("SM_ArchivioCabina"),{-126,313,0},180,true);
	Archive->SetMaterialByName(TEXT("MI_Opale"),Pilot);
	for (int32 K=0;K<4;++K)
	{
		const double Shelf= -18.-72.*K;
		Sign(*FString::Printf(TEXT("COPIE    %02d"),K+1),{Shelf,283.57,237.4},-90,4.64f,41);
		for (int32 Drawer=0;Drawer<2;++Drawer)
		{
			auto* Card=Sign(*FString::Printf(TEXT("%c  /  %02d"),'A'+Drawer,K+1),
				{Shelf,285.16,29.33+28.62*Drawer},-90,2.88f,17);
			Card->SetTextRenderColor(FColor(33,38,38));
			Card->SetCullDistance(363);
		}
	}
	Part(TEXT("SM_ConsolleCabina"),{-263,174,0},-90,true);
	Sign(TEXT("CONTROLLO   SALA"),{-276.75,174,207},0,7.36f,88);
	const FVector Monitor(-273.93,174,164);
	auto* Return=Set.Prop(TEXT("Plane"),Booth+Monitor,0,false,{.92,.5175,1},Rubber);
	Return->SetRelativeRotation(FRotationMatrix::MakeFromXY(FVector(0,-1,0),FVector(0,0,-1)).Rotator());
	Return->ComponentTags.Add(TEXT("BoothReturn"));
	Return->SetCastShadow(false);
	// Il telaio del proiettore riceve la luce di lavoro. La pupilla emette
	// solo quando il motore è in marcia. L'asse incontra il rinvio a quota 139.
	const FVector Machine(-6,10,0);
	auto* Unit=Part(TEXT("SM_Proiettore"),Machine,-90,true);
	Unit->SetMaterialByName(TEXT("MI_Opale"),Set.Finish({.642f,.838f,1.f},.045f,.22f,TEXT("BoothLens")));
	Unit->SetMaterialByName(TEXT("MI_Schermo"),Set.Finish({.009f,.064f,.07f},.39f,.48f));
	Sign(TEXT("35 mm   /   24"),Machine+FVector(-77.04,6,144),180,3.74f,22);
	auto* Stock=Set.Grain(Set.Satin,{.018f,.012f,.0109f},.68f,3.8f);
	Stock->SetScalarParameterValue(TEXT("Roughness"),.477f);
	for (int32 I=0;I<2;++I)
	{
		const FVector Center=Machine+FVector(I ? 4. : -2.,-43,I ? 64. : 188.);
		const double Radius=I ? 13 : 18;
		// L'origine del modello è sul bordo. Il perno fisso porta sia le
		// flange sia il rotolo di pellicola, senza spostare il mozzo.
		auto* Spindle=NewObject<USceneComponent>(Set.Stage,NAME_None,RF_Transient);
		Spindle->SetupAttachment(Set.Stage->GetRootComponent());
		Spindle->SetRelativeLocation(Booth+Center);
		// X locale lungo il perno, così i giri completi avvengono in rollio
		// senza attraversare la singolarità del beccheggio a ±90°.
		Spindle->SetRelativeRotation(FRotator(0,90,0));
		Spindle->ComponentTags.Add(TEXT("BoothSpindle"));
		Spindle->RegisterComponent();
		auto* Reel=Part(TEXT("SM_Rullo"),Center-FVector(0,0,23),0);
		Reel->AttachToComponent(Spindle,FAttachmentTransformRules::KeepWorldTransform);
		Reel->ComponentTags.Add(I==0 ? TEXT("BoothFeed") : TEXT("BoothTakeup"));
		// Collider stabile sul perno. Il nastro passa tra le due flange.
		auto* Roll=Set.Prop(TEXT("Cylinder"),Booth+Center,0,false,{.02*Radius,.02*Radius,.035},Stock);
		Roll->SetRelativeRotation(FRotator(0,0,90));
		Roll->AttachToComponent(Spindle,FAttachmentTransformRules::KeepWorldTransform);
		Roll->SetCastShadow(true);
		Block(Center,{41,6,41},Iron,true)->SetVisibility(false);
	}
	// Da entrambi i lati del vano, il pavimento riceve la luce delle due sospensioni.
	Set.Softbox(Booth+FVector(-62,-161,271),Booth+FVector(-48,-81,92),Warm,421,451,259,34,true);
	Set.Softbox(Booth+FVector(-62,211,253),Booth+FVector(-70,144,75),{1.f,.813f,.658f},340,438,237,33,!bLight);
	Set.Softbox(Booth+FVector(-71,-309,233),Booth+FVector(-69,-283,94),Warm,139,220,292,22);
	Set.Softbox(Booth+FVector(-61,-297,133),Booth+FVector(-61,-293,92),{1.f,.857f,.71f},17,89,21,21,true);
	Set.Softbox(Booth+FVector(-119,211,182),Booth+FVector(-126,325,107),Warm,141,259,235,142);
	Set.Softbox(Booth+FVector(-167,94,207),Booth+FVector(-258,174,115),Neutral,131,238,93,67);
	// Luce radente sulla parete dell'orologio. Taglio freddo sulla cornice
	// della presa d'aria, un riflesso morbido nel corridoio di servizio.
	Set.Softbox(Booth+FVector(-188,-152,256),Booth+FVector(-295,-154,164),Warm,152,318,108,58);
	Set.Softbox(Booth+FVector(37,194,228),Booth+FVector(96,337,120),Neutral,69,247,55,119);
	Set.Softbox(Booth+FVector(83,-95,209),Booth+FVector(-15,-35,129),Neutral,125,267,59,103,!bLight);
	Set.Softbox(Booth+FVector(-153,-127,157),Booth+FVector(-51,-7,127),Warm,125,269,87,111);
	Set.Light(Booth+FVector(-85,8,236),Neutral,162,352);
	Set.Light(Booth+FVector(-222,-166,169),Warm,97,214);
}
