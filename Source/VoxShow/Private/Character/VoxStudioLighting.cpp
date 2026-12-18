#include "VoxStudioLighting.h"
#include "VoxRoomDresser.h"

namespace
{
	// Fronte verso +X e asse verticale Z. Il lato destro di chi guarda è -Y.
	const FVector Plate(-438.,72.5,145.);
	constexpr float FadeTime = .42f;

	// Una sezione per finitura. Stessa lavorazione a raggio costante per cassa,
	// cornice, incassi e tornitura della manopola, senza collisioni aggiuntive.
	struct FPanelSection
	{
		TArray<FVector> P, N;
		TArray<FVector2D> UV;
		TArray<FProcMeshTangent> T;
		TArray<int32> Faces;

		void Vertex(FVector Point, FVector Normal)
		{
			P.Add(Point);
			N.Add(Normal);
			UV.Emplace(-Point.Y*.01, -Point.Z*.01);
			T.Emplace(FVector(0,-1,0) - Normal * (-Normal.Y),false);
			if (T.Last().TangentX.IsNearlyZero()) { T.Last().TangentX = FVector::XAxisVector; }
			T.Last().TangentX.Normalize();
		}

		void Form(FVector Origin, double W, double H, double R, double Depth, double Edge, int32 Steps=6, double Tilt=0.)
		{
			const bool bRound = W == 2*R && H == 2*R;
			const int32 Count = (Steps + (bRound ? 0 : 1))*4;
			const int32 First = P.Num();
			const FQuat Rot(FVector::XAxisVector,Tilt);
			for (int32 I=0; I<Count; ++I)
			{
				const int32 Quarter = I/(Count/4);
				const double A = (Quarter + double(I%(Count/4))/Steps)*UE_DOUBLE_HALF_PI;
				const FVector Out(0.,FMath::Cos(A),FMath::Sin(A));
				const FVector Corner(0., (Quarter==0 || Quarter==3 ? 1 : -1)*(W*.5-R),
					(Quarter<2 ? 1 : -1)*(H*.5-R));
				const FVector Side = Rot.RotateVector(Out);
				const FVector Rim = Origin+Rot.RotateVector(Corner+R*Out);
				Vertex(Rim,Side);
				Vertex(Rim+FVector(Depth-Edge,0,0),Side);
				Vertex(Rim+FVector(Depth,0,0)-Side*Edge,FVector::XAxisVector);
			}
			const int32 Center = P.Num();
			Vertex(Origin+FVector(Depth,0,0),FVector::XAxisVector);
			for (int32 I=0; I<Count; ++I)
			{
				const int32 A=First+I*3, B=First+((I+1)%Count)*3;
				for (int32 K=0; K<2; ++K)
				{
					Faces.Append({A+K,A+K+1,B+K, B+K,A+K+1,B+K+1});
				}
				Faces.Append({Center,B+2,A+2});
			}
		}

		void Finish(UProceduralMeshComponent& Part, int32 Section, UMaterialInterface* Material)
		{
			Part.CreateMeshSection(Section,P,Faces,N,UV,{},T,false);
			Part.SetMaterial(Section,Material);
		}
	};
}

void FVoxStudioLighting::MountPanel(const FVoxRoomDresser& Set)
{
	auto* Part = NewObject<UProceduralMeshComponent>(Set.Stage,NAME_None,RF_Transient);
	Part->SetupAttachment(Set.Stage->GetRootComponent());
	Part->SetRelativeLocation(Set.Place(Plate));
	Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Part->SetCanEverAffectNavigation(false);
	Part->SetCastShadow(false);
	Part->RegisterComponent();
	Center = Part->GetComponentLocation() + FVector(3.,0.,0.);

	auto* Oak = Set.Grain(Set.Timber,{.17f,.066f,.024f},2.4f,1.3f);
	auto* Gold = Set.Grain(Set.Satin,{.66f,.347f,.118f},2.f,2.f);
	Gold->SetScalarParameterValue(TEXT("Metallic"),.68f);
	Gold->SetScalarParameterValue(TEXT("Roughness"),.36f);
	auto* Lacquer = Set.Finish({.018f,.053f,.056f},0.f,.37f);
	auto* Ink = Set.Finish({.006f,.012f,.014f},0.f,.59f);
	auto* Dial = Set.Finish({.061f,.09f,.092f},0.f,.32f);
	Indicator = Set.Finish(FLinearColor::White,1.8f);
	FPanelSection Wood, Brass, Face, Dark, Knob, Glow;
	Wood.Form({-.1,0,0},25.6,39.6,2.,2.05,.26);
	Brass.Form({1.88,0,0},24.25,38.2,1.55,.37,.09);
	Face.Form({2.19,0,0},23.65,37.6,1.37,.25,.07);
	Dark.Form({2.41,0,10.15},20.4,8.35,.76,.14,.05);
	Dark.Form({2.41,0,-12.1},19.,.46,.23,.17,.04);
	for (double Y : {-10.45,10.45})
	{
		for (double Z : {-17.45,17.45})
		{
			Brass.Form({2.39,Y,Z},.74,.74,.37,.19,.09);
			Dark.Form({2.57,Y,Z},.49,.098,.045,.03,.01,2,Y*Z*.005);
		}
	}
	// Collare luminoso e ghiera zigrinata.
	const FVector Hub(0.,0.,-2.);
	Dark.Form(Hub+FVector(2.4,0,0),11.9,11.9,5.95,.36,.15,18);
	Glow.Form(Hub+FVector(2.73,0,0),11.,11.,5.5,.15,.06,18);
	Brass.Form(Hub+FVector(2.82,0,0),10.36,10.36,5.18,1.44,.14,24);
	for (int32 I=0; I<64; ++I)
	{
		const double A=I*UE_DOUBLE_PI/32.;
		Dark.Form({3.08,5.16*FMath::Sin(A),-2.+5.16*FMath::Cos(A)},.078,.12,.038,1.03,.026,2,-A);
	}
	Knob.Form({4.19,0,-2.},9.63,9.63,4.815,.45,.17,24);
	Brass.Form({4.62,0,-2.},7.96,7.96,3.98,.09,.04,24);
	Face.Form({4.68,0,-2.},7.68,7.68,3.84,.12,.05,24);
	for (int32 I=0; I<10; ++I)
	{
		const double A=FMath::DegreesToRadians(-135.+I*30.);
		Brass.Form({2.425,-6.8*FMath::Sin(A),-2.+6.8*FMath::Cos(A)},.19, I==0||I==9 ? 1.2 : .73,
			.09,.095,.03,2,A);
	}
	for (int32 I=-2; I<=2; ++I)
	{
		Glow.Form({2.44,I*.57,16.45},.245,2.1-.61*FMath::Abs(I),.12,.07,.02,3);
	}
	for (double Y : {-5.25,5.25}) { Brass.Form({2.41,Y,16.45},5.7,.1,.049,.10,.018,2); }
	Wood.Finish(*Part,0,Oak);
	Brass.Finish(*Part,1,Gold);
	Face.Finish(*Part,2,Lacquer);
	Dark.Finish(*Part,3,Ink);
	Knob.Finish(*Part,4,Dial);
	Glow.Finish(*Part,5,Indicator.Get());
	Needle = Set.Block(Plate,{.09,.28,1.48},Indicator.Get());
	LevelBar = Set.Block(Plate,{.08,1,.28},Indicator.Get());

	auto Line = [&](const TCHAR* Text, double Z, float Size, float Width)
	{
		auto* Label = Set.Label(Text,Plate+FVector(2.645,0,Z),0,Size,Width);
		Label->SetTextRenderColor(FColor(255,230,187));
		return Label;
	};
	Line(TEXT("L U C E"),12.27,1.8f,16.f);
	Title = Line(TEXT("Tramonto"),9.03,3.05f,17.4f);
	Percent = Line(TEXT("100%"),-2,2.15f,6.35f);
	Percent->SetRelativeLocation(Set.Place(Plate)+FVector(4.92,0,-2.));
	Line(Set.bPreview ? TEXT("F   Atmosfera") : TEXT("E   Atmosfera"),-13.98,1.64f,18.f);
	Line(TEXT("C   Colore"),-15.93,1.81f,18.f);
	Line(TEXT("Rotella   Intensità"),-17.90,1.51f,17.6f);
}

void FVoxStudioLighting::Install(const FVoxRoomDresser& Set, ULightComponent* Tally, ULightComponent* Reader,
	ULightComponent* Lamp, const TArray<ULightComponent*>& Washes, const TArray<ULightComponent*>& Ambient)
{
	MountPanel(Set);
	// Prima di arredare il resto della casa il palco contiene solo le sorgenti
	// di questo studio. Il segnale della registrazione è sempre autonomo.
	TInlineComponentArray<ULocalLightComponent*> Lights(Set.Stage);
	for (auto* Light : Lights)
	{
		if (Light == Tally) { continue; }
		const float Floor = Light == Reader ? .78f : Light == Lamp ? .31f : 0.f;
		Sources.Add({Light,Light->Intensity,Floor,Washes.Contains(Light),Ambient.Contains(Light),Light->GetLightColor()});
	}
	// La piccola luce del quadrante è fuori dal circuito del dimmer.
	auto* PanelLight = Set.Softbox({-406,75,143},Plate,{1.f,.84f,.648f},9.8f,40,18,33);
	PanelLight->SetSpecularScale(.09f);
	Select({},true);
}

bool FVoxStudioLighting::Near(const FVector& Eye) const
{
	return !Sources.IsEmpty() && Eye.X>Center.X && FVector::DistSquared(Eye,Center)<=260.*260.;
}

bool FVoxStudioLighting::AimedAt(const FVector& Eye, const FVector& Direction) const
{
	if (!Near(Eye) || Direction.X >= -.1) { return false; }
	const FVector Offset = Center-Eye;
	const FVector Ray = Direction*(Offset.X/Direction.X);
	const FVector Miss = Ray-Offset;
	// Un po' di margine attorno al bordo per il mirino a distanza.
	return Ray.SizeSquared() <= 220.*220. && FMath::Abs(Miss.Y) <= 16. && FMath::Abs(Miss.Z) <= 23.;
}

void FVoxStudioLighting::Paint(int32 Index)
{
	static const FLinearColor Paints[] = {{.043f,.084f,.112f}, {.026f,.101f,.095f}, {.062f,.081f,.086f},
		{.178f,.132f,.084f}, {.08f,.057f,.115f}};
	if (auto* Mat = Walls.Get()) { Mat->SetVectorParameterValue(TEXT("Tint"), Paints[FMath::Clamp(Index,0,4)]); }
}

void FVoxStudioLighting::Select(FVoxLightSetting Next, bool bInitial)
{
	if (!bInitial && Next.Pack() == Setting.Pack()) { return; }
	if (bInitial || Setting.Mode != Next.Mode) { Paint(Next.Mode); }
	Setting = Next;
	StartAmount = CurrentAmount;
	StartMix = CurrentMix;
	StartHue = CurrentHue;
	Elapsed = bInitial ? FadeTime : 0.f;
	if (Monitor.IsValid()) { Monitor->SetText(FText::FromString(Setting.Name())); }
	if (Title.IsValid()) { Title->SetText(FText::FromString(Setting.Name())); }
	if (Percent.IsValid())
	{
		Percent->SetText(FText::FromString(FString::Printf(TEXT("%d%%"), Setting.Level*10)));
	}
	if (Needle.IsValid())
	{
		const double A = FMath::DegreesToRadians(-135.+30.*(Setting.Level-1));
		const FQuat Turn(FVector::XAxisVector,A);
		Needle->SetWorldLocationAndRotation(Center+FVector(1.86,0,-2.)+Turn.RotateVector({0.,0.,3.55}),Turn);
	}
	if (LevelBar.IsValid())
	{
		const double Width = Setting.Level*1.86;
		LevelBar->SetWorldLocation(Center+FVector(-.36,9.3-Width*.5,-12.1));
		LevelBar->SetRelativeScale3D(FVector(.0008,Width*.01,.0028));
	}
	if (bInitial) { Tick(0.f); }
}

void FVoxStudioLighting::UpdateShade()
{
	if (auto* Bulb = Shade.Get())
	{
		Bulb->SetScalarParameterValue(TEXT("Glow"),bLampOn ? .83f + 1.53f*CurrentAmount : 0.f);
		Bulb->SetVectorParameterValue(TEXT("Tint"), bLampOn ? FLinearColor(1.f,.62f,.32f) : FLinearColor(.61f,.41f,.23f));
	}
}

void FVoxStudioLighting::Preview(TOptional<uint32> RGB)
{
	// Le prove non toccano lo stato ricevuto dall'host. Anche se cambia durante
	// il trascinamento, Annulla torna sempre all'ultimo valore condiviso.
	PreviewRGB = RGB;
	if (PreviewRGB.IsSet())
	{
		auto Draft = Setting;
		Draft.RGB = PreviewRGB.GetValue();
		Apply(CurrentAmount,Draft.Tint(),1.f);
	}
	else
	{
		StartHue = CurrentHue;
		StartMix = CurrentMix;
		StartAmount = CurrentAmount;
		Elapsed = 0.f;
	}
}

void FVoxStudioLighting::Apply(float Amount, FLinearColor Hue, float Mix)
{
	CurrentMix = Mix;
	CurrentAmount = Amount;
	CurrentHue = Hue;
	// La gola e i punti di rimbalzo conservano un po' di colore anche al minimo.
	const FLinearColor Accent = Hue * (.20f + .80f*Amount);
	for (const auto& Ref : Accents)
	{
		if (auto* Mat = Ref.Get()) { Mat->SetVectorParameterValue(TEXT("Tint"), Accent); }
	}
	if (Indicator.IsValid()) { Indicator->SetVectorParameterValue(TEXT("Tint"),Hue); }
	for (const FSource& Source : Sources)
	{
		if (auto* Light = Source.Light.Get())
		{
			if (Source.bAccent) { Light->SetLightColor(Hue); }
			else if (Source.bAmbient)
			{
				// Sulla luce diffusa rimane una parte del colore naturale. La piantana,
				// il leggio e gli indicatori di registrazione restano indipendenti.
				Light->SetLightColor(FMath::Lerp(Source.Original,Hue,.76f*Mix));
			}
			Light->SetIntensity(Source.Lumens * FMath::Lerp(Source.Minimum,1.f,Amount));
		}
	}
	UpdateShade();
}

void FVoxStudioLighting::Tick(float Delta)
{
	if (Sources.IsEmpty() || (Elapsed >= FadeTime && CurrentAmount > 0.f)) { return; }
	Elapsed = FMath::Min(Elapsed+Delta,FadeTime);
	const float T = FMath::SmoothStep(0.f,FadeTime,Elapsed);
	const float Target = .078f + 1.02f*FMath::Pow(Setting.Level*.1f,1.52f);
	const float Amount = FMath::Lerp(StartAmount,Target,T);
	if (PreviewRGB.IsSet())
	{
		Apply(Amount,CurrentHue,1.f);
		return;
	}
	Apply(Amount,FMath::Lerp(StartHue,Setting.Tint(),T),FMath::Lerp(StartMix,Setting.RGB ? 1.f : 0.f,T));
}
