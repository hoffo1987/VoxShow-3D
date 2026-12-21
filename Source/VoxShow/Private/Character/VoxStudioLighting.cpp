#include "VoxStudioLighting.h"
#include "VoxRoomDresser.h"

namespace
{
	// Fronte verso +X e asse verticale Z. Il lato destro di chi guarda è -Y.
	const FVector Plate(-438.,72.5,145.);
	constexpr float FadeTime = .42f;
}

void FVoxStudioLighting::MountPanel(const FVoxRoomDresser& Set)
{
	// Le origini dei due FBX sono sul piano di posa. In entrambe le ali il
	// fronte guarda +X. Il quadrante è ancorato alla parete, ruota solo la ghiera.
	const float Facing = Set.bMirror ? 180.f : 0.f;
	auto* Body = Set.Prop(TEXT("SM_PannelloLuce"), Plate, Facing);
	auto* Knob = Set.Prop(TEXT("SM_ManopolaLuce"), Plate+FVector(0,0,-.5), Facing);
	Dial = Knob;
	Center = Body->GetComponentLocation()+FVector(3.,0.,0.);
	Indicator = Set.Finish(FLinearColor::White,1.78f);
	for (auto* Part : {Body,Knob})
	{
		Part->SetMaterialByName(TEXT("MI_LuceNicchia"),Indicator.Get());
	}
	// Il pettine del pannello separa la barra in dieci finestre.
	LevelBar = Set.Block(Plate,{.046,1,.687},Indicator.Get());
	auto Line = [&](const TCHAR* Text, double Depth, double Right, double Z, float Size, float Width)
	{
		auto* Label = Set.Label(Text,Plate+FVector(Depth,0,Z),0,Size,Width);
		// La pianta è specchiata in Y, le legende e i due tasti restano diritti.
		Label->AddWorldOffset(FVector(0,-Right,0));
		Label->SetTextRenderColor(FColor(255,235,202));
		return Label;
	};
	Line(TEXT("L U C E"),3.628,0,13.50,1.31f,11.f);
	Title = Line(TEXT("Tramonto"),3.628,0,11.04,2.50f,17.4f);
	Percent = Line(TEXT("100%"),6.032,0,-.50,2.15f,6.45f);
	Line(Set.bPreview ? TEXT("F") : TEXT("E"),3.941,-5.27,-12.62,1.86f,5.f);
	Line(TEXT("ATMOSFERA"),3.941,-5.27,-14.53,1.16f,8.35f);
	Line(TEXT("C"),3.941,5.27,-12.62,1.86f,5.f);
	Line(TEXT("COLORE"),3.941,5.27,-14.53,1.16f,8.35f);
	Line(TEXT("Rotella   ·   Intensità"),3.297,0,-17.35,1.36f,14.f);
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
	auto* PanelLight = Set.Softbox({-406,75,142},Plate,{1.f,.86f,.716f},15.3f,45,21,36);
	PanelLight->SetSpecularScale(.085f);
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
	if (bPreviewing) { return; }
	StartLevel = CurrentLevel;
	ShowSetting(Setting);
	if (bInitial) { Tick(0.f); }
}

void FVoxStudioLighting::ShowSetting(FVoxLightSetting Display)
{
	if (Title.IsValid()) { Title->SetText(FText::FromString(Display.Name())); }
	if (Percent.IsValid())
	{
		Percent->SetText(FText::FromString(FString::Printf(TEXT("%d%%"), Display.Level*10)));
	}
	if (LevelBar.IsValid())
	{
		const double Width = Display.Level*1.92;
		LevelBar->SetWorldLocation(Center+FVector(.415,9.6-Width*.5,-9.484));
		LevelBar->SetRelativeScale3D(FVector(.00046,Width*.01,.00687));
	}
}

void FVoxStudioLighting::RotateDial(float Position)
{
	CurrentLevel = Position;
	if (Dial.IsValid())
	{
		const double Angle = FMath::DegreesToRadians(-135.+30.*(Position-1.));
		Dial->SetRelativeRotation(FQuat(FVector::XAxisVector,Angle));
	}
}

void FVoxStudioLighting::UpdateShade()
{
	if (auto* Bulb = Shade.Get())
	{
		Bulb->SetScalarParameterValue(TEXT("Glow"),bLampOn ? .83f + 1.53f*CurrentAmount : 0.f);
		Bulb->SetVectorParameterValue(TEXT("Tint"), bLampOn ? FLinearColor(1.f,.62f,.32f) : FLinearColor(.61f,.41f,.23f));
	}
}

void FVoxStudioLighting::Preview(uint32 RGB, int32 Level)
{
	// Durante il trascinamento nessun aggiornamento dello stato condiviso.
	auto Draft = Setting;
	bPreviewing = Draft.Edit(RGB,Level);
	if (bPreviewing)
	{
		ShowSetting(Draft);
		RotateDial(Draft.Level);
		Apply(Draft.Amount(),Draft.Tint(),Draft.RGB ? 1.f : 0.f);
	}
	else
	{
		StartHue = CurrentHue;
		StartMix = CurrentMix;
		StartAmount = CurrentAmount;
		StartLevel = CurrentLevel;
		Elapsed = 0.f;
		ShowSetting(Setting);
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
	if (bPreviewing || Sources.IsEmpty() || (Elapsed >= FadeTime && CurrentAmount > 0.f)) { return; }
	Elapsed = FMath::Min(Elapsed+Delta,FadeTime);
	const float T = FMath::SmoothStep(0.f,FadeTime,Elapsed);
	const float Amount = FMath::Lerp(StartAmount,Setting.Amount(),T);
	RotateDial(FMath::Lerp(StartLevel,float(Setting.Level),T));
	Apply(Amount,FMath::Lerp(StartHue,Setting.Tint(),T),FMath::Lerp(StartMix,Setting.RGB ? 1.f : 0.f,T));
}
