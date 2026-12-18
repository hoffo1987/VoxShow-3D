// Tools/prova_luci_rete.ps1. Due processi di gioco su loopback. Il server sposta
// i personaggi, poi si usano i tasti e il selettore di gioco. Nessun RPC di prova.
#include "VoxHouse.h"
#include "Components/LightComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerState.h"
#include "HAL/IConsoleManager.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Crc.h"
#include "Misc/Parse.h"
#include "UI/SVoxLightPicker.h"
#include "VoxShow.h"

#if !UE_BUILD_SHIPPING
namespace VoxLightProbe
{
	constexpr int32 Rooms = 8;
	constexpr int32 Wheel = Rooms*2+1;
	constexpr int32 Preset = Wheel+1;

	// 01–08 dall'ospite, poi una seconda tinta per ciascuna sala dall'host.
	// L'ultimo studio viene regolato ancora con la rotella e con E.
	int32 Target(int32 Step) { return Step > 2*Rooms ? Rooms-1 : (Step-1)%Rooms; }
	float Hue(int32 Step) { return float((17+43*Target(Step)+(Step>Rooms ? 163 : 0))%360); }

	FVoxLightSetting Expected(int32 Room, int32 Step)
	{
		if (Room>=Step) { return {}; }
		constexpr int32 Levels[] = {1,2,3,4,6,7,8,10};
		const bool bSecond = Room+Rooms<Step;
		const FLinearColor RGB = FLinearColor(Hue(1+Room+(bSecond ? Rooms : 0)),.87f,1.f).HSVToLinearRGB();
		FVoxLightSetting Result{2,bSecond ? 11-Levels[Room] : Levels[Room],FVoxLightSetting::EncodeTint(RGB)};
		if (Room==Rooms-1 && Step>=Wheel) { Result.Level = 2; }
		if (Room==Rooms-1 && Step==Preset) { Result.RGB = 0; }
		return Result;
	}

	// Misura le sorgenti reali dopo la dissolvenza. L'ordine di creazione dei componenti
	// può differire tra processi. Confrontiamo il colore e il flusso per posizione.
	bool Measure(const FVoxStudioLighting& Rig, const FVoxLightSetting& Want, FString& Record)
	{
		TArray<FString> Samples;
		int32 Accents = 0;
		for (const auto& Source : Rig.Sources)
		{
			const auto* Light = Source.Light.Get();
			if (!Light || !Light->IsRegistered()) { return false; }
			const float Flux = Source.Lumens * FMath::Lerp(Source.Minimum,1.f,Want.Amount());
			if (!FMath::IsNearlyEqual(Light->Intensity,Flux,.01f)) { return false; }
			if (Source.bAccent)
			{
				if (!Light->GetLightColor().Equals(Want.Tint(),.01f)) { return false; }
				++Accents;
			}
			const FVector P = Light->GetComponentLocation();
			Samples.Add(FString::Printf(TEXT("%.2f,%.2f,%.2f:%s:%d"),P.X,P.Y,P.Z,
				*Light->GetLightColor().ToFColor(true).ToHex(),FMath::RoundToInt(Light->Intensity*100.f)));
		}
		if (Accents==0) { return false; }
		Samples.Sort();
		const FString Values = FString::Join(Samples,TEXT("|"));
		Record += FString::Printf(TEXT(" %06X/%d/%d/%d/%08X"),Rig.Setting.RGB,Rig.Setting.Level*10,
			Rig.Setting.Mode,Samples.Num(),FCrc::StrCrc32(*Values));
		return true;
	}

	APlayerController* Guest(UWorld& World)
	{
		for (auto It=World.GetPlayerControllerIterator(); It; ++It)
		{
			auto* PC = It->Get();
			if (PC && !PC->IsLocalController() && PC->PlayerState && PC->GetPawn()) { return PC; }
		}
		return nullptr;
	}

	void Press(AVoxPlayerController& PC, FKey Key)
	{
		PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Pressed,1.f));
		PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,IE_Released,0.f));
	}

	struct FProbe
	{
		explicit FProbe(const FString& Role) : bHost(Role==TEXT("host")), bLate(Role==TEXT("rientro")),
			Step(bLate ? Rooms : 0) {}

		const bool bHost, bLate;
		int32 Step;
		bool bInitial = true;
		enum class EPhase { Position, Aim, Reopen, Cancel, Restore, RestoreCheck, Pick, Confirm, Wait };
		EPhase Phase = EPhase::Position;
		double Since = FPlatformTime::Seconds();
		double Stable = 0.;
		double AtPhase = 0.;
		FString Detail;

		bool Fail(const FString& Why) const
		{
			UE_LOG(LogVoxShow,Display,TEXT("luci-rete: FALLITO passo %d fase %d, %s"),Step,int32(Phase),*Why);
			return false;
		}

		void MoveTo(EPhase Next)
		{
			Phase = Next;
			AtPhase = FPlatformTime::Seconds();
		}

		bool Tick()
		{
			if (FPlatformTime::Seconds()-Since > (bInitial || Step==Rooms+1 ? 180. : 20.))
			{
				return Fail(TEXT("tempo scaduto, ")+Detail);
			}
			if (!GEngine) { return true; }
			for (const FWorldContext& Context : GEngine->GetWorldContexts())
			{
				UWorld* World = Context.World();
				if (!World || Context.WorldType!=EWorldType::Game || !World->HasBegunPlay() ||
					World->GetNetMode()!=(bHost ? NM_ListenServer : NM_Client)) { continue; }
				auto* PC = Cast<AVoxPlayerController>(GEngine->GetFirstLocalPlayerController(World));
				if (!PC || !PC->PlayerState || !PC->GetPawn() || !PC->GetPawn()->GetPlayerState()) { continue; }
				if (!bHost && PC->GetPawn()->GetLocalRole()!=ROLE_AutonomousProxy) { continue; }
				TActorIterator<AVoxHouse> House(World);
				if (!House || !House->HasActorBegunPlay() || !House->IsActorTickEnabled()) { continue; }
				// Il caricamento del processo ospite fa parte dell'ingresso.
				// I tempi di azione iniziano quando entrambi hanno un personaggio.
				if (bHost && bInitial && !Guest(*World)) { return true; }
				if (bInitial && PC->IsMenuOpen()) { PC->SetMenuOpen(false); }
				return Run(*PC,**House);
			}
			return true;
		}

		// Il nuovo ospite segnala all'host che ha letto il passo precedente
		// ruotando il personaggio. Le luci arrivano solo tramite AVoxHouse.
		static double ReadyYaw(int32 Last) { return 33.+5.*Last; }

		bool Run(AVoxPlayerController& PC, AVoxHouse& House)
		{
			const double Now = FPlatformTime::Seconds();
			const int32 Studio = Target(Step);
			if (!bInitial)
			{
				for (int32 I=0; I<Rooms; ++I)
				{
					const uint32 Seen = House.GetStudioLight(I).Pack();
					const bool bMayChange = I==Studio && Phase==EPhase::Wait;
					if (Seen!=Expected(I,Step-1).Pack() && !(bMayChange && Seen==Expected(I,Step).Pack()))
					{
						return Fail(FString::Printf(TEXT("modifica inattesa nello studio %02d, valore %08X"),I+1,Seen));
					}
				}
				if (Phase!=EPhase::Wait)
				{
					return Operate(PC,House,Studio,Now-AtPhase);
				}
			}

			// Aspetta la replica, inclusa quella iniziale per chi entra a partita avviata.
			for (int32 I=0; I<Rooms; ++I)
			{
				if (House.GetStudioLight(I).Pack()!=Expected(I,Step).Pack())
				{
					Detail = FString::Printf(TEXT("studio %02d, letto %08X, atteso %08X"),
						I+1, House.GetStudioLight(I).Pack(),Expected(I,Step).Pack());
					Stable = 0.;
					return true;
				}
			}
			if (Stable==0.) { Stable = Now; }
			if (Now-Stable<.65) { return true; }
			FString Record;
			for (int32 I=0; I<Rooms; ++I)
			{
				if (!Measure(House.StudioLighting(I),Expected(I,Step),Record))
				{
					Detail = FString::Printf(TEXT("sorgenti dello studio %02d"),I+1);
					if (Now-Stable>4.) { return Fail(Detail); }
					return true;
				}
			}
			UE_LOG(LogVoxShow,Display,TEXT("luci-rete: quadro %02d%s"),Step,*Record);
			if (Step==Preset || (!bHost && !bLate && Step==Rooms))
			{
				UE_LOG(LogVoxShow,Display,TEXT("luci-rete: FATTO"));
				return false;
			}
			if (bLate) { PC.SetControlRotation(FRotator(0.,ReadyYaw(Step),0.)); }
			++Step;
			Stable = 0.;
			Since = Now;
			bInitial = false;
			Detail = TEXT("posizione o ospite");
			MoveTo(bLate ? EPhase::Wait : EPhase::Position);
			return true;
		}

		bool Operate(AVoxPlayerController& PC, AVoxHouse& House, int32 Studio, double Age)
		{
			auto& Rig = House.StudioLighting(Studio);
			const FVector Stand = Rig.Center + FVector(123,0,-53);
			APawn* Body = PC.GetPawn();
			const FRotator View = (Rig.Center-Body->GetPawnViewLocation()).Rotation();
			switch (Phase)
			{
			case EPhase::Position:
				if (bHost)
				{
					auto* Other = Guest(*PC.GetWorld());
					if (!Other) { return true; }
					if (Step>Rooms && FMath::Abs(FMath::FindDeltaAngleDegrees(Other->GetControlRotation().Yaw,ReadyYaw(Step-1)))>2.)
					{
						return true;
					}
					APawn* Operator = Step<=Rooms ? Other->GetPawn().Get() : Body;
					if (FVector::Dist2D(Operator->GetActorLocation(),Stand)>5. && !Operator->TeleportTo(Stand,FRotator(0.,180.,0.)))
					{
						return Fail(TEXT("postazione occupata"));
					}
					if (Step<=Rooms) { MoveTo(EPhase::Wait); return true; }
				}
				if (FVector::Dist2D(Body->GetActorLocation(),Stand)<6.) { MoveTo(EPhase::Aim); }
				return true;
			case EPhase::Aim:
				PC.SetControlRotation(View);
				if (Age<.42) { return true; }
				if (House.AimedLightPanel(*Body,View)!=Studio) { return Fail(TEXT("pannello fuori mira")); }
				if (Step==Wheel || Step==Preset)
				{
					Press(PC,Step==Wheel ? EKeys::MouseScrollUp : EKeys::E);
					MoveTo(EPhase::Wait);
					return true;
				}
				if (Step==1)
				{
					// Davanti alla 01, chiedere la 02 non deve cambiare nessuno studio.
					PC.OpenLightPicker(House,House.StudioLighting(1),1);
					auto Wrong = PC.GetLightPicker();
					if (!Wrong) { return Fail(TEXT("selettore per la prova di distanza assente")); }
					Wrong->Pick(60.f,1.f);
					Wrong->SetLevel(9);
					Wrong->Finish(true);
					MoveTo(EPhase::Reopen);
					return true;
				}
				Press(PC,EKeys::C);
				MoveTo(EPhase::Pick);
				return true;
			case EPhase::Reopen:
				if (Age<.8) { return true; }
				PC.SetControlRotation(View);
				Press(PC,EKeys::C);
				MoveTo(EPhase::Cancel);
				return true;
			case EPhase::Cancel:
			case EPhase::Pick:
			{
				auto Picker = PC.GetLightPicker();
				if (!Picker) { if (Age>2.) { return Fail(TEXT("selettore non aperto")); } return true; }
				if (Phase==EPhase::Cancel)
				{
					Picker->Pick(220.f,1.f);
					Picker->SetLevel(9);
					MoveTo(EPhase::Restore);
				}
				else
				{
					Picker->Pick(Hue(Step),.87f);
					Picker->SetLevel(Expected(Studio,Step).Level);
					MoveTo(EPhase::Confirm);
				}
				return true;
			}
			case EPhase::Restore:
			case EPhase::Confirm:
			{
				if (Age<.38) { return true; }
				auto Picker = PC.GetLightPicker();
				if (!Picker) { return Fail(TEXT("selettore chiuso")); }
				const bool bCancel = Phase==EPhase::Restore;
				FString Draft;
				const FVoxLightSetting Blue{2,9,FVoxLightSetting::EncodeTint(FLinearColor(220.f,1.f,1.f).HSVToLinearRGB())};
				if (!Measure(Rig,bCancel ? Blue : Expected(Studio,Step),Draft)) { return Fail(TEXT("anteprima errata")); }
				Picker->Finish(!bCancel);
				if (PC.GetLightPicker()) { return Fail(TEXT("selettore ancora aperto")); }
				MoveTo(bCancel ? EPhase::RestoreCheck : EPhase::Wait);
				return true;
			}
			case EPhase::RestoreCheck:
			{
				if (Age<.72) { return true; }
				FString After;
				if (!Measure(Rig,{},After)) { return Fail(TEXT("annullamento errato")); }
				UE_LOG(LogVoxShow,Display,TEXT("luci-rete: anteprima annullata e studio estraneo invariato"));
				PC.SetControlRotation(View);
				Press(PC,EKeys::C);
				MoveTo(EPhase::Pick);
				return true;
			}
			default: return Fail(TEXT("fase ignota"));
			}
		}
	};

	FAutoConsoleCommand Command(TEXT("Vox.ProvaLuciRete"), TEXT("Prova dei pannelli su loopback (Tools/prova_luci_rete.ps1)."),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			const TCHAR* Line = FCommandLine::Get();
			FString Address;
			if (!FParse::Param(Line,TEXT("VoxProvaLuci")) || !FParse::Param(Line,TEXT("VoxLan")) ||
				!FParse::Param(Line,TEXT("nosteam")) || !FParse::Value(Line,TEXT("multihome="),Address) ||
				Address!=TEXT("127.0.0.1") || Args.Num()!=1 ||
				(Args[0]!=TEXT("host") && Args[0]!=TEXT("ospite") && Args[0]!=TEXT("rientro"))) { return; }
			const auto Probe = MakeShared<FProbe>(Args[0]);
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}),.025f);
		}));
}
#endif
