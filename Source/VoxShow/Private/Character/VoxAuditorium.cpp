#include "VoxAuditorium.h"
#include "VoxRoomDresser.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Math/RotationMatrix.h"

bool DressVoxCinema(FVoxRoomDresser& Set, UWorld* World, const FVector& Booth)
{
	using namespace VoxAuditorium;
	const FVector Delta = Booth - PlanBooth;
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	TGuardValue<bool> TagCinema(Set.bCinemaLighting,true);
	const FLinearColor Honey(1.f,.50f,.20f), Sky(.32f,.57f,1.f);
	auto* Gold = Set.Grain(Set.Satin,{.74f,.398f,.139f},1,1);
	Gold->SetScalarParameterValue(TEXT("Metallic"),.55f);
	Gold->SetScalarParameterValue(TEXT("Roughness"),.34f);
	auto* Walnut = Set.Grain(Set.Timber,{.18f,.058f,.024f},1,1);
	auto* Plum = Set.Grain(Set.Wool,{.34f,.018f,.033f},1,1);
	auto* Red = Set.Grain(Set.Wool,{.49f,.031f,.046f},1,1);
	auto* Blue = Set.Grain(Set.Wool,{.025f,.075f,.096f},1,1);
	auto* Carpet = Set.Grain(Set.Wool,{.059f,.025f,.046f},5,19);
	auto* Runner = Set.Grain(Set.Wool,{.185f,.026f,.047f},1,1);
	auto* Cord = Set.Finish({.68f,.27f,.072f},.12f);
	auto* Night = Set.Finish({.009f,.019f,.04f});
	auto* Ink = Set.Finish({.006f,.009f,.016f});
	auto* Milk = Set.Finish({1.f,.603f,.293f},1.66f);
	auto* Amber = Set.Finish({1.f,.399f,.091f},1.42f);
	auto* Ice = Set.Finish({.36f,.69f,1.f},4.f);
	auto* Teal = Set.Finish({.035f,.31f,.218f},.62f);
	auto Box = [&](FVector P,FVector Size,UMaterialInterface* Material,bool Solid=false)
	{
		return Set.Block(Delta+P,Size,Material,Solid);
	};
	auto Floor = [&](double X,double Y,double Z,double L,double W,UMaterialInterface* Mat)
	{
		Box({X,Y,Z-12},{L,W,24},Mat,true)->CanCharacterStepUpOn = ECB_Yes;
	};
	auto Label = [&](const FString& Caption,FVector P,double Angle,double Height,double Max)
	{
		auto* T = Set.Label(*Caption,Delta+P,Angle,Height,Max);
		T->SetTextRenderColor(FColor(255,215,146));
		T->SetCullDistance(Height<9 ? 840 : 2600);
		return T;
	};
	auto Finish = [&](UStaticMeshComponent* Item, UMaterialInterface* Cloth)
	{
		Item->SetMaterialByName(TEXT("MI_Petrolio"),Cloth);
		Item->SetMaterialByName(TEXT("MI_Parete"),Blue);
		Item->SetMaterialByName(TEXT("MI_Noce"),Walnut);
		Item->SetMaterialByName(TEXT("MI_Ottone"),Gold);
		Item->SetMaterialByName(TEXT("MI_Ocra"),Cord);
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
	auto* Chairs = Group(TEXT("SM_Fauteuil"),true,Red);
	auto* Treads = Group(TEXT("SM_Corsia"),false,Runner);
	auto* Dots = Group(TEXT("Cylinder"),false,Milk);
	Dots->SetMaterial(0,Milk);
	Dots->SetCastShadow(false);
	auto Dot = [&](FVector P,double R)
	{
		Dots->AddInstance(FTransform(FRotator::ZeroRotator,P,FVector(R*.02,R*.02,.023)));
	};
	// Involucro sotto la casa e raccordo alla scala del proiettore.
	Box({2270,0,-434},{40,2120,850},Ink,true);
	Box({3775,0,-12},{2970,2080,10},Night,true);
	Floor(2596.5,0,-836,613,2080,Carpet);
	Floor(5167.5,0,-360,217,2080,Carpet);
	Box({5266,-696,-186},{20,688,348},Blue,true);
	Box({5266,402,-186},{20,1284,348},Blue,true);
	Box({5266,-296,-55},{20,112,92},Walnut,true);
	// Gradoni. Ogni fila poggia su una pedana unica. Tre scale con due alzate da 17 cm.
	for (int32 Row=0;Row<Rows;++Row)
	{
		const double X = 2980.+Row*Pitch;
		const double Z = Chair(Row,0).Z;
		for (double S : {-1.,1.})
		{
			Floor(X,475*S,Z,Pitch,774,Carpet);
			Box({X-77.,475*S,Z-20},{2,774,39},Walnut);
			Box({X-77.7,475*S,Z-2.5},{1,774,2},Gold);
			for (int32 Step=0;Step<2;++Step)
			{
				const double SX=X-38.5+77*Step, H=Z-17.+17*Step;
				Floor(SX,951*S,H,77,178,Carpet);
				Box({SX-37,951*S,H+.15},{1.4,177,.32},Gold);
				Box({SX-37,891*S,H+.4},{1.6,32,.4},Milk);
				if (S<0) { continue; }
				Floor(SX,0,H,77,176,Carpet);
				Treads->AddInstance(FTransform(FRotator(0,90,0),FVector(SX,0,H+.14)));
			}
			const FString Letter = FString::Chr(TCHAR('A'+Row));
			Box({X,90*S,Z+21},{30,5,39},Walnut);
			Box({X,87*S,Z+28},{25,2,20},Gold);
			Box({X,85.8*S,Z+28},{22,1,17},Ink);
			Box({X,85.8*S,Z+9},{19,3,3},Milk);
			Label(Letter,{X,85*S,Z+28},-90*S,13,16);
		}
		for (int32 N=0;N<Seats;++N)
		{
			const FVector At = Chair(Row,N);
			Chairs->AddInstance(FTransform(FRotator(0,90,0),At));
			auto* Number = Label(FString::Printf(TEXT("%c%02d"),'A'+Row,N+1),At+FVector(28.69,0,73),0,4.6,12.7);
			Number->SetRelativeRotation(FRotator(-10,0,0));
			if (HasSnack(Row,N))
			{
				Detail(TEXT("SM_Popcorn"),At+FVector(-8,0,49.68),N%2 ? 72 : 98,Red)->SetRelativeRotation(FRotator(2.4,N%2 ? 72 : 98,-3.6));
			}
		}
	}
	Chairs->RegisterComponent();
	Treads->RegisterComponent();
	// Boccascena con ribalta curva, bordi di ottone e un unico piano video.
	Box({2325,0,-431},{65,1830,782},Ink,true);
	for (int32 Band=0;Band<4;++Band)
	{
		const double H=-830+Band*12.;
		auto* Edge=Set.Prop(TEXT("Cylinder"),Delta+FVector(2352,0,H),0,true,
			FVector(5.3-Band*.48,18.3-Band*.36,.12),Walnut);
		Edge->CanCharacterStepUpOn=ECB_Yes;
		Set.Prop(TEXT("Cylinder"),Delta+FVector(2352,0,H+5),0,false,
			FVector(5.32-Band*.48,18.32-Band*.36,.017),Band==2 ? Amber : Gold);
	}
	for (int32 N=-14;N<=14;++N)
	{
		const double A=N*.076;
		Dot({2352+185*cos(A),810*sin(A),-786},4.2);
	}
	// Fodera più scura dietro la quinta. Si vede tra la piega e il mascherino del telo.
	auto* Lining=NewObject<UProceduralMeshComponent>(Set.Stage,NAME_None,RF_Transient);
	Lining->SetupAttachment(Set.Stage->GetRootComponent());
	Lining->SetRelativeLocation(Delta);
	Lining->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Lining->SetCanEverAffectNavigation(false);
	Lining->SetMaterial(0,Runner);
	TArray<FVector> Fabric, Normals;
	TArray<FVector2D> UV;
	TArray<int32> Faces;
	for (double Edge : {-819.,571.})
	{
		for (int32 J=0;J<=160;++J)
		{
			const double U=J/160., A=22.*UE_DOUBLE_PI*U;
			const double X=2393.+7.*FMath::Sin(A);
			const int32 N=Fabric.Num();
			for (int32 K=0;K<2;++K)
			{
				Fabric.Emplace(X,Edge+248.*U,-788.+705.*K);
				Normals.Add(FVector(1,-1.95*FMath::Cos(A),0).GetSafeNormal());
				UV.Emplace(U*10.4,K*29.4);
			}
			if (J>0) { Faces.Append({N-2,N-1,N,N,N-1,N+1}); }
		}
	}
	Lining->CreateMeshSection(0,Fabric,Faces,Normals,UV,{},{},false);
	Lining->RegisterComponent();
	Detail(TEXT("SM_Sipario"),{2404,0,-788},-90,Plum)->SetRelativeScale3D(FVector(1,1,.985));
	Detail(TEXT("SM_ArcoSala"),{2488,0,-788},-90,Plum)->SetRelativeScale3D(FVector(1,1,1.055));
	auto* Film = Set.Prop(TEXT("Plane"),Delta+Screen,0,false,{Width/100.,6.3,1},Set.Film);
	Film->SetRelativeRotation(FRotationMatrix::MakeFromXY(FVector(0,-1,0),FVector(0,0,-1)).Rotator());
	// Mascherino per formati diversi dal 16:9.
	Box(Screen-FVector(2,0,0),{1,1120,630},Ink);
	Film->ComponentTags.Add(TEXT("VoxDemoCinema"));
	for (double S : {-1.,1.})
	{
		Box(Screen+FVector(-1,S*566,0),{3,12,655},Ink);
		Box(Screen+FVector(-1,0,S*321),{3,1120,12},Ink);
		Box(Screen+FVector(2,S*575,0),{2,3,657},Gold);
		Box(Screen+FVector(2,0,S*328),{2,1153,3},Gold);
		Set.Softbox(Delta+FVector(2641,630*S,-410),Delta+FVector(2420,718*S,-450),Honey,684,558,147,435);
	}
	Set.Softbox(Delta+Screen+FVector(15,0,0),Delta+FVector(3960,0,-620),Sky,3100,2240,1050,558,false)
		->ComponentTags.Add(TEXT("CinemaBounce"));
	// Otto campate su ciascun fianco. La fascia bassa accompagna la pendenza.
	for (double S : {-1.,1.})
	{
		Box({3775,1050*S,-431},{2970,20,828},Night,true);
		for (int32 J=0;J<8;++J)
		{
			const double X=2910.+J*308.;
			const double Z=-836.+J*68.;
			const double Top = -98.;
			const double H=Top-Z;
			Box({X,1037*S,Z+H*.5},{305,10,H},Blue);
			Box({X,1027*S,Z+63},{307,22,126},Walnut);
			for (double V : {24.,109.,124.})
			{
				Box({X,1015*S,Z+V},{308,6,3},V==24 ? Amber : Gold);
			}
			for (int32 K=-5;K<=5;++K)
			{
				Box({X+K*26.,1016*S,Z+69},{3,6,76},Gold);
			}
			const double B = Top-248.;
			const bool bInlay = J==1 || J==5;
			Detail(bInlay ? TEXT("SM_Notturno") : TEXT("SM_Ventaglio"),{X,1023*S,B},S>0 ? 180 : 0,Blue);
			Set.Light(Delta+FVector(X,916*S,B+111),bInlay ? Sky : Honey,bInlay ? 397 : 482,403);
			if (J<6 && B>Z+128)
			{
				const double Height=B-Z-128;
				for (int32 Rib=-10;Rib<=10;++Rib)
				{
					Box({X+Rib*13.,1027*S,Z+128+Height*.5},{8,10,Height},Rib%5 ? Ink : Walnut);
				}
			}
			if (J==0 || J==2 || J==4)
			{
				// Diffusori surround con tela, profili ed apertura inferiore.
				const double Height=Z+199;
				Box({X,1007*S,Height},{64,52,84},Ink);
				Box({X,978*S,Height+6},{60,8,66},Blue);
				for (double Rim : {-1.,1.})
				{
					Box({X+Rim*30.5,974*S,Height},{1.6,3,78},Gold);
				}
				Box({X,977*S,Height-31},{40,6,2},Walnut);
				Box({X,973*S,Height-23},{7,1,1.4},Gold);
			}
			const double Pillar=X-154.;
			Box({Pillar,1013*S,Z+H*.5},{29,53,H+128},Walnut);
			for (int32 D=-1;D<=1;++D)
			{
				Box({Pillar+D*9.,985*S,Z+H*.5},{3,5,H+83},D ? Gold : Amber);
			}
			if (J%2==0)
			{
				Set.Softbox(Delta+FVector(Pillar,873*S,Z+187),Delta+FVector(X,610*S,Z+42),Honey,325,639,140,104);
			}
		}
		// Battenti a oblò negli angoli vicini alla ribalta.
		Box({2626,1021*S,-705},{225,32,262},Walnut);
		for (double D : {-1.,1.})
		{
			const double X=2626+D*49;
			Box({X,999*S,-721},{95,14,230},Blue);
			Box({X,989*S,-724},{87,7,5},Gold);
			Box({X,989*S,-818},{88,6,30},Gold);
			for (int32 K=0;K<2;++K)
			{
				auto* Window = Set.Prop(TEXT("Cylinder"),Delta+FVector(X,(988-4*K)*S,-668),0,false,
					FVector(.42-.08*K,.42-.08*K,.06),K ? Night : Gold);
				Window->SetRelativeRotation(FRotator(0,0,90));
			}
		}
		Box({2626,995*S,-579},{113,14,28},Teal);
		Label(TEXT("USCITA"),{2626,986*S,-579},-S*90,21,94);
		Set.Light(Delta+FVector(2655,911*S,-688),Honey,226,373);
		// Gola perimetrale e vele di legno ai lati della volta.
		for (int32 J=0;J<4;++J)
		{
			const double Y=(1007.-J*49)*S, Z=-82.+16*J;
			Box({3800,Y,Z},{2920,61,32},Walnut);
			Box({3800,Y-32*S,Z-9},{2920,4,3},Gold);
			Box({3800,Y-32*S,Z+11},{2920,5,5},J==0 ? Milk : Amber);
		}
	}
	// Plafoniere e cielo stellato. Le stelle sono raggruppate e non proiettano ombre.
	FRandomStream Stars(772);
	for (int32 I=0;I<510;++I)
	{
		Dot({Stars.FRandRange(2560,5210),Stars.FRandRange(-832,832),-20},Stars.FRandRange(.63f,2.1f));
	}
	for (int32 K=0;K<3;++K)
	{
		const double X = 3010.+K*839.;
		Detail(TEXT("SM_Rosone"),{X,0,-18},0,Blue);
		Set.Softbox(Delta+FVector(X,0,-102),Delta+FVector(X,0,-730),{1.f,.68f,.44f},K==2?1320:2510,1070,352,352,!bLight || K==1);
		for (double S : {-1.,1.})
		{
			Set.Light(Delta+FVector(X,682*S,-156),{.27f,.46f,1.f},432,612);
			Box({X,786*S,-23},{831,5,10},Gold);
			for (int32 J=0;J<3;++J)
			{
				const double Y=(280+156*J)*S;
				Box({X,Y,-22},{678,3,7},Gold);
				for (double Side : {-1.,1.})
				{
					Dot({X+Side*347,Y,-27},5);
				}
			}
		}
		Box({X+412,0,-28},{29,1714,22},Walnut);
		Box({X+412,0,-40},{7,1711,3},Amber);
	}
	// Fondale della sala, finestrelle da proiezione e indicazioni per il ritorno.
	Box({5251,0,-135},{24,417,132},Walnut);
	for (int32 J=-1;J<=1;++J)
	{
		const double Y=J*129.;
		Box({5237,Y,-131},{14,115,86},Gold);
		Box({5228,Y,-131},{8,109,80},Ink);
		for (int32 I=0;I<3;++I)
		{
			auto* Port = Set.Prop(TEXT("Cylinder"),Delta+FVector(5221-I*5,Y,-131),0,false,
				FVector(.58-.14*I,.58-.14*I,.08),I==0 ? Gold : (I==2 && !J ? Ice : Ink));
			Port->SetRelativeRotation(FRotator(90,0,0));
		}
	}
	Set.Light(Delta+FVector(5165,0,-136),Sky,235,431);
	// Riempimento posteriore, soprattutto per le spalliere nel profilo senza rimbalzi.
	Set.Softbox(Delta+FVector(5184,0,-172),Delta+FVector(4371,0,-399),Honey,bLight ? 990 : 623,1170,619,91);
	for (double S : {-1.,1.})
	{
		Box({5242,0,-135+S*71},{26,451,6},Gold);
		Box({5234,0,-135+S*76},{12,450,3},Amber);
		Box({5242,S*213,-135},{24,8,135},Gold);
	}
	for (int32 N=0;N<6;++N)
	{
		Box({5245,0,-273.-N*8.},{20,344,4},Walnut);
	}
	Label(TEXT("C I N E M A     A U R O R A"),{5236,0,-236},180,24,369);
	Box({5252,-296,-87},{12,160,40},Teal);
	Label(TEXT("CABINA"),{5244,-296,-86},180,22,123);
	for (double S : {-1.,1.})
	{
		for (double Y : {549.,862.})
		{
			Detail(TEXT("SM_Ventaglio"),{5245,Y*S,-323},90,Blue);
			Set.Light(Delta+FVector(5167,Y*S,-198),Honey,303,395);
		}
	}
	Set.Light(Delta+FVector(5110,-298,-201),Honey,141,314);
	Dots->RegisterComponent();
	FActorSpawnParameters Params;
	Params.ObjectFlags |= RF_Transient;
	auto* Anchor = World->SpawnActor<AActor>(Params);
	if (!Anchor) { return false; }
	auto* Root = NewObject<USceneComponent>(Anchor,NAME_None,RF_Transient);
	Anchor->SetRootComponent(Root);
	Root->RegisterComponent();
	Anchor->SetActorLocation(Set.Stage->GetActorLocation()+Delta+Screen);
	Anchor->SetActorScale3D(FVector(Width/100.,1,1));
	Anchor->Tags.Add(TEXT("VoxCinemaSchermo"));
	UE_LOG(LogVoxShow,Display,TEXT("cinema: %d file, %d posti, telo %.2f m"),Rows,Chairs->GetInstanceCount(),Width/100.);
	return true;
}
