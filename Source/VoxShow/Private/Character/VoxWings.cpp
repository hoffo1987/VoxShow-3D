#include "VoxRoomDresser.h"

// Il piano di riferimento è il piede del setto. Il modello si monta solo
// nella visita locale del 033. Il livello contiene già tutti i muri solidi.
bool DressVoxWings(FVoxRoomDresser& Set, UWorld* World, const TMap<FName,FBox>& Places)
{
	const FBox* Left = Places.Find(TEXT("corridoio_sx"));
	const FBox* Right = Places.Find(TEXT("corridoio_dx"));
	if (!Left || !Right || !Left->GetSize().Equals(FVector(3700,360,320),.1) ||
		!Left->GetSize().Equals(Right->GetSize(),.1)) { return false; }
	for (const TCHAR* Name : {TEXT("SM_Caffe"), TEXT("SM_Pellicola"), TEXT("SM_Intarsio"), TEXT("SM_Nastro"), TEXT("SM_Plafone")})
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
	const double Back = Places.FindChecked(TEXT("foyer")).Min.X-Zero.X;
	const double Portal = -418;
	const double Gap = Right->Min.Y-Zero.Y;
	const double Outer = Right->Max.Y-Zero.Y;
	const double H = Left->GetSize().Z;
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	auto* Petrol = Set.Grain(Set.PanelFabric,{.026f,.082f,.094f},1,1);
	auto* Joint = Set.Finish({.011f,.023f,.023f});
	auto* Reveal = Set.Finish({.735f,.609f,.455f},0,.53f);
	auto* Cove = Set.Finish({.055f,.041f,.029f},0,.45f);
	auto* White = Set.Finish({1.f,.821f,.582f},1.95f);
	auto* Milk = Set.Finish({1.f,.738f,.427f},2.45f);
	auto* Brass = Set.Grain(Set.Satin,{.61f,.341f,.117f},1.8f,2.4f);
	Brass->SetScalarParameterValue(TEXT("Metallic"),.55f);
	Brass->SetScalarParameterValue(TEXT("Roughness"),.42f);
	auto* Strip = Set.Grain(Set.Satin,{.564f,.321f,.103f},3,3);
	Strip->SetScalarParameterValue(TEXT("Metallic"),.63f);
	auto* Timber = Set.Grain(Set.Timber,{.414f,.185f,.074f},.84f,1.05f);
	auto* DarkOak = Set.Grain(Set.Timber,{.13f,.051f,.029f},2,1);
	auto* Ivory = Set.Grain(Stone,{.61f,.59f,.565f},6.2f,7.9f);
	Ivory->SetScalarParameterValue(TEXT("Roughness"),.43f);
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
			if (P.X<0) { Part->SetMaterial(0,P.X<Portal ? Ivory : Landing); }
			else if (P.X < Left->GetSize().X) { Part->SetMaterial(0,P.Y<0 ? Honey : Velvet); }
		}
		if (P.X < 21 && P.Z > 0 && P.Z < H && FMath::Abs(P.Y) < Outer+20)
		{
			Part->SetMaterial(0,Petrol);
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
	const double Mid = (Back+Portal-10)*.5;
	const double Length = Portal-10-Back;
	Panel(Mid,0,H-1.6,Length,620,3,White);
	Panel(Back+3,0,H-5,6,620,10,Cove);
	Panel(Portal-13,0,H-5,6,620,10,Cove);
	Panel(Back+1.4,0,7,2.8,620,14,Timber);
	for (double S : {-1.,1.})
	{
		Panel(Mid,S*307,H-5,Length,6,10,Cove);
		Panel(Mid,S*308.6,7,Length,2.8,14,Timber);
		for (int32 I=1; I<=4; ++I)
		{
			Panel(Back+I*Length/5.,S*309.85,161,.62,.34,298,Joint);
		}
		// Battuta chiara e coprifilo sui due lati della spalla.
		Panel(Portal,S*258.2,133,21,3.6,266,Reveal);
		for (double End : {-1.,1.})
		{
			Panel(Portal+End*10.4,S*261.8,132,1.1,10.8,264,Reveal);
			Panel(Portal+End*10.4,S*267.7,289,1,.62,48,Joint);
		}
		Panel(Portal-11.45,S*288.6,7,3,42.8,14,Timber);
		Panel(Portal,S*256.4,6.6,23,1.5,13.2,Timber);
		Panel(Portal+11.4,S*(Outer+267)/2,6,2.8,Outer-267,12,Cove);
		Panel(Portal+13,S*(Outer+267)/2,11.2,.7,Outer-267,1,Brass);
		Panel(Portal*.5,S*(Outer-1.35),6,-Portal,2.7,12,Cove);
		Panel(Portal*.5,S*(Outer-2.85),11.2,-Portal,.7,1,Brass);
		Set.Label(TEXT("VOXSHOW"),O+FVector(Portal+1+10,S*455,156),0,37,235)->SetTextRenderColor(FColor(234,197,139));
		Panel(Portal+11.3,S*455,123,.9,146,1.8,Brass);
	}
	Panel(Portal,0,264.5,21,514,3,Reveal);
	for (double End : {-1.,1.}) { Panel(Portal+End*10.4,0,267,1.1,534,8,Reveal); }
	Panel(Portal,0,.1,4,511,.2,Strip);
	Panel(-1.6,0,6,3.2,2*Gap,12,Cove);
	Panel(-3.3,0,11.2,.55,2*Gap,1,Brass);
	Panel(-2,0,H-4,4,2*Gap,8,Cove);
	Panel(-.16,0,162,.35,.82,300,Joint);
	for (double Y : {-149.,0.,149.})
	{
		Set.Prop(TEXT("SM_Intarsio"),O+FVector(Portal-106,Y,.025),0,false,FVector(1.15,1,1),Strip);
	}
	Set.Prop(TEXT("SM_Nastro"),O+FVector(-535,-280,0),0,true,FVector(.75,1,1),Timber);
	Set.Prop(TEXT("SM_Caffe"),O+FVector(-.12,-133,169),90,false,FVector::OneVector,Brass);
	Set.Prop(TEXT("SM_Pellicola"),O+FVector(-.12,133,169),90,false,FVector::OneVector,Brass);
	// Al ritorno il marchio si legge dal centro del portale.
	Panel(Back+.8,0,160,1.6,356,126,Cove);
	Set.Label(TEXT("V O X S H O W"),O+FVector(Back+2,0,179),0,40,306)->SetTextRenderColor(FColor(247,206,137));
	Set.Label(TEXT("STUDI DI DOPPIAGGIO"),O+FVector(Back+2,0,133),0,13,258);
	Panel(Back+1.8,0,153,.6,147,1.1,Brass);
	for (double X : {Mid-177,Mid+177})
	{
		Set.Softbox(O+FVector(X,0,297),O+FVector(X,0,0),Day,747,658,476,314,true);
	}
	Set.Softbox(O+FVector(Back+182,0,252),O+FVector(Back,0,145),Day,244,346,230,92);
	Square(O+FVector(-210,0,H));
	Set.Softbox(O+FVector(-213,0,285),O+FVector(0,0,140),Day,bLight ? 595 : 398,537,335,116,true);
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
