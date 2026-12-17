#include "Scene/VoxDubStation.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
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
	/**
	 * Il cartello: accanto al quadro, a destra di chi guarda, alto come il quadro. Lettere da 8,5 cm per il titolo e lo
	 * stato, 7 per il testo e 6,5 per i tasti: dal microfono, a 3,6 m, si leggono tutte anche a 1080p.
	 */
	constexpr float SignGap = 40.f;
	constexpr float SignTop = 255.f;
	constexpr float TitleLetters = 8.5f;
	constexpr float BodyLetters = 7.f;
	constexpr float StateLetters = 8.5f;
	constexpr float KeysLetters = 6.5f;
	/** Tra una parte e l'altra, e il margine del pannello. */
	constexpr float SignSpacing = 6.f;
	constexpr float BoardMargin = 9.f;
	constexpr float BoardMinWidth = 110.f;
	/** I colori: ambra per il titolo (come le targhette), carta chiara, grigio caldo per i tasti, pannello scuro. */
	const FColor TitleColor(240, 176, 72);
	const FColor BodyColor(236, 228, 210);
	const FColor KeysColor(168, 160, 148);
	const FLinearColor BoardColor(0.004f, 0.004f, 0.0045f);
	/** L'asta: grafite opaca; la capsula un po' più chiara, come una griglia di metallo. */
	const FLinearColor StandColor(0.02f, 0.02f, 0.022f);
	// Molto scura: la luce della stanza le sta quasi sopra e una capsula più chiara diventa bianca in cima.
	const FLinearColor CapsuleColor(0.008f, 0.008f, 0.009f);
	/** Le forme di base dell'engine sono cubi e cilindri da 100 cm. */
	constexpr float BasicSize = 100.f;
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
	const auto MakePart = [this, PlainMaterial](const TCHAR* Name, UStaticMesh* Mesh, const FVector& At, const FVector& Scale)
	{
		UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Base);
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
	MicFoot = MakePart(TEXT("PiedeAsta"), Cylinder.Object, FVector(MicDistance, 0.f, 1.f), FVector(0.5f, 0.5f, 0.02f));
	MicPole = MakePart(TEXT("Asta"), Cylinder.Object, FVector(MicDistance, 0.f, PoleHeight / 2.f), FVector(0.03f, 0.03f, PoleHeight / BasicSize));
	// La capsula è un cilindro corto, come un microfono da studio: la sfera dell'engine resta bianca anche colorata.
	MicCapsule = MakePart(TEXT("Capsula"), Cylinder.Object, FVector(MicDistance, 0.f, CapsuleHeight), FVector(0.055f, 0.055f, 0.1f));

	// Il pannello: un cubo schiacciato contro la parete, grande quanto il testo (LayOutSign).
	SignBoard = MakePart(TEXT("Pannello"), Cube.Object, FVector(ScreenGap, -(ScreenWidth / 2.f + SignGap), SignTop), FVector(0.01f, 1.f, 1.f));
	SignBoard->SetVisibility(false);
	const auto MakeText = [this](const TCHAR* Name, float Letters, const FColor& Color)
	{
		UTextRenderComponent* Text = CreateDefaultSubobject<UTextRenderComponent>(Name);
		Text->SetupAttachment(Base);
		// Il testo si legge dal suo +X, cioè dalla stanza; scorre verso -Y, la destra di chi guarda lo schermo.
		Text->SetHorizontalAlignment(EHTA_Left);
		Text->SetVerticalAlignment(EVRTA_TextTop);
		Text->SetWorldSize(Letters);
		Text->SetTextRenderColor(Color);
		Text->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Text->SetCastShadow(false);
		return Text;
	};
	SignTitle = MakeText(TEXT("CartelloTitolo"), TitleLetters, TitleColor);
	SignBody = MakeText(TEXT("CartelloTesto"), BodyLetters, BodyColor);
	SignState = MakeText(TEXT("CartelloStato"), StateLetters, FColor::White);
	SignKeys = MakeText(TEXT("CartelloTasti"), KeysLetters, KeysColor);
}

void AVoxDubStation::BeginPlay()
{
	Super::BeginPlay();
	using namespace VoxDubStation;
	Paint(MicFoot, StandColor);
	Paint(MicPole, StandColor);
	Paint(MicCapsule, CapsuleColor);
	Paint(SignBoard, BoardColor);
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
	return FTransform(FRotator::ZeroRotator, FVector(ScreenGap, 0.f, ScreenHeight)) * GetActorTransform();
}

FVector AVoxDubStation::GetCapsule() const
{
	return MicCapsule ? MicCapsule->GetComponentLocation() : GetActorLocation();
}

FTransform AVoxDubStation::GetDubberSpot() const
{
	using namespace VoxDubStation;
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
	if (!SignTitle || !SignBody || !SignState || !SignKeys || !SignBoard)
	{
		return;
	}
	const float Left = -(ScreenWidth / 2.f + SignGap + BoardMargin);
	const float TextX = ScreenGap + 1.f;
	SignState->SetTextRenderColor(SignText.StateColor);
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
