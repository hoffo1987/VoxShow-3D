#include "VoxRoomDresser.h"

namespace
{
// Le minuterie di una sosta condividono una sezione per finitura. Niente
// attori o componenti per i singoli fori, grani di ghiaia e punti metallici.
struct FVoxDisplayLayer
{
	TArray<FVector> Points, Normals;
	TArray<FVector2D> UV;
	TArray<FProcMeshTangent> Basis;
	TArray<int32> Indices;

	void Quad(FVector A, FVector B, FVector C, FVector D)
	{
		const int32 I = Points.Num();
		Points.Append({A,B,C,D});
		const FVector Normal = FVector::CrossProduct(D-A,B-A).GetSafeNormal();
		const FVector Along = (B-A).GetSafeNormal();
		for (int32 N=0; N<4; ++N)
		{
			Normals.Add(Normal);
			Basis.Emplace(Along,false);
		}
		UV.Append({{0,1},{1,1},{1,0},{0,0}});
		Indices.Append({I,I+1,I+2,I,I+2,I+3});
	}

	void Print(double X, double Depth, double Z, double Width, double Height)
	{
		const FVector P(X,Depth,Z), U(Width*.5,0,0), V(0,0,Height*.5);
		Quad(P-U-V,P+U-V,P+U+V,P-U+V);
	}

	void Disc(FVector P, double Radius, int32 Steps=16)
	{
		const int32 Start = Points.Num();
		Points.Add(P);
		Normals.Add(FVector::YAxisVector);
		Basis.Emplace(FVector::XAxisVector,false);
		UV.Emplace(.5,.5);
		for (int32 J=0; J<Steps; ++J)
		{
			const double A = 2.*UE_DOUBLE_PI*J/Steps, U = FMath::Cos(A), V = FMath::Sin(A);
			Points.Add(P+FVector(U*Radius,0,V*Radius));
			Normals.Add(FVector::YAxisVector);
			Basis.Emplace(FVector::XAxisVector,false);
			UV.Emplace(.5+.5*U,.5-.5*V);
			Indices.Append({Start,Start+J+1,Start+1+(J+1)%Steps});
		}
	}

	struct FRing
	{
		FVector Center;
		double Radius;
		FRing(double X, double Y, double Z, double R) : Center(X,Y,Z), Radius(R) {}
	};

	// Profilo a raggio variabile in centimetri.
	// La cucitura segue la curva anche quando il gancio torna su sé stesso.
	void Profile(const TArray<FRing>& Path, int32 Steps=10)
	{
		FVector U = FVector::YAxisVector;
		double Length = 0.;
		for (int32 K=0; K<Path.Num(); ++K)
		{
			const FRing& Before = Path[FMath::Max(0,K-1)];
			const FRing& After = Path[FMath::Min(Path.Num()-1,K+1)];
			const FVector Delta = After.Center-Before.Center;
			const FVector Axis = Delta.GetSafeNormal();
			if (FMath::Abs(Axis|U)>.998) { U = FMath::Abs(Axis.X)<.8 ? FVector::XAxisVector : FVector::ZAxisVector; }
			const FVector V = (Axis^U).GetSafeNormal();
			U = V^Axis;
			const double Slope = (After.Radius-Before.Radius)/FMath::Max(.001,Delta.Size());
			Length += (Path[K].Center-Before.Center).Size();
			for (int32 J=0; J<=Steps; ++J)
			{
				const double A = 2.*UE_DOUBLE_PI*J/Steps;
				const FVector Out = U*FMath::Cos(A)+V*FMath::Sin(A);
				const int32 I = Points.Num(), Prev = I-Steps-1;
				Points.Add(Path[K].Center+Out*Path[K].Radius);
				Normals.Add((Out-Axis*Slope).GetSafeNormal());
				Basis.Emplace(Axis^Out,false);
				UV.Emplace(double(J)/Steps,Length/20.);
				if (K && J<Steps) { Indices.Append({Prev,I,Prev+1,Prev+1,I,I+1}); }
			}
		}
	}

	void Wire(double R, const TArray<FVector>& Path)
	{
		TArray<FRing> Rings;
		auto Cap = [&](int32 I, int32 Next)
		{
			const FVector P = Path[I]+(Path[I]-Path[Next]).GetSafeNormal()*(.13*R);
			Rings.Emplace(P.X,P.Y,P.Z,.005);
		};
		Cap(0,1);
		for (const FVector& P : Path) { Rings.Emplace(P.X,P.Y,P.Z,R); }
		Cap(Path.Num()-1,Path.Num()-2);
		Profile(Rings);
	}
};

struct FVoxWingDisplay
{
	FVoxRoomDresser& Set;
	const FVector Wall;
	const double Side, Yaw;
	TMap<UMaterialInterface*,FVoxDisplayLayer> Layers;
	UMaterialInterface *Wood, *Brass, *Ink, *Paper, *Tint, *Felt, *Ochre, *Milk;

	FVoxWingDisplay(FVoxRoomDresser& InSet, FVector InWall, bool bCafe)
		: Set(InSet), Wall(InWall), Side(bCafe?-1.:1.), Yaw(bCafe?180.:0.)
	{
		Wood = Set.Grain(Set.Timber,bCafe ? FLinearColor(.34f,.15f,.054f) : FLinearColor(.168f,.055f,.029f),1.14f,1.08f);
		auto* Metal = Set.Grain(Set.Satin,{.59f,.326f,.108f},2,2);
		Metal->SetScalarParameterValue(TEXT("Metallic"),.68f);
		Brass = Metal;
		Ink = Set.Finish({.011f,.023f,.031f});
		Paper = Set.Finish({.9f,.724f,.484f});
		Tint = Set.Finish(bCafe ? FLinearColor(.49f,.079f,.034f) : FLinearColor(.022f,.218f,.223f),0,.42f);
		Felt = Set.Grain(Set.Wool,bCafe ? FLinearColor(.026f,.086f,.083f) : FLinearColor(.193f,.026f,.044f),2,2);
		Ochre = Set.Finish({.84f,.352f,.073f});
		Milk = Set.Finish({1.f,.653f,.341f},1.53f);
	}

	// X verso destra per chi guarda la sosta, Y verso chi la guarda.
	FVector At(FVector P) const { return Wall+FVector(P.X*Side,P.Y*Side,P.Z); }
	FVoxDisplayLayer& Detail(UMaterialInterface* Material) { return Layers.FindOrAdd(Material); }

	void Finish(double LightHeight, float Width)
	{
		auto* Details = NewObject<UProceduralMeshComponent>(Set.Stage,NAME_None,RF_Transient);
		Details->SetupAttachment(Set.Stage->GetRootComponent());
		Details->SetRelativeLocationAndRotation(Wall,FRotator(0,Yaw,0));
		Details->SetCanEverAffectNavigation(false);
		Details->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Details->SetCastShadow(false);
		int32 Index = 0;
		for (const auto& Pair : Layers)
		{
			const auto& L = Pair.Value;
			Details->CreateMeshSection(Index,L.Points,L.Indices,L.Normals,L.UV,{},L.Basis,false);
			Details->SetMaterial(Index++,Pair.Key);
		}
		Details->RegisterComponent();
		Details->SetCullDistance(1380.f);
		auto* Lamp = Set.Softbox(At({0,92,LightHeight}),At({0,20,129}),
			Side<0 ? FLinearColor(1.f,.65f,.4f) : FLinearColor(1.f,.76f,.58f),180,239,Width,23);
		Lamp->SetMaxDrawDistance(1280.f);
		Lamp->SetMaxDistanceFadeRange(420.f);
	}

	UStaticMeshComponent* Block(FVector P, FVector Size, UMaterialInterface* Mat, bool bSolid=false)
	{
		auto* Part = Set.Block(At(P),Size,Mat,bSolid);
		if (!bSolid) { Part->SetCullDistance(1460.f); }
		if (Mat==Set.Glass) { Part->SetCastShadow(false); }
		return Part;
	}

	void Caption(const TCHAR* Words, FVector P, float Size, float Width, bool bDark=false)
	{
		auto* Text = Set.Label(Words,At(P),Side*90.,Size,Width);
		Text->SetTextRenderColor(bDark ? FColor(23,36,39) : FColor(255,230,177));
		Text->SetCullDistance(Size<5.f ? 620.f : 1380.f);
	}

	void Bolt(FVector P)
	{
		Detail(Brass).Disc(P,.82);
		Detail(Ink).Print(P.X,P.Y+.04,P.Z,1.,.16);
	}

	// Cassa sospesa con coprifili, vetro da 6 mm e coppia di cerniere.
	void Case(double W, double Depth, double Low, double High, UMaterialInterface* Back)
	{
		const double Mid = (Low+High)*.5, H = High-Low;
		Block({0,2,Mid},{W,4,H},Back,true);
		for (double S : {-1.,1.})
		{
			const double X = S*(W*.5-2), Z = Mid+S*(H*.5-2);
			Block({X,Depth*.5,Mid},{4,Depth,H},Wood,true);
			Block({0,Depth*.5,Z},{W-8,Depth,4},Wood,true);
			Detail(Brass).Print(X,Depth+.07,Mid,1.,H-4);
			Detail(Brass).Print(0,Depth+.07,Z,W-4,1.);
			Block({W*.5-2,Depth+.64,Mid+S*H*.31},{3.8,1.28,9.4},Brass);
			Bolt({W*.5-2,Depth+1.33,Mid+S*H*.31});
		}
		Block({0,Depth-.86,Mid},{W-8,.6,H-8},Set.Glass,true);
		Block({-W*.5+2,Depth+.71,Mid},{3,1.4,8},Brass);
		Detail(Ink).Disc({-W*.5+2,Depth+1.47,Mid},.76);
		Block({0,Depth-4,High-4.46},{W-12,2,.92},Milk);
	}

	void Calls();
	void Reading();
	void Wardrobe();
	void Coffee();
	void Intercom();
	void Foley();
	void Editing();
	void Program();
};

void FVoxWingDisplay::Calls()
{
	auto* Cork = Set.Grain(Set.Wool,{.381f,.18f,.077f},6,4);
	Case(216,18,85,217,Cork);
	Block({0,5,197},{193,1.9,23},Felt);
	Caption(TEXT("C O N V O C A Z I O N I"),{0,6.1,197},11,159);
	struct FCall { double X, Z; const TCHAR* Time; const TCHAR* Name; const TCHAR* Part; };
	const FCall CallsToday[] = {
		{-74,152,TEXT("09.30"),TEXT("LIA"),TEXT("Capitana")},
		{-26,141,TEXT("11.00"),TEXT("TEO"),TEXT("Marinaio")},
		{ 22,155,TEXT("14.15"),TEXT("ANNA"),TEXT("Marta")},
		{ 71,148,TEXT("16.30"),TEXT("LUCA"),TEXT("Il faro")}
	};
	for (int32 I=0; I<4; ++I)
	{
		const auto& Page = CallsToday[I];
		const double X = Page.X, Z = Page.Z;
		auto* Sheet = I==1 ? Ochre : Paper;
		Detail(Ink).Print(X+.4,4.14,Z-1,39,50);
		Detail(Sheet).Print(X,4.3,Z,39,50);
		// Risvolto della carta verso il vetro e spillo con testa di smalto.
		Detail(Sheet).Quad({X-19.5,6.4,Z-29},{X+19.5,5.3,Z-29},{X+19.5,4.3,Z-25},{X-19.5,4.3,Z-25});
		Detail(Tint).Profile({{X,4.2,Z+22,1.},{X,5.8,Z+22,1.43},{X,6.7,Z+22,1.13},{X,7.1,Z+22,.01}});
		Detail(Tint).Print(X,4.36,Z+8,31,.7);
		Caption(Page.Time,{X,4.49,Z+14},7,32,true);
		Caption(Page.Name,{X,4.49,Z+1},6,30,true);
		Caption(Page.Part,{X,4.49,Z-7},4.3f,32,true);
		for (int32 K=0; K<3; ++K) { Detail(Ink).Print(X-1.6*K,4.38,Z-15-2*K,30-3.2*K,.45); }
	}
	Block({44,12,100},{109,2,11},Ink);
	Caption(TEXT("IL TRAGHETTO    /    RIPRESE"),{44,13.2,100},5.6f,99);
	Finish(216,169);
}

void FVoxWingDisplay::Reading()
{
	// Due posti con il velluto impunturato del divano. Tasca dei copioni
	// aperta in alto e matite di lunghezze diverse sull'altro bracciolo.
	Block({0,3,111},{230,6,214},Wood,true);
	Block({0,7.5,132},{180,4,162},Felt,true);
	Block({0,30,16},{211,54,32},Wood,true);
	Block({0,32,34},{229,62,4},Wood,true);
	for (double S : {-1.,1.})
	{
		const double X = S*39;
		auto* Seat = Set.Prop(TEXT("SM_Seduta"),At({X,35,36}),Yaw,true,{1.073,.805,.8});
		Seat->SetCullDistance(2300.f);
		Block({S*96,31,53},{35,57,34},Wood,true);
		Block({S*96,32,69},{36,60,4},Wood,true);
		Detail(Brass).Print(S*96,62.12,69,34,.81);
		Block({S*110,9,119},{7,8,183},Wood,true);
	}
	for (int32 J=-4; J<=4; ++J)
	{
		const double H = 17.+48.*FMath::Square(FMath::Cos(.55*J));
		Detail(Ochre).Wire(1.38,{{J*11.,11,145-H*.5},{J*11.,11,145+H*.5}});
	}
	Caption(TEXT("LETTURA"),{0,10,193},14,112);
	Block({0,17,217},{230,34,6},Wood,true);
	Block({0,28,213.72},{161,4,.53},Milk);
	Block({-96,14,100},{34,11,57},Wood,true);
	for (int32 I=0; I<3; ++I)
	{
		Block({-98.+2*I,21.+2*I,96.-4*I},{25,1.9,42},I==1 ? Tint : Paper);
	}
	Block({-96,27,83},{33,2,24},Felt,true);
	Detail(Brass).Print(-96,28.13,94,32,1);
	Caption(TEXT("COPIONI"),{-96,28.23,84},4.8f,28);
	Set.Prop(TEXT("SM_Libro"),At({-96,44,71}),Yaw+8)->SetCullDistance(900.f);
	Detail(Tint).Profile({{96,35,71,5},{96,35,81,5},{96,35,81.1,4.5},{96,35,72,4.5}},24);
	for (int32 J=-1; J<=1; ++J)
	{
		const double X = 96.+2.45*J, Z = 88.+J*2.;
		Detail(Ochre).Wire(.58,{{X,35,73},{X+J,35,Z}});
		Detail(Paper).Profile({{X+J,35,Z,.6},{X+J,35,Z+2,.16}});
		Detail(Ink).Wire(.16,{{X+J,35,Z+2},{X+J,35,Z+2.52}});
	}
	Finish(209,148);
}

void FVoxWingDisplay::Wardrobe()
{
	Block({0,4,115},{217,8,221},Felt,true);
	Block({0,26,220},{220,52,6},Wood,true);
	Block({0,23,1},{210,39,2},Ink,true);
	Block({0,23,10},{216,46,16},Wood,true);
	for (double S : {-1.,1.}) { Block({S*105,24,117},{6,48,202},Wood,true); }
	// Anta trasparente scorrevole, per fermare anche la sonda della terza persona.
	Block({0,46,117.5},{204,.6,199},Set.Glass,true);
	Block({-95,47,131},{2.5,2,35},Brass);
	Block({0,34,199},{205,3,3},Brass,true);
	for (double X : {-72.,-21.,39.,82.})
	{
		// Gancio, spalle curvate e traversino della gruccia.
		Detail(Brass).Wire(.81,{{X-4,33,197},{X-5,33,201},{X-3,33,204},{X+2,33,205},
			{X+5,33,202},{X+4,33,198},{X,33,194},{X,33,190}});
		Detail(Wood).Wire(1.71,{{X-20,33,178},{X-19,33,180},{X-10,33,184},{X-3,33,189},
			{X+3,33,189},{X+10,33,184},{X+19,33,180},{X+20,33,178}});
		Detail(Brass).Wire(.58,{{X-20,33,178},{X+20,33,178}});
	}
	// Due falde della sciarpa sul traversino. Le pieghe proseguono
	// attraverso le righe a contrasto e terminano nei fili della frangia.
	for (int32 Fold=0; Fold<2; ++Fold)
	{
		const double End = Fold==0 ? 81. : 108.;
		auto Point = [=](int32 J, double Z)
		{
			const double Drift = (178-Z)*.076;
			return FVector(-32.+J*1.1+(Fold?Drift:-Drift),31.+Fold*4.+1.2*FMath::Sin(J*.94),Z);
		};
		for (int32 J=0; J<20; ++J)
		{
			const double Bands[] = {End,End+4,End+5,End+8,End+12,End+15,End+16,179.5};
			for (int32 B=0; B<7; ++B)
			{
				Detail(B%2?Ochre:Tint).Quad(Point(J,Bands[B]),Point(J+1,Bands[B]),
					Point(J+1,Bands[B+1]),Point(J,Bands[B+1]));
			}
			Detail(Tint).Wire(.31,{Point(J,End),Point(J,End-6.+FMath::Sin(J*2.1))});
		}
	}
	// Vaschetta smaltata e manico di ombrello in faggio.
	Block({64,27,22},{62,34,8},Ink,true);
	for (int32 K=0; K<12; ++K) { Block({37.+K*5.,27,26},{1.4,32,1.7},Brass); }
	Detail(Tint).Profile({{62,28,26,1},{62,28,34,2},{59,28,94,10},{59,28,97,5},{59,28,99,1}},12);
	Detail(Wood).Wire(1.38,{{59,28,98},{59,28,111},{57,28,115},{54,28,116},{50,28,115},{48,28,111},{48,28,106}});
	Detail(Brass).Wire(5.5,{{61,28,56},{61,28,60}});
	Finish(211,162);
}

void FVoxWingDisplay::Coffee()
{
	Case(246,46,74,216,Felt);
	for (int32 Row=0; Row<2; ++Row)
	{
		const double Z = 104.+Row*51.;
		Block({-54,24,Z},{124,32,4},Wood,true);
		Block({-54,40,Z},{121,1,1},Milk);
		for (int32 I=0; I<3; ++I)
		{
			const double X = -94.+40.*I, W = .92+.25*((I+Row)%3);
			const double H = Row ? 2.45-I*.5 : .93+I*.16;
			Set.Prop(TEXT("SM_Piattino"),At({X,25,Z+2}),Yaw,false,{W,W,1.})->SetCullDistance(1160.f);
			auto* Cup = Set.Prop(TEXT("SM_Tazza"),At({X,25,Z+3.72}),Yaw+14.*I+Row*177.,false,{W,W,H});
			Cup->SetCullDistance(1160.f);
			if (I==Row) { Cup->SetMaterial(Cup->GetMaterialIndex(TEXT("MI_Petrolio")),Tint); }
		}
	}
	for (double Z : {94.,191.}) { Block({63,11,Z},{107,8,2},Brass); }
	Block({62,16,142.5},{96,3,95},Wood,true);
	Block({62,18,142.5},{91,1.5,90},Ink);
	Caption(TEXT("OGGI"),{62,19,174},12,68);
	Detail(Brass).Print(62,19,164,72,1.05);
	Caption(TEXT("Caffè con panna"),{62,19,151},8,77);
	Caption(TEXT("Torta di pere"),{62,19,136},8,77);
	Caption(TEXT("Frollini al miele"),{62,19,121},8,77);
	Detail(Paper).Wire(.55,{{36,18.55,98.2},{46,18.55,98.2}});
	Block({62,19,97},{93,7,1.5},Wood);
	Finish(216,189);
}

void FVoxWingDisplay::Intercom()
{
	// Citofono di scena. Nessun dispositivo e nessuno stato condiviso.
	Block({0,4,144},{138,8,140},Wood,true);
	Block({0,10,144},{128,6,130},Ink,true);
	Caption(TEXT("I N T E R F O N O"),{0,13.3,195},10,99);
	// La lamiera ha fori passanti e labbri svasati. Dallo scorcio si
	// intravede il diaframma scuro arretrato di 1,5 cm.
	Block({-25,13.75,140},{54,1.5,61.2},Ink,true);
	for (double S : {-1.,1.})
	{
		Block({-25.+29*S,14,140},{4,4,78},Brass,true);
		Block({-25,14,140.+34.8*S},{54,4,8.4},Brass,true);
	}
	auto& Grille = Detail(Brass);
	FVector Rim[9], Edge[9], Lip[9];
	for (int32 K=0; K<=8; ++K)
	{
		const double A = K*UE_DOUBLE_PI*.25;
		const FVector R(FMath::Cos(A),0,FMath::Sin(A));
		Edge[K] = R*(1.8/R.GetAbsMax());
		Rim[K] = R*1.35;
		Lip[K] = R*1.06-FVector(0,.52,0);
	}
	for (int32 J=-8; J<=8; ++J)
	{
		for (int32 I=-7; I<=7; ++I)
		{
			const FVector P(-25.+I*3.6,16,140.+J*3.6);
			for (int32 K=0; K<8; ++K)
			{
				Grille.Quad(P+Rim[K],P+Edge[K],P+Edge[K+1],P+Rim[K+1]);
				Grille.Quad(P+Lip[K],P+Rim[K],P+Rim[K+1],P+Lip[K+1]);
			}
		}
	}
	for (double S : {-1.,1.})
	{
		Bolt({-53,16.2,140.+S*36.});
		Bolt({3,16.2,140.+S*36.});
	}
	const TCHAR* Names[] = {TEXT("Studi"),TEXT("Regia"),TEXT("Cabina")};
	for (int32 I=0; I<3; ++I)
	{
		const double Z = 144.-I*17.;
		Block({30,13.9,Z},{28,1.5,11},Paper);
		Caption(Names[I],{30,14.82,Z},5.7f,25,true);
		Detail(Brass).Profile({{52,13,Z,6.},{52,16,Z,6.},{52,16.31,Z,4.7}},32);
		Detail(Tint).Profile({{52,16,Z,4.75},{52,18,Z,4.45},{52,18.23,Z,.01}},32);
	}
	Block({36,14.4,170},{47,3,17},Brass);
	Block({36,16,170},{44,1,13},Paper);
	Caption(TEXT("ALA CINEMA"),{36,16.66,170},5.68f,40,true);
	Caption(TEXT("FUORI SERVIZIO"),{0,13.35,89},5.8f,84);
	Finish(217,118);
}

void FVoxWingDisplay::Foley()
{
	Case(250,54,80,209,Felt);
	Caption(TEXT("IL MESTIERE DEI RUMORISTI"),{0,4.28,187},13,216);
	const TCHAR* Sounds[] = {TEXT("Passi sul ponte"),TEXT("Sassi del molo"),TEXT("Porta di cabina")};
	for (int32 I=0; I<3; ++I)
	{
		const double X = (I-1)*76.;
		Block({X,26,111},{71,38,12},Wood,true);
		Block({X,45.55,111},{66,1,9.4},Paper);
		Caption(Sounds[I],{X,46.19,111},5.8f,62,true);
	}
	// Scarpe da scena. Suole e tomaie sono tornite lungo la punta,
	// il tacco resta separato per mostrare la piastrina che batte sul legno.
	auto* Leather = Set.Finish({.218f,.069f,.026f},0,.49f);
	for (double X : {-90.,-64.})
	{
		Block({X,15,119.4},{13,11,4.8},Ink);
		Block({X,15,117.35},{13.6,11.6,.7},Brass);
		Block({X,28,122},{15,34,2},Ink);
		Detail(Leather).Profile({{X,9,131,1.},{X,10,131,7},{X,15,131,8.5},{X,24,130,8.1},
			{X,31,127,7.6},{X,39,126,7.2},{X,45,126,6.},{X,47,126,.01}},24);
		Detail(Leather).Profile({{X,18,131,8.},{X,18,143,7.5},{X,18,144,7.},{X,18,144.1,6.},{X,18,136,6.}},24);
		for (int32 K=0; K<5; ++K)
		{
			const double Z = 141.-K*2.4, Y = 25.2+K*.46;
			for (double S : {-1.,1.}) { Detail(Paper).Wire(.31,{{X-4,Y,Z},{X,Y+1.6,Z+S},{X+4,Y,Z+S*1.86}}); }
		}
	}
	for (double S : {-1.,1.})
	{
		Block({31.*S,25,120},{3,36,6},Brass);
		Block({0,25.+S*17.,120},{60,2,6},Brass);
	}
	FRandomStream Pebbles(3306);
	for (int32 K=0; K<121; ++K)
	{
		const double X = Pebbles.FRandRange(-26,26), Y = Pebbles.FRandRange(13,37);
		const double R = Pebbles.FRandRange(1.7f,3.8f);
		const double Z = 118.+4.*(1.-FMath::Abs(X/26.))+R;
		Detail(K%5==0 ? Ink : K%3==0 ? Paper : Wood).Profile(
			{{X,Y,117.,R*.31},{X,Y,Z,R},{X+.4,Y,Z+R*.61,R*.58},{X+.53,Y,Z+R*.76,.01}},7);
	}
	Block({76,18,142},{46,7,50},Wood,true);
	Block({69,22,141},{10,2,34},Brass);
	Detail(Ink).Disc({69,23.2,134},1.7);
	Detail(Ink).Print(69,23.2,131,1.62,5.);
	Detail(Brass).Profile({{69,23,149,4.6},{69,24,149,4.5},{69,25,149,2.4},{69,34,149,2.4},
		{70,35,149,2.4},{72,36,149,2.4},{91,36,149,2.35},{92,36,149,.01}},20);
	Finish(210,191);
}

void FVoxWingDisplay::Editing()
{
	Case(238,57,79,218,Felt);
	Caption(TEXT("M O N T A G G I O"),{0,4.2,197},12,154);
	Block({0,28,108},{223,48,9},Wood,true);
	// Due rocchetti verticali, due rulli di rinvio e una giuntatrice a leva.
	for (double S : {-1.,1.})
	{
		const double X = S*75.;
		Detail(Brass).Wire(4.,{{X,4,152},{X,21,152}});
		Set.Prop(TEXT("SM_Rullo"),At({X,20,126.8}),Yaw,false,FVector(1.4))->SetCullDistance(1380.f);
		Detail(Brass).Profile({{X,20,152,2.1},{X,27,152,2.1},{X,28,152,.01}});
		Detail(Ink).Profile({{S*38.,4,132,5},{S*38.,23,132,5},{S*38.,24,132,.01}});
		Detail(Brass).Disc({S*38.,24.12,132},2.1);
		Detail(Ink).Wire(.7,{{X-S*16.,20,168.},{S*34.,20,134.},{S*33.,20,126.}});
	}
	Detail(Ink).Print(0,20,126,67,7);
	for (int32 J=-16; J<=16; ++J)
	{
		for (double Z : {123.5,128.5}) { Detail(Paper).Print(J*2.,20.1,Z,1.14,.91); }
		if (J%3==0) { Detail(Ochre).Print(J*2.,20.1,126,4.7,3.1); }
	}
	Block({0,25,116},{49,29,7},Tint,true);
	for (double X : {-16.,16.}) { Block({X,21,121},{13,13,3},Brass); }
	Detail(Brass).Wire(1.9,{{0,18,119},{0,18,132},{23,18,151}});
	Detail(Ink).Wire(3.21,{{19,18,147},{29,18,156}});
	const TCHAR* Titles[] = {TEXT("Molo"),TEXT("Sirena"),TEXT("Coda")};
	for (int32 I=0; I<3; ++I)
	{
		const double X = I==2 ? 73. : -88.+I*32.;
		Block({X,37,118},{30,26,11},I==1 ? Ink : Tint);
		Block({X,37,123},{31,27,2},Wood);
		Block({X,50.2,117},{23,.6,7},Paper);
		Caption(Titles[I],{X,50.65,117},4.06f,21,true);
	}
	Caption(TEXT("IL TRAGHETTO     /     COPIA DI LAVORO"),{0,52.28,108},5.7f,212);
	Finish(216,191);
}

void FVoxWingDisplay::Program()
{
	Case(206,18,62,229,Ink);
	// Serigrafia originale del traghetto al tramonto. Gli strati
	// sovrapposti della stampa sono distanziati di frazioni di cm.
	auto* Sky = Set.Finish({.686f,.111f,.041f},.41f);
	auto* Sea = Set.Finish({.012f,.114f,.137f},.58f);
	Detail(Milk).Print(-39,4.35,145,112,148);
	Detail(Sky).Print(-39,4.5,145,106,142);
	Detail(Milk).Disc({-40,4.63,151},39,72);
	Detail(Sea).Print(-39,4.78,107,106,66);
	for (int32 K=0; K<9; ++K)
	{
		const double X = -42.+5.*FMath::Sin(2.8*K);
		Detail(Ochre).Print(X,4.88,136.-K*4.3,36.-K*3.1,1.8);
	}
	Detail(Ink).Quad({-70,5,131},{-12,5,131},{-6,5,144},{-83,5,144});
	Detail(Ink).Print(-47,5.08,149,51,13);
	Detail(Ink).Print(-50,5.12,159,36,9);
	Detail(Ink).Print(-54,5.14,168,8,11);
	Detail(Ink).Print(-31,5.16,163,1.7,21);
	Detail(Sky).Print(-26,5.24,171,10,5);
	for (int32 K=0; K<8; ++K)
	{
		Detail(Paper).Print(-68.+K*6.,5.36,149,3.6,5.2);
		if (K<5) { Detail(Paper).Print(-63.+K*6.,5.36,159,3.6,3.6); }
	}
	Detail(Ochre).Print(-44,5.44,138,67,1);
	Caption(TEXT("IL TRAGHETTO"),{-39,5.6,201},16,94);
	Caption(TEXT("U N   F I L M   D I   V O C I"),{-39,5.6,86},5.4f,87);
	Block({56,6,145},{75,3,111},Felt);
	Caption(TEXT("STASERA"),{56,7.77,181},11,64);
	Detail(Brass).Print(56,7.8,170,59,1.1);
	Caption(TEXT("20.30"),{56,7.82,157},9,58);
	Caption(TEXT("Dietro le voci"),{56,7.82,146},6,59);
	Caption(TEXT("21.00"),{56,7.82,126},9,58);
	Caption(TEXT("Il traghetto"),{56,7.82,115},6,59);
	Finish(227,151);
}
}

void DressVoxDisplays(FVoxRoomDresser& Set, FVector Wall, int32 Number)
{
	FVoxWingDisplay Display(Set,Wall,Number<=4);
	switch (Number)
	{
	case 1: Display.Calls(); break;
	case 2: Display.Reading(); break;
	case 3: Display.Wardrobe(); break;
	case 4: Display.Coffee(); break;
	case 5: Display.Intercom(); break;
	case 6: Display.Foley(); break;
	case 7: Display.Editing(); break;
	case 8: Display.Program(); break;
	default: checkNoEntry(); break;
	}
}
