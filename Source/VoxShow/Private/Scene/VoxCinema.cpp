#include "Scene/VoxCinema.h"

#include "Character/VoxAuditorium.h"
#include "Components/LightComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxEvening.h"
#include "Game/VoxEveningClient.h"
#include "Game/VoxGameState.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Net/VoxHostClock.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxTakeMail.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "VoxShow.h"
#include "World/VoxRoom.h"

namespace VoxCinema
{
	const FName PlaceTag(TEXT("VoxCinemaSchermo"));
	const FName ProjectorKind(TEXT("projector"));
	/** Una preparazione andata male si riprova, ma non di continuo. */
	constexpr double RetryAfter = 30.0;
	/** Ogni quanto si guarda se la scena è ancora con l'orologio dell'host. */
	constexpr double CheckEvery = 1.0;
}

// Ogni copia della sala ha i propri componenti. Dalla rete arrivano solo la fase e lo zero del film.
struct FVoxAuditoriumLights
{
	enum ECircuit { Frontal, Ceiling, Cove, Side, Guide };
	struct FLamp
	{
		TWeakObjectPtr<ULightComponent> Source;
		ECircuit Circuit;
		float Rest;
		float Showing;
	};
	struct FSurface
	{
		TWeakObjectPtr<UMaterialInstanceDynamic> Material;
		ECircuit Circuit;
		float Rest;
		float Showing;
	};
	TArray<FLamp> Lamps;
	TArray<FSurface> Surfaces;
	TArray<TWeakObjectPtr<UTextRenderComponent>> Labels;
	TWeakObjectPtr<ULightComponent> Bounce;
	TWeakObjectPtr<UMaterialInstanceDynamic> Lens;
	TWeakObjectPtr<UMaterialInstanceDynamic> Optic;
	double FloorZ;
	float Fade = 0.f;
	bool bBelow = true;
	bool bSignal = false;

	FVoxAuditoriumLights(AActor& Stage, UMaterialInstanceDynamic& Standby, double Floor)
		: FloorZ(Floor)
	{
		for (auto* C : Stage.GetComponentsByTag(ULightComponent::StaticClass(), TEXT("CinemaLight")))
		{
			auto* Source = CastChecked<ULightComponent>(C);
			// I segnapasso, le uscite e un filo di luce laterale restano leggibili al buio.
			const ECircuit Circuit = Source->ComponentHasTag(TEXT("CinemaSide")) ? Side
				: Source->ComponentHasTag(TEXT("CinemaVault")) ? Cove
				: Source->ComponentHasTag(TEXT("CinemaFrontal")) ? Frontal : Ceiling;
			Lamps.Add(FLamp{Source, Circuit, Source->Intensity, Circuit == Side ? Source->Intensity * .047f : 0.f});
			if (Source->ComponentHasTag(TEXT("CinemaBounce"))) { Bounce = Source; }
		}
		for (auto* C : Stage.GetComponentsByTag(UTextRenderComponent::StaticClass(), TEXT("CinemaLabel")))
		{
			Labels.Add(CastChecked<UTextRenderComponent>(C));
		}
		auto Dim = [&](UMaterialInstanceDynamic* Mat, ECircuit Circuit, float Low)
		{
			if (Mat) { Surfaces.Add(FSurface{Mat, Circuit, Mat->K2_GetScalarParameterValue(TEXT("Glow")), Low}); }
		};
		Dim(&Standby, Guide, 0.f);
		Dim(FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseDiffuser")), Ceiling, 0.f);
		Dim(FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseCove")), Cove, 0.f);
		Dim(FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseSconce")), Side, .108f);
		Dim(FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseStep")), Guide, .079f);
		Dim(FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseExit")), Guide, .067f);
		Lens = FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("BoothLens"));
		Optic = FindObjectFast<UMaterialInstanceDynamic>(&Stage, TEXT("HouseOptic"));
	}

	void Update(UWorld& World, float Delta, bool bDark, bool bPicture)
	{
		// In un listen server conta solo la visuale locale. L'ospite governa le luci del proprio PC.
		bool bVisible = false;
		for (auto It = World.GetPlayerControllerIterator(); It; ++It)
		{
			const APlayerController* PC = It->Get();
			if (!PC || !PC->IsLocalController()) { continue; }
			FVector Eye;
			FRotator View;
			PC->GetPlayerViewPoint(Eye, View);
			if (Eye.Z < FloorZ - 46.) { bVisible = true; break; }
		}
		if (bVisible != bBelow)
		{
			bBelow = bVisible;
			for (const FLamp& Lamp : Lamps)
			{
				if (auto* Source = Lamp.Source.Get()) { Source->SetVisibility(bVisible); }
			}
		}
		if (bSignal != bPicture)
		{
			bSignal = bPicture;
			if (auto* Mat = Lens.Get()) { Mat->SetScalarParameterValue(TEXT("Glow"), bSignal ? 2.295f : .045f); }
			if (auto* Mat = Optic.Get()) { Mat->SetScalarParameterValue(TEXT("Glow"), bSignal ? 1.013f : .03f); }
			if (auto* Beam = Bounce.Get()) { Beam->SetIntensity(bSignal ? 340.f : 0.f); }
		}
		const float Prev = Fade;
		// Chi entra in corsa ha già l'immagine e deve trovare la sala al buio.
		Fade = bPicture ? 1.f : FMath::FInterpConstantTo(Prev, bDark ? 1.f : 0.f, Delta, bDark ? .5f : .75f);
		if (Fade == Prev) { return; }
		// Come nella visita locale, prima scendono le luci del sipario e per ultime le applique.
		const float Blend[] = {
			FMath::SmoothStep(.04f, .47f, Fade), FMath::SmoothStep(0.f, .65f, Fade),
			FMath::SmoothStep(.12f, .79f, Fade), FMath::SmoothStep(.29f, .98f, Fade),
			FMath::SmoothStep(.22f, .93f, Fade)
		};
		for (const FLamp& Lamp : Lamps)
		{
			auto* Source = Lamp.Source.Get();
			if (Source && Source != Bounce.Get()) { Source->SetIntensity(FMath::Lerp(Lamp.Rest, Lamp.Showing, Blend[Lamp.Circuit])); }
		}
		for (const FSurface& Surface : Surfaces)
		{
			if (auto* Mat = Surface.Material.Get())
			{
				Mat->SetScalarParameterValue(TEXT("Glow"), FMath::Lerp(Surface.Rest, Surface.Showing, Blend[Surface.Circuit]));
			}
		}
		if ((Prev < .72f) != (Fade < .72f))
		{
			for (const auto& Label : Labels)
			{
				if (auto* Text = Label.Get()) { Text->SetTextRenderColor(bDark ? FColor(31,32,34) : FColor(226,219,201)); }
			}
		}
		if (Fade == 0.f || Fade == 1.f)
		{
			UE_LOG(LogVoxShow, Display, TEXT("cinema: platea %s, %d luci, %d superfici"),
				bDark ? TEXT("al buio") : TEXT("riaccesa"), Lamps.Num(), Surfaces.Num());
		}
	}
};

void UVoxCinema::MountAuditorium(AVoxScreen& Canvas, AActor& Stage, UMaterialInstanceDynamic& Standby)
{
	if (!Canvas.ActorHasTag(VoxCinema::PlaceTag) || Canvas.GetWorld() != GetWorld()) { return; }
	if (IsValid(Screen) && Screen.Get() != &Canvas)
	{
		// Se il rullo è arrivato prima della casa, ripartire dallo stesso zero sulla tela definitiva.
		StopShow(TEXT("allestimento della platea"));
		Screen->Destroy();
		ShownPlay = -1;
	}
	Screen = &Canvas;
	if (FApp::CanEverRender() && GetWorld()->GetNetMode() != NM_DedicatedServer)
	{
		const double Floor = Canvas.GetActorLocation().Z - VoxAuditorium::Screen.Z;
		Auditorium = MakeShared<FVoxAuditoriumLights>(Stage, Standby, Floor);
	}
	UE_LOG(LogVoxShow, Display, TEXT("cinema: schermo largo %.0f cm in %s, VoxCinemaSchermo"),
		Canvas.GetActorScale3D().X * 100., *Canvas.GetActorLocation().ToCompactString());
}

bool UVoxCinema::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

bool UVoxCinema::IsTickable() const
{
	const UWorld* World = GetWorld();
	return IsInitialized() && World && World->HasBegunPlay();
}

TStatId UVoxCinema::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UVoxCinema, STATGROUP_Tickables);
}

void UVoxCinema::Deinitialize()
{
	++PrepareSerial;
	Auditorium.Reset();
	Screen = nullptr;
	Super::Deinitialize();
}

TSharedRef<const FVoxPcm, ESPMode::ThreadSafe> UVoxCinema::MakeBeep()
{
	// Il tono del 2D (watch.js, senza il file del 2-pop): attacco di 6 ms, coda di 15 ms.
	TSharedRef<FVoxPcm, ESPMode::ThreadSafe> Pcm = MakeShared<FVoxPcm, ESPMode::ThreadSafe>();
	const int32 Frames = FMath::RoundToInt32(BeepSeconds * FVoxPcm::Rate);
	Pcm->Samples.SetNumUninitialized(Frames * FVoxPcm::Channels);
	for (int32 Frame = 0; Frame < Frames; ++Frame)
	{
		const double T = static_cast<double>(Frame) / FVoxPcm::Rate;
		const double Envelope = FMath::Min3(1.0, T / 0.006, (BeepSeconds - T) / 0.015);
		const int16 Value = static_cast<int16>(FMath::RoundToInt32(BeepGain * FMath::Max(0.0, Envelope) * FMath::Sin(2.0 * PI * 1000.0 * T) * 32767.0));
		for (int32 Channel = 0; Channel < FVoxPcm::Channels; ++Channel)
		{
			Pcm->Samples[Frame * FVoxPcm::Channels + Channel] = Value;
		}
	}
	return Pcm;
}

int32 UVoxCinema::GetReelLoad(const FString& ReelPrint) const
{
	if (ReelPrint.IsEmpty())
	{
		return -1;
	}
	if (bReady && PreparedPrint == ReelPrint)
	{
		return 100;
	}
	// Le take contano per quasi tutto; la preparazione della scena (le battute, il video) per l'ultimo pezzo.
	const UGameInstance* GameInstance = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
	const UVoxSceneMail* Scenes = GameInstance ? GameInstance->GetSubsystem<UVoxSceneMail>() : nullptr;
	const float Takes = Scenes && Scenes->GetReelPrint() == ReelPrint ? FMath::Max(0.f, Scenes->GetReelProgress()) : 0.f;
	const int32 Load = FMath::FloorToInt32(Takes * 18.f) * 5 + (bPreparing && PreparedPrint == ReelPrint ? 5 : 0);
	return FMath::Clamp(Load, 0, 95);
}

void UVoxCinema::Forget()
{
	++PrepareSerial;
	PreparedPrint.Reset();
	bPreparing = false;
	bReady = false;
	FailedAt = -1000.0;
	Assets = FVoxSceneAssets();
	SceneEnd = 0.0;
	ShownPlay = -1;
	bEnded = false;
}

void UVoxCinema::StopShow(const TCHAR* Why)
{
	if (bRunning && IsValid(Screen))
	{
		Screen->StopScene();
	}
	if (bRunning)
	{
		UE_LOG(LogVoxShow, Display, TEXT("cinema: proiezione ferma (%s)"), Why);
	}
	bRunning = false;
}

void UVoxCinema::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	UVoxEveningClient* Client = GameInstance ? GameInstance->GetSubsystem<UVoxEveningClient>() : nullptr;
	UVoxSceneMail* Scenes = GameInstance ? GameInstance->GetSubsystem<UVoxSceneMail>() : nullptr;
	const AVoxGameState* State = World ? World->GetGameState<AVoxGameState>() : nullptr;
	const FVoxEveningView* View = State && Client ? &State->GetEvening() : nullptr;
	if (Auditorium && World)
	{
		// Spegnere durante i bip. La fase resta Proiezione anche a fine film, finché l'host decide.
		const bool bDark = View && View->Phase == EVoxEveningPhase::Proiezione && View->ShowStart > 0.
			&& (!bEnded || ShownPlay != View->ShowPlay);
		Auditorium->Update(*World, DeltaTime, bDark, bDark && IsValid(Screen) && Screen->IsOnCanvas());
	}
	const bool bReel = View && !View->ReelPrint.IsEmpty()
		&& (View->Phase == EVoxEveningPhase::Rullo || View->Phase == EVoxEveningPhase::Proiezione);
	if (!bReel || !Scenes)
	{
		StopShow(TEXT("niente rullo"));
		if (!PreparedPrint.IsEmpty())
		{
			Forget();
		}
		// Solo se è l'host a non avere più il rullo: da soli (usciti, magari per rientrare) quello che arriva resta.
		if (Scenes && Scenes->GetReelState() != EVoxSceneFetch::None && World && World->GetNetMode() == NM_Client)
		{
			Scenes->NotNeededReel();
		}
		return;
	}
	if (PreparedPrint != View->ReelPrint && !PreparedPrint.IsEmpty())
	{
		// Un rullo nuovo (un altro giro).
		StopShow(TEXT("rullo nuovo"));
		Forget();
	}
	// Le take del rullo su questo PC; quelle degli altri arrivano dall'host.
	TArray<FString> ReelHashes;
	TMap<FString, FString> Takes;
	for (const FVoxEveningPair& Line : View->Reel)
	{
		if (!Line.B.IsEmpty())
		{
			ReelHashes.AddUnique(Line.B);
			Takes.Add(Line.A, UVoxTakeMail::TakeFile(Line.B));
		}
	}
	Scenes->WantReel(View->ReelPrint, ReelHashes);
	const double Now = FPlatformTime::Seconds();
	const FVoxDubPack* Pack = Client->FindScenePack();
	if (!bReady && !bPreparing && Pack && Scenes->GetReelPrint() == View->ReelPrint && Scenes->GetReelState() == EVoxSceneFetch::Done
		&& Now - FailedAt >= VoxCinema::RetryAfter)
	{
		PreparedPrint = View->ReelPrint;
		StartPrepare(*Pack, Takes);
	}
	if (bReady && View->Phase == EVoxEveningPhase::Proiezione)
	{
		Follow(*View, Now);
	}
	else
	{
		StopShow(TEXT("il rullo non è sul proiettore"));
	}
}

void UVoxCinema::StartPrepare(const FVoxDubPack& Pack, const TMap<FString, FString>& Takes)
{
	bPreparing = true;
	const int32 Serial = ++PrepareSerial;
	FVoxSceneRequest Request;
	Request.Pack = Pack;
	Request.Takes = Takes;
	UE_LOG(LogVoxShow, Display, TEXT("cinema: preparo «%s» con %d take"), *Pack.Title, Takes.Num());
	TWeakObjectPtr<UVoxCinema> Weak(this);
	FVoxScene::Prepare(Request, [Weak, Serial](const FVoxSceneAssets& Result)
	{
		UVoxCinema* Self = Weak.Get();
		if (!Self || Serial != Self->PrepareSerial)
		{
			return;
		}
		Self->bPreparing = false;
		for (const FString& Warning : Result.Warnings)
		{
			UE_LOG(LogVoxShow, Warning, TEXT("cinema: %s"), *Warning);
		}
		if (!Result.bOk || !Result.Mix.IsValid())
		{
			Self->FailedAt = FPlatformTime::Seconds();
			UE_LOG(LogVoxShow, Warning, TEXT("cinema: la scena non si prepara: %s"), *Result.Error);
			return;
		}
		Self->Assets = Result;
		Self->SceneEnd = FMath::Max(Result.Mix->Duration(), Result.VideoDuration);
		// I tre bip prima dello zero (sincronizzati su tutti i PC come la scena).
		const TSharedRef<const FVoxPcm, ESPMode::ThreadSafe> Beep = MakeBeep();
		for (int32 Index = 1; Index <= 3; ++Index)
		{
			Self->Assets.Mix->Add({ Beep, -static_cast<double>(Index), 1.f, 0.0 });
		}
		Self->bReady = true;
		UE_LOG(LogVoxShow, Display, TEXT("cinema: rullo pronto in %.1f s: %d battute, %.1f s di scena"), Result.Seconds, Result.Lines, Self->SceneEnd);
	});
}

void UVoxCinema::Follow(const FVoxEveningView& View, double Now)
{
	if (View.ShowStart <= 0.0)
	{
		StopShow(TEXT("l'host l'ha fermata"));
		ShownPlay = View.ShowPlay;
		return;
	}
	UVoxHostClock* Clock = GetWorld()->GetGameInstance()->GetSubsystem<UVoxHostClock>();
	if (!Clock || !Clock->IsSynced())
	{
		// Appena entrati: l'orologio dell'host si sa al primo ping.
		return;
	}
	const double Start = Clock->ToLocal(View.ShowStart);
	// L'host può lasciare il rullo sul proiettore. Un rientro a film terminato non lo rimette in moto.
	if (Now - Start > SceneEnd + 1.0)
	{
		StopShow(TEXT("fine della scena"));
		ShownPlay = View.ShowPlay;
		bEnded = true;
		return;
	}
	if (ShownPlay != View.ShowPlay || (!bRunning && !bEnded))
	{
		AVoxScreen* Target = EnsureScreen();
		if (!Target)
		{
			return;
		}
		// Si riapre anche se l'ultima volta non si era aperto: il file può essere tornato (compito 021).
		// In -nullrhi rimangono il mix, i bip e l'orologio. Electra non ha un decodificatore.
		if (FApp::CanEverRender() && GetWorld()->GetNetMode() != NM_DedicatedServer && !Target->HasVideo(Assets.VideoFile))
		{
			UE_LOG(LogVoxShow, Display, TEXT("cinema: apro il video %s"), *FPaths::GetCleanFilename(Assets.VideoFile));
			Target->OpenVideo(Assets.VideoFile, 0.0);
		}
		Target->SetMix(Assets.Mix);
		Target->StartAtTime(Start);
		LocalStart = Start;
		ShownPlay = View.ShowPlay;
		bRunning = true;
		bEnded = false;
		LastCheck = Now;
		UE_LOG(LogVoxShow, Display, TEXT("cinema: %s (orologio dell'host %+.1f ms rispetto a qui)"),
			Now < Start ? *FString::Printf(TEXT("la proiezione parte tra %.2f s"), Start - Now)
				: *FString::Printf(TEXT("entro in corsa a %.2f s della scena"), Now - Start),
			(Clock->HostNow() - FPlatformTime::Seconds()) * 1000.0);
		return;
	}
	if (!bRunning || Now - LastCheck < VoxCinema::CheckEvery)
	{
		return;
	}
	LastCheck = Now;
	// L'orologio dell'host si corregge piano (al massimo 15 ms per ping): lo zero si sposta con lui.
	LocalStart = Start;
	const double Wanted = Now - LocalStart;
	const UVoxSceneSound* Sound = Screen ? Screen->GetSound() : nullptr;
	if (Sound && Sound->IsClockRunning())
	{
		const double Drift = Screen->GetScenePosition() - Wanted;
		if (FMath::Abs(Drift) > ResyncOver)
		{
			++Resyncs;
			UE_LOG(LogVoxShow, Display, TEXT("cinema: la scena era %+.0f ms dall'orologio dell'host, riparte al punto giusto"), Drift * 1000.0);
			Screen->StartAtTime(LocalStart);
		}
	}
}

AVoxScreen* UVoxCinema::EnsureScreen()
{
	if (IsValid(Screen))
	{
		return Screen;
	}
	UWorld* World = GetWorld();
	FTransform Place;
	float Width = 600.f;
	if (!FindPlace(Place, Width))
	{
		// Senza la stanza del proiettore (una mappa di prova): davanti a chi gioca.
		const APlayerController* Controller = World ? World->GetFirstPlayerController() : nullptr;
		FVector Eye = FVector(0.0, 0.0, 170.0);
		FRotator View = FRotator::ZeroRotator;
		if (Controller)
		{
			Controller->GetPlayerViewPoint(Eye, View);
		}
		Place = FTransform(FRotator(0.f, View.Yaw + 180.f, 0.f), Eye + FRotator(0.f, View.Yaw, 0.f).Vector() * 600.f);
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Screen = World ? World->SpawnActor<AVoxScreen>(Place.GetLocation(), Place.Rotator(), Params) : nullptr;
	if (Screen)
	{
		Screen->SetWidth(Width);
		UE_LOG(LogVoxShow, Display, TEXT("cinema: schermo largo %.0f cm in %s"), Width, *Place.GetLocation().ToCompactString());
	}
	return Screen;
}

bool UVoxCinema::FindPlace(FTransform& OutPlace, float& OutWidth) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (It->ActorHasTag(VoxCinema::PlaceTag))
		{
			OutPlace = FTransform(It->GetActorRotation(), It->GetActorLocation());
			OutWidth = FMath::Max(100.f, static_cast<float>(It->GetActorScale3D().X) * 100.f);
			return true;
		}
	}
	for (TActorIterator<AVoxRoom> It(World); It; ++It)
	{
		if (It->Kind != VoxCinema::ProjectorKind)
		{
			continue;
		}
		// La parete in fondo (la stanza del proiettore chiude il corridoio, che va lungo X): chi entra la ha davanti.
		const FBox Box = It->GetSpaceBounds();
		const FVector Size = Box.GetSize();
		const float Height = static_cast<float>(Size.Z);
		OutWidth = FMath::Clamp(FMath::Min(static_cast<float>(Size.Y) * 0.8f, Height * 0.6f * 16.f / 9.f), 150.f, 1200.f);
		const FVector At(Box.Max.X - 5.0, Box.GetCenter().Y, Box.Min.Z + Size.Z * 0.55);
		OutPlace = FTransform(FRotator(0.f, 180.f, 0.f), At);
		return true;
	}
	return false;
}
