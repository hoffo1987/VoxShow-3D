#include "VoxScriptBook.h"

#include "Components/StaticMeshComponent.h"
#include "Components/WidgetComponent.h"
#include "Engine/World.h"
#include "Fonts/CompositeFont.h"
#include "Game/VoxDubbing.h"
#include "Game/VoxEveningClient.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "UI/VoxUiTokens.h"
#include "VoxShow.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace VoxScriptBook
{
	// 30 px/cm. I due fogli sono centrati a ±11 cm, con 17,8 cm utili
	// fra i richiami a matita. La carta, le righe in ottone e le pinze sono 3D.
	constexpr float Scale = 30.f;
	constexpr float Width = 22.f * Scale;
	constexpr float Height = 22.f * Scale;
	constexpr float PrintWidth = 17.8f * Scale;

	TSharedRef<const FCompositeFont> Typeface()
	{
		static const TSharedRef<FCompositeFont> Font = []()
		{
			const FString Family = FVoxUiTokens::Get().ScriptFont.Replace(TEXT(" "), TEXT(""));
			const FString Path = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("VoxShow/Interfaccia/Fonts"), Family);
			auto Face = MakeShared<FCompositeFont>();
			for (const TCHAR* Weight : {TEXT("Regular"), TEXT("Bold")})
			{
				Face->DefaultTypeface.Fonts.Emplace(FName(Weight), Path + TEXT("-") + Weight + TEXT(".ttf"),
					EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
			}
			return Face;
		}();
		return Font;
	}

	TSharedRef<SWidget> Print(const FVoxScriptPage& Page)
	{
		const FVoxUiTokens& T = FVoxUiTokens::Get();
		const FLinearColor Red = T.Recording * T.Recording * FLinearColor(.35f,.08f,.06f);
		auto Row = [&](const FString& Text, float Size, float Depth, bool bBold, bool bMark, bool bWrap = false)
		{
			const FSlateFontInfo Font(Typeface(), FVoxUiTokens::FontPoints(Size), bBold ? TEXT("Bold") : TEXT("Regular"));
			return SNew(SBox).WidthOverride(PrintWidth).HeightOverride(Depth)
				[
					SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
					.HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						SNew(STextBlock).Text(FText::FromString(Text)).Font(Font)
						.Justification(ETextJustify::Center).ColorAndOpacity(bMark ? Red : T.Ink)
						.WrapTextAt(bWrap ? PrintWidth : 0.f).WrappingPolicy(ETextWrappingPolicy::AllowPerCharacterWrapping)
					]
				];
		};
		auto Leaf = [&](bool bCurrent)
		{
			const auto& Cue = bCurrent ? Page.Current : Page.Next;
			const bool bLast = !bCurrent && Cue.Time.IsEmpty();
			const bool bGood = bCurrent && Page.State == EVoxDubTake::Sent;
			const FString Heading = bCurrent ? FString::Printf(TEXT("BATTUTA %02d / %02d"),Page.Number,Page.Total)
				: bLast ? TEXT("FINE COPIONE") : TEXT("A SEGUIRE");
			const FString Foot = bCurrent ? Page.Player : Page.Title;
			return SNew(SBox).WidthOverride(Width).HeightOverride(Height).HAlign(HAlign_Center)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()[Row(Heading, T.Title, 3.5f*Scale, true, true)]
				+ SVerticalBox::Slot().AutoHeight()[Row(bLast ? Page.Title : Cue.Name.ToUpper(), T.Display, 4.f*Scale, true, false)]
				+ SVerticalBox::Slot().AutoHeight()[Row(bLast ? TEXT("Ultima battuta") : Cue.Words,
					bCurrent ? T.Title*2 : T.Display, 9.f*Scale, bCurrent, false, true)]
				+ SVerticalBox::Slot().AutoHeight()[Row(bGood ? TEXT("BUONA") : Cue.Time, T.Title, 2.5f*Scale, true, bGood)]
				+ SVerticalBox::Slot().AutoHeight()[Row(bLast ? FString() : Foot, T.Title, 2.f*Scale, false, false)]
			];
		};
		return SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth()[Leaf(true)]
			+ SHorizontalBox::Slot().AutoWidth()[Leaf(false)];
	}

	UWidgetComponent* Mount(FVoxLectern& Stand, bool bFront)
	{
		auto* Surface = Stand.Sheet(bFront);
		auto* Ink = NewObject<UWidgetComponent>(Surface->GetOwner(), NAME_None, RF_Transient);
		Ink->SetupAttachment(Surface);
		Ink->SetRelativeTransform(FVoxLectern::PrintPose(bFront));
		Ink->SetRelativeScale3D(FVector(1.f / Scale));
		Ink->SetDrawSize(FVector2D(Width*2, Height));
		Ink->SetPivot({.5,.5});
		Ink->SetBlendMode(EWidgetBlendMode::Transparent);
		Ink->SetBackgroundColor(FLinearColor::Transparent);
		Ink->SetManuallyRedraw(true);
		Ink->SetCastShadow(false);
		Ink->SetGenerateOverlapEvents(false);
		Ink->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Ink->SetVisibility(false);
		Ink->RegisterComponent();
		return Ink;
	}
}

FVector FVoxScriptBook::Center() const
{
	const FVoxLectern* Stand = Stands.Find(Studio);
	return Stand ? Stand->PaperPoint(0.,-3.2,5.73) : FVector::ZeroVector;
}

void FVoxScriptBook::Clear()
{
	if (Studio.IsNone()) { return; }
	if (auto* Stand = Stands.Find(Studio)) { Stand->Reset(); }
	if (Front.IsValid()) { Front->DestroyComponent(); }
	if (Under.IsValid()) { Under->DestroyComponent(); }
	Front.Reset();
	Under.Reset();
	Page = {};
	Studio = NAME_None;
	Round = INDEX_NONE;
}

void FVoxScriptBook::Show(FVoxLectern& Stand, const FVoxScriptPage& NewPage, bool bTurn)
{
	if (Stand.IsTurning()) { Stand.Reset(); }
	if (FApp::CanEverRender())
	{
		if (!Front.IsValid()) { Front = VoxScriptBook::Mount(Stand, true); }
		if (bTurn && Stand.BeginSheetTurn())
		{
			if (!Under.IsValid()) { Under = VoxScriptBook::Mount(Stand, false); }
			Under->SetSlateWidget(VoxScriptBook::Print(NewPage));
			Under->RequestRenderUpdate();
		}
		else
		{
			if (Under.IsValid()) { Under->SetVisibility(false); }
			Front->SetSlateWidget(VoxScriptBook::Print(NewPage));
			Front->SetVisibility(true);
			Front->RequestRenderUpdate();
		}
	}
	Page = NewPage;
	UE_LOG(LogVoxShow, Display, TEXT("copione: %s, battuta %d/%d, %s, %s"), *Studio.ToString(),
		Page.Number, Page.Total, *Page.Clip, Page.State == EVoxDubTake::Sent ? TEXT("buona") : TEXT("in lettura"));
}

void FVoxScriptBook::Update(UWorld* World, float Delta)
{
	const auto* Dub = UVoxDubbing::Get(World);
	const auto* Client = UVoxEveningClient::Get(World);
	const auto* View = Client ? Client->GetView() : nullptr;
	const auto* Me = View ? View->FindPlayer(Client->GetMyKey()) : nullptr;
	const auto* Line = Dub ? Dub->GetDesk().Current() : nullptr;
	const FName Room = Dub ? Dub->GetMyRoom() : NAME_None;
	auto* Stand = Stands.Find(Room);
	if (!Me || !Line || !Stand || !Stand->Sheet(true) || !Stand->Sheet(false) || !Dub->IsReady() ||
		Me->Room != Room.ToString() || (View->Phase != EVoxEveningPhase::Doppiaggio &&
		!(View->Phase == EVoxEveningPhase::Montaggio && !Me->bDone)))
	{
		Clear();
		return;
	}
	if (Studio != Room || Round != View->Round) { Clear(); }
	const bool bChanged = Page.Clip != Line->Clip;
	if (bChanged || Page.Number != Dub->GetDesk().GetIndex()+1 || Page.Total != Dub->GetDesk().Num() ||
		Page.Player != Me->Name || (Page.State == EVoxDubTake::Sent) != (Line->State == EVoxDubTake::Sent))
	{
		const auto* Pack = Client->FindScenePack();
		if (!Pack) { Clear(); return; }
		const auto NewPage = FVoxScriptPage::Read(Dub->GetDesk(), *Pack, Me->Name);
		if (NewPage.Clip.IsEmpty()) { Clear(); return; }
		Studio = Room;
		Round = View->Round;
		Show(*Stand, NewPage, bChanged && !Page.Clip.IsEmpty() && !Dub->IsRecording());
	}
	if (!Stand->IsTurning() || !Front.IsValid() || !Under.IsValid()) { return; }
	// Se parte la take, la nuova battuta deve essere già leggibile.
	const double Duration = FMath::Max(.001, FVoxUiTokens::Get().PageTurnMs / 1000.);
	Stand->Step(Dub->IsRecording() ? 1. : Delta * .95 / Duration);
	Under->SetVisibility(Stand->PageAngle() > 2.5);
	if (!Stand->IsTurning())
	{
		Front->SetSlateWidget(VoxScriptBook::Print(Page));
		Front->RequestRenderUpdate();
	}
}
