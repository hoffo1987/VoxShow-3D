// Tools/prova_oggetti.ps1. Il server dispone due oggetti reali al centro dell'ala per la prova.
// Da lì ogni comando parte dal giocatore locale, anche per la contesa e la ripresa dopo il lancio.
// Nessun RPC di prova. Il comando è disponibile solo in sviluppo e su loopback esplicito.
#include "VoxStudioProp.h"
#include "VoxGrabComponent.h"
#include "VoxHouse.h"
#include "Components/StaticMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Game/VoxPlayerController.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerState.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "VoxShow.h"

#if !UE_BUILD_SHIPPING
namespace VoxPropProbe
{
	const FVector GuestSpot(600, -460, 94);
	const FVector StartSpot(690, -460, 22);
	const FVector HostSpot = GuestSpot + FVector(135,85,0);

	void Report(const FString& Text)
	{
		UE_LOG(LogVoxShow, Display, TEXT("oggetti-prova: %s"), *Text);
	}

	void Pose(const TCHAR* Phase, const AVoxStudioProp& Item)
	{
		const FVector P = Item.Body->GetComponentLocation();
		const FQuat Q = Item.Body->GetComponentQuat();
		Report(FString::Printf(TEXT("posa %s %d %.3f %.3f %.3f %.7f %.7f %.7f %.7f"),
			Phase, Item.Slot, P.X, P.Y, P.Z, Q.X, Q.Y, Q.Z, Q.W));
	}

	void Stage(AVoxStudioProp& Item)
	{
		Item.Body->SetWorldLocationAndRotation(StartSpot, FRotator::ZeroRotator, false, nullptr, ETeleportType::ResetPhysics);
		Item.Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Item.Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
		Item.Body->WakeAllRigidBodies();
	}

	bool Aim(AVoxPlayerController& PC, AVoxStudioProp& Item)
	{
		const FVector Eye = PC.GetPawn()->GetPawnViewLocation();
		const FVector Ray = (Item.Body->Bounds.Origin - Eye).GetSafeNormal();
		PC.SetControlRotation(Ray.Rotation());
		FHitResult Hit;
		FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxProbeAim), false, PC.GetPawn());
		return PC.GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + 225. * Ray, ECC_PhysicsBody, Query)
			&& Hit.GetActor() == &Item;
	}

	bool Settled(const AVoxStudioProp& Item)
	{
		return Item.HolderId == INDEX_NONE && Item.bAtRest;
	}

	APlayerController* OtherPlayer(UWorld& World)
	{
		for (auto It = World.GetPlayerControllerIterator(); It; ++It)
		{
			APlayerController* PC = It->Get();
			if (PC && !PC->IsLocalController() && PC->PlayerState && PC->GetPawn()) { return PC; }
		}
		return nullptr;
	}

	// Gli occhiali, le cuffie e le bobine possono avere un foro proprio al centro.
	// Cerca un punto fisicamente puntabile sulla mesh, scartando gli ostacoli davanti.
	bool FindAim(const AVoxStudioProp& Item, const FVector& Eye, FRotator& AimRotation, const APawn* Player = nullptr)
	{
		const FBox Box = Item.Body->GetStaticMesh()->GetBoundingBox();
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(VoxProbeReach), false, Player);
		for (double Z : {0., .7, -.7})
		for (double X : {0., .55, -.55, .88, -.88})
		for (double Y : {0., .55, -.55, .88, -.88})
		{
			const FVector At = Item.GetActorTransform().TransformPosition(Box.GetCenter() + FVector(X,Y,Z)*Box.GetExtent());
			const FVector Ray = (At - Eye).GetSafeNormal();
			FHitResult Hit;
			if (Item.GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + 225.*Ray, ECC_PhysicsBody, Query)
				&& Hit.GetActor() == &Item)
			{
				AimRotation = Ray.Rotation();
				return true;
			}
		}
		return false;
	}

	// Prima di spostare qualunque oggetto cerchiamo, alla sua posizione naturale, un posto
	// per la capsula del giocatore con visuale libera da una quota di 162 cm dal pavimento.
	bool Reachable(const AVoxStudioProp& Item)
	{
		const FVector Center = Item.Body->Bounds.Origin;
		UWorld* World = Item.GetWorld();
		const FCollisionShape Capsule = FCollisionShape::MakeCapsule(34.f,88.f);
		for (double Radius : {95., 135., 65., 165., 195.})
		for (int32 I=0; I<24; ++I)
		{
			const FVector Start = Center + FRotator(0.,15.*I,0.).Vector()*Radius + FVector(0,0,30);
			FHitResult Floor;
			if (!World->LineTraceSingleByChannel(Floor, Start, Start-FVector(0,0,230), ECC_Pawn) ||
				!Floor.IsValidBlockingHit() || Floor.ImpactNormal.Z < .7 || Floor.ImpactPoint.Z > Center.Z) { continue; }
			if (World->OverlapBlockingTestByChannel(Floor.ImpactPoint+FVector(0,0,90), FQuat::Identity, ECC_Pawn, Capsule)) { continue; }
			FRotator Target;
			if (FindAim(Item, Floor.ImpactPoint+FVector(0,0,162), Target)) { return true; }
		}
		return false;
	}

	class FProbe
	{
	public:
		explicit FProbe(const FString& Role) : bHost(Role == TEXT("host")), bLate(Role == TEXT("rientro")) {}

		bool Tick()
		{
			const double Age = FPlatformTime::Seconds() - Since;
			if (Age > ((Step == 0 || Step == 12) ? 160. : 30.)) { return Fail(TEXT("tempo scaduto")); }
			if (!GEngine) { return true; }
			for (const FWorldContext& Context : GEngine->GetWorldContexts())
			{
				UWorld* World = Context.World();
				if (!World || Context.WorldType != EWorldType::Game || !World->HasBegunPlay() ||
					World->GetNetMode() != (bHost ? NM_ListenServer : NM_Client)) { continue; }
				auto* PC = Cast<AVoxPlayerController>(GEngine->GetFirstLocalPlayerController(World));
				if (!PC || !PC->GetPawn() || !PC->PlayerState || !PC->GetPawn()->GetPlayerState()) { return true; }
				// Durante il viaggio il mondo precedente può riportare NM_Client per un fotogramma.
				if (!bHost && PC->GetPawn()->GetLocalRole() != ROLE_AutonomousProxy) { return true; }
				auto* Grip = PC->GetPawn()->FindComponentByClass<UVoxGrabComponent>();
				if (!Grip) { return Fail(TEXT("componente di presa assente")); }
				if (PC->IsMenuOpen()) { PC->SetMenuOpen(false); }
				if (Step == 0)
				{
					APlayerController* Guest = OtherPlayer(*World);
					if (bHost && !Guest) { return true; }
					TActorIterator<AVoxHouse> House(World);
					if (!House || !House->HasActorBegunPlay() || !House->Item(29)) { return true; }
					if (!Inventory(*World)) { return Fail(TEXT("inventario incompleto o simulazione sul PC sbagliato")); }
					bAll = FParse::Param(FCommandLine::Get(), TEXT("VoxProvaTutti"));
					if (bHost)
					{
						if (FParse::Value(FCommandLine::Get(), TEXT("VoxFotoOggetti="), Folder))
						{
							const FString Local = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Foto/Oggetti"));
							const FString Pack = FPaths::Combine(FPaths::ProjectDir(), TEXT("../../../Foto/Oggetti"));
							if (FPaths::IsRelative(Folder) ||
								(!FPaths::IsSamePath(Folder, Local) && !FPaths::IsSamePath(Folder, Pack)))
							{
								return Fail(TEXT("percorso delle foto non valido"));
							}
						}
						if (!Guest->GetPawn()->TeleportTo(GuestSpot, FRotator::ZeroRotator) ||
							!PC->GetPawn()->TeleportTo(HostSpot, FRotator::ZeroRotator))
						{
							return Fail(TEXT("corsia non libera"));
						}
						GuestId = Guest->PlayerState->GetPlayerId();
						if (bAll)
						{
							for (const auto& Ref : InventoryBySlot)
							{
								if (!Reachable(*Ref.Get()))
								{
									Report(FString::Printf(TEXT("non raggiungibile %d %s"), Ref->Slot, *Ref->Label));
									++Blocked;
								}
							}
							Report(FString::Printf(TEXT("mira in sede %d su %d"), InventoryBySlot.Num()-Blocked, InventoryBySlot.Num()));
						}
						else { Stage(*Book.Get()); }
					}
					else { GuestId = PC->PlayerState->GetPlayerId(); }
					return Next(bAll ? 20 : (bLate ? 12 : 1));
				}
				if (bAll) { return Tour(*PC, *Grip, Age); }
				if (!Book.IsValid() || !Pillow.IsValid()) { return Fail(TEXT("oggetto scomparso")); }
				return Run(*PC, *Grip, Age);
			}
			return true;
		}

	private:
		bool Inventory(UWorld& World)
		{
			InventoryBySlot.SetNum(30);
			for (TActorIterator<AVoxStudioProp> It(&World); It; ++It)
			{
				AVoxStudioProp* Item = *It;
				if (!Item->Body || !Item->Body->GetStaticMesh() || Item->Body->IsSimulatingPhysics() != bHost ||
					Item->Body->GetCollisionResponseToChannel(ECC_PhysicsBody) != ECR_Block ||
					!InventoryBySlot.IsValidIndex(Item->Slot) || InventoryBySlot[Item->Slot].IsValid()) { return false; }
				InventoryBySlot[Item->Slot] = Item;
				const FVector Home = Item->Home.GetLocation();
				if (Home.X > 60. && Home.X < 940. && Home.Y < -660.)
				{
					const FName Model = Item->Body->GetStaticMesh()->GetFName();
					if (Model == TEXT("SM_Libro")) { Book = Item; }
					if (Model == TEXT("SM_Cuscino")) { Pillow = Item; }
				}
			}
			for (const auto& Ref : InventoryBySlot) { if (!Ref.IsValid()) { return false; } }
			if (!Book.IsValid() || !Pillow.IsValid()) { return false; }
			Report(FString::Printf(TEXT("inventario di %d oggetti distinti, libro %d e cuscino %d"), InventoryBySlot.Num(), Book->Slot, Pillow->Slot));
			return true;
		}

		static void PlaceOnFloor(AVoxStudioProp& Item, FVector Base)
		{
			Base.Z = 2. - Item.Body->GetStaticMesh()->GetBoundingBox().Min.Z * Item.GetActorScale3D().Z;
			Item.Body->SetWorldLocationAndRotation(Base, FRotator::ZeroRotator, false, nullptr, ETeleportType::ResetPhysics);
			Item.Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
			Item.Body->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
			Item.Body->PutRigidBodyToSleep();
		}

		// Controllo eseguito da entrambe le copie. Gli ID devono corrispondere a due
		// personaggi presenti e ogni componente di presa deve risolvere il proprio corpo.
		bool BothHolding(AVoxStudioProp& GuestItem) const
		{
			if (Book->HolderId == INDEX_NONE || Book->HolderId == GuestId || GuestItem.HolderId != GuestId ||
				Book->Body->Bounds.Origin.Z < 115. || GuestItem.Body->Bounds.Origin.Z < 115.) { return false; }
			bool bBookHeld = false, bGuestHeld = false;
			for (TActorIterator<APawn> It(GuestItem.GetWorld()); It; ++It)
			{
				const auto* State = It->GetPlayerState();
				const auto* Hand = It->FindComponentByClass<UVoxGrabComponent>();
				if (!State || !Hand) { continue; }
				if (State->GetPlayerId() == Book->HolderId && Hand->Held() == Book.Get()) { bBookHeld = true; }
				if (State->GetPlayerId() == GuestId && Hand->Held() == &GuestItem) { bGuestHeld = true; }
			}
			return bBookHeld && bGuestHeld;
		}

		// In modalità -Tutti il primo ospite prova una volta ogni oggetto, da un punto
		// ripetibile e libero. La fisica viene risvegliata da Take come per la presa dal mobile.
		bool Tour(AVoxPlayerController& PC, UVoxGrabComponent& Grip, double Age)
		{
			if (!InventoryBySlot[Current].IsValid() || !Book.IsValid()) { return Fail(TEXT("oggetto scomparso")); }
			auto& Item = *InventoryBySlot[Current].Get();
			if (Age > 10.) { return Fail(TEXT("tempo scaduto sul singolo oggetto")); }
			switch (Step)
			{
			case 20:
				if (bHost)
				{
					if (Current == 0)
					{
						// L'host guarda in direzione opposta, due metri dietro al lanciatore.
						const FVector Back = GuestSpot - FVector(200, 0, 0);
						const FRotator Reverse(0, 180, 0);
						if (Book.Get() == &Item || !PC.GetPawn()->TeleportTo(Back, Reverse))
						{
							return Fail(TEXT("postazione della presa simultanea non disponibile"));
						}
						PlaceOnFloor(*Book.Get(), Back - FVector(90, 0, 0));
						return Next(26);
					}
					PlaceOnFloor(Item, StartSpot);
					return Next(22);
				}
				if (Current == 1 && (!Settled(*Book.Get()) || !Book->Home.GetLocation().Equals(Book->GetActorLocation(), 1.)))
				{
					return true;
				}
				if (Settled(Item) && FVector::Dist2D(Item.GetActorLocation(), StartSpot) < 4. &&
					FVector::Dist2D(PC.GetPawn()->GetActorLocation(), GuestSpot) < 10.) { return Next(21); }
				return true;
			case 26: // L'host attende che il corpo del libro sia puntabile prima di iniziare il giro.
				if (!Aim(PC, *Book.Get())) { return true; }
				Grip.Take(Book.Get());
				if (Grip.Held() != Book.Get()) { return Fail(TEXT("presa del secondo oggetto")); }
				PC.SetControlRotation(FRotator(0, 180, 0));
				PlaceOnFloor(Item, StartSpot);
				return Next(22);
			case 21:
			{
				const FVector Eye = PC.GetPawn()->GetPawnViewLocation();
				FRotator View;
				if (!FindAim(Item, Eye, View, PC.GetPawn()))
				{
					if (Age < 2.) { return true; }
					const FVector Center = Item.Body->Bounds.Origin;
					FHitResult Hit;
					PC.GetWorld()->LineTraceSingleByChannel(Hit, Eye, Eye + 225.*(Center-Eye).GetSafeNormal(),
						ECC_PhysicsBody, FCollisionQueryParams(SCENE_QUERY_STAT(VoxProbeBlocker), false, PC.GetPawn()));
					Report(FString::Printf(TEXT("mira %s, occhio %s, centro %s, distanza %.1f cm, primo ostacolo %s/%s a %.1f cm"),
						*Item.Body->GetStaticMesh()->GetName(), *Eye.ToString(), *Center.ToString(), FVector::Distance(Center,Eye),
						*GetNameSafe(Hit.GetActor()), *GetNameSafe(Hit.GetComponent()), Hit.Distance));
					return Fail(TEXT("mira in corsia"));
				}
				PC.SetControlRotation(View);
				if (Age < .12) { return true; }
				PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Pressed, 1.f));
				PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::F, IE_Released, 0.f));
				return Next(22);
			}
			case 22:
				if (Item.HolderId != GuestId) { return true; }
				if (!bHost)
				{
					if (Grip.Held() != &Item) { return Fail(TEXT("presa diversa sulla copia dell'ospite")); }
					PC.SetControlRotation(FRotator::ZeroRotator);
				}
				if (Item.Body->Bounds.Origin.Z < 115.) { return true; }
				if (Current == 0)
				{
					if (!BothHolding(Item)) { return true; }
					Report(FString::Printf(TEXT("prese simultanee, host %d oggetto %d, ospite %d oggetto %d"),
						Book->HolderId, Book->Slot, GuestId, Item.Slot));
				}
				if (!bHost) { Grip.BeginCharge(); }
				return Next(23);
			case 23:
				if (Item.GripCharge < (bHost ? .15f : .38f)) { return true; }
				if (!bHost) { Grip.Launch(); }
				return Next(24);
			case 24:
				if (Item.ThrowSerial != 1 || Item.HolderId != INDEX_NONE || Item.bAtRest ||
					Item.GetActorLocation().X < StartSpot.X + 80. || Item.Body->Bounds.Origin.Z < 55.) { return true; }
				if (bHost && Item.Body->GetPhysicsLinearVelocity().X < 200.) { return Fail(TEXT("impulso insufficiente")); }
				Report(FString::Printf(TEXT("volo %d %s, quota %.1f cm"), Item.Slot, *Item.Body->GetStaticMesh()->GetName(), Item.Body->Bounds.Origin.Z));
				if (!bHost) { PC.SetControlRotation(FRotator(0,90,0)); }
				return Next(25);
			case 25:
				if (bHost)
				{
					// L'ospite guarda a destra solo quando ha visto il volo. A quel punto si può
					// riordinare questo oggetto senza cancellare il movimento per chi lo osserva.
					auto* Guest = OtherPlayer(*PC.GetWorld());
					if (!Guest || FMath::Abs(Guest->GetControlRotation().Yaw-90.) > 5.) { return true; }
					if (Current == 0)
					{
						if (Grip.Held() != Book.Get()) { return Fail(TEXT("il lancio dell'ospite ha sganciato il libro dell'host")); }
						Grip.Drop();
						if (Grip.Held() || Book->HolderId != INDEX_NONE) { return Fail(TEXT("rilascio del libro dell'host")); }
						Book->PutBack();
					}
					Item.PutBack();
				}
				if (++Current < InventoryBySlot.Num()) { return Next(20); }
				if (Blocked > 0) { return Fail(TEXT("controllare i punti di presa in sede")); }
				Report(TEXT("FATTO"));
				return false;
			default:
				return Fail(TEXT("fase inattesa"));
			}
		}

		void Photograph(AVoxPlayerController& PC, const TCHAR* Name, bool bReady)
		{
			if (Folder.IsEmpty()) { return; }
			const FVector Target = GuestSpot + FVector(38, 4, 19);
			PC.SetControlRotation((Target-PC.GetPawn()->GetPawnViewLocation()).Rotation());
			if (bReady && LastPhoto != Name && !FScreenshotRequest::IsScreenshotRequested())
			{
				LastPhoto = Name;
				FScreenshotRequest::RequestScreenshot(FPaths::Combine(Folder, LastPhoto + TEXT(".png")), false, false);
				Report(FString::Printf(TEXT("foto %s"), Name));
			}
		}

		bool Run(AVoxPlayerController& PC, UVoxGrabComponent& Grip, double Age)
		{
			auto& B = *Book.Get();
			auto& P = *Pillow.Get();
			const int32 LocalId = PC.PlayerState->GetPlayerId();
			switch (Step)
			{
			case 1: // La mira del client deve già essere arrivata all'host prima della presa.
				if (!bHost && Settled(B) && FVector::Dist2D(B.GetActorLocation(), StartSpot) < 20. &&
					FVector::Dist2D(PC.GetPawn()->GetActorLocation(), GuestSpot) < 10. && Aim(PC, B))
				{
					return Next(2);
				}
				if (bHost && B.HolderId == GuestId) { return Next(3); }
				return true;
			case 2:
				if (Age < .4 || !Aim(PC, B)) { return true; }
				Grip.Take(&B);
				return Next(3);
			case 3: // Alzare il libro, puntarlo anche dall'altro lato e provare a sottrarlo.
				if (B.HolderId != GuestId) { return true; }
				if (!bHost)
				{
					if (Grip.Held() != &B) { return true; }
					PC.SetControlRotation(FRotator::ZeroRotator);
				}
				if (B.GetActorLocation().Z < 115. || Age < .8) { return true; }
				if (bHost)
				{
					if (!Aim(PC, B)) { return true; }
					Grip.Take(&B);
				}
				Before = B.GetActorTransform();
				return Next(4);
			case 4:
				if (B.HolderId != GuestId || (bHost && Grip.Held())) { return Fail(TEXT("seconda presa accettata")); }
				if (bHost) { Photograph(PC, TEXT("presa"), Age >= .4); }
				// La prima lettura del framebuffer può bloccare il processo dell'host.
				// L'ospite tiene fermo il libro finché la posa è visibile anche a lui.
				if (Age < (bHost ? .6 : 2.6)) { return true; }
				if (bHost) { Report(TEXT("presa contesa rifiutata, il libro resta all'ospite")); }
				else { Grip.Adjust(1, 1.f); }
				return Next(5);
			case 5:
			{
				if (!bHost && Wheel < 4 && Age >= Wheel * .12) { Grip.Adjust(1, 1.f); ++Wheel; }
				if (!bHost && Age < .8) { return true; }
				const double Cm = FVector::Distance(B.GetActorLocation(), Before.GetLocation());
				const double Degrees = FMath::RadiansToDegrees(B.GetActorQuat().AngularDistance(Before.GetRotation()));
				if (Cm < 18. || Degrees < 25.) { return true; }
				Report(FString::Printf(TEXT("rotazione %.1f gradi, spostamento %.1f cm"), Degrees, Cm));
				if (!bHost)
				{
					Grip.Adjust(0, 0.f);
					return Next(16);
				}
				return Next(6);
			}
			case 16: // Riporta il libro alla distanza della mano prima di prendere la rincorsa.
				if (Wheel > 0) { Grip.Adjust(-1, 0.f); --Wheel; return true; }
				if (Age < .7 || FVector::Distance(B.GetActorLocation(), Before.GetLocation()) > 12.) { return true; }
				Grip.BeginCharge();
				return Next(6);
			case 6:
				if (bHost) { Photograph(PC, TEXT("carica"), B.GripCharge > .46f); }
				if (B.HolderId != GuestId) { return Fail(TEXT("libro perso prima della carica")); }
				if (B.GripCharge < .8f) { return true; }
				if (!bHost) { Grip.Launch(); }
				return Next(7);
			case 7:
				if (!Flight(B, TEXT("libro"))) { return true; }
				Pose(TEXT("lancio"), B);
				return Next(8);
			case 8:
				if (bHost && Age > 1.)
				{
					FVector At = B.GetActorLocation() - FVector(88, 0, 0);
					At.Z = GuestSpot.Z;
					if (!PC.GetPawn()->TeleportTo(At, FRotator::ZeroRotator) || !Aim(PC, B))
					{
						return Fail(TEXT("libro non raggiungibile dopo il lancio"));
					}
					Grip.Take(&B);
					return Next(9);
				}
				if (!bHost && B.HolderId != INDEX_NONE && B.HolderId != GuestId) { return Next(9); }
				return true;
			case 9:
				if (bHost && Grip.Held() == &B) { PC.SetControlRotation(FRotator::ZeroRotator); }
				if (Age < .8 || B.GetActorLocation().Z < 105. || B.HolderId == INDEX_NONE || B.HolderId == GuestId) { return true; }
				Report(TEXT("ripresa del libro da parte dell'host"));
				return Next(10);
			case 10:
				if (bHost && Age > .6 && Grip.Held() == &B) { Grip.Drop(); }
				if (!Settled(B) || B.GetActorLocation().Z > 25.) { return true; }
				Pose(TEXT("rilascio"), B);
				if (bHost)
				{
					Stage(P);
					if (!Folder.IsEmpty() && !PC.GetPawn()->TeleportTo(HostSpot, FRotator::ZeroRotator))
					{
						return Fail(TEXT("postazione foto non libera"));
					}
				}
				return Next(11);
			case 11:
				if (bHost)
				{
					if (P.HolderId == GuestId && P.GetActorLocation().Z > 105. && !bRaised)
					{
						bRaised = true;
						Since = FPlatformTime::Seconds();
						return true;
					}
					Photograph(PC, TEXT("cuscino"), bRaised && Age > .4 && P.HolderId == GuestId);
					if (OtherPlayer(*PC.GetWorld()) || !Settled(P) || P.GetActorLocation().Z > 50.) { return true; }
					if (!bRaised) { return Fail(TEXT("cuscino mai alzato dall'ospite")); }
					Pose(TEXT("caduta"), P);
					Report(TEXT("caduta dopo lo scollegamento, cuscino libero"));
					Report(TEXT("pronto per il rientro"));
					return Next(12);
				}
				if (P.HolderId == GuestId && Grip.Held() == &P)
				{
					PC.SetControlRotation(FRotator::ZeroRotator);
					if (P.GetActorLocation().Z > 105.)
					{
						if (!bRaised) { bRaised = true; Since = FPlatformTime::Seconds(); }
						else if (Age > .8)
						{
							Report(TEXT("esco con il cuscino"));
							GEngine->Exec(PC.GetWorld(), TEXT("Vox.Lascia"));
							return false;
						}
					}
					return true;
				}
				if (!bRequested && Settled(P) && FVector::Dist2D(P.GetActorLocation(), StartSpot) < 40. && Aim(PC, P))
				{
					if (Aimed < 0.) { Aimed = Age; }
					if (Age - Aimed > .4) { Grip.Take(&P); bRequested = true; }
				}
				return true;
			case 12:
				if (bLate)
				{
					if (Age < .6 || !Settled(B) || !Settled(P) || B.ThrowSerial != 1 ||
						FMath::Abs(P.GetActorLocation().Y - GuestSpot.Y) > 100.) { return true; }
					Pose(TEXT("rilascio"), B);
					Pose(TEXT("caduta"), P);
					// Segnale di arrivo tramite una rotazione normale del personaggio.
					PC.SetControlRotation(FRotator(0, 90, 0));
					return Next(13);
				}
				if (auto* Other = OtherPlayer(*PC.GetWorld()))
				{
					if (FMath::Abs(Other->GetControlRotation().Yaw - 90.) > 5.) { return true; }
					FVector At = P.GetActorLocation() - FVector(88, 0, 0);
					At.Z = GuestSpot.Z;
					if (!PC.GetPawn()->TeleportTo(At, FRotator::ZeroRotator) || !Aim(PC, P))
					{
						return Fail(TEXT("cuscino non raggiungibile dopo la caduta"));
					}
					Grip.Take(&P);
					return Next(13);
				}
				return true;
			case 13:
				if (P.HolderId == INDEX_NONE || (bHost && P.HolderId != LocalId) || (bLate && P.HolderId == LocalId)) { return true; }
				if (bHost)
				{
					PC.SetControlRotation(FRotator::ZeroRotator);
					if (Age < .8) { return true; }
					Grip.BeginCharge();
				}
				return Next(14);
			case 14:
				if (P.GripCharge < .55f) { return true; }
				if (bHost && P.GripCharge < .9f) { return true; }
				if (bHost) { Grip.Launch(); }
				return Next(15);
			case 15:
				if (!Flight(P, TEXT("cuscino"))) { return true; }
				Pose(TEXT("cuscino"), P);
				Report(TEXT("FATTO"));
				return false;
			default:
				return Fail(TEXT("passo sconosciuto"));
			}
		}

		bool Flight(const AVoxStudioProp& Item, const TCHAR* Label)
		{
			if (Item.ThrowSerial != 1 || Item.HolderId != INDEX_NONE) { return false; }
			const FVector Pos = Item.GetActorLocation();
			if (!Item.bAtRest && Pos.Z > 60. && Pos.X > StartSpot.X + 55.) { ++Flying; }
			if (bHost) { Speed = FMath::Max(Speed, Item.Body->GetPhysicsLinearVelocity().Size()); }
			if (!Settled(Item) || Pos.X < StartSpot.X + 150. || Flying < 2 || (bHost && Speed < 500.)) { return false; }
			Report(FString::Printf(TEXT("lancio del %s, %d campioni in volo, arrivo X %.1f cm%s"), Label, Flying, Pos.X,
				bHost ? *FString::Printf(TEXT(", velocità %.0f cm/s"), Speed) : TEXT("")));
			Flying = 0;
			Speed = 0.;
			return true;
		}

		bool Next(int32 NewStep)
		{
			Step = NewStep;
			Since = FPlatformTime::Seconds();
			Report(FString::Printf(TEXT("passo %d"), Step));
			return true;
		}

		bool Fail(const TCHAR* Error)
		{
			Report(FString::Printf(TEXT("FALLITO al passo %d, %s%s"), Step, Error,
				bAll ? *FString::Printf(TEXT(" (indice %d)"), Current) : TEXT("")));
			return false;
		}

		const bool bHost;
		const bool bLate;
		int32 Step = 0;
		double Since = FPlatformTime::Seconds();
		int32 GuestId = INDEX_NONE;
		TWeakObjectPtr<AVoxStudioProp> Book, Pillow;
		FTransform Before;
		int32 Wheel = 1;
		int32 Flying = 0;
		double Speed = 0.;
		double Aimed = -1.;
		bool bRaised = false;
		bool bRequested = false;
		FString Folder, LastPhoto;
		bool bAll = false;
		int32 Current = 0;
		int32 Blocked = 0;
		TArray<TWeakObjectPtr<AVoxStudioProp>> InventoryBySlot;
	};

	FAutoConsoleCommand Command(TEXT("Vox.ProvaOggetti"), TEXT("Prova della fisica su loopback (Tools/prova_oggetti.ps1)."),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			const TCHAR* Line = FCommandLine::Get();
			FString Address;
			if (!FParse::Param(Line, TEXT("VoxProvaOggetti")) || !FParse::Param(Line, TEXT("VoxLan")) ||
				!FParse::Param(Line, TEXT("nosteam")) || !FParse::Value(Line, TEXT("multihome="), Address) ||
				Address != TEXT("127.0.0.1") || Args.Num() != 1 ||
				(Args[0] != TEXT("host") && Args[0] != TEXT("ospite") && Args[0] != TEXT("rientro"))) { return; }
			const auto Probe = MakeShared<FProbe>(Args[0]);
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Probe](float)
			{
				return Probe->Tick();
			}), .025f);
		}));
}
#endif
