#include "VoxLectern.h"

#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"

namespace VoxLectern
{
	// Coordinate dei modelli in Modelli/leggio.py. U va da sinistra a destra,
	// V sale verso la lampada, W esce dal foglio. L'importazione inverte Y.
	constexpr double Rest = 42.;
	constexpr double Clearance = .1;
	constexpr double Top = 5.63;
	constexpr double Under = 5.54;
	const FVector Axle(0,0,113);

	FVector Local(double U, double V, double W)
	{
		const double A = FMath::DegreesToRadians(Rest);
		const double C = FMath::Cos(A), S = FMath::Sin(A);
		return Axle + FVector(U,W*S-V*C,V*S+W*C);
	}

	FTransform Pivot(const FVector& Center, double Degrees)
	{
		const FQuat Turn(FVector::XAxisVector,FMath::DegreesToRadians(Degrees));
		return FTransform(Turn,Center-Turn.RotateVector(Center));
	}
}

bool FVoxLectern::Assemble(UStaticMeshComponent& Column, UStaticMeshComponent& Desk, UStaticMeshComponent& Sheets)
{
	Stem = &Column;
	Board = &Desk;
	Paper = &Sheets;
	Home = Column.GetRelativeLocation();
	// Le tre origini coincidono a riposo. Anche le collisioni UCX seguono le cerniere.
	return Desk.AttachToComponent(&Column,FAttachmentTransformRules::KeepWorldTransform)
		&& Sheets.AttachToComponent(&Desk,FAttachmentTransformRules::KeepWorldTransform);
}

void FVoxLectern::AddLine(double U, double V, UTextRenderComponent& First, UTextRenderComponent& Second)
{
	FLine& Line = Lines.AddDefaulted_GetRef();
	Line.At = FVector2D(U,V);
	Line.Top = &First;
	Line.Under = &Second;
	Line.Scenes[0] = First.Text;
	Line.Scenes[1] = Second.Text;
	// Il limite di 17,8 cm vale separatamente per le due battute.
	Line.Sizes[0] = First.WorldSize;
	Line.Sizes[1] = Second.WorldSize;
	auto Mount = [&](UTextRenderComponent& Text, UStaticMeshComponent* Parent, double Surface)
	{
		Text.AttachToComponent(Parent,FAttachmentTransformRules::KeepWorldTransform);
		Text.SetRelativeLocationAndRotation(VoxLectern::Local(U,V,Surface+VoxLectern::Clearance),
			FRotator(90.-VoxLectern::Rest,90.,0.));
	};
	Mount(First,Paper.Get(),VoxLectern::Top);
	Mount(Second,Board.Get(),VoxLectern::Under);
	Second.SetVisibility(false);
}

void FVoxLectern::FLine::Print(UTextRenderComponent* Surface, bool bSecond) const
{
	if (!Surface) { return; }
	const int32 Scene = bSecond ? 1 : 0;
	Surface->SetWorldSize(Sizes[Scene]);
	Surface->SetText(Scenes[Scene]);
}

void FVoxLectern::Adjust(int32 Wheel, int32 Tilt, double Seconds)
{
	if (IsTurning()) { return; }
	Target.X = FMath::Clamp(Target.X+Wheel*1.5,-9.,12.);
	Target.Y = FMath::Clamp(Target.Y+Tilt*24.*FMath::Clamp(Seconds,0.,.1),32.,56.);
}

void FVoxLectern::Pose(bool bReset)
{
	const ETeleportType Mode = bReset ? ETeleportType::TeleportPhysics : ETeleportType::None;
	Stem->SetRelativeLocation(Home+FVector(0,0,Position.X),false,nullptr,Mode);
	Board->SetRelativeTransform(VoxLectern::Pivot(VoxLectern::Axle,VoxLectern::Rest-Position.Y),false,nullptr,Mode);
}

bool FVoxLectern::TurnPage(bool bShowSecond)
{
	if (IsTurning() || !Paper.IsValid()) { return false; }
	Target = Position;
	Time = 0.;
	bDestination = bShowSecond;
	for (const FLine& Line : Lines) { Line.Print(Line.Under.Get(),bDestination); }
	return true;
}

void FVoxLectern::Step(double Seconds)
{
	if (Seconds <= 0. || !Board.IsValid() || !Stem.IsValid() || !Paper.IsValid()) { return; }
	if (!IsTurning())
	{
		if (Target == Position) { return; }
		Position += (Target-Position)*(1.-FMath::Exp(-18.*Seconds));
		if (Position.Equals(Target,.001)) { Position = Target; }
		Pose(false);
		return;
	}

	// Le due pinze ruotano sul perno superiore. La breve pausa alla massima
	// apertura lascia in vista la nuova scena già stampata sul foglio sottostante.
	constexpr double Duration = .95;
	const double Previous = Time;
	Time = FMath::Min(Duration,Time+Seconds);
	const double Phase = FMath::Min(1.,FMath::Min(Time,Duration-Time)/.44);
	const double Next = 54.*(1.-FMath::Cos(UE_DOUBLE_PI*Phase));
	Paper->SetRelativeTransform(VoxLectern::Pivot(VoxLectern::Local(0.,12.4,6.18),Next));
	// Vicino alla battuta, 1 mm di distacco farebbe trasparire la seconda stampa
	// attraverso la prima. Scoprirla solo quando c'è spazio per l'intera riga alta.
	if ((Next > 2.5) != (Angle > 2.5))
	{
		for (const FLine& Line : Lines)
		{
			if (auto* Text = Line.Under.Get()) { Text->SetVisibility(Next > 2.5); }
		}
	}
	if (Previous < Duration*.5 && Time >= Duration*.5)
	{
		for (const FLine& Line : Lines) { Line.Print(Line.Top.Get(),bDestination); }
	}
	Angle = Next;
	if (Time >= Duration) { Time = -1.; }
}

void FVoxLectern::Reset()
{
	if (!Board.IsValid() || !Stem.IsValid() || !Paper.IsValid()) { return; }
	Position = Target = FVector2D(0.,VoxLectern::Rest);
	bDestination = false;
	Time = -1.;
	Angle = 0.;
	Paper->SetRelativeTransform(FTransform::Identity,false,nullptr,ETeleportType::TeleportPhysics);
	Pose(true);
	for (const FLine& Line : Lines)
	{
		Line.Print(Line.Top.Get(),false);
		if (auto* Text = Line.Under.Get()) { Text->SetVisibility(false); }
	}
}

FVector FVoxLectern::PaperPoint(double U, double V, double W) const
{
	return Paper.IsValid() ? Paper->GetComponentTransform().TransformPosition(VoxLectern::Local(U,V,W))
		: FVector::ZeroVector;
}

double FVoxLectern::TextError() const
{
	// Scarto massimo in cm sui centri e sulle estremità della riga larga 17,8 cm.
	if (!Paper.IsValid() || !Board.IsValid() || Lines.IsEmpty()) { return TNumericLimits<double>::Max(); }
	double Error = 0.;
	for (const FLine& Line : Lines)
	{
		for (bool bTop : {true,false})
		{
			auto* Text = bTop ? Line.Top.Get() : Line.Under.Get();
			auto* Parent = bTop ? Paper.Get() : Board.Get();
			if (!Text || Text->GetAttachParent()!=Parent || Text->IsVisible()!=(bTop || Angle > 2.5))
			{
				return TNumericLimits<double>::Max();
			}
			const FTransform& Frame = Parent->GetComponentTransform();
			const double W = bTop ? VoxLectern::Top : VoxLectern::Under;
			for (double Edge : {-8.9,0.,8.9})
			{
				const FVector Surface = Frame.TransformPosition(VoxLectern::Local(Line.At.X+Edge,Line.At.Y,W));
				const FVector Projected = Text->GetComponentTransform().TransformPosition({-VoxLectern::Clearance,-Edge,0.});
				Error = FMath::Max(Error,FVector::Distance(Projected,Surface));
			}
		}
	}
	return Error;
}

bool FVoxLectern::IsSecondPrinted() const
{
	for (const FLine& Line : Lines)
	{
		if (!Line.Top.IsValid() || !Line.Top->Text.EqualTo(Line.Scenes[1])) { return false; }
	}
	return !Lines.IsEmpty();
}
