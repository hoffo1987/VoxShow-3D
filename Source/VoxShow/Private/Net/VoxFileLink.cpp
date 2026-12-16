#include "Net/VoxFileLink.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Net/UnrealNetwork.h"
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
