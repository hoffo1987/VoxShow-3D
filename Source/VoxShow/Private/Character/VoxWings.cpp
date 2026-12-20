#include "VoxRoomDresser.h"

// Il piano di riferimento è il piede del setto. Il livello contiene già tutti i muri solidi.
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
		if (!Set.Accepts(Mesh)) { return false; }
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
	auto* Fabric = Set.Grain(Set.PanelFabric,{.043f,.088f,.101f},1,1);
	auto* Cove = Set.Finish({.055f,.041f,.029f},0,.45f);
	auto* Milk = Set.Finish({1.f,.738f,.427f},2.45f);
	auto* Brass = Set.Grain(Set.Satin,{.61f,.341f,.117f},1.8f,2.4f);
	Brass->SetScalarParameterValue(TEXT("Metallic"),.55f);
	Brass->SetScalarParameterValue(TEXT("Roughness"),.42f);
	// Il modulo da 240 cm contiene quattro volte le scaglie del precedente.
	auto* Ivory = Set.Grain(Stone,{.62f,.60f,.57f},3.01f,2.585f);
	Ivory->SetScalarParameterValue(TEXT("Roughness"),.325f);
	auto* Baseboard = Set.Grain(Set.Timber,{.099f,.044f,.028f},47,3);
	auto* Landing = Set.Grain(Set.Wool,{.122f,.104f,.084f},32,9);

	// Sostituzione locale delle finiture sui solidi esistenti, sotto la finitura calpestabile.
	// Restano invariati i solidi delle ante e delle finestre.
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		if (!It->ActorHasTag(TEXT("VoxGenerato"))) { continue; }
		const FVector P = It->GetActorLocation()-Zero;
		auto* Part = It->GetStaticMeshComponent();
		if (P.Z == -5 && FMath::Abs(P.Y)<Outer)
		{
			if (P.X<0) { Part->SetMaterial(0,P.X<Portal && P.X>Entry+250 ? Ivory : Landing); }
			else if (P.X < Left->GetSize().X) { Part->SetMaterial(0,Baseboard); }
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
	if (!DressVoxFoyer(Set,O,Entry,Portal,Stone)) { return false; }
	for (double S : {-1.,1.})
	{
		// Il coprifilo del portale termina a 268,37 cm. Giunto di 1,3 mm.
		constexpr double Start = 268.5;
		Panel(Portal+11.4,S*(Outer+Start)/2,6,2.8,Outer-Start,12,Cove);
		Panel(Portal+13.15,S*(Outer+Start)/2,11.2,.7,Outer-Start,1,Brass);
		Panel(Portal*.5,S*(Outer-1.35),6,-Portal,2.7,12,Cove);
		Panel(Portal*.5,S*(Outer-2.85),11.2,-Portal,.7,1,Brass);
	}
	Set.Softbox(O+FVector(-213,0,285),O+FVector(0,0,140),Day,bLight ? 480 : 325,537,335,116,true);
	for (double S : {-1.,1.})
	{
		Panel(-.74,S*(Gap-1),162,1.5,2,301,Cove);
		Panel(3,S*(Gap+.3),162,6,.64,301,Brass);
		Square(O+FVector(-120,S*460,H));
		Set.Light(O+FVector(-113,S*460,244),Day,570,464);
	}
	return DressVoxGalleries(Set,O,Places);
}
