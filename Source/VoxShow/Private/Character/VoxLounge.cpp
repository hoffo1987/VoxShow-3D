#include "VoxRoomDresser.h"

namespace
{
struct FLoungePiece
{
	const TCHAR* Model;
	FVector Center;
	float Yaw;
};

// Origine al pavimento della sala. Il rovere finisce a 5,1 mm, il tappeto a 11,5 mm.
const FLoungePiece LoungeLayout[] = {
	{TEXT("SM_PosaRistoro"),{0,0,0},0},
	{TEXT("SM_ParetiRistoro"),{0,0,0},0},
	{TEXT("SM_SerraRistoro"),{0,0,0},0},
	{TEXT("SM_SoffittoRistoro"),{0,0,0},0},
	{TEXT("SM_LampadarioRistoro"),{0,0,0},0},
	{TEXT("SM_BarParete"),{0,0,0.51},0},
	{TEXT("SM_BarBanco"),{0,0,0.51},0},
	{TEXT("SM_BarScorte"),{0,0,0.51},0},
	{TEXT("SM_BarEspresso"),{0,0,0.51},0},
	{TEXT("SM_BarDolci"),{0,0,0.51},0},
	{TEXT("SM_BarServizio"),{0,0,0.51},0},
	{TEXT("SM_SalottoLuna"),{35,417,1.15},0},
	{TEXT("SM_SalottoConca"),{-165,244,1.15},0},
	{TEXT("SM_SalottoAla"),{222,224,1.15},0},
	{TEXT("SM_SalottoPausa"),{40,280,1.15},0},
	{TEXT("SM_Spuma"),{-282,-487,0.51},0},
	{TEXT("SM_Calcetto"),{-314,308,0.51},0},
	{TEXT("SM_RadioVisione"),{446,0,0},90},
	{TEXT("SM_Dischi"),{446,0,0.51},90},
};

void LoungeBodies(FVoxRoomDresser& Set, FVector O, UMaterialInterface* Dark)
{
	// Le scocche hanno collisioni semplici anche nel profilo leggero. Nessun gradino sui tappeti.
	auto Body = [&](double X, double Y, double W, double D, double H)
	{
		auto* Hull = Set.Block(O+FVector(X,Y,H*.5),{W,D,H},Dark,true);
		Hull->SetVisibility(false);
		Hull->SetCastShadow(false);
	};
	Body(102,-443,501,86,266);
	Body(148,-272,394,77,107);
	Body(311,-356,74,92,221);
	Body(258,-275,126,56,155);
	for (double X : {19.,99.}) { Body(X,-201,43,43,95); }
	Body(-282,-446,149,81,208);
	Body(-314,308,148,79,94);
	Body(-314,308,112,123,84);
	Body(412,0,75,399,67);
	Body(420,0,52,426,243);
	Body(35,415,236,87,94);
	for (double S : {-1.,1.}) { Body(35+122*S,385,62,87,90); }
	Body(-168,241,88,91,97);
	Body(224,225,96,98,114);
	Body(171,149,59,59,41);
	Body(40,285,140,84,42);
	Body(27,478,562,25,61);
	Body(373,-187,58,58,103);
	Body(372,303,63,63,107);
	Body(-393,-263,46,46,106);
}

void LoungeLighting(FVoxRoomDresser& Set, FVector O)
{
	const FLinearColor Day(1.f,.877f,.744f), Honey(1.f,.68f,.412f), Sky(.621f,.867f,1.f);
	const bool bLight = FParse::Param(FCommandLine::Get(),TEXT("VoxStudioLight"));
	auto Fill = [&](FVector At,FVector Aim,FLinearColor Hue,float Power,float Radius,float W,float H,bool Shadow=false)
	{
		auto* Lamp = Set.Softbox(O+At,O+Aim,Hue,Power*(bLight ? .69f : .415f),Radius,W,H,Shadow && !bLight);
		Lamp->SetMaxDrawDistance(2650.f);
		Lamp->SetMaxDistanceFadeRange(539.f);
	};
	Fill({18,263,215},{48,308,21},Day,656,490,141,108,true);
	Fill({10,-267,271},{88,-292,77},Day,773,494,203,129,true);
	Fill({-255,0,276},{-253,17,1},Day,659,478,129,174);
	Fill({273,-28,277},{418,0,109},Day,411,421,222,72);
	Fill({66,-362,237},{76,-467,128},Honey,226,273,185,36);
	Fill({241,-351,229},{278,-459,175},Day,194,225,123,48);
	Fill({268,-232,145},{258,-278,116},Day,31,93,95,11);
	Fill({-281,-369,180},{-282,-439,110},Day,117,254,104,52);
	Fill({-83,152,229},{-234,301,37},Day,402,430,119,76);
	Fill({36,451,174},{36,82,106},Sky,425,441,337,107);
	Fill({24,309,247},{34,480,134},Honey,192,292,289,38);
	Fill({382,0,169},{0,0,130},Sky,172,349,260,131);
	for (double Side : {-1.,1.})
	{
		Fill({-388,Side*184,206},{-448,Side*235,147},Honey,56,149,38,77);
		Fill({301,Side*318,244},{430,Side*279,135},Honey,178,278,136,42);
	}
}
}

bool DressVoxLounge(FVoxRoomDresser& Set, FVector O, UMaterialInterface* Tally)
{
	auto Master = [](const TCHAR* Family)
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Materiali/M_Vox%s.M_Vox%s"), Family, Family);
		return LoadObject<UMaterialInterface>(nullptr,*Path);
	};
	auto* Wood = Master(TEXT("AliFrassino"));
	auto* Alloy = Master(TEXT("AliAnodizzato"));
	auto* Cloth = Master(TEXT("AliLino"));
	auto* Mesh = Master(TEXT("AliMaglia"));
	auto* Enamel = Master(TEXT("AliLacca"));
	auto* Felt = Master(TEXT("AliFeltro"));
	auto* Planks = Master(TEXT("AliRovere"));
	auto* Speckle = Master(TEXT("Graniglia"));
	auto* Jasper = Master(TEXT("FoyerRosso"));
	auto* Green = Master(TEXT("FoyerVerde"));
	auto* Velvet = Master(TEXT("FoyerSaia"));
	auto* Cream = Master(TEXT("FoyerOnice"));
	if (!Wood || !Alloy || !Cloth || !Mesh || !Enamel || !Felt || !Planks ||
		!Speckle || !Jasper || !Green || !Velvet || !Cream || !Tally) { return false; }
	auto Grain = [&](UMaterialInterface* Material,FLinearColor Tint,float U,float V,float Rough,float Metal=0.f)
	{
		auto* Finish = Set.Grain(Material,Tint,U,V);
		Finish->SetScalarParameterValue(TEXT("Roughness"),Rough);
		Finish->SetScalarParameterValue(TEXT("Metallic"),Metal);
		return Finish;
	};
	auto* Brass = Grain(Alloy,{.68f,.382f,.146f},2.68f,3.8f,.31f,.76f);
	auto* Dark = Grain(Alloy,{.053f,.059f,.064f},2.1f,2.1f,.414f,.57f);
	auto* Porcelain = Grain(Enamel,{.89f,.768f,.56f},1,1,.28f);
	const TMap<FName,UMaterialInterface*> Finishes = {
		{TEXT("MI_Noce"),Grain(Wood,{.242f,.101f,.045f},1.13f,2.4f,.42f)},
		{TEXT("MI_Legno"),Grain(Wood,{.476f,.241f,.102f},.91f,2.22f,.37f)},
		{TEXT("MI_Ottone"),Brass},{TEXT("MI_Metallo"),Dark},
		{TEXT("MI_Alluminio"),Grain(Alloy,{.69f,.72f,.734f},3,4,.28f,.73f)},
		{TEXT("MI_Schermo"),Grain(Enamel,{.008f,.014f,.02f},1.64f,1.64f,.35f,.17f)},
		{TEXT("MI_Petrolio"),Grain(Enamel,{.017f,.13f,.124f},.53f,.53f,.36f,.15f)},
		{TEXT("MI_Smalto"),Grain(Enamel,{.029f,.195f,.204f},2,2,.29f,.19f)},
		{TEXT("MI_Argilla"),Grain(Enamel,{.65f,.129f,.06f},1.63f,1.63f,.38f,.12f)},
		{TEXT("MI_Ocra"),Grain(Velvet,{.657f,.284f,.046f},1.2f,1.2f,.82f)},
		{TEXT("MI_Miele"),Grain(Enamel,{.963f,.391f,.072f},3,3,.52f)},
		{TEXT("MI_InOnda"),Grain(Enamel,{.758f,.034f,.015f},1.56f,1.56f,.31f,.13f)},
		{TEXT("MI_Ceramica"),Porcelain},
		{TEXT("MI_Avorio"),Grain(Cloth,{.86f,.716f,.474f},3,3,.73f)},
		{TEXT("MI_Parete"),Grain(Velvet,{.489f,.092f,.039f},1.1f,1.1f,.83f)},
		{TEXT("MI_Tela"),Grain(Cloth,{.028f,.144f,.155f},6.25f,6.25f,.82f)},
		{TEXT("MI_Risvolto"),Grain(Mesh,{.047f,.065f,.071f},1.69f,1.69f,.81f)},
		{TEXT("MI_Opale"),Set.Finish({1.f,.79f,.543f},1.83f)},
		{TEXT("MI_LED"),Set.Finish({1.f,.917f,.793f},1.74f)},
		{TEXT("MI_Foglia"),Set.Finish({.028f,.154f,.079f},0,.49f)},
		{TEXT("MI_Lamina"),Set.Finish({.018f,.108f,.073f},0,.39f)},
		{TEXT("MI_Germoglio"),Set.Finish({.084f,.236f,.096f},0,.52f)},
		{TEXT("MI_Costa"),Set.Finish({.142f,.319f,.115f},0,.59f)},
		{TEXT("MI_Stelo"),Set.Finish({.056f,.188f,.089f},0,.58f)},
		{TEXT("MI_Torba"),Set.Finish({.048f,.025f,.017f},0,.94f)}
	};
	for (const FLoungePiece& Part : LoungeLayout)
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Modelli/Ristoro/%s.%s"),Part.Model,Part.Model);
		auto* Model = LoadObject<UStaticMesh>(nullptr,*Path);
		if (!Model || !Model->HasValidNaniteData())
		{
			UE_LOG(LogVoxShow,Error,TEXT("ristoro: manca il modello Nanite %s"),*Path);
			return false;
		}
		const FName Id(Part.Model);
		Set.Models.Add(Id,Model);
		auto* Object = Set.Prop(Id,O+Part.Center,Part.Yaw);
		for (FName Slot : Object->GetMaterialSlotNames())
		{
			auto* Material = Finishes.FindRef(Slot);
			if (!Material)
			{
				UE_LOG(LogVoxShow,Error,TEXT("ristoro: finitura mancante %s su %s"),*Slot.ToString(),Part.Model);
				return false;
			}
			Object->SetMaterial(Object->GetMaterialIndex(Slot),Material);
		}
		auto Override = [&](FName Slot,UMaterialInterface* Material)
		{
			const int32 Index = Object->GetMaterialIndex(Slot);
			if (Index>=0) { Object->SetMaterial(Index,Material); }
		};
		if (Id==TEXT("SM_PosaRistoro"))
		{
			Override(TEXT("MI_Legno"),Grain(Planks,{.704f,.637f,.581f},1,1,.436f));
			Override(TEXT("MI_Ceramica"),Grain(Speckle,{.869f,.813f,.701f},.84f,.84f,.392f));
			Override(TEXT("MI_Argilla"),Grain(Jasper,{.892f,.8f,.778f},.51f,.51f,.34f));
			Override(TEXT("MI_Petrolio"),Grain(Green,{.851f,.887f,.851f},.32f,.32f,.316f));
			Override(TEXT("MI_Smalto"),Grain(Cloth,{.049f,.238f,.208f},5,5,.88f));
			Override(TEXT("MI_Risvolto"),Grain(Felt,{.017f,.082f,.094f},2,2,.89f));
			Override(TEXT("MI_Ocra"),Grain(Cloth,{.91f,.68f,.372f},1.7f,1.7f,.84f));
			Override(TEXT("MI_Miele"),Grain(Cloth,{.874f,.377f,.065f},5,5,.87f));
			Object->SetCastShadow(false);
		}
		else if (Id==TEXT("SM_ParetiRistoro"))
		{
			Override(TEXT("MI_Parete"),Grain(Felt,{.097f,.235f,.225f},.57f,.57f,.86f));
			Override(TEXT("MI_LED"),Set.Finish({1.f,.72f,.421f},1.18f));
		}
		else if (Id==TEXT("SM_RadioVisione"))
		{
			Override(TEXT("MI_Parete"),Grain(Cloth,{.049f,.103f,.116f},1.37f,1.37f,.87f));
			Override(TEXT("MI_Petrolio"),Set.Finish({.011f,.069f,.076f},.38f,.62f));
			Override(TEXT("MI_Tela"),Set.Finish({.028f,.039f,.041f},0,.49f));
			Override(TEXT("MI_Smalto"),Set.Finish({.163f,.546f,.512f},.49f));
			Override(TEXT("MI_InOnda"),Tally);
		}
		else if (Id==TEXT("SM_BarBanco") || Id==TEXT("SM_BarParete"))
		{
			Override(TEXT("MI_Ceramica"),Grain(Cream,{.944f,.875f,.804f},.73f,.73f,.253f));
		}
		else if (Id==TEXT("SM_BarDolci"))
		{
			Override(TEXT("MI_Ocra"),Grain(Felt,{.87f,.409f,.086f},1,1,.66f));
		}
		else if (Id==TEXT("SM_Calcetto"))
		{
			Override(TEXT("MI_Petrolio"),Grain(Felt,{.041f,.249f,.125f},.95f,.95f,.56f));
		}
	}
	LoungeBodies(Set,O,Dark);
	LoungeLighting(Set,O);
	const FColor Milk(255,235,197), Ink(22,17,14);
	auto Sign = [&](const TCHAR* Words,FVector At,float Yaw,float Size,float Width,FColor Color)
	{
		auto* Label = Set.Label(Words,O+At,Yaw,Size,Width);
		Label->SetTextRenderColor(Color);
		Label->SetCullDistance(Size<5.f ? 560.f : 2480.f);
	};
	Sign(TEXT("CAFFÈ DI SCENA"),{75.5,-454.67,222.51},90,16,142,Milk);
	Sign(TEXT("SPUMA"),{-282,-411.4,184.51},90,18,95,Milk);
	Sign(TEXT("Cornetti"),{223,-245.1,109.51},90,2.85f,23,Ink);
	Sign(TEXT("Maritozzi"),{258,-245.1,109.51},90,2.85f,23,Ink);
	Sign(TEXT("Crostatine"),{293,-245.1,109.51},90,2.85f,23,Ink);
	Sign(TEXT("STUDI"),{425.7,-58,225},180,15,67,Milk);
	Sign(TEXT("IN ONDA"),{425.7,85,225},180,11,71,Milk);
	for (int32 I=0;I<8;++I)
	{
		Sign(*FString::Printf(TEXT("%02d"),I+1),{425.24,-104.+64*(I%4),179.-53*(I/4)},180,20,29,Milk);
	}
	UE_LOG(LogVoxShow,Display,TEXT("ristoro: %d modelli Nanite, spia dello studio 01 collegata"),int32(UE_ARRAY_COUNT(LoungeLayout)));
	return true;
}
