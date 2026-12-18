#include "Game/VoxEveningClient.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Game/VoxDubbing.h"
#include "Game/VoxGameState.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/PlayerState.h"
#include "Hash/Blake3.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPackSubsystem.h"
#include "Scene/VoxCinema.h"
#include "VoxShow.h"

UVoxEveningClient* UVoxEveningClient::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UVoxEveningClient>() : nullptr;
}

void UVoxEveningClient::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (UVoxPackSubsystem* Packs = Collection.InitializeDependency<UVoxPackSubsystem>())
	{
		PacksChanged = Packs->OnPacksChanged.AddWeakLambda(this, [this]() { PrintsFor = -1; });
	}
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UVoxEveningClient::Tick), 0.25f);
}

void UVoxEveningClient::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	if (UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>())
	{
		Packs->OnPacksChanged.Remove(PacksChanged);
	}
	Super::Deinitialize();
}

const FVoxEveningView* UVoxEveningClient::GetView() const
{
	const UWorld* World = GetGameInstance()->GetWorld();
	const AVoxGameState* State = World ? World->GetGameState<AVoxGameState>() : nullptr;
	return State ? &State->GetEvening() : nullptr;
}

AVoxPlayerController* UVoxEveningClient::GetController() const
{
	return Cast<AVoxPlayerController>(GetGameInstance()->GetFirstLocalPlayerController());
}

FString UVoxEveningClient::GetMyKey() const
{
	const AVoxPlayerController* Controller = GetController();
	return Controller ? UVoxTakeMail::PlayerKey(Controller->PlayerState) : FString();
}

TArray<FString> UVoxEveningClient::GetMyLines() const
{
	const FVoxEveningView* View = GetView();
	return View ? View->LinesOf(GetMyKey()) : TArray<FString>();
}

FString UVoxEveningClient::LocalPrint(const FString& Print) const
{
	const UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>();
	if (!Packs || Packs->IsScanning() || Print.IsEmpty())
	{
		return FString();
	}
	if (PrintsFor != Packs->GetPacks().Num())
	{
		// Le impronte dei pack di questo PC: si calcolano una volta per lettura (73 pack: pochi millisecondi).
		UVoxEveningClient* Self = const_cast<UVoxEveningClient*>(this);
		Self->Prints.Reset();
		for (const FVoxDubPack& Pack : Packs->GetPacks())
		{
			const FVoxEveningScene Scene = FVoxEveningScene::FromPack(Pack);
			if (Scene.IsSet() && !Self->Prints.Contains(Scene.Print))
			{
				Self->Prints.Add(Scene.Print, Pack.Key);
			}
		}
		Self->PrintsFor = Packs->GetPacks().Num();
	}
	const FString* Key = Prints.Find(Print);
	return Key ? *Key : FString();
}

const FVoxDubPack* UVoxEveningClient::FindScenePack() const
{
	const FVoxEveningView* View = GetView();
	const UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>();
	if (!View || !Packs || !View->Scene.IsSet())
	{
		return nullptr;
	}
	// Sull'host è il pack scelto: un altro con le stesse battute può avere un'altra musica o un altro video (compito 021).
	if (!GetWorld() || GetWorld()->GetNetMode() != NM_Client)
	{
		return Packs->FindPack(View->Scene.Key);
	}
	// Su un ospite, la scena uguale a quella dell'host: un pack di qui controllato file per file, o quella arrivata.
	const UVoxSceneMail* Scenes = UVoxSceneMail::Get(this);
	if (!Scenes || Scenes->GetFetchPrint() != View->Scene.Print)
	{
		return nullptr;
	}
	if (Scenes->GetFetchState() == EVoxSceneFetch::Done)
	{
		return Packs->FindPack(Scenes->GetFetchPackKey());
	}
	// L'host non la può mandare (il suo video non si converte...): meglio la scena di qui che nessuna, ma si dice.
	const FString Key = Scenes->GetFetchHostError().IsEmpty() ? FString() : LocalPrint(View->Scene.Print);
	const FVoxDubPack* Pack = Key.IsEmpty() ? nullptr : Packs->FindPack(Key);
	if (Pack && WarnedFallback != View->Scene.Print)
	{
		WarnedFallback = View->Scene.Print;
		UE_LOG(LogVoxShow, Warning, TEXT("serata: qui: l'host non può mandare «%s» (%s): uso quella di questo PC, senza sapere se musica e video sono uguali"),
			*View->Scene.Title, *Scenes->GetFetchHostError());
	}
	return Pack;
}

bool UVoxEveningClient::Ask(EVoxEveningAsk What, const FString& A, const FString& B, int32 N)
{
	AVoxPlayerController* Controller = GetController();
	if (!Controller || !GetView())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("serata: nessuna partita"));
		return false;
	}
	Controller->ServerEvening(What, A, B, N);
	return true;
}

void UVoxEveningClient::RequestDone()
{
	const FVoxEveningView* View = GetView();
	const UVoxTakeMail* Mail = GetGameInstance()->GetSubsystem<UVoxTakeMail>();
	if (View && Mail)
	{
		Done.Request(Mail->GetSendEvening(), View->Round);
	}
}

void UVoxEveningClient::RequestNotDone()
{
	Done.Cancel();
	Ask(EVoxEveningAsk::NonFinito);
}

bool UVoxEveningClient::Tick(float DeltaTime)
{
	const FVoxEveningView* View = GetView();
	const FString MyKey = GetMyKey();
	if (!View || MyKey.IsEmpty())
	{
		LastRev = -1;
		return true;
	}
	const double Now = FPlatformTime::Seconds();
	if (View->Rev != LastRev)
	{
		Report(*View);
		LastRev = View->Rev;
	}
	const FVoxEveningPlayer* Me = View->FindPlayer(MyKey);
	if (!Me)
	{
		return true;
	}
	// Dice all'host se la scena c'è su questo PC (di nuovo ogni volta che lui la pensa diversamente). Se non c'è, la
	// prende dall'host (compito 016) e gli dice a che punto è.
	UVoxSceneMail* Scenes = UVoxSceneMail::Get(this);
	const bool bGuest = GetWorld() && GetWorld()->GetNetMode() == NM_Client;
	if (Scenes && bGuest && View->Scene.IsSet() && !Scenes->GetFetchPrint().IsEmpty() && Scenes->GetFetchPrint() != View->Scene.Print)
	{
		// L'host ha scelto un'altra scena: quella che si stava prendendo si ferma, anche se la nuova c'è già qui. Fuori
		// dalla serata invece (View nullo) resta a metà, e riprende al rientro.
		Scenes->NotNeeded(Scenes->GetFetchPrint());
	}
	if (View->Scene.IsSet() && Me->bHere)
	{
		// Su un ospite la scena c'è solo uguale a quella dell'host (compito 021): anche con un pack di qui si controlla.
		const bool bHave = FindScenePack() != nullptr;
		int32 Load = -1;
		const UVoxPackSubsystem* Packs = GetGameInstance()->GetSubsystem<UVoxPackSubsystem>();
		if (Scenes && !bHave && Packs && !Packs->IsScanning() && bGuest)
		{
			Scenes->Want(View->Scene.Print, View->Scene.Title);
			const float Progress = Scenes->GetFetchPrint() == View->Scene.Print ? Scenes->GetFetchProgress() : -1.f;
			// A passi di 5: la serata non si rimanda per ogni pezzo.
			Load = Progress < 0.f ? -1 : FMath::Clamp(FMath::FloorToInt32(Progress * 20.f) * 5, 0, 100);
		}
		if ((bHave != Me->bHasScene || (!bHave && Load != Me->SceneLoad)) && Now - LastHaveSent > 2.0)
		{
			LastHaveSent = Now;
			Ask(EVoxEveningAsk::HoLaScena, bHave ? View->Scene.Print : FString(), FString(), bHave ? -1 : Load);
		}
	}
	else if (Scenes && !Scenes->GetFetchPrint().IsEmpty() && !View->Scene.IsSet() && GetWorld() && GetWorld()->GetNetMode() == NM_Client)
	{
		// Solo se è l'host a non averla più: da soli (usciti, magari per rientrare) quello che arriva resta a metà.
		Scenes->NotNeeded(Scenes->GetFetchPrint());
	}
	// Con il rullo: a che punto è su questo PC (le take dall'host e la scena pronta per il cinema, compito 021).
	const UVoxCinema* Cinema = GetWorld() ? GetWorld()->GetSubsystem<UVoxCinema>() : nullptr;
	if (Cinema && Me->bHere && !View->ReelPrint.IsEmpty()
		&& (View->Phase == EVoxEveningPhase::Rullo || View->Phase == EVoxEveningPhase::Proiezione))
	{
		const int32 Load = Cinema->GetReelLoad(View->ReelPrint);
		if (Load != Me->ReelLoad && (Load == 100 || Now - LastReelSent > 2.0))
		{
			LastReelSent = Now;
			Ask(EVoxEveningAsk::HoIlRullo, View->ReelPrint, FString(), Load);
		}
	}
	LastRound = View->Round;
	const UVoxTakeMail* Mail = GetGameInstance()->GetSubsystem<UVoxTakeMail>();
	if (!Mail)
	{
		return true;
	}
	// «Ho finito» vale solo per questa serata e questo giro, e conta solo le take che vanno a questa serata: una take
	// rimasta a metà in un'altra serata non lo blocca.
	const FString Evening = Mail->GetSendEvening();
	const bool bOpen = View->Phase == EVoxEveningPhase::Doppiaggio || View->Phase == EVoxEveningPhase::Montaggio;
	const bool bNothingToDo = !bOpen || Me->Lines == 0 || Me->bDone;
	// A doppiaggio chiuso si finisce da soli, appena le take in viaggio sono arrivate.
	if (!bNothingToDo && View->Phase == EVoxEveningPhase::Montaggio && !Done.IsWanted())
	{
		Done.Request(Evening, View->Round);
	}
	// Prima che la take entri in posta può esserci ancora una registrazione in rifinitura.
	// Dopo un rifiuto la posta è vuota, ma deve restare possibile riprovare al microfono.
	const UVoxDubbing* Dubbing = GetWorld() ? GetWorld()->GetSubsystem<UVoxDubbing>() : nullptr;
	const bool bWaiting = Mail->IsSendingTo(Evening) || (Dubbing && Dubbing->HasWorkForRound(View->Round));
	if (Done.Poll(Evening, View->Round, bNothingToDo, bWaiting, Now))
	{
		Ask(EVoxEveningAsk::Finito);
	}
	return true;
}

void UVoxEveningClient::Report(const FVoxEveningView& View)
{
	// Solo i cambi di fase e di scena: il resto lo scrive l'host.
	if (View.Scene.IsSet())
	{
		const FString Line = FString::Printf(TEXT("la scena è «%s», su questo PC %s"), *View.Scene.Title,
			LocalPrint(View.Scene.Print).IsEmpty() ? TEXT("non c'è") : TEXT("c'è"));
		if (Line != LastSceneLine)
		{
			LastSceneLine = Line;
			UE_LOG(LogVoxShow, Display, TEXT("serata: qui: %s"), *Line);
		}
	}
	if (View.Phase == LastPhase && View.Round == LastRound)
	{
		return;
	}
	LastPhase = View.Phase;
	switch (View.Phase)
	{
	case EVoxEveningPhase::Doppiaggio:
	{
		const TArray<FString> Mine = View.LinesOf(GetMyKey());
		UE_LOG(LogVoxShow, Display, TEXT("serata: qui: doppiaggio, giro %d, le mie battute: %d%s"), View.Round, Mine.Num(),
			Mine.Num() > 0 ? *FString::Printf(TEXT(" (%s)"), *FString::Join(Mine, TEXT(", "))) : TEXT(", guardo"));
		break;
	}
	case EVoxEveningPhase::Rullo:
	{
		FString Canon;
		int32 WithTake = 0;
		for (const FVoxEveningPair& Line : View.Reel)
		{
			Canon += Line.A + TEXT("=") + Line.B + TEXT("\n");
			WithTake += Line.B.IsEmpty() ? 0 : 1;
		}
		const FTCHARToUTF8 Utf8(*Canon);
		UE_LOG(LogVoxShow, Display, TEXT("serata: qui: rullo pronto, %d take e %d originali, impronta del rullo %s"), WithTake,
			View.Reel.Num() - WithTake, *LexToString(FBlake3::HashBuffer(Utf8.Get(), Utf8.Length())).Left(12));
		break;
	}
	default:
		UE_LOG(LogVoxShow, Display, TEXT("serata: qui: %s"), FVoxEveningView::PhaseName(View.Phase));
		break;
	}
}

// ---------------------------------------------------------------- comandi

namespace VoxEveningCommands
{
	UVoxEveningClient* ClientOf(UWorld* World)
	{
		UVoxEveningClient* Client = UVoxEveningClient::Get(World);
		if (!Client || !Client->GetView())
		{
			UE_LOG(LogVoxShow, Warning, TEXT("serata: nessuna partita"));
			return nullptr;
		}
		return Client;
	}

	FString Joined(const TArray<FString>& Args)
	{
		return FString::Join(Args, TEXT(" ")).TrimStartAndEnd();
	}

	void Simple(const TCHAR* Name, const TCHAR* Help, EVoxEveningAsk What)
	{
		IConsoleManager::Get().RegisterConsoleCommand(Name, Help,
			FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([What](const TArray<FString>& Args, UWorld* World)
			{
				if (UVoxEveningClient* Client = ClientOf(World))
				{
					Client->Ask(What, Joined(Args), FString(), Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 0);
				}
			}), ECVF_Default);
	}

	struct FRegister
	{
		FRegister()
		{
			Simple(TEXT("Vox.Prendo"), TEXT("Prende un personaggio della scena: Vox.Prendo <personaggio>."), EVoxEveningAsk::Prendo);
			Simple(TEXT("Vox.Lascio"), TEXT("Lascia un personaggio: Vox.Lascio <personaggio>."), EVoxEveningAsk::Lascio);
			Simple(TEXT("Vox.Via"), TEXT("Solo l'host: comincia il doppiaggio, con un timer se si danno i minuti (Vox.Via [minuti])."), EVoxEveningAsk::Via);
			Simple(TEXT("Vox.Chiudi"), TEXT("Solo l'host: chiude il doppiaggio (o smette di aspettare le ultime take)."), EVoxEveningAsk::Chiudi);
			Simple(TEXT("Vox.InAttesa"), TEXT("Solo l'host: torna in attesa con la stessa scena."), EVoxEveningAsk::InAttesa);
			Simple(TEXT("Vox.Proietta"), TEXT("Solo l'host: monta il rullo; la proiezione parte quando tutti i PC sono pronti."), EVoxEveningAsk::Proietta);
			Simple(TEXT("Vox.Rivedi"), TEXT("Solo l'host: la proiezione riparte da capo per tutti."), EVoxEveningAsk::Rivedi);
			Simple(TEXT("Vox.Ferma"), TEXT("Solo l'host: ferma la proiezione."), EVoxEveningAsk::Ferma);
		}
	} Register;

	FAutoConsoleCommandWithWorldAndArgs SceneCommand(TEXT("Vox.Scena"),
		TEXT("Solo l'host: sceglie la scena tra i pack di questo PC (Vox.Scena <numero di Vox.Pack o chiave>)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVoxEveningClient* Client = ClientOf(World);
			const UVoxPackSubsystem* Packs = UVoxPackSubsystem::Get(World);
			if (!Client || !Packs)
			{
				return;
			}
			const FString Which = Joined(Args);
			const int32 Number = Which.IsNumeric() ? FCString::Atoi(*Which) : 0;
			const TArray<FVoxDubPack>& All = Packs->GetPacks();
			const FString Key = All.IsValidIndex(Number - 1) ? All[Number - 1].Key : Which;
			Client->Ask(EVoxEveningAsk::Scena, Key);
		}));

	FAutoConsoleCommandWithWorldAndArgs AssignCommand(TEXT("Vox.Assegna"),
		TEXT("Solo l'host: dà un personaggio a un giocatore (Vox.Assegna <personaggio> = <giocatore>), o lo toglie (= nessuno)."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVoxEveningClient* Client = ClientOf(World);
			FString Character;
			FString Player;
			if (!Client || !Joined(Args).Split(TEXT("="), &Character, &Player))
			{
				UE_LOG(LogVoxShow, Warning, TEXT("serata: si scrive Vox.Assegna <personaggio> = <giocatore>"));
				return;
			}
			Character.TrimStartAndEndInline();
			Player.TrimStartAndEndInline();
			FString Key;
			if (Player != TEXT("nessuno"))
			{
				const FVoxEveningPlayer* Who = Client->GetView()->Players.FindByPredicate([&Player](const FVoxEveningPlayer& P)
				{
					return P.Name.Equals(Player, ESearchCase::IgnoreCase);
				});
				if (!Who)
				{
					UE_LOG(LogVoxShow, Warning, TEXT("serata: nella serata non c'è «%s»"), *Player);
					return;
				}
				Key = Who->Key;
			}
			Client->Ask(EVoxEveningAsk::Assegna, Character, Key);
		}));

	FAutoConsoleCommandWithWorldAndArgs DoneCommand(TEXT("Vox.Finito"),
		TEXT("Ho finito di doppiare (parte appena le take sono all'host); Vox.Finito no: torno a doppiare."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVoxEveningClient* Client = ClientOf(World))
			{
				if (Args.Num() > 0 && Args[0] == TEXT("no"))
				{
					Client->RequestNotDone();
				}
				else
				{
					Client->RequestDone();
				}
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs StateCommand(TEXT("Vox.Serata"),
		TEXT("Scrive nel registro lo stato della serata: fase, scena, cast, battute e take di ognuno."),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			UVoxEveningClient* Client = ClientOf(World);
			if (!Client)
			{
				return;
			}
			const FVoxEveningView& View = *Client->GetView();
			UE_LOG(LogVoxShow, Display, TEXT("serata: fase %s, giro %d, scena %s"), FVoxEveningView::PhaseName(View.Phase), View.Round,
				View.Scene.IsSet() ? *FString::Printf(TEXT("«%s» (%d battute)"), *View.Scene.Title, View.Scene.Clips.Num()) : TEXT("nessuna"));
			for (const FVoxEveningPlayer& Player : View.Players)
			{
				TArray<FString> Characters;
				for (const FVoxEveningPair& Claim : View.Claims)
				{
					if (Claim.B == Player.Key)
					{
						Characters.Add(Claim.A);
					}
				}
				UE_LOG(LogVoxShow, Display, TEXT("serata:   %s%s%s: %s; personaggi: %s; battute %d, take %d%s%s"), *Player.Name,
					Player.bHost ? TEXT(" (host)") : TEXT(""), Player.bHere ? TEXT("") : TEXT(" (uscito)"),
					Player.bHasScene ? TEXT("ha la scena") : TEXT("non ha la scena"),
					Characters.Num() > 0 ? *FString::Join(Characters, TEXT(", ")) : TEXT("nessuno"), Player.Lines, Player.Takes,
					Player.bDone && Player.Lines > 0 ? TEXT(", ha finito") : TEXT(""),
					Player.ReelLoad >= 0 ? *FString::Printf(TEXT(", rullo al %d%%"), Player.ReelLoad) : TEXT(""));
			}
		}));
}
