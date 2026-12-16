#include "Scene/VoxCinema.h"

#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxEvening.h"
#include "Game/VoxEveningClient.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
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
	if (Screen)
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
	const FVoxEveningView* View = Client ? Client->GetView() : nullptr;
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
	if (ShownPlay != View.ShowPlay || (!bRunning && !bEnded))
	{
		AVoxScreen* Target = EnsureScreen();
		if (!Target)
		{
			return;
		}
		// Si riapre anche se l'ultima volta non si era aperto: il file può essere tornato (compito 021).
		if (!Target->HasVideo(Assets.VideoFile))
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
	if (Wanted > SceneEnd + 1.0)
	{
		StopShow(TEXT("fine della scena"));
		bEnded = true;
		return;
	}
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
	if (Screen)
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
