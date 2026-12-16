#include "Net/VoxFileLink.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformTime.h"
#include "Net/UnrealNetwork.h"
#include "Net/VoxHostClock.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxTakeMail.h"

AVoxFileLink::AVoxFileLink()
{
	bReplicates = true;
	bOnlyRelevantToOwner = true;
	bAlwaysRelevant = false;
	// Manda solo la serata, una volta; il resto sono RPC.
	SetNetUpdateFrequency(1.f);
	PrimaryActorTick.bCanEverTick = false;
}

void AVoxFileLink::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME_CONDITION(AVoxFileLink, Evening, COND_InitialOnly);
}

void AVoxFileLink::OnRep_Evening()
{
	if (HasActorBegunPlay())
	{
		Register();
	}
}

APlayerController* AVoxFileLink::GetLocalOwner() const
{
	APlayerController* Controller = Cast<APlayerController>(GetOwner());
	return Controller && Controller->IsLocalController() ? Controller : nullptr;
}

void AVoxFileLink::Register()
{
	// Senza la serata la via non serve: una take non saprebbe a chi va.
	if (bRegistered || !GetLocalOwner() || Evening.IsEmpty())
	{
		return;
	}
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		bRegistered = true;
		Mail->LinkUp(this);
	}
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		bRegistered = true;
		Scenes->LinkUp(this);
	}
	if (UVoxHostClock* Clock = UVoxHostClock::Get(this))
	{
		bRegistered = true;
		Clock->LinkUp(this);
	}
}

void AVoxFileLink::BeginPlay()
{
	Super::BeginPlay();
	Register();
}

void AVoxFileLink::OnRep_Owner()
{
	Super::OnRep_Owner();
	if (HasActorBegunPlay())
	{
		Register();
	}
}

void AVoxFileLink::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (bRegistered)
	{
		if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
		{
			Mail->LinkDown(this);
		}
		if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
		{
			Scenes->LinkDown(this);
		}
		if (UVoxHostClock* Clock = UVoxHostClock::Get(this))
		{
			Clock->LinkDown(this);
		}
		bRegistered = false;
	}
	Super::EndPlay(EndPlayReason);
}

void AVoxFileLink::ServerTakePiece_Implementation(const FString& Upload, const FString& Clip, int64 Size, int32 Seq, int64 Offset, const TArray<uint8>& Data)
{
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		Mail->HostPiece(this, Upload, Clip, Size, Seq, Offset, Data);
	}
}

void AVoxFileLink::ClientTakeReply_Implementation(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply)
{
	if (UVoxTakeMail* Mail = UVoxTakeMail::Get(this))
	{
		Mail->ClientReply(Upload, Seq, Reply);
	}
}

void AVoxFileLink::ServerSceneAsk_Implementation(const FString& Print)
{
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->HostAsk(this, Print);
	}
}

void AVoxFileLink::ClientSceneManifest_Implementation(const FVoxSceneManifest& Manifest)
{
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->GuestManifest(Manifest);
	}
}

void AVoxFileLink::ServerSceneWant_Implementation(const FString& Print, const TArray<FString>& Names)
{
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->HostWant(this, Print, Names);
	}
}

void AVoxFileLink::ClientScenePiece_Implementation(const FString& Upload, const FString& Name, int64 Size, int32 Seq, int64 Offset,
	const TArray<uint8>& Data)
{
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->GuestPiece(this, Upload, Name, Size, Seq, Offset, Data);
	}
}

void AVoxFileLink::ServerSceneReply_Implementation(const FString& Upload, int32 Seq, const FVoxPieceReply& Reply)
{
	if (UVoxSceneMail* Scenes = UVoxSceneMail::Get(this))
	{
		Scenes->HostReply(this, Upload, Seq, Reply);
	}
}

void AVoxFileLink::ServerClockPing_Implementation(double Sent)
{
	// L'orologio si legge il più tardi possibile: subito prima di rispondere.
	ClientClockPong(Sent, FPlatformTime::Seconds());
}

void AVoxFileLink::ClientClockPong_Implementation(double Sent, double Host)
{
	if (UVoxHostClock* Clock = UVoxHostClock::Get(this))
	{
		Clock->OnPong(Sent, Host);
	}
}
