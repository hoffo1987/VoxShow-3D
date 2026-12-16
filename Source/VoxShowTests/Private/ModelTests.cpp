#include "Animation/AnimSequence.h"
#include "Audio.h"
#include "Character/VoxMouth.h"
#include "Character/VoxPuppet.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/Material.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshAttributes.h"
#include "World/VoxDoor.h"

// I modelli di Astra in Unreal (compito 007): la porta, anta e telaio, montata come nel gioco. Davanti, scala e
// origine arrivano giusti se il telaio riempie il vano della pianta, la maniglia sta a destra guardando dal corridoio
// e l'anta gira fino a 90 gradi sul suo cardine senza toccare il telaio.

namespace
{
	/** I vertici del modello dove il componente li mette (la porta sta nell'origine: è lo spazio della porta). */
	TArray<FVector> ModelVertices(const UStaticMeshComponent* Component)
	{
		TArray<FVector> Out;
		UStaticMesh* Mesh = Component->GetStaticMesh();
		const FMeshDescription* Description = Mesh ? Mesh->GetMeshDescription(0) : nullptr;
		if (!Description)
		{
			return Out;
		}
		const FTransform ToDoor = Component->GetComponentTransform();
		FStaticMeshConstAttributes Attributes(*Description);
		for (const FVector3f& Position : Attributes.GetVertexPositions().GetRawArray())
		{
			Out.Add(ToDoor.TransformPosition(FVector(Position)));
		}
		return Out;
	}

	bool ReadDoorPlan(double& Width, double& Height, double& Wall)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("Data/pianta.json"))))
		{
			return false;
		}
		TSharedPtr<FJsonObject> Plan;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Plan) || !Plan.IsValid())
		{
			return false;
		}
		const TSharedPtr<FJsonObject>* Door = nullptr;
		const TSharedPtr<FJsonObject>* WallObject = nullptr;
		return Plan->TryGetObjectField(TEXT("door"), Door) && Plan->TryGetObjectField(TEXT("wall"), WallObject)
			&& (*Door)->TryGetNumberField(TEXT("width"), Width) && (*Door)->TryGetNumberField(TEXT("height"), Height)
			&& (*WallObject)->TryGetNumberField(TEXT("thickness"), Wall);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxDoorModelTest, "VoxShow.Modelli.Porta",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxDoorModelTest::RunTest(const FString& Parameters)
{
	UStaticMesh* LeafModel = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/VoxShow/Modelli/Stanze/SM_Porta.SM_Porta"));
	UStaticMesh* FrameModel = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/VoxShow/Modelli/Stanze/SM_Telaio.SM_Telaio"));
	if (!LeafModel || !FrameModel)
	{
		AddWarning(TEXT("SM_Porta e SM_Telaio non sono in Unreal: lancia Tools\\modelli.ps1 (serve Blender). Prova saltata."));
		return true;
	}
	double Width = 0.0, Height = 0.0, Wall = 0.0;
	if (!TestTrue(TEXT("Data/pianta.json dice vano e muro"), ReadDoorPlan(Width, Height, Wall)))
	{
		return false;
	}

	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaPortaModello"));
	FWorldContext& Context = GEngine->CreateNewWorldContext(EWorldType::Game);
	Context.SetCurrentWorld(World);
	ON_SCOPE_EXIT
	{
		GEngine->DestroyWorldContext(World);
		World->DestroyWorld(false);
	};
	// La porta nell'origine, come la mette la mappa: X verso la stanza, Y a destra guardando dal corridoio.
	AVoxDoor* Door = World->SpawnActor<AVoxDoor>(FVector::ZeroVector, FRotator::ZeroRotator);
	if (!TestNotNull(TEXT("la porta"), Door))
	{
		return false;
	}
	Door->OpeningWidth = Width;
	Door->OpeningHeight = Height;
	Door->WallThickness = Wall;
	Door->LeafModel = LeafModel;
	Door->FrameModel = FrameModel;
	// Le porte partono aperte: qui si misura l'anta chiusa, poi la si apre a mano un grado alla volta.
	Door->SetState(EVoxDoorState::Closed);
	Door->Layout();
	UStaticMeshComponent* Leaf = Door->GetLeaf();
	UStaticMeshComponent* FrameMesh = Door->GetFrameMesh();

	// 1. Il telaio riempie il vano: largo e alto quanto la pianta, profondo quanto il muro, centrato a terra.
	const FBox Frame = FrameMesh->Bounds.GetBox();
	const double Tolerance = 0.5;
	TestTrue(FString::Printf(TEXT("telaio da %.1f a %.1f cm in larghezza, il vano è %.0f"), Frame.Min.Y, Frame.Max.Y, Width),
		FMath::Abs(Frame.Min.Y + Width / 2) <= Tolerance && FMath::Abs(Frame.Max.Y - Width / 2) <= Tolerance);
	TestTrue(FString::Printf(TEXT("telaio da %.1f a %.1f cm in altezza, il vano è %.0f"), Frame.Min.Z, Frame.Max.Z, Height),
		FMath::Abs(Frame.Min.Z) <= Tolerance && FMath::Abs(Frame.Max.Z - Height) <= Tolerance);
	TestTrue(FString::Printf(TEXT("telaio profondo da %.1f a %.1f cm, il muro è %.0f"), Frame.Min.X, Frame.Max.X, Wall),
		Frame.Min.X >= -Wall / 2 - Tolerance && Frame.Max.X <= Wall / 2 + Tolerance);

	// 2. La maniglia: le parti che sporgono dalle due facce dell'anta (oltre le piastre) stanno a destra guardando dal
	// corridoio (Y > 0). L'anta, senza le sporgenze, è spessa 4 cm in mezzo al muro.
	const TArray<FVector> LeafPoints = ModelVertices(Leaf);
	if (!TestTrue(TEXT("i vertici dell'anta si leggono"), LeafPoints.Num() > 0))
	{
		return false;
	}
	FBox Slab(ForceInit);
	double CorridorY = 0.0, RoomY = 0.0;
	int32 CorridorCount = 0, RoomCount = 0;
	for (const FVector& Point : LeafPoints)
	{
		if (Point.X < -3.0)
		{
			CorridorY += Point.Y;
			++CorridorCount;
		}
		else if (Point.X > 3.0)
		{
			RoomY += Point.Y;
			++RoomCount;
		}
		else if (FMath::Abs(Point.X) <= 2.05)
		{
			Slab += Point;
		}
	}
	TestTrue(FString::Printf(TEXT("l'anta è spessa 4 cm in mezzo al muro (da %.1f a %.1f)"), Slab.Min.X, Slab.Max.X),
		FMath::Abs(Slab.Min.X + 2.0) <= 0.05 && FMath::Abs(Slab.Max.X - 2.0) <= 0.05);
	TestTrue(TEXT("l'anta sta nel vano"), Slab.Min.Y >= -Width / 2 && Slab.Max.Y <= Width / 2 && Slab.Min.Z > 0.0 && Slab.Max.Z < Height);
	if (TestTrue(TEXT("la maniglia sporge da tutte e due le parti"), CorridorCount > 0 && RoomCount > 0))
	{
		CorridorY /= CorridorCount;
		RoomY /= RoomCount;
		TestTrue(FString::Printf(TEXT("dal corridoio la maniglia è a destra (%.0f cm dal centro)"), CorridorY), CorridorY > Width / 4);
		TestTrue(FString::Printf(TEXT("dalla stanza è dalla stessa parte (%.0f cm dal centro)"), RoomY), RoomY > Width / 4);
	}

	// 3. L'anta gira sul cardine fino a 90 gradi verso la stanza senza toccare il telaio, che resta fermo.
	USceneComponent* Hinge = Door->GetHinge();
	const FTransform FrameBefore = FrameMesh->GetComponentTransform();
	auto Touches = [&](const FVector& Shift)
	{
		FCollisionQueryParams Query(TEXT("VoxProvaPorta"), false);
		return FrameMesh->ComponentOverlapComponent(Leaf, Leaf->GetComponentLocation() + Shift, Leaf->GetComponentQuat(), Query);
	};
	// Il controllo funziona: spostata di 1 cm verso la battuta, l'anta chiusa tocca il telaio.
	if (!TestTrue(TEXT("la prova sente il contatto (anta spostata di 1 cm verso la battuta)"), Touches(FVector(0.0, 1.0, 0.0))))
	{
		return false;
	}
	FString Hits;
	for (int32 Degrees = 0; Degrees <= 90; ++Degrees)
	{
		Hinge->SetRelativeRotation(FRotator(0.f, -Degrees, 0.f));
		if (Touches(FVector::ZeroVector))
		{
			Hits += FString::Printf(TEXT(" %d°"), Degrees);
		}
	}
	TestTrue(FString::Printf(TEXT("da 0 a 90 gradi l'anta non tocca il telaio (tocca a:%s)"), *Hits), Hits.IsEmpty());
	const FBox Open = Leaf->Bounds.GetBox();
	TestTrue(FString::Printf(TEXT("aperta, l'anta sta dalla parte della stanza (X da %.1f a %.1f)"), Open.Min.X, Open.Max.X),
		Open.Min.X >= -Tolerance && Open.Max.X > Width - 20.0);
	TestTrue(TEXT("il telaio non si è mosso"), FrameMesh->GetComponentTransform().Equals(FrameBefore));
	return true;
}

// La bocca segue il volume (compito 007): chiusa nel silenzio, aperta in fretta quando si parla forte, a metà quando
// si parla piano, chiusa poco dopo la fine. Poi con la voce finta di Tools/modelli.py e sulla forma vera di SK_Persona.

namespace
{
	TArray<float> MouthTestTone(int32 Rate, float Seconds, float Amplitude)
	{
		TArray<float> Out;
		Out.SetNumZeroed(FMath::RoundToInt(Rate * Seconds));
		for (int32 i = 0; i < Out.Num(); ++i)
		{
			Out[i] = Amplitude * FMath::Sin(2.f * PI * 200.f * i / Rate);
		}
		return Out;
	}

	bool ReadMouthTestWave(const FString& Path, TArray<float>& Samples, int32& Rate)
	{
		TArray<uint8> Bytes;
		FWaveModInfo Info;
		if (!FFileHelper::LoadFileToArray(Bytes, *Path) || !Info.ReadWaveInfo(Bytes.GetData(), Bytes.Num())
			|| *Info.pBitsPerSample != 16 || *Info.pChannels != 1)
		{
			return false;
		}
		Rate = *Info.pSamplesPerSec;
		const int16* Data = reinterpret_cast<const int16*>(Info.SampleDataStart);
		const int32 Count = Info.SampleDataSize / 2;
		Samples.SetNumUninitialized(Count);
		for (int32 i = 0; i < Count; ++i)
		{
			Samples[i] = Data[i] / 32768.f;
		}
		return Count > 0;
	}

	/** Un mondo da solo per i personaggi, che si chiude alla fine della prova. */
	struct FPuppetWorld
	{
		UWorld* World = nullptr;
		explicit FPuppetWorld(const TCHAR* Name)
		{
			World = UWorld::CreateWorld(EWorldType::Game, false, Name);
			GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
		}
		~FPuppetWorld()
		{
			GEngine->DestroyWorldContext(World);
			World->DestroyWorld(false);
		}
	};

	USkeletalMesh* LoadPersona()
	{
		return LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/VoxShow/Modelli/Personaggi/SK_Persona.SK_Persona"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxMouthTest, "VoxShow.Modelli.Bocca",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxMouthTest::RunTest(const FString& Parameters)
{
	// 1. Un suono fatto qui: silenzio, forte (−9 dB), silenzio, piano (−40 dB), silenzio. Pezzi di 10 ms.
	constexpr int32 Rate = 48000;
	constexpr float Frame = 0.01f;
	TArray<float> Samples;
	Samples.Append(MouthTestTone(Rate, 0.3f, 0.f));
	Samples.Append(MouthTestTone(Rate, 0.4f, 0.5f));
	Samples.Append(MouthTestTone(Rate, 0.4f, 0.f));
	Samples.Append(MouthTestTone(Rate, 0.4f, 0.014f));
	Samples.Append(MouthTestTone(Rate, 0.3f, 0.f));
	const TArray<float> Levels = FVoxMouthFollower::Envelope(Samples, Rate, Frame);
	FVoxMouthFollower Follower;
	TArray<float> Opening;
	for (float Level : Levels)
	{
		Opening.Add(Follower.Update(Level, Frame));
	}
	auto At = [&Opening](float Seconds) { return Opening[FMath::Clamp(FMath::RoundToInt(Seconds / 0.01f) - 1, 0, Opening.Num() - 1)]; };
	TestTrue(FString::Printf(TEXT("nel silenzio la bocca è chiusa (%.3f)"), At(0.3f)), At(0.3f) < 0.01f);
	TestTrue(FString::Printf(TEXT("60 ms dopo che si parla forte è quasi aperta (%.2f)"), At(0.36f)), At(0.36f) > 0.8f);
	TestTrue(FString::Printf(TEXT("parlando forte è aperta del tutto (%.3f)"), At(0.7f)), At(0.7f) > 0.99f);
	TestTrue(FString::Printf(TEXT("300 ms dopo la fine è chiusa (%.3f)"), At(1.0f)), At(1.0f) < 0.05f);
	TestTrue(FString::Printf(TEXT("parlando piano è aperta poco (%.2f)"), At(1.5f)), At(1.5f) > 0.05f && At(1.5f) < 0.4f);
	TestTrue(FString::Printf(TEXT("alla fine è chiusa (%.3f)"), Opening.Last()), Opening.Last() < 0.05f);

	// 2. La voce finta che Tools/modelli.py fa per il livello di prova: parla e fa pause.
	const FString Wave = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Modelli/prova-voce.wav"));
	TArray<float> Voice;
	int32 VoiceRate = 0;
	if (ReadMouthTestWave(Wave, Voice, VoiceRate))
	{
		FVoxMouthFollower Talker;
		int32 Open = 0, Shut = 0;
		float Widest = 0.f;
		const TArray<float> VoiceLevels = FVoxMouthFollower::Envelope(Voice, VoiceRate, 1.f / 60.f);
		for (float Level : VoiceLevels)
		{
			const float Now = Talker.Update(Level, 1.f / 60.f);
			Widest = FMath::Max(Widest, Now);
			Open += Now > 0.3f;
			Shut += Now < 0.05f;
		}
		const float OpenShare = float(Open) / VoiceLevels.Num();
		const float ShutShare = float(Shut) / VoiceLevels.Num();
		TestTrue(FString::Printf(TEXT("con la voce di prova la bocca si apre (fino a %.2f)"), Widest), Widest > 0.8f);
		TestTrue(FString::Printf(TEXT("e si apre e chiude: aperta il %.0f%% del tempo, chiusa il %.0f%%"), OpenShare * 100.f, ShutShare * 100.f),
			OpenShare > 0.2f && OpenShare < 0.9f && ShutShare > 0.1f);
	}
	else
	{
		AddWarning(FString::Printf(TEXT("%s non c'è (la fa Tools/modelli.ps1 con SK_Persona): parte saltata"), *Wave));
	}

	// 3. Sulla forma vera del personaggio di Astra.
	USkeletalMesh* Persona = LoadPersona();
	if (!Persona)
	{
		AddWarning(TEXT("SK_Persona non è in Unreal (Tools/modelli.ps1): parte saltata"));
		return true;
	}
	TestNotNull(TEXT("SK_Persona ha la forma BoccaAperta"), Persona->FindMorphTarget(TEXT("BoccaAperta")));
	for (const TCHAR* Name : {TEXT("HairFringe"),TEXT("HairCrest"),TEXT("HairNape"),TEXT("HairSide")})
	{
		TestNotNull(FString::Printf(TEXT("ciocche del 03, %s"),Name),Persona->FindMorphTarget(Name));
	}
	TestEqual(TEXT("32 forme facciali e 4 movimenti dei capelli"), Persona->GetMorphTargets().Num(), 36);
	// Senza i due flag, in gioco la faccia diventa grigia appena la bocca si apre (Tools/modelli.py li accende).
	for (const FSkeletalMaterial& Slot : Persona->GetMaterials())
	{
		TestTrue(FString::Printf(TEXT("lo slot %s usa i materiali definitivi"), *Slot.MaterialSlotName.ToString()),
			Slot.MaterialInterface && Slot.MaterialInterface->GetPathName().StartsWith(TEXT("/Game/VoxShow/Materiali/")));
		const UMaterial* Base = Slot.MaterialInterface ? Slot.MaterialInterface->GetMaterial() : nullptr;
		TestTrue(FString::Printf(TEXT("il materiale %s segue ossa e forme"), *Slot.MaterialSlotName.ToString()),
			Base && Base->GetUsageByFlag(MATUSAGE_SkeletalMesh) && Base->GetUsageByFlag(MATUSAGE_MorphTargets));
	}
	FPuppetWorld Place(TEXT("VoxProvaBocca"));
	AVoxPuppet* Puppet = Place.World->SpawnActorDeferred<AVoxPuppet>(AVoxPuppet::StaticClass(), FTransform::Identity);
	Puppet->Model = Persona;
	Puppet->FinishSpawning(FTransform::Identity);
	UVoxMouthComponent* Mouth = Puppet->GetMouth();
	USkeletalMeshComponent* Body = Puppet->GetBody();
	Mouth->SetFace(Body);
	Mouth->Hold(0.7f);
	TestEqual(TEXT("tenuta a 0,7 la forma vale 0,7"), Body->GetMorphTarget(TEXT("BoccaAperta")), 0.7f, 0.001f);
	Mouth->Hold(-1.f);
	Mouth->SetLevel(0.5f);
	FVoxMouthFollower ReferenceVoice;
	for (int32 i = 0; i < 6; ++i)
	{
		Mouth->TickComponent(1.f / 60.f, LEVELTICK_All, nullptr);
		TestEqual(TEXT("la mimica lascia l'apertura originale"), Body->GetMorphTarget(TEXT("BoccaAperta")),
			ReferenceVoice.Update(.5f, 1.f / 60.f), .001f);
		if (i == 0)
		{
			TestTrue(TEXT("gli occhi anticipano il sopracciglio"), Body->GetMorphTarget(TEXT("Sguardo_L")) > .2f &&
				Body->GetMorphTarget(TEXT("SopracciglioAlto_L")) < .1f);
		}
	}
	TestTrue(FString::Printf(TEXT("col volume la forma si apre (%.2f)"), Body->GetMorphTarget(TEXT("BoccaAperta"))),
		Body->GetMorphTarget(TEXT("BoccaAperta")) > 0.9f);
	TestTrue(TEXT("l'accento muove commessure, zigomo e sopracciglia"),
		Body->GetMorphTarget(TEXT("Sorriso_L")) > Body->GetMorphTarget(TEXT("Sorriso_R")) &&
		Body->GetMorphTarget(TEXT("Zigomo_L")) > 0.f && Body->GetMorphTarget(TEXT("SopracciglioAlto_L")) > .3f &&
		Body->GetMorphTarget(TEXT("SopracciglioBasso_R")) > 0.f);

	// Gli occhi si muovono anche in silenzio. Bloccare la posa durante la chiusura
	// controlla che la foto non conservi un battito a metà.
	Mouth->SetLevel(0.f);
	bool bLooked = false, bBlinked = false;
	for (int32 TickIndex = 0; TickIndex < 120; ++TickIndex)
	{
		Mouth->TickComponent(1.f / 30.f, LEVELTICK_All, nullptr);
		const float Left = Body->GetMorphTarget(TEXT("Sguardo_L"));
		const float Right = Body->GetMorphTarget(TEXT("Sguardo_R"));
		bLooked |= FMath::Max(Left, Right) > .01f;
		if (Body->GetMorphTarget(TEXT("OcchiChiusi")) > .99f)
		{
			bBlinked = true;
			TestTrue(TEXT("sguardo neutro durante la chiusura"), Left + Right < .01f);
			break;
		}
	}
	TestTrue(TEXT("il doppiatore cambia sguardo e batte le palpebre"), bLooked && bBlinked);
	Mouth->Hold(.7f);
	Mouth->SetLevel(.5f);
	Mouth->TickComponent(1.f / 30.f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("la foto resta alla posa richiesta"), Body->GetMorphTarget(TEXT("BoccaAperta")), .7f, .001f);
	for (FName Name : { FName(TEXT("OcchiChiusi")), FName(TEXT("Sguardo_L")), FName(TEXT("Sguardo_R")),
		FName(TEXT("SguardoSu")), FName(TEXT("SguardoGiu")), FName(TEXT("Sorriso_L")), FName(TEXT("Sorriso_R")),
		FName(TEXT("SopracciglioAlto_L")), FName(TEXT("SopracciglioAlto_R")), FName(TEXT("SopracciglioBasso_R")),
		FName(TEXT("OcchioSpalancato_L")), FName(TEXT("OcchioSpalancato_R")), FName(TEXT("Zigomo_L")), FName(TEXT("Zigomo_R")) })
	{
		TestEqual(FString::Printf(TEXT("foto, %s a riposo"), *Name.ToString()), Body->GetMorphTarget(Name), 0.f);
	}
	// Un tono continuo non deve generare un accento a ogni intervallo.
	Mouth->Hold(-1.f);
	for (int32 i = 0; i < 33; ++i)
	{
		Mouth->SetLevel(.5f);
		Mouth->TickComponent(1.f / 30.f, LEVELTICK_All, nullptr);
	}
	TestTrue(TEXT("ritorno alla posa di parlato sul tono costante"),
		Body->GetMorphTarget(TEXT("SopracciglioAlto_L")) < .2f && Body->GetMorphTarget(TEXT("Zigomo_L")) < .13f);
	return true;
}

// Il personaggio usa le animazioni del manichino di UE5, riportate sul suo scheletro da Tools/modelli.py: ferma,
// cammina e corre senza esplodere, coi piedi a terra e il bacino alla sua altezza, e camminando i piedi si alternano.

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxCharacterAnimationTest, "VoxShow.Modelli.Personaggio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxCharacterAnimationTest::RunTest(const FString& Parameters)
{
	USkeletalMesh* Persona = LoadPersona();
	if (!Persona)
	{
		AddWarning(TEXT("SK_Persona non è in Unreal (Tools/modelli.ps1): prova saltata"));
		return true;
	}
	const FReferenceSkeleton& Skeleton = Persona->GetRefSkeleton();
	auto RestHeight = [&Skeleton](FName Bone)
	{
		FTransform Global = FTransform::Identity;
		for (int32 i = Skeleton.FindBoneIndex(Bone); i != INDEX_NONE; i = Skeleton.GetParentIndex(i))
		{
			Global = Global * Skeleton.GetRefBonePose()[i];
		}
		return Global.GetLocation().Z;
	};
	const FName Pelvis(TEXT("pelvis"));
	const FName Feet[] = { TEXT("foot_l"), TEXT("foot_r"), TEXT("ball_l"), TEXT("ball_r") };
	for (FName Bone : Feet)
	{
		if (!TestTrue(FString::Printf(TEXT("lo scheletro ha %s"), *Bone.ToString()), Skeleton.FindBoneIndex(Bone) != INDEX_NONE))
		{
			return false;
		}
	}
	const double PelvisRest = RestHeight(Pelvis);
	TestTrue(TEXT("radice senza scala di conversione FBX"),
		Skeleton.GetRefBonePose()[0].GetScale3D().Equals(FVector::OneVector, 0.001));
	TestTrue(TEXT("bacino di SK_Persona a 85 cm nella posa di riferimento"), FMath::IsNearlyEqual(PelvisRest, 85.0, 0.1));
	const double FootRest = FMath::Min(RestHeight(TEXT("foot_l")), RestHeight(TEXT("ball_l")));

	FPuppetWorld Place(TEXT("VoxProvaPersonaggio"));
	for (const TCHAR* Label : { TEXT("Fermo"), TEXT("Cammina"), TEXT("Corsa") })
	{
		const FString Path = FString::Printf(TEXT("/Game/VoxShow/Modelli/Personaggi/Animazioni/SK_Persona/SK_Persona_%s.SK_Persona_%s"), Label, Label);
		UAnimSequence* Animation = LoadObject<UAnimSequence>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!TestNotNull(FString::Printf(TEXT("c'è l'animazione %s (%s)"), Label, *Path), Animation))
		{
			continue;
		}
		TestTrue(FString::Printf(TEXT("%s è sullo scheletro di SK_Persona"), Label), Animation->GetSkeleton() == Persona->GetSkeleton());
		const float Length = Animation->GetPlayLength();
		TestTrue(FString::Printf(TEXT("%s dura %.2f s"), Label, Length), Length > 0.3f);

		AVoxPuppet* Puppet = Place.World->SpawnActorDeferred<AVoxPuppet>(AVoxPuppet::StaticClass(), FTransform::Identity);
		Puppet->Model = Persona;
		Puppet->FinishSpawning(FTransform::Identity);
		USkeletalMeshComponent* Body = Puppet->GetBody();
		Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Body->SetAnimation(Animation);
		const bool bRun = FCString::Strcmp(Label, TEXT("Corsa")) == 0;
		const bool bWalk = FCString::Strcmp(Label, TEXT("Cammina")) == 0;
		double LowestEver = 1e9, Highest = 0.0, PelvisLow = 1e9, PelvisHigh = 0.0, AheadLeft = 0.0, AheadRight = 0.0;
		FString Floating;
		constexpr int32 Steps = 24;
		for (int32 Step = 0; Step < Steps; ++Step)
		{
			const float Time = Length * Step / Steps;
			Body->SetPosition(Time, false);
			Body->TickAnimation(0.f, false);
			Body->RefreshBoneTransforms();
			double Lowest = 1e9;
			for (FName Bone : Feet)
			{
				Lowest = FMath::Min(Lowest, Body->GetBoneLocation(Bone, EBoneSpaces::ComponentSpace).Z);
			}
			LowestEver = FMath::Min(LowestEver, Lowest);
			if (!bRun && Lowest > FootRest + 8.0)
			{
				Floating += FString::Printf(TEXT(" %.2f s (%.0f cm)"), Time, Lowest - FootRest);
			}
			const double PelvisZ = Body->GetBoneLocation(Pelvis, EBoneSpaces::ComponentSpace).Z;
			PelvisLow = FMath::Min(PelvisLow, PelvisZ);
			PelvisHigh = FMath::Max(PelvisHigh, PelvisZ);
			for (int32 i = 0; i < Skeleton.GetNum(); ++i)
			{
				Highest = FMath::Max(Highest, Body->GetBoneLocation(Skeleton.GetBoneName(i), EBoneSpaces::ComponentSpace).Size());
			}
			// Il personaggio guarda +Y: quale piede sta avanti.
			const double Ahead = Body->GetBoneLocation(TEXT("foot_l"), EBoneSpaces::ComponentSpace).Y
				- Body->GetBoneLocation(TEXT("foot_r"), EBoneSpaces::ComponentSpace).Y;
			AheadLeft = FMath::Max(AheadLeft, Ahead);
			AheadRight = FMath::Max(AheadRight, -Ahead);
		}
		AddInfo(FString::Printf(TEXT("%s: %.2f s, bacino tra %.0f e %.0f cm (a riposo %.0f), piede più basso a %.1f cm (a riposo %.1f), piedi avanti di %.0f e %.0f cm, osso più lontano a %.0f cm"),
			Label, Length, PelvisLow, PelvisHigh, PelvisRest, LowestEver, FootRest, AheadLeft, AheadRight, Highest));
		TestTrue(FString::Printf(TEXT("%s: nessun osso scappa (il più lontano a %.0f cm)"), Label, Highest), Highest < 300.0 && FMath::IsFinite(Highest));
		TestTrue(FString::Printf(TEXT("%s: il bacino sta tra %.0f e %.0f cm, a riposo %.0f"), Label, PelvisLow, PelvisHigh, PelvisRest),
			PelvisLow > PelvisRest * 0.75 && PelvisHigh < PelvisRest * 1.15);
		TestTrue(FString::Printf(TEXT("%s: un piede tocca terra (il più basso a %.1f cm, a riposo %.1f)"), Label, LowestEver, FootRest),
			FMath::Abs(LowestEver - FootRest) < 8.0);
		if (!bRun)
		{
			TestTrue(FString::Printf(TEXT("%s: sempre un piede a terra (staccati a:%s)"), Label, *Floating), Floating.IsEmpty());
		}
		if (bWalk || bRun)
		{
			TestTrue(FString::Printf(TEXT("%s: i piedi si alternano (sinistro avanti di %.0f cm, destro di %.0f)"), Label, AheadLeft, AheadRight),
				AheadLeft > 15.0 && AheadRight > 15.0);
		}
		Puppet->Destroy();
	}
	return true;
}
