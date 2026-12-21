#include "VoxRoomDresser.h"
#include "Components/BoxComponent.h"
#include "Math/RotationMatrix.h"
#include "World/VoxDoor.h"
#include "Scene/VoxProjector.h"

// La cabina e il pianerottolo sono riferiti allo stesso vano del 031.
// Il punto zero della macchina è il centro del suo basamento.
void DressVoxBooth(FVoxRoomDresser& Set,const FVector& Booth)
{
	const bool bLight=FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	const FLinearColor Warm(1.f,.728f,.502f),Neutral(.805f,.921f,1.f);
	auto Metal=[&](FLinearColor Color,float Rough,float Weight)
	{
		auto* Mat=Set.Grain(Set.BoothMetal,Color,1.58f,1.86f);
		Mat->SetScalarParameterValue(TEXT("Metallic"),Weight);
		Mat->SetScalarParameterValue(TEXT("Roughness"),Rough);
		return Mat;
	};
	auto* Enamel=Set.Grain(Set.BoothPaint,{.032f,.079f,.088f},.72f,.72f);
	Enamel->SetScalarParameterValue(TEXT("Roughness"),.357f);
	Enamel->SetScalarParameterValue(TEXT("Metallic"),.29f);
	auto* Silver=Metal({.41f,.452f,.468f},.346f,.742f);
	auto* Brass=Metal({.437f,.318f,.196f},.367f,.71f);
	auto* Shell=Metal({.222f,.249f,.248f},.426f,.29f);
	auto* Iron=Metal({.036f,.042f,.048f},.49f,.541f);
	auto* Rubber=Set.Grain(Set.BoothVinyl,{.011f,.013f,.016f},.84f,.84f);
	Rubber->SetScalarParameterValue(TEXT("Roughness"),.7f);
	auto* Paper=Set.Finish({.841f,.768f,.602f},.118f,.627f);
	auto* Optic=Set.Finish({.012f,.056f,.092f},.068f,.093f);
	auto* LED=Set.Finish({.194f,.73f,.729f},1.26f,.3f);
	auto* Cue=Set.Finish({.771f,.093f,.031f},1.09f,.48f);
	auto* Milk=Set.Finish({1.f,.806f,.567f},1.48f,.63f);
	auto* Pilot=Set.Finish({1.f,.596f,.302f},.82f,.7f);
	auto* Walnut=Set.Grain(Set.BoothWood,{.123f,.062f,.034f},.81f,1.06f);
	auto* Oak=Set.Grain(Set.BoothWood,{.229f,.128f,.071f},.89f,.94f);
	Oak->SetVectorParameterValue(TEXT("OffsetUV"),FLinearColor(.318f,.063f,0));
	auto* Fabric=Set.Grain(Set.BoothCloth,{.037f,.068f,.077f},.54f,.54f);
	auto* Liner=Set.Grain(Set.BoothCloth,{.079f,.105f,.11f},.51f,.51f);
	auto* Baffle=Set.Grain(Set.BoothFibre,{.082f,.112f,.118f},.38f,.38f);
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
		Slot(TEXT("MI_Avorio"),Paper);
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
	auto* Reflector=Metal({.285f,.324f,.341f},.384f,.63f);
	Ceiling->SetMaterialByName(TEXT("MI_Alluminio"),Reflector);
	auto* Joinery=Part(TEXT("SM_BoiserieCabina"),FVector::ZeroVector,0);
	Joinery->SetMaterialByName(TEXT("MI_Petrolio"),Fabric);
	Joinery->SetMaterialByName(TEXT("MI_Parete"),Baffle);
	Joinery->SetMaterialByName(TEXT("MI_Avorio"),Set.Finish({.689f,.579f,.418f},0,.53f));
	auto* Floor=Part(TEXT("SM_ParquetCabina"),FVector::ZeroVector,0);
	// Frassino con due diversi tagli del durame, a scala metrica.
	auto* Board=Set.Grain(Set.BoothWood,{.19f,.111f,.07f},1,1);
	Board->SetScalarParameterValue(TEXT("Roughness"),.436f);
	auto* Heartwood=Set.Grain(Set.BoothWood,{.149f,.083f,.052f},1,1);
	Heartwood->SetScalarParameterValue(TEXT("Roughness"),.461f);
	Floor->SetMaterialByName(TEXT("MI_Legno"),Board);
	Floor->SetMaterialByName(TEXT("MI_Noce"),Heartwood);
	Floor->SetMaterialByName(TEXT("MI_Petrolio"),Set.Grain(Set.BoothVinyl,{.029f,.045f,.048f},.66f,.66f));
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
	// Un perno per ciascuna lancetta. Le lame sottili non proiettano
	// ombre sulle scale a pochi millimetri di distanza.
	auto Hand=[&](FName Name,FVector Pivot,double Length,double Tail,double Width,double Roll,UMaterialInterface* Material)
	{
		auto* Axis=NewObject<USceneComponent>(Set.Stage,Name,RF_Transient);
		Axis->SetupAttachment(Set.Stage->GetRootComponent());
		Axis->SetRelativeLocationAndRotation(Booth+Pivot,FRotator(0,0,Roll));
		Axis->RegisterComponent();
		auto* Blade=Block(Pivot,{.23,Width,Length+Tail},Material);
		Blade->AttachToComponent(Axis,FAttachmentTransformRules::KeepRelativeTransform);
		Blade->SetRelativeLocation(FVector(0,0,(Length-Tail)*.5));
		Blade->SetCastShadow(false);
		Blade->SetCullDistance(920);
	};
	for (int32 I=0;I<4;++I)
	{
		const double A=I*UE_DOUBLE_HALF_PI;
		Sign(*FString::FromInt(I ? 3*I : 12),{-290.56,-154.-14.1*FMath::Sin(A),183.+14.1*FMath::Cos(A)},0,4.52f,10);
	}
	Hand(TEXT("BoothHour"),{-290.16,-154,183},15.2,3.8,2.33,0,Paper);
	Hand(TEXT("BoothMinute"),{-289.79,-154,183},22.58,4.1,1.39,0,Paper);
	Hand(TEXT("BoothSecond"),{-289.36,-154,183},24.3,5.4,.57,0,Cue);
	Sign(TEXT("ALIMENTAZIONE"),{-285.12,-228,179},0,3.9f,42);
	// Il telaio a tre campi lascia un vano libero dietro gli avvolgitori.
	auto* Tools=Part(TEXT("SM_PareteBanco"),{-69,-302,0},0);
	Tools->SetMaterialByName(TEXT("MI_Parete"),Liner);
	auto* Bench=Part(TEXT("SM_BancoCabina"),{-69,-302,0},0,true);
	Bench->SetMaterialByName(TEXT("MI_Camoscio"),Set.Grain(Set.BoothLinoleum,{.048f,.121f,.108f},1.95f,1.95f));
	Bench->SetMaterialByName(TEXT("MI_Ocra"),Set.Grain(Set.BoothVinyl,{.131f,.051f,.029f},.72f,.72f));
	auto Legend=[&](const TCHAR* Caption,FVector P,float Yaw,float Size,float Width,bool Dark)
	{
		auto* Text=Sign(Caption,P,Yaw,Size,Width);
		Text->SetCullDistance(Size<2.f ? 320 : 460);
		if (Dark) { Text->SetTextRenderColor(FColor(34,40,41)); }
		return Text;
	};
	Sign(TEXT("CODE E NASTRI"),{-176,-325.23,225.18},90,6.17f,75);
	Sign(TEXT("PREPARAZIONE  35 mm"),{-69,-325.23,225.18},90,6.17f,92);
	Sign(TEXT("SCHEDE"),{38,-325.23,225.18},90,6.17f,75);
	Legend(TEXT("COPIA 01"),{20.8,-324.36,204.4},90,3.1f,30,false);
	Legend(TEXT("CONTROLLO"),{65.8,-324.36,204.4},90,3.1f,30,false);
	// Schede del corto di prova. Le righe sono allineate alle caselle sul
	// foglio e spariscono quando non sono più leggibili dalla camera.
	const TCHAR* Sheets[][2]={
		{TEXT("FORMATO"),TEXT("35 mm")},{TEXT("PASSO"),TEXT("4 P")},{TEXT("QUADRI"),TEXT("24/s")},
		{TEXT("TESTA"),TEXT("12 m")},{TEXT("RULLO"),TEXT("01")},{TEXT("CODA"),TEXT("6 m")},
		{TEXT("FINESTRA"),TEXT("A1")},{TEXT("FUOCO"),TEXT("A2")},{TEXT("GIUNTE"),TEXT("B1")},
		{TEXT("TRACCIA"),TEXT("B2")},{TEXT("RITORNO"),TEXT("C1")},{TEXT("SALA"),TEXT("C2")}};
	for (int32 I=0;I<12;++I)
	{
		const double X=I<6 ? 20. : 65., Z=196.62-4.77*(I%6);
		Legend(Sheets[I][0],{X-4,-324.37,Z},90,2.1f,14.4f,true)->SetCullDistance(320);
		Legend(Sheets[I][1],{X+7.5,-324.37,Z},90,1.81f,5.97f,true);
	}
	auto Note=[&](const TCHAR* Caption,double X,double Y,double Z,float Size,float Width,bool Dark=true)
	{
		auto* Line=Legend(Caption,{-69.+X,-302.-Y,Z},90,Size,Width,Dark);
		Line->SetRelativeRotation(FRotator(90,90,0));
		Line->SetCullDistance(320);
	};
	Note(TEXT("COPIA 01"),-131.14,-18.95,95.46,1.5f,10.6f);
	Note(TEXT("35 mm   /   24"),-131.14,-21.42,95.46,1.22f,10.6f);
	Note(TEXT("CODE"),-131.14,-23.91,95.46,1.34f,10.6f);
	Note(TEXT("REGISTRO   /   GIUNTE"),-88,-16.71,91.46,1.81f,24,false);
	const TCHAR* Logbook[][3]={
		{TEXT("RULLO"),TEXT("QUADRO"),TEXT("NOTA")},{TEXT("01"),TEXT("0016"),TEXT("TESTA")},
		{TEXT("01"),TEXT("0128"),TEXT("GIUNTA")},{TEXT("01"),TEXT("0240"),TEXT("CAMBIO")},
		{TEXT("01"),TEXT("0480"),TEXT("CODA")}};
	for (int32 I=0;I<5;++I)
	{
		const double Y=-19.66-I*2.29;
		Note(Logbook[I][0],-97,Y,91.43,1.32f,6.1f);
		Note(Logbook[I][1],-89.65,Y,91.43,1.32f,6.38f);
		Note(Logbook[I][2],-80.7,Y,91.43,1.32f,9.13f);
	}
	const TCHAR* Drawers[]={TEXT("CODE"),TEXT("POSITIVI"),TEXT("NEGATIVI"),TEXT("PROVINI"),TEXT("ATTREZZI"),TEXT("GIUNTE")};
	const double Heights[]={20.90,41.87,59.18,73.29,53.67,71.35};
	for (int32 I=0;I<6;++I) { Legend(Drawers[I],{I<4 ? -213. : 25.,-269.5,Heights[I]},90,2.35f,15,true); }
	Legend(TEXT("VISORE 35"),{52,-310.48,107.22},90,2.5f,20,false);
	Legend(TEXT("TENSIONE"),{-166,-310.4,109.8},90,2.1f,12,false);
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
	// Il dorso lascia liberi lo zoccolo e il filetto della boiserie.
	const FVector Console(-257,174,0);
	auto* ControlDesk=Part(TEXT("SM_ConsolleCabina"),Console,-90,true);
	// La tastiera e i selettori sono incisi sul piano della consolle.
	auto Desk=[&](double X,double Y,double Z){ return Console+FVector(-Y,-X,Z); };
	Sign(TEXT("CONTROLLO   SALA"),Desk(0,13.75,207),0,7.36f,88);
	for (double S : {-1.,1.})
	{
		const bool Left=S<0;
		Hand(Left?TEXT("BoothLeft"):TEXT("BoothRight"),Desk(S*18.5,6.82,111.8),13.2,0,.24,54,Iron);
		Legend(Left?TEXT("VIDEO S"):TEXT("VIDEO D"),Desk(S*18.5,6.98,109.54),0,1.94f,12,true);
		Legend(Left?TEXT("SINISTRA"):TEXT("DESTRA"),Desk(S*42,7.77,126.3),0,1.8f,10.8f,false);
		auto* Lamp=Set.Finish({.155f,.86f,.677f},.06f,.29f,Left?TEXT("PilotLeft"):TEXT("PilotRight"));
		auto* Bulb=Set.Prop(TEXT("Cylinder"),Booth+Desk(S*42,6.75,121.5),0,false,{.0245,.0245,.003},Lamp);
		Bulb->SetRelativeRotation(FRotator(90,0,0));
		Bulb->SetCastShadow(false);
		Bulb->SetCullDistance(920);
	}
	const TCHAR* Keys[]={TEXT("SALA"),TEXT("LUCI"),TEXT("TENDE"),TEXT("SCENA"),
		TEXT("CIN."),TEXT("LINEA"),TEXT("AUX"),TEXT("MIC"),TEXT("MONO"),TEXT("STEREO"),
		TEXT("MUTO"),TEXT("PROVA"),TEXT("PRE 1"),TEXT("PRE 2"),TEXT("PRE 3"),TEXT("RIPR.")};
	for (int32 I=0;I<16;++I)
	{
		const FVector P=Desk(25.+7.86*(I%4),-18.+8.7*(1+I/4),98.31);
		Legend(Keys[I],P,0,1.27f,5.3f,false)->SetRelativeRotation(FRotator(90,0,0));
	}
	for (int32 I=0;I<10;++I)
	{
		const FVector P=Desk(-38.+6.05*I,-24,96.54);
		Legend(*FString::Printf(TEXT("%02d"),I+1),P,0,1.4f,4.65f,false)->SetRelativeRotation(FRotator(90,0,0));
	}
	const FVector Monitor=Desk(0,10.93,164);
	auto* Return=Set.Prop(TEXT("Plane"),Booth+Monitor,0,false,{.92,.5175,1},Rubber);
	Return->SetRelativeRotation(FRotationMatrix::MakeFromXY(FVector(0,-1,0),FVector(0,0,-1)).Rotator());
	Return->ComponentTags.Add(TEXT("BoothReturn"));
	Return->SetCastShadow(false);
	// Il riflesso interessa solo le manopole e le superfici sotto la cornice.
	auto* Spill=Set.Softbox(Booth+Monitor+FVector(3,0,-12),Booth+Desk(0,-12,96),Neutral,0,119,78,26);
	Spill->ComponentTags.Add(TEXT("BoothSpill"));
	// Il telaio del proiettore riceve la luce di lavoro. La pupilla emette
	// solo quando il motore è in marcia. L'asse incontra il rinvio a quota 139.
	const FVector Machine(-6,10,0);
	auto* Unit=Part(TEXT("SM_Proiettore"),Machine,-90,true);
	Unit->SetMaterialByName(TEXT("MI_Opale"),Set.Finish({.642f,.838f,1.f},.045f,.22f,TEXT("BoothLens")));
	Unit->SetMaterialByName(TEXT("MI_Schermo"),Set.Finish({.009f,.064f,.07f},.39f,.48f));
	Sign(TEXT("35 mm   /   24"),Machine+FVector(-77.04,6,144),180,3.74f,22);
	auto* Stock=Set.Grain(Set.BoothMetal,{.018f,.012f,.0109f},.68f,3.8f);
	Stock->SetScalarParameterValue(TEXT("Roughness"),.477f);
	UStaticMeshComponent* Feed = nullptr;
	USceneComponent* Takeup = nullptr;
	for (int32 I=0;I<2;++I)
	{
		const FVector Center=I ? Machine+FVector(4,-43,64)
			: Unit->GetSocketTransform(TEXT("Rullo"),RTS_Actor).GetLocation()-Booth;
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
		auto* Reel=Part(TEXT("SM_Rullo"),Center,0);
		Reel->AddLocalOffset(-Reel->GetSocketTransform(TEXT("Presa"),RTS_Component).GetLocation());
		Reel->AttachToComponent(Spindle,FAttachmentTransformRules::KeepWorldTransform);
		Reel->ComponentTags.Add(I==0 ? TEXT("BoothFeed") : TEXT("BoothTakeup"));
		// Collider stabile sul perno. Il nastro passa tra le due flange.
		auto* Roll=Set.Prop(TEXT("Cylinder"),Booth+Center,0,false,{.02*Radius,.02*Radius,.035},Stock);
		Roll->SetRelativeRotation(FRotator(0,0,90));
		Roll->AttachToComponent(Spindle,FAttachmentTransformRules::KeepWorldTransform);
		Roll->SetCastShadow(true);
		if (I) { Takeup = Spindle; }
		else { Feed = Reel; }
		if (I || Set.bPreview) { Block(Center,{41,6,41},Iron,true)->SetVisibility(false); }
	}
	if (!Set.bPreview && Feed && Takeup)
	{
		// In fondo al banco, una culla per la copia da proiettare. Due
		// tacche fermano il bordo a quota 90, lasciando libero il mozzo.
		const FVector Stand(40,-229,0);
		Block(Stand+FVector(0,0,4),{52,36,8},Iron,true);
		Block(Stand+FVector(0,0,44),{47,31,72},Walnut,true);
		Block(Stand+FVector(0,0,80),{56,37,2},Brass);
		Block(Stand+FVector(0,0,85),{58,38,10},Enamel,true);
		for (double Side : {-1.,1.})
		{
			Block(Stand+FVector(13*Side,0,91.5),{3,10,3},Brass);
			Block(Stand+FVector(0,5*Side,92),{27,1,4},Rubber);
		}
		auto* State = Sign(TEXT("PREPARAZIONE"),Stand+FVector(0,19.1,85),90,4.7f,53);
		const FVector Hub = Set.Stage->GetActorTransform().TransformPosition(Booth+Stand+FVector(0,0,113));
		AVoxProjector::Install(*Unit,*Feed,*Takeup,*State,Hub);
	}
	// Da entrambi i lati del vano, il pavimento riceve la luce delle due sospensioni.
	auto* BenchLight=Set.Softbox(Booth+FVector(-62,-211,253),Booth+FVector(-48,-112,92),Warm,421,451,259,34,true);
	Set.Softbox(Booth+FVector(-62,161,271),Booth+FVector(-70,121,75),{1.f,.813f,.658f},340,438,237,33,!bLight);
	Set.Softbox(Booth+FVector(-69,-294,228),Booth+FVector(-69,-325,165),{1.f,.866f,.737f},84,161,256,20);
	Set.Softbox(Booth+FVector(-207,196,159),Booth+FVector(-252,180,95),Warm,34,144,63,29);
	Set.Softbox(Booth+FVector(-71,-309,233),Booth+FVector(-69,-283,94),Warm,139,220,292,22);
	auto* TaskLight=Set.Softbox(Booth+FVector(-61,-297,133),Booth+FVector(-61,-293,92),{1.f,.857f,.71f},17,89,21,21,true);
	if (bLight)
	{
		// In fondo al corridoio il vano della porta inquadra solo la macchina.
		// Evitiamo di inviare le mesh laterali e le due mappe d'ombra del
		// banco quando tutta la postazione è nascosta dallo stipite.
		for (auto* Item : {Tools,Bench,Archive,ControlDesk,Return}) { Item->SetCullDistance(2160); }
		for (auto* Lamp : {BenchLight,TaskLight})
		{
			Lamp->SetMaxDrawDistance(2150);
			Lamp->SetMaxDistanceFadeRange(480);
		}
	}
	Set.Softbox(Booth+FVector(-119,211,182),Booth+FVector(-126,325,107),Warm,141,259,235,142);
	Set.Softbox(Booth+FVector(-167,94,207),Booth+FVector(-258,174,115),Neutral,131,238,93,67);
	// Luce radente sulla parete dell'orologio. Taglio freddo sulla cornice
	// della presa d'aria, un riflesso morbido nel corridoio di servizio.
	Set.Softbox(Booth+FVector(-188,-152,256),Booth+FVector(-295,-154,164),Warm,152,318,108,58);
	Set.Softbox(Booth+FVector(37,194,228),Booth+FVector(96,337,120),Neutral,69,247,55,119);
	Set.Softbox(Booth+FVector(83,-95,209),Booth+FVector(-15,-35,129),Neutral,125,267,59,103,!bLight);
	Set.Softbox(Booth+FVector(-153,-127,157),Booth+FVector(-51,-7,127),Warm,125,269,87,111);
	// La sorgente provvisoria della pianta cadeva a meno di un centimetro
	// dal mozzo di una bocchetta. La sostituiamo solo durante la demo.
	for (TActorIterator<APointLight> It(Set.Stage->GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("VoxGenerato")) &&
			It->GetActorLocation().Equals(Set.Stage->GetActorLocation()+Booth+FVector(0,0,290),.5))
		{
			It->PointLightComponent->SetVisibility(false);
		}
	}
	Set.Softbox(Booth+FVector(-15,0,269),Booth+FVector(-16,0,56),{1.f,.797f,.625f},394,517,168,96,!bLight);
	Set.Light(Booth+FVector(-85,8,236),Neutral,198,352);
	// La luce indiretta delle sospensioni sfiora la fibra e i bordi dei
	// setti. Il fascio è corto e rivolto in alto, lontano dai quadranti.
	for (double S : {-1.,1.})
	{
		const FVector Source(-61.,S>0 ? 161. : -211.,S>0 ? 285. : 267.);
		auto* Uplight=Set.Softbox(Booth+Source,Booth+FVector(-64,S*118.,307),{1.f,.806f,.642f},49,165,208,16);
		Uplight->SetSpecularScale(.07f);
		Uplight->SetMaxDrawDistance(1280);
		Uplight->SetMaxDistanceFadeRange(380);
	}
	Set.Light(Booth+FVector(-222,-166,169),Warm,97,214);
}
