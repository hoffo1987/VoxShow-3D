#include "Scene/VoxDubStation.h"

#include "Character/VoxBoom.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UI/VoxUiTokens.h"
#include "UObject/ConstructorHelpers.h"
#include "UObject/UObjectIterator.h"
#include "World/VoxRoom.h"

namespace VoxDubStation
{
	/** Il centro del quadro, dal pavimento. */
	constexpr float ScreenHeight = 190.f;
	/** Quanto il quadro sta davanti alla parete. */
	constexpr float ScreenGap = 4.f;
	/**
	 * L'asta: a che distanza dalla parete, quanto è alta la capsula. Gli occhi del personaggio sono a 160 cm e la bocca
	 * a 148 (AVoxCharacter, UVoxVoiceSubsystem): la capsula sta appena sotto la bocca, così dal microfono non copre lo
	 * schermo (resta sotto il suo bordo, come in uno studio vero).
	 */
	constexpr float MicDistance = 300.f;
	constexpr float CapsuleHeight = 145.f;
	/** Chi doppia sta dietro il microfono, a un palmo e mezzo. */
	constexpr float DubberBehind = 40.f;
	/** Sul cartello libero e sulla striscia sotto il telo i token si traducono da pixel a centimetri. */
	constexpr float SignGap = 40.f;
	constexpr float SignTop = 255.f;
	constexpr float BoardScale = 0.39f;
	constexpr float StripScale = 0.34f;
	/** Tra una parte e l'altra, e il margine del pannello. */
	constexpr float SignSpacing = 6.f;
	constexpr float BoardMargin = 9.f;
	constexpr float BoardMinWidth = 110.f;
	/** L'asta: grafite opaca; la capsula un po' più chiara, come una griglia di metallo. */
	const FLinearColor StandColor(0.02f, 0.02f, 0.022f);
	// Molto scura: la luce della stanza le sta quasi sopra e una capsula più chiara diventa bianca in cima.
	const FLinearColor CapsuleColor(0.008f, 0.008f, 0.009f);
	/** Le forme di base dell'engine sono cubi e cilindri da 100 cm. */
	constexpr float BasicSize = 100.f;

	/**
	 * Gli studi di Astra. Il telo di SM_Schermo (Modelli/Stanze/SM_Schermo.py) nel modello è 240 × 135 cm, col centro a
	 * 70 cm dall'origine e la faccia 3,57 cm davanti: il quadro del video sta mezzo centimetro più avanti.
	 */
	const FName StudioScreenMesh(TEXT("SM_Schermo"));
	const FName StudioMicMesh(TEXT("SM_Microfono"));
	constexpr float TeloWidth = 240.f;
	constexpr float TeloHeight = 135.f;
	constexpr float TeloMiddle = 70.f;
	constexpr float TeloFront = 3.57f;
	constexpr float VideoGap = 0.5f;
	/**
	 * La striscia sotto il telo: poggia a terra e si appoggia indietro verso la parete, come una spia da palco, così da
	 * chi sta al microfono si legge quasi di fronte. Il bordo in alto resta sotto il telo: non copre il video.
	 */
	constexpr float StripTilt = 22.f;
	constexpr float StripLift = 0.5f;
	constexpr float StripUnderTelo = 6.f;
	constexpr float StripMinHeight = 34.f;
	constexpr float StripMargin = 7.f;
	constexpr float StripSpacing = 4.f;
}

AVoxDubStation::AVoxDubStation()
{
	PrimaryActorTick.bCanEverTick = false;
	Base = CreateDefaultSubobject<USceneComponent>(TEXT("Base"));
	RootComponent = Base;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	// Le forme di base hanno il materiale a scacchi dell'engine: questo invece ha un colore (parametro Color).
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Plain(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	using namespace VoxDubStation;
	UMaterialInterface* PlainMaterial = Plain.Object;
	const auto MakePart = [this, PlainMaterial](const TCHAR* Name, UStaticMesh* Mesh, const FVector& At, const FVector& Scale, USceneComponent* Parent)
	{
		UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Parent);
		Part->SetStaticMesh(Mesh);
		Part->SetMaterial(0, PlainMaterial);
		Part->SetRelativeLocation(At);
		Part->SetRelativeScale3D(Scale);
		// Non si inciampa nell'asta: è sottile, e chi doppia ci sta proprio accanto.
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Part->SetCastShadow(false);
		return Part;
	};
	const float PoleHeight = CapsuleHeight - 6.f;
	MicFoot = MakePart(TEXT("PiedeAsta"), Cylinder.Object, FVector(MicDistance, 0.f, 1.f), FVector(0.5f, 0.5f, 0.02f), Base);
	MicPole = MakePart(TEXT("Asta"), Cylinder.Object, FVector(MicDistance, 0.f, PoleHeight / 2.f), FVector(0.03f, 0.03f, PoleHeight / BasicSize), Base);
	// La capsula è un cilindro corto, come un microfono da studio: la sfera dell'engine resta bianca anche colorata.
	MicCapsule = MakePart(TEXT("Capsula"), Cylinder.Object, FVector(MicDistance, 0.f, CapsuleHeight), FVector(0.055f, 0.055f, 0.1f), Base);

	// Il cartello ha il suo perno: fermo accanto al quadro, inclinato sotto il telo negli studi (LayOutStrip).
	SignPivot = CreateDefaultSubobject<USceneComponent>(TEXT("Cartello"));
	SignPivot->SetupAttachment(Base);
	// Il pannello: un cubo schiacciato contro la parete, grande quanto il testo (LayOutSign).
	SignBoard = MakePart(TEXT("Pannello"), Cube.Object, FVector(ScreenGap, -(ScreenWidth / 2.f + SignGap), SignTop), FVector(0.01f, 1.f, 1.f), SignPivot);
	SignBoard->SetVisibility(false);
	// La scritta è luminosa anche quando il film o la luce della stanza cambiano.
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Letters(TEXT("/Engine/EngineMaterials/UnlitText.UnlitText"));
	const auto MakeText = [this](const TCHAR* Name)
	{
		UTextRenderComponent* Text = CreateDefaultSubobject<UTextRenderComponent>(Name);
		Text->SetupAttachment(SignPivot);
		// Il testo si legge dal suo +X, cioè dalla stanza; scorre verso -Y, la destra di chi guarda lo schermo.
		Text->SetHorizontalAlignment(EHTA_Left);
		Text->SetVerticalAlignment(EVRTA_TextTop);
		if (Letters.Succeeded()) { Text->SetTextMaterial(Letters.Object); }
		Text->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Text->SetCastShadow(false);
		return Text;
	};
	SignTitle = MakeText(TEXT("CartelloTitolo"));
	SignBody = MakeText(TEXT("CartelloTesto"));
	SignState = MakeText(TEXT("CartelloStato"));
	SignKeys = MakeText(TEXT("CartelloTasti"));
}

void AVoxDubStation::BeginPlay()
{
	Super::BeginPlay();
	using namespace VoxDubStation;
	Paint(MicFoot, StandColor);
	Paint(MicPole, StandColor);
	Paint(MicCapsule, CapsuleColor);
	const FVoxUiTokens& Tokens = FVoxUiTokens::Get();
	Paint(SignBoard, Tokens.Background);
	SignTitle->SetTextRenderColor(Tokens.Action.ToFColor(true));
	SignBody->SetTextRenderColor(Tokens.Text.ToFColor(true));
	SignKeys->SetTextRenderColor(Tokens.TextSecondary.ToFColor(true));
}

void AVoxDubStation::Paint(UStaticMeshComponent* Part, const FLinearColor& Color)
{
	if (!Part)
	{
		return;
	}
	if (UMaterialInstanceDynamic* Material = Part->CreateAndSetMaterialInstanceDynamic(0))
	{
		Material->SetVectorParameterValue(TEXT("Color"), Color);
	}
}

FString FVoxDubSign::ToString() const
{
	TArray<FString> Rows;
	for (const FString* Part : { &Title, &Body, &State, &Keys })
	{
		if (!Part->IsEmpty())
		{
			Rows.Add(*Part);
		}
	}
	return FString::Join(Rows, TEXT("\n"));
}

FTransform AVoxDubStation::GetScreenTransform() const
{
	using namespace VoxDubStation;
	if (bStudio)
	{
		return FTransform(ScreenFacing.Rotation(), ScreenCenter);
	}
	return FTransform(FRotator::ZeroRotator, FVector(ScreenGap, 0.f, ScreenHeight)) * GetActorTransform();
}

FVector AVoxDubStation::GetCapsule() const
{
	using namespace VoxDubStation;
	if (bStudio && StudioMic.IsValid())
	{
		return FVoxBoom::VoiceTarget(*StudioMic.Get());
	}
	return MicCapsule ? MicCapsule->GetComponentLocation() : GetActorLocation();
}

FTransform AVoxDubStation::GetDubberSpot() const
{
	using namespace VoxDubStation;
	if (bStudio && StudioMic.IsValid())
	{
		const FVector Spot = FVoxBoom::ReaderMark(*StudioMic.Get(), GetActorLocation().Z);
		return FTransform((ScreenCenter - Spot).GetSafeNormal2D().Rotation(), Spot);
	}
	// Rivolto alla parete: yaw di 180 gradi nello spazio della postazione.
	return FTransform(FRotator(0.f, 180.f, 0.f), FVector(MicDistance + DubberBehind, 0.f, 0.f)) * GetActorTransform();
}

bool AVoxDubStation::IsAtMic(const FVector& Where) const
{
	return FVector::Dist2D(Where, GetCapsule()) <= MicReach;
}

void AVoxDubStation::SetSign(const FVoxDubSign& Text)
{
	if (bSignShown && Text == SignText)
	{
		return;
	}
	SignText = Text;
	bSignShown = true;
	LayOutSign();
}

void AVoxDubStation::LayOutSign()
{
	using namespace VoxDubStation;
	if (!SignTitle || !SignBody || !SignState || !SignKeys || !SignBoard || !SignPivot)
	{
		return;
	}
	const FVoxUiTokens& Tokens = FVoxUiTokens::Get();
	const float Scale = bStudio ? StripScale : BoardScale;
	const float Heading = bStudio && !SignText.State.IsEmpty() ? Tokens.Title : Tokens.Dialogue;
	SignTitle->SetWorldSize(Scale * Heading);
	SignBody->SetWorldSize(Scale * (bStudio ? Tokens.Dialogue : Tokens.Body));
	SignState->SetWorldSize(Scale * Heading);
	SignKeys->SetWorldSize(Scale * Tokens.Caption);
	SignState->SetTextRenderColor(SignText.StateColor);
	if (bStudio)
	{
		LayOutStrip();
		return;
	}
	const float Left = -(ScreenWidth / 2.f + SignGap + BoardMargin);
	const float TextX = ScreenGap + 1.f;
	float Top = SignTop - BoardMargin;
	float Widest = 0.f;
	const TPair<UTextRenderComponent*, const FString*> Parts[] = {
		{ SignTitle, &SignText.Title }, { SignBody, &SignText.Body }, { SignState, &SignText.State }, { SignKeys, &SignText.Keys } };
	bool bFirst = true;
	for (const TPair<UTextRenderComponent*, const FString*>& Part : Parts)
	{
		UTextRenderComponent* Text = Part.Key;
		const FString& Value = *Part.Value;
		Text->SetText(FText::FromString(Value));
		Text->SetVisibility(!Value.IsEmpty());
		if (Value.IsEmpty())
		{
			continue;
		}
		Top -= bFirst ? 0.f : SignSpacing;
		bFirst = false;
		Text->SetRelativeLocation(FVector(TextX, Left, Top));
		const FVector Size = Text->GetTextLocalSize();
		Top -= Size.Z;
		Widest = FMath::Max(Widest, static_cast<float>(Size.Y));
	}
	// Il pannello: dall'alto del cartello a sotto l'ultima riga, largo quanto la riga più lunga.
	const float Width = FMath::Max(BoardMinWidth, Widest + 2.f * BoardMargin);
	const float Height = SignTop - Top + BoardMargin;
	SignBoard->SetVisibility(!bFirst);
	SignBoard->SetRelativeLocation(FVector(ScreenGap - 0.5f, -(ScreenWidth / 2.f + SignGap) - Width / 2.f, SignTop - Height / 2.f));
	SignBoard->SetRelativeScale3D(FVector(0.01f, Width / BasicSize, Height / BasicSize));
}

void AVoxDubStation::LayOutStrip()
{
	using namespace VoxDubStation;
	const float Tilt = FMath::DegreesToRadians(StripTilt);
	const float TeloBottom = static_cast<float>(ScreenCenter.Z - GetActorLocation().Z) - ScreenMaxHeight / 2.f;
	const float Highest = FMath::Max(StripMinHeight, (TeloBottom - StripUnderTelo - StripLift) / FMath::Cos(Tilt));
	const float ColumnWidth = ScreenWidth * 0.5f - 2.f * StripMargin;
	// I nomi, le frasi e gli avvisi dei pack possono essere più lunghi di una colonna.
	const auto Fill = [ColumnWidth](UTextRenderComponent* Text, const FString& Value, float HeightLimit, float Inset = 0.f) -> FVector
	{
		Text->SetText(FText::FromString(Value));
		Text->SetVisibility(!Value.IsEmpty());
		if (Value.IsEmpty())
		{
			return FVector::ZeroVector;
		}
		const FVector Size = Text->GetTextLocalSize();
		const float Fit = FMath::Min((ColumnWidth - Inset) / FMath::Max(1.f, static_cast<float>(Size.Y)),
			HeightLimit / FMath::Max(1.f, static_cast<float>(Size.Z)));
		if (Fit < 1.f)
		{
			Text->SetWorldSize(Text->WorldSize * FMath::Max(Fit, 0.001f));
			return Text->GetTextLocalSize();
		}
		return Size;
	};
	const float Available = Highest - 2.f * StripMargin - StripSpacing;
	// Il leggio e il braccio nascondono una parte della striscia al doppiatore.
	// Durante la take l'attacco e il tempo si leggono ai lati della spia ON AIR.
	const bool bCue = !SignText.State.IsEmpty();
	const float Inset = bCue ? 40.f : 0.f;
	const FVector Title = Fill(SignTitle, SignText.Title, Available * 0.4f, Inset);
	const FVector State = Fill(SignState, SignText.State, Available * 0.5f, Inset);
	const FVector LowerTitle = bCue ? FVector::ZeroVector : Title;
	const FVector LowerState = bCue ? FVector::ZeroVector : State;
	const FVector Body = Fill(SignBody, SignText.Body, Available - static_cast<float>(LowerTitle.Z));
	const FVector Keys = Fill(SignKeys, SignText.Keys, Available - static_cast<float>(LowerState.Z));
	const auto Column = [](const FVector& Upper, const FVector& Lower)
	{
		return static_cast<float>(Upper.Z + Lower.Z) + (Upper.Z > 0.0 && Lower.Z > 0.0 ? StripSpacing : 0.f);
	};
	const float Tall = FMath::Max(Column(LowerTitle, Body), Column(LowerState, Keys));
	SignBoard->SetVisibility(Tall > 0.f);
	// Durante il doppiaggio il bordo superiore resta fisso sotto il video. Così la prima riga
	// della battuta supera il leggio e i tasti non saltano quando il testo cambia lunghezza.
	const float Height = bCue ? Highest : FMath::Clamp(Tall + 2.f * StripMargin, StripMinHeight, Highest);
	const float Width = ScreenWidth;
	const float Top = Height - StripMargin;
	// Il testo si legge dal +X del perno e scorre verso -Y: a sinistra di chi guarda (+Y) il titolo e la battuta, a
	// destra lo stato e i tasti, che finiscono al bordo destro.
	const float LeftStart = Width / 2.f - StripMargin;
	const float RightStart = -Width / 2.f + StripMargin + static_cast<float>(FMath::Max(LowerState.Y, Keys.Y));
	const auto Place = [](UTextRenderComponent* Text, const FVector& Size, float Start, float At)
	{
		if (Size.Z > 0.0)
		{
			Text->SetRelativeLocationAndRotation(FVector(1.f, Start, At), FRotator::ZeroRotator);
		}
	};
	Place(SignTitle, LowerTitle, LeftStart, Top);
	Place(SignBody, Body, LeftStart, Top - (LowerTitle.Z > 0.0 ? static_cast<float>(LowerTitle.Z) + StripSpacing : 0.f));
	Place(SignState, LowerState, RightStart, Top);
	Place(SignKeys, Keys, RightStart, Top - (LowerState.Z > 0.0 ? static_cast<float>(LowerState.Z) + StripSpacing : 0.f));
	SignBoard->SetRelativeLocation(FVector(-0.6f, 0.f, Height / 2.f));
	SignBoard->SetRelativeScale3D(FVector(0.012f, Width / BasicSize, Height / BasicSize));
	// Il bordo in alto segue il piano del telo, davanti al rivestimento della parete.
	const double Front = FVector::DotProduct(ScreenCenter - GetActorLocation(), ScreenFacing);
	SignPivot->SetRelativeLocationAndRotation(FVector(Front + Height * FMath::Sin(Tilt), 0.f, StripLift), FRotator(StripTilt, 0.f, 0.f));
	if (bCue)
	{
		const FVector Center = ScreenCenter + FVector::UpVector * (ScreenMaxHeight * 0.5f + 20.f);
		const FVector Left = GetActorRightVector();
		SignTitle->SetWorldLocationAndRotation(Center + Left * LeftStart + FVector::UpVector * (Title.Z * 0.5), GetActorRotation());
		// Inizio fisso anche quando le cifre cambiano larghezza, per evitare scie sulla scritta.
		SignState->SetWorldLocationAndRotation(Center - Left * (Inset + StripMargin) + FVector::UpVector * (State.Z * 0.5), GetActorRotation());
	}
}

void AVoxDubStation::FindStudioParts(UWorld& World, TArray<UStaticMeshComponent*>& Screens, TArray<UStaticMeshComponent*>& Mics)
{
	using namespace VoxDubStation;
	for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
	{
		UStaticMeshComponent* Part = *It;
		if (!IsValid(Part) || Part->IsTemplate() || Part->GetWorld() != &World || !Part->GetStaticMesh())
		{
			continue;
		}
		const FName Mesh = Part->GetStaticMesh()->GetFName();
		if (Mesh == StudioScreenMesh)
		{
			Screens.Add(Part);
		}
		else if (Mesh == StudioMicMesh)
		{
			Mics.Add(Part);
		}
	}
}

bool AVoxDubStation::FitStudio(const AVoxRoom& Room, const TArray<UStaticMeshComponent*>& Screens, const TArray<UStaticMeshComponent*>& Mics)
{
	using namespace VoxDubStation;
	const FBox Space = Room.GetSpaceBounds();
	// Uno solo per stanza: con due non si sa quale usare.
	const auto OneInside = [&Space](const TArray<UStaticMeshComponent*>& Parts) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* Found = nullptr;
		for (UStaticMeshComponent* Part : Parts)
		{
			if (IsValid(Part) && Space.IsInsideOrOn(Part->GetComponentLocation()))
			{
				if (Found)
				{
					return nullptr;
				}
				Found = Part;
			}
		}
		return Found;
	};
	UStaticMeshComponent* Telo = OneInside(Screens);
	UStaticMeshComponent* Mic = OneInside(Mics);
	if (!Telo || !Mic)
	{
		return false;
	}
	// Lo schermo è sottile verso la stanza: quella è la direzione in cui guarda.
	const FVector Origin = Telo->GetComponentLocation();
	const FVector Size = Telo->Bounds.GetBox().GetSize();
	const FVector Middle = Space.GetCenter();
	const FVector Facing = Size.X < Size.Y
		? FVector(FMath::Sign(Middle.X - Origin.X), 0.f, 0.f)
		: FVector(0.f, FMath::Sign(Middle.Y - Origin.Y), 0.f);
	if (Facing.IsNearlyZero())
	{
		return false;
	}
	const float Scale = static_cast<float>(Telo->GetComponentScale().Z);
	ScreenWidth = TeloWidth * Scale;
	ScreenMaxHeight = TeloHeight * Scale;
	ScreenFacing = Facing;
	ScreenCenter = Origin + Facing * (TeloFront * Scale + VideoGap) + FVector(0.f, 0.f, TeloMiddle * Scale);
	// L'origine va sul pavimento, contro la parete dietro lo schermo (il bordo della stanza), sotto il centro del telo.
	FVector Wall = Origin;
	if (Facing.X != 0.0)
	{
		Wall.X = Facing.X > 0.0 ? Space.Min.X : Space.Max.X;
	}
	else
	{
		Wall.Y = Facing.Y > 0.0 ? Space.Min.Y : Space.Max.Y;
	}
	Wall.Z = Space.Min.Z;
	SetActorLocationAndRotation(Wall, Facing.Rotation());
	RoomId = Room.RoomId;
	StudioMic = Mic;
	bStudio = true;
	// Il microfono è quello di Astra: l'asta semplice non serve.
	for (UStaticMeshComponent* Part : { MicFoot.Get(), MicPole.Get(), MicCapsule.Get() })
	{
		if (Part)
		{
			Part->SetVisibility(false);
		}
	}
	// La striscia poggia a terra: la sua ombra la tiene sul pavimento.
	SignBoard->SetCastShadow(true);
	if (bSignShown)
	{
		LayOutSign();
	}
	return true;
}

void AVoxDubStation::PlaceIn(const AVoxRoom& Room, const FVector* Door)
{
	const FBox Space = Room.GetSpaceBounds();
	const FVector Center = Space.GetCenter();
	const FVector Extent = Space.GetExtent();
	// La parete di fondo è quella più lontana dalla porta: la porta sta sul lato corto della stanza rispetto al centro.
	FVector2D Away(1.f, 0.f);
	if (Door)
	{
		const FVector ToCenter = Center - *Door;
		const float AlongX = Extent.X > 1.f ? FMath::Abs(ToCenter.X) / Extent.X : 0.f;
		const float AlongY = Extent.Y > 1.f ? FMath::Abs(ToCenter.Y) / Extent.Y : 0.f;
		Away = AlongX >= AlongY ? FVector2D(FMath::Sign(ToCenter.X), 0.f) : FVector2D(0.f, FMath::Sign(ToCenter.Y));
		if (Away.IsNearlyZero())
		{
			Away = FVector2D(1.f, 0.f);
		}
	}
	const FVector Wall(Center.X + Away.X * Extent.X, Center.Y + Away.Y * Extent.Y, Space.Min.Z);
	// +X dell'attore guarda dalla parete verso la stanza.
	SetActorLocationAndRotation(Wall, FVector(-Away.X, -Away.Y, 0.f).Rotation());
	RoomId = Room.RoomId;
}
