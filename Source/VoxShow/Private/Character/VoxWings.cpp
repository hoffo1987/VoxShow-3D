#include "VoxRoomDresser.h"

// Il piano di riferimento è il piede del setto. Il modello si monta solo
// nella visita locale del 036. Il livello contiene già tutti i muri solidi.
bool DressVoxWings(FVoxRoomDresser& Set, UWorld* World, const TMap<FName,FBox>& Places)
{
	const FBox* Left = Places.Find(TEXT("corridoio_sx"));
	const FBox* Right = Places.Find(TEXT("corridoio_dx"));
	if (!Left || !Right || !Left->GetSize().Equals(FVector(3700,360,320),.1) ||
		!Left->GetSize().Equals(Right->GetSize(),.1)) { return false; }
	for (const TCHAR* Name : {TEXT("SM_Caffe"), TEXT("SM_Pellicola"), TEXT("SM_Plafone"),
		TEXT("SM_VoxShow"),TEXT("SM_Portone"),TEXT("SM_AntaIngresso"),TEXT("SM_BancoIngresso"),
		TEXT("SM_LampadaIngresso"),TEXT("SM_Salotto"),TEXT("SM_TavoloLettura"),TEXT("SM_Imbotte"),
		TEXT("SM_Seminato"),TEXT("SM_Accordo"),TEXT("SM_NuvolaIngresso"),
		TEXT("SM_Quinte"),TEXT("SM_Solchi"),TEXT("SM_Felce"),TEXT("SM_Ficus"),TEXT("SM_Tramonto"),TEXT("SM_Partitura"),
		TEXT("SM_Bussola")})
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Modelli/Ingresso/%s.%s"),Name,Name);
		UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr,*Path);
		if (!Mesh || !Mesh->HasValidNaniteData()) { return false; }
		Set.Models.Add(FName(Name),Mesh);
	}
	auto* Stone = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/VoxShow/Materiali/M_VoxGraniglia.M_VoxGraniglia"));
	if (!Stone) { return false; }
	const FVector Zero(Left->Min.X,(Left->Max.Y+Right->Min.Y)*.5,Left->Min.Z);
	const FVector Base = Set.Stage->GetActorLocation();
	const FVector O = Zero-Base;
	const double Entry = Places.FindChecked(TEXT("foyer")).Min.X-Zero.X;
	if (!FMath::IsNearlyEqual(Entry,-1390.,.1)) { return false; }
	const double Portal = -418;
	const double Gap = Right->Min.Y-Zero.Y;
	const double Outer = Right->Max.Y-Zero.Y;
	const double H = Left->GetSize().Z;
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	auto* Petrol = Set.Grain(Set.PanelFabric,{.026f,.082f,.094f},1,1);
	auto* Joint = Set.Finish({.011f,.023f,.023f});
	auto* Fabric = Set.Grain(Set.PanelFabric,{.043f,.088f,.101f},1,1);
	auto* Cove = Set.Finish({.055f,.041f,.029f},0,.45f);
	auto* Milk = Set.Finish({1.f,.738f,.427f},2.45f);
	auto* Brass = Set.Grain(Set.Satin,{.61f,.341f,.117f},1.8f,2.4f);
	Brass->SetScalarParameterValue(TEXT("Metallic"),.55f);
	Brass->SetScalarParameterValue(TEXT("Roughness"),.42f);
	auto* Timber = Set.Grain(Set.Timber,{.414f,.185f,.074f},.84f,1.05f);
	auto* DarkOak = Set.Grain(Set.Timber,{.13f,.051f,.029f},2,1);
	// Il modulo da 240 cm contiene quattro volte le scaglie del precedente.
	auto* Ivory = Set.Grain(Stone,{.62f,.60f,.57f},3.01f,2.585f);
	Ivory->SetScalarParameterValue(TEXT("Roughness"),.325f);
	auto* Landing = Set.Grain(Set.Wool,{.122f,.104f,.084f},32,9);
	auto* Honey = Set.Grain(Set.Wool,{.144f,.112f,.079f},9,92);
	auto* Velvet = Set.Grain(Set.Wool,{.103f,.045f,.055f},9,92);

	// Sostituzione locale delle finiture sui solidi esistenti, senza sovrapporre
	// un altro pavimento o modificare la collisione di ante e finestre.
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
		const FVector P = It->GetActorLocation()-Zero;
		auto* Part = It->GetStaticMeshComponent();
		if (P.Z == -5 && FMath::Abs(P.Y)<Outer)
		{
			if (P.X<0) { Part->SetMaterial(0,P.X<Portal && P.X>Entry+250 ? Ivory : Landing); }
			else if (P.X < Left->GetSize().X) { Part->SetMaterial(0,P.Y<0 ? Honey : Velvet); }
		}
		if (P.X < 21 && P.Z > 0 && P.Z < H && FMath::Abs(P.Y) < Outer+20)
		{
			Part->SetMaterial(0,P.X<=0 ? Fabric : Petrol);
		}
	}

	auto Panel = [&](double X, double Y, double Z, double L, double W, double T, UMaterialInterface* Mat)
	{
		return Set.Block(O+FVector(X,Y,Z),{L,W,T},Mat);
	};
	auto Square = [&](FVector At)
	{
		auto* Light = Set.Prop(TEXT("SM_Plafone"),At);
		Light->SetMaterial(Light->GetMaterialIndex(TEXT("MI_Opale")),Milk);
	};
	const FLinearColor Day(1.f,.846f,.689f);
	const FLinearColor Amber(1.f,.654f,.403f);
	if (!DressVoxFoyer(Set,O,Entry,Portal,Stone)) { return false; }
	for (double S : {-1.,1.})
	{
		Panel(Portal+11.4,S*(Outer+267)/2,6,2.8,Outer-267,12,Cove);
		Panel(Portal+13,S*(Outer+267)/2,11.2,.7,Outer-267,1,Brass);
		Panel(Portal*.5,S*(Outer-1.35),6,-Portal,2.7,12,Cove);
		Panel(Portal*.5,S*(Outer-2.85),11.2,-Portal,.7,1,Brass);
	}
	Set.Softbox(O+FVector(-213,0,285),O+FVector(0,0,140),Day,bLight ? 480 : 325,537,335,116,true);
	for (int32 I=0; I<2; ++I)
	{
		const double S = I==0 ? -1. : 1.;
		const FBox& Bounds = I==0 ? *Left : *Right;
		const FVector Lane = O+FVector(0,Bounds.GetCenter().Y-Zero.Y,0);
		const double Run = Bounds.GetSize().X;
		auto* Wood = I==0 ? Timber : DarkOak;
		auto* Sign = I==0 ? TEXT("SM_Caffe") : TEXT("SM_Pellicola");
		Panel(-.74,S*(Gap-1),162,1.5,2,301,Cove);
		Panel(3,S*(Gap+.3),162,6,.64,301,Brass);
		Panel(Run*.5,S*(Gap+1.6),6,Run,3.2,12,Cove);
		Panel(Run*.5,S*(Gap+3.3),11.2,Run,.55,1,Brass);
		Panel(Run*.5,S*(Gap+2),H-4,Run,4,8,Cove);
		Panel(Run*.5,S*(Outer-2),H-4,Run,4,8,Wood);
		double Prev=0;
		auto Plinth = [&](double End)
		{
			Panel((Prev+End)*.5,S*(Outer-1.6),6,End-Prev,3.2,12,Wood);
			Panel((Prev+End)*.5,S*(Outer-3.3),11.2,End-Prev,.55,1,Brass);
		};
		for (int32 J=0; J<4; ++J)
		{
			const int32 N = I*4+J+1;
			const FBox* Room = Places.Find(FName(*FString::Printf(TEXT("stanza_%d"),N)));
			if (!Room) { return false; }
			const double X = Room->GetCenter().X-Zero.X;
			Plinth(X-55);
			Prev = X+55;
			DressVoxDisplays(Set,O+FVector(X-185,S*Gap,0),N);
			// Numero perpendicolare alla parete, visibile dai due sensi di marcia.
			const FVector Flag = Lane+FVector(X-112,S*140,251);
			Set.Block(Flag,{7,80,53},Wood);
			Set.Block(Flag+FVector(0,0,-25),{7.5,80,1.7},Brass);
			for (double Face : {-1.,1.})
			{
				Set.Block(Flag+FVector(Face*3.54,0,0),{.5,74,45},Joint);
				Set.Label(*FString::Printf(TEXT("%02d"),N),Flag+FVector(Face*3.89,0,0),Face<0 ? 180 : 0,39,65)->SetTextRenderColor(FColor(255,230,177));
			}
			for (double D : {-126.,291.})
			{
				const FVector Roof = Lane+FVector(X+D,0,H);
				Square(Roof);
				const float T = float((X+D)/Run);
				const FLinearColor Hue = FMath::Lerp(Day,I==0 ? FLinearColor(1.f,.595f,.283f) : FLinearColor(1.f,.53f,.44f),T);
				auto* Fill = Set.Light(Roof-FVector(0,0,62),Hue, I==0 ? 505+T*280 : 515-T*72, 462);
				Fill->SetMaxDrawDistance(3150.f);
				Fill->SetMaxDistanceFadeRange(810.f);
			}
		}
		Plinth(Run);
		Square(Lane+FVector(-120,0,H));
		Set.Light(Lane+FVector(-113,0,244),Day,570,464);
		// Le insegne sospese non riducono la luce libera delle porte.
		const FVector Arrival = Lane+FVector(Run-126,0,267);
		Set.Block(Arrival,{6,195,87},Petrol);
		Set.Block(Arrival-FVector(0,0,42),{6.5,195,2},Brass);
		for (double Side : {-1.,1.}) { Set.Block(Arrival+FVector(0,Side*76,48),{2,2,10},Cove); }
		Set.Prop(Sign,Arrival-FVector(3.1,0,0),90,false,FVector(.62),Brass);
		Set.Softbox(Arrival-FVector(170,0,37),Arrival,Amber,185,291,124,39);
		Set.Light(Lane+FVector(Run+36,0,190),I==0 ? Amber : FLinearColor(1.f,.48f,.32f),I==0 ? 1150 : 320,363);
	}
	return true;
}
