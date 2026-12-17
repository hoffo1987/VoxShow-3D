#include "VoxRoomDresser.h"

namespace
{
struct FLoungePiece
{
	const TCHAR* Model;
	FVector Center;
	float Yaw;
};

struct FLoungeSurface
{
	const TCHAR* Models;
	const TCHAR* Slot;
	const TCHAR* Family;
	float R, G, B, U, V, Roughness, Metal, Specular, Glow;
};

constexpr FLoungeSurface LoungeSurfaces[] = {
#define VOX_TINT(Models,Slot,Family,...) {TEXT(Models),TEXT(Slot),TEXT(Family),__VA_ARGS__},
#include "VoxLoungeFinishes.inl"
#undef VOX_TINT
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
		auto* Lamp = Set.Softbox(O+At,O+Aim,Hue,Power*(bLight ? .69f : .415f),Radius,W,H,Shadow);
		// Conservare il contatto fra piedi e pavimento anche senza l'occlusione di Lumen.
		if (bLight && Shadow) { Lamp->SetSpecularScale(.24f); }
		Lamp->SetMaxDrawDistance(2650.f);
		Lamp->SetMaxDistanceFadeRange(539.f);
	};
	// Luce riflessa dal piano chiaro. Senza Lumen il bordo esterno rimaneva nero.
	if (bLight)
	{
		Fill({30,-33,185},{10,0,301},Day,305,661,289,275);
		Fill({12,332,184},{0,388,307},Sky,151,408,271,122);
		Fill({-9,16,128},{-70,292,109},Day,169,567,206,137);
	}
	Fill({-237,234,225},{-428,327,165},Day,144,321,103,84);
	Fill({268,-65,143},{405,-38,65},Honey,74,237,101,58);
	Fill({18,263,215},{48,308,21},Day,656,490,141,108,true);
	Fill({10,-267,271},{88,-292,77},Day,773,494,203,129,true);
	Fill({-255,0,276},{-253,17,1},Day,659,478,129,174);
	Fill({273,-28,277},{418,0,109},Day,411,421,222,72);
	Fill({66,-362,237},{76,-467,128},Honey,226,273,185,36);
	Fill({241,-351,229},{278,-459,175},Day,194,225,123,48);
	Fill({259,-395,173},{263,-438,158},Day,36,117,131,19);
	Fill({-80,-389,221},{-77,-442,192},Honey,28,126,108,30);
	Fill({-301,-391,121},{-296,-434,117},Day,21,99,66,79);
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
	if (!Tally) { return false; }
	using FSlotMap = TMap<FName,UMaterialInterface*>;
	TMap<FName,FSlotMap> Finishes;
	TMap<FName,UMaterialInterface*> Masters;
	for (const FLoungeSurface& Row : LoungeSurfaces)
	{
		auto*& Master = Masters.FindOrAdd(FName(Row.Family));
		if (!Master)
		{
			const FString Path = FString::Printf(TEXT("/Game/VoxShow/Materiali/M_VoxRistoro%s.M_VoxRistoro%s"),Row.Family,Row.Family);
			Master = LoadObject<UMaterialInterface>(nullptr,*Path);
			if (!Master)
			{
				UE_LOG(LogVoxShow,Error,TEXT("ristoro: manca il materiale %s"),*Path);
				return false;
			}
		}
		auto* Finish = Set.Grain(Master,{Row.R,Row.G,Row.B},Row.U,Row.V);
		Finish->SetScalarParameterValue(TEXT("Roughness"),Row.Roughness);
		Finish->SetScalarParameterValue(TEXT("Metallic"),Row.Metal);
		Finish->SetScalarParameterValue(TEXT("Specular"),Row.Specular);
		if (Row.Glow>0) { Finish->SetScalarParameterValue(TEXT("Glow"),Row.Glow); }
		TArray<FString> Models;
		FString(Row.Models).ParseIntoArray(Models,TEXT("|"),true);
		for (const FString& Name : Models)
		{
			Finishes.FindOrAdd(FName(*Name)).Add(FName(Row.Slot),Finish);
		}
	}
	Finishes.FindOrAdd(TEXT("SM_RadioVisione")).Add(TEXT("MI_InOnda"),Tally);
	const FSlotMap& Common = Finishes.FindChecked(TEXT("*"));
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
		const FSlotMap* Local = Finishes.Find(Id);
		for (FName Slot : Object->GetMaterialSlotNames())
		{
			auto* Material = Local ? Local->FindRef(Slot) : nullptr;
			if (!Material) { Material = Common.FindRef(Slot); }
			if (!Material)
			{
				UE_LOG(LogVoxShow,Error,TEXT("ristoro: finitura mancante %s su %s"),*Slot.ToString(),Part.Model);
				return false;
			}
			Object->SetMaterial(Object->GetMaterialIndex(Slot),Material);
		}
		if (Id==TEXT("SM_PosaRistoro")) { Object->SetCastShadow(false); }
	}
	LoungeBodies(Set,O,Common.FindChecked(TEXT("MI_Metallo")));
	LoungeLighting(Set,O);
	const FColor Milk(255,235,197), Ink(22,17,14);
	auto Sign = [&](const TCHAR* Words,FVector At,float Yaw,float Size,float Width,FColor Color)
	{
		auto* Label = Set.Label(Words,O+At,Yaw,Size,Width);
		Label->SetTextRenderColor(Color);
		Label->SetCullDistance(Size<5.f ? 560.f : 2480.f);
	};
	Sign(TEXT("VERSO GLI STUDI"),{-441.9,0,284},0,12,164,Milk);
	Sign(TEXT("CAFFÈ DI SCENA"),{75.5,-454.67,222.51},90,16,142,Milk);
	Sign(TEXT("SPUMA"),{-282,-411.4,184.51},90,18,95,Milk);
	Sign(TEXT("Cornetti"),{223,-245.1,109.51},90,2.85f,23,Ink);
	Sign(TEXT("Maritozzi"),{258,-245.1,109.51},90,2.85f,23,Ink);
	Sign(TEXT("Crostatine"),{293,-245.1,109.51},90,2.85f,23,Ink);
	for (double X : {24.,128.})
	{
		Sign(TEXT("bar"),{X,-406.84,143.18},90,1.51f,4.6f,Milk);
	}
	Sign(TEXT("ONDA  FM"),{397.86,116,90.74},180,3.7f,17,Milk);
	Sign(TEXT("88     92     96    100    104    108"),{397.82,116,82.08},180,1.31f,27,Ink);
	Sign(TEXT("STUDI"),{425.7,-58,225},180,15,67,Milk);
	Sign(TEXT("IN ONDA"),{425.7,85,225},180,11,71,Milk);
	for (int32 I=0;I<8;++I)
	{
		Sign(*FString::Printf(TEXT("%02d"),I+1),{425.24,-104.+64*(I%4),179.-53*(I/4)},180,20,29,Milk);
	}
	UE_LOG(LogVoxShow,Display,TEXT("ristoro: %d modelli Nanite, spia dello studio 01 collegata"),int32(UE_ARRAY_COUNT(LoungeLayout)));
	return true;
}
