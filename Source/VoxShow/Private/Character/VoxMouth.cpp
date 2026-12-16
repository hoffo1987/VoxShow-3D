#include "Character/VoxMouth.h"

#include "Components/AudioComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundWave.h"
#include "VoxShow.h"

namespace
{
	// Un volume che nessuno rinnova vale questo tempo, poi è silenzio: una voce in rete che smette non manda zeri.
	constexpr double MouthLevelHold = 0.1;

	namespace VoxExpression
	{
		const FName Blink(TEXT("OcchiChiusi"));
		const FName Left(TEXT("Sguardo_L")), Right(TEXT("Sguardo_R"));
		const FName Up(TEXT("SguardoSu")), Down(TEXT("SguardoGiu"));
		const FName SmileL(TEXT("Sorriso_L")), SmileR(TEXT("Sorriso_R"));
		const FName BrowL(TEXT("SopracciglioAlto_L")), BrowR(TEXT("SopracciglioAlto_R"));
		const FName LowerR(TEXT("SopracciglioBasso_R"));
		const FName WideL(TEXT("OcchioSpalancato_L")), WideR(TEXT("OcchioSpalancato_R"));
		const FName CheekL(TEXT("Zigomo_L")), CheekR(TEXT("Zigomo_R"));
		const FName Channels[] = { Blink, Left, Right, Up, Down, SmileL, SmileR, BrowL, BrowR,
			LowerR, WideL, WideR, CheekL, CheekR };
	}
}

float FVoxMouthFollower::Target(float Level) const
{
	const float Db = 20.f * FMath::LogX(10.f, FMath::Max(Level, 1e-6f));
	return FMath::Clamp((Db - QuietDb) / (LoudDb - QuietDb), 0.f, 1.f);
}

float FVoxMouthFollower::Update(float Level, float DeltaSeconds)
{
	const float Wanted = Target(Level);
	const float Time = Wanted > Opening ? Attack : Release;
	const float Step = Time > 0.f ? 1.f - FMath::Exp(-FMath::Max(DeltaSeconds, 0.f) / Time) : 1.f;
	Opening += (Wanted - Opening) * Step;
	return Opening;
}

TArray<float> FVoxMouthFollower::Envelope(TConstArrayView<float> Samples, int32 SampleRate, float Seconds, int32 Channels)
{
	TArray<float> Out;
	if (SampleRate <= 0 || Channels <= 0 || Samples.Num() % Channels != 0 || Seconds <= 0.f)
	{
		return Out;
	}
	const int32 Block = FMath::Max(1, FMath::RoundToInt(SampleRate * Seconds)) * Channels;
	for (int32 Start = 0; Start < Samples.Num(); Start += Block)
	{
		const int32 End = FMath::Min(Samples.Num(), Start + Block);
		double Sum = 0.0;
		for (int32 i = Start; i < End; ++i)
		{
			Sum += double(Samples[i]) * Samples[i];
		}
		Out.Add(float(FMath::Sqrt(Sum / (End - Start))));
	}
	return Out;
}

#if WITH_EDITOR
void FVoxMouthTrack::BuildFromWave(const USoundWave* Wave)
{
	*this = FVoxMouthTrack();
	if (!Wave)
	{
		return;
	}
	TArray<uint8> PCM;
	uint32 Rate = 0;
	uint16 Channels = 0;
	if (!Wave->GetImportedSoundWaveData(PCM, Rate, Channels) || PCM.IsEmpty())
	{
		UE_LOG(LogVoxShow, Warning, TEXT("Bocca: nessun campione nella voce %s"), *Wave->GetName());
		return;
	}
	// Il PCM originale a 16 bit è disponibile solo nell'editor. Nel livello bastano 100 valori al secondo.
	const int16* Data = reinterpret_cast<const int16*>(PCM.GetData());
	TArray<float> Samples;
	Samples.SetNumUninitialized(PCM.Num() / sizeof(int16));
	for (int32 Index = 0; Index < Samples.Num(); ++Index)
	{
		Samples[Index] = Data[Index] / 32768.f;
	}
	Build(Samples, Rate, Channels);
}
#endif

void FVoxMouthTrack::Build(TConstArrayView<float> Samples, int32 SampleRate, int32 Channels)
{
	constexpr float Window = 0.01f;
	Levels = FVoxMouthFollower::Envelope(Samples, SampleRate, Window, Channels);
	// L'ultimo blocco può essere più corto. Il giro riparte alla fine esatta del PCM.
	Duration = Levels.IsEmpty() ? 0.0 : double(Samples.Num() / Channels) / SampleRate;
	Step = Levels.IsEmpty() ? 0.0 : double(FMath::Max(1, FMath::RoundToInt(SampleRate * Window))) / SampleRate;
}

float FVoxMouthTrack::LevelAt(double Seconds, bool bLoop) const
{
	if (Levels.IsEmpty() || Seconds < 0.0 || (!bLoop && Seconds >= Duration))
	{
		return 0.f;
	}
	const double Time = bLoop ? FMath::Fmod(Seconds, Duration) : Seconds;
	return Levels[FMath::Min(int32(Time / Step), Levels.Num() - 1)];
}

UVoxMouthComponent::UVoxMouthComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// Dopo l'animazione del corpo: la forma si mette sulla posa di questo fotogramma.
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
}

void UVoxMouthComponent::BeginPlay()
{
	Super::BeginPlay();
	if (!Face.IsValid() && GetOwner())
	{
		SetFace(GetOwner()->FindComponentByClass<USkeletalMeshComponent>());
	}
}

void UVoxMouthComponent::SetFace(USkeletalMeshComponent* InFace)
{
	ResetExpression();
	Face = InFace;
	const USkeletalMesh* Model = InFace ? InFace->GetSkeletalMeshAsset() : nullptr;
	bHasExpression = Model && MorphName == TEXT("BoccaAperta");
	if (bHasExpression)
	{
		for (FName Name : VoxExpression::Channels)
		{
			if (!Model->FindMorphTarget(Name))
			{
				bHasExpression = false;
				break;
			}
		}
		UE_LOG(LogVoxShow, Verbose, TEXT("viso: %s, %d forme, mimica=%d"),
			*Model->GetName(), Model->GetMorphTargets().Num(), int32(bHasExpression));
		ExpressionRandom.Initialize(GetOwner() ? GetOwner()->GetFName() : InFace->GetFName());
		BlinkTime = -1.f - 1.4f * ExpressionRandom.FRand();
		FixationTime = .3f + .5f * ExpressionRandom.FRand();
	}
	Apply();
}

void UVoxMouthComponent::ResetExpression()
{
	if (bHasExpression && Face.IsValid())
	{
		for (FName Name : VoxExpression::Channels) { Face->SetMorphTarget(Name, 0.f); }
	}
	Gaze = GazeTarget = FVector2f::ZeroVector;
	Emphasis = Smile = 0.f;
	Effort = Surprise = 0.f;
	QuietTime = AccentTime = 1.f;
	bPhraseStart = false;
	bAccentReady = true;
	BlinkTime = -1.f;
	FixationTime = .5f;
}

void UVoxMouthComponent::UpdateExpression(float DeltaTime)
{
	USkeletalMeshComponent* Mesh = Face.Get();
	if (!bHasExpression || !Mesh || Held >= 0.f) { return; }

	// L'inviluppo dà il ritmo, senza identificare parole o fonemi. Una pausa separa
	// le frasi. All'interno di una frase serve un calo e una nuova salita della voce.
	const float Opening = Follower.GetOpening();
	const bool bStart = Opening > .2f && QuietTime >= .28f;
	const float PreviousQuiet = QuietTime;
	QuietTime = Opening > .2f ? 0.f : QuietTime + DeltaTime;
	AccentTime += DeltaTime;
	if (Opening < .33f) { bAccentReady = true; }
	if (bStart || (bAccentReady && Opening > .62f && AccentTime > .56f))
	{
		AccentTime = 0.f;
		bPhraseStart = bStart;
		// All'attacco gli occhi anticipano il sopracciglio. Poi 03 torna a guardare
		// davanti a sé. L'accento successivo ha un'occhiata più breve, dall'altro lato.
		GazeTarget = bStart ? FVector2f(.56f, .14f) : FVector2f(-.24f, .06f);
		FixationTime = bStart ? .31f : .19f;
	}
	if (Opening > .62f) { bAccentReady = false; }
	if (PreviousQuiet < .14f && QuietTime >= .14f)
	{
		// Riprende fiato abbassando lo sguardo. Se il battito è vicino, lo anticipa qui.
		GazeTarget = FVector2f(-.12f, -.44f);
		FixationTime = .26f;
		if (BlinkTime < 0.f && BlinkTime > -1.f) { BlinkTime = 0.f; }
	}
	const float Rate = Opening > Emphasis ? 11.f : 4.f;
	Emphasis += (Opening - Emphasis) * (1.f - FMath::Exp(-Rate * DeltaTime));
	const float Beat = FMath::SmoothStep(.018f, .15f, AccentTime) *
		(1.f - FMath::SmoothStep(.24f, .52f, AccentTime));
	const float Lift = bPhraseStart ? Beat : 0.f;
	const float Reply = bPhraseStart ? 0.f : Beat;

	// Palpebre veloci in discesa, brevemente a contatto, più lente nella riapertura.
	BlinkTime += DeltaTime;
	if (BlinkTime >= .23f) { BlinkTime -= 2.6f + 2.8f * ExpressionRandom.FRand(); }
	const float Closure = FMath::SmoothStep(0.f, .073f, BlinkTime) *
		(1.f - FMath::SmoothStep(.112f, .23f, BlinkTime));
	Mesh->SetMorphTarget(VoxExpression::Blink, Closure);

	// Fissazioni separate da brevi spostamenti di entrambi gli occhi. La forma verticale
	// muove anche il bordo della palpebra, quindi si annulla mentre l'occhio si chiude.
	FixationTime -= DeltaTime;
	if (FixationTime <= 0.f)
	{
		if (QuietTime > .65f && GazeTarget.IsNearlyZero())
		{
			const float Side = ExpressionRandom.FRand() < .5f ? -1.f : 1.f;
			GazeTarget.X = Side * (.1f + .22f * ExpressionRandom.FRand());
			GazeTarget.Y = -.2f + .31f * ExpressionRandom.FRand();
			FixationTime = .32f + .57f * ExpressionRandom.FRand();
		}
		else
		{
			GazeTarget = FVector2f::ZeroVector;
			FixationTime = .64f + 1.18f * ExpressionRandom.FRand();
		}
	}
	Gaze += (GazeTarget - Gaze) * (1.f - FMath::Exp(-38.f * DeltaTime));
	const FVector2f Look = Gaze * (1.f - Closure);
	Mesh->SetMorphTarget(VoxExpression::Left, FMath::Max(0.f, Look.X));
	Mesh->SetMorphTarget(VoxExpression::Right, FMath::Max(0.f, -Look.X));
	Mesh->SetMorphTarget(VoxExpression::Up, FMath::Max(0.f, Look.Y));
	Mesh->SetMorphTarget(VoxExpression::Down, FMath::Max(0.f, -Look.Y));

	// La corsa tende un sopracciglio. In frenata gli occhi si spalancano prima
	// che il busto finisca di arretrare. La battuta mantiene la precedenza.
	const float Speed = GetOwner() ? float(GetOwner()->GetVelocity().Size2D()) : 0.f;
	const float Sprint = FMath::SmoothStep(185.f, 318.f, Speed);
	const float Stop = FMath::SmoothStep(.18f, .52f, Effort - Sprint);
	Surprise += (Stop - Surprise) * (1.f - FMath::Exp(-(Stop > Surprise ? 21.f : 5.f) * DeltaTime));
	Effort += (Sprint - Effort) * (1.f - FMath::Exp(-5.4f * DeltaTime));
	const float Pause = (1.f - Emphasis) * (1.f - Beat);
	const float Alarm = Pause * Surprise;
	const float Rush = Pause * Effort * (1.f - Surprise);
	// Un sopracciglio sale, l'altro si stringe appena, poi i due si distendono.
	// Sfumare anche l'apertura supplementare delle palpebre durante il battito.
	const float RightBrow = .1f * Emphasis + .35f * Reply - .34f * Lift + .81f * Alarm - .65f * Rush;
	Mesh->SetMorphTarget(VoxExpression::BrowL, .16f * Emphasis + .56f * Lift + .08f * Reply + .95f * Alarm + .43f * Rush);
	Mesh->SetMorphTarget(VoxExpression::BrowR, FMath::Max(0.f, RightBrow));
	Mesh->SetMorphTarget(VoxExpression::LowerR, FMath::Max(0.f, -RightBrow));
	Mesh->SetMorphTarget(VoxExpression::WideL, (.26f * Lift + .09f * Reply + .94f * Alarm + .57f * Rush) * (1.f - Closure));
	Mesh->SetMorphTarget(VoxExpression::WideR, (.07f * Lift + .19f * Reply + .91f * Alarm + .36f * Rush) * (1.f - Closure));

	// Il mezzo sorriso arriva dopo lo sguardo. La guancia resta sollevata anche
	// quando la commessura cede alla mandibola, poi si rilassa nella pausa.
	const float TargetSmile = .20f * Emphasis + .42f * Lift + .12f * Reply;
	Smile += (TargetSmile - Smile) * (1.f - FMath::Exp(-(TargetSmile > Smile ? 12.f : 6.f) * DeltaTime));
	const float Corner = Smile * (1.f - .35f * Opening);
	Mesh->SetMorphTarget(VoxExpression::SmileL, Corner);
	Mesh->SetMorphTarget(VoxExpression::SmileR, .31f * Corner);
	Mesh->SetMorphTarget(VoxExpression::CheekL, .55f * Smile);
	Mesh->SetMorphTarget(VoxExpression::CheekR, .25f * Smile);
}

void UVoxMouthComponent::SetLevel(float InLevel)
{
	Level = FMath::Max(InLevel, 0.f);
	LevelTime = FPlatformTime::Seconds();
}

void UVoxMouthComponent::ListenTo(UAudioComponent* Audio, const FVoxMouthTrack& Track)
{
	if (UAudioComponent* Old = Voice.Get())
	{
		Old->OnAudioPlaybackPercentNative.RemoveAll(this);
	}
	Voice.Reset();
	Position = 0.0;
	LastPercent = -1.f;
	bPositionUpdated = false;
	Level = 0.f;
	LevelTime = -1.0;
	const USoundWave* Wave = Audio ? Cast<USoundWave>(Audio->GetSound()) : nullptr;
	if (Wave && Track.GetDuration() > 0.0)
	{
		Voice = Audio;
		Playback = Track;
		bLoop = Wave->bLooping;
		Audio->OnAudioPlaybackPercentNative.AddUObject(this, &UVoxMouthComponent::OnProgress);
	}
}

void UVoxMouthComponent::OnProgress(const UAudioComponent* Audio, const USoundWave* Wave, float Percent)
{
	// Il mixer comunica solo la posizione. Nei suoni ciclici può superare 1.
	if (Audio == Voice.Get() && Percent >= 0.f && Percent != LastPercent)
	{
		LastPercent = Percent;
		Position = double(Percent) * Playback.GetDuration();
		bPositionUpdated = true;
	}
}

void UVoxMouthComponent::Hold(float InOpening)
{
	if (InOpening >= 0.f && Held < 0.f) { ResetExpression(); }
	Held = InOpening;
	Apply();
}

void UVoxMouthComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (const UAudioComponent* Audio = Voice.Get())
	{
		// In secondo piano o con -nosound possono mancare gli aggiornamenti del mixer.
		// Continua col tempo della scena, mantenendo invece le pause esplicite.
		const bool bPaused = Audio->GetPlayState() == EAudioComponentPlayState::Paused;
		if (!bPaused && !bPositionUpdated)
		{
			Position += double(DeltaTime) * Audio->PitchMultiplier;
		}
		bPositionUpdated = false;
		SetLevel(bPaused ? 0.f : Playback.LevelAt(Position, bLoop));
	}
	const bool bFresh = LevelTime >= 0.0 && FPlatformTime::Seconds() - LevelTime <= MouthLevelHold;
	Follower.Update(bFresh ? Level : 0.f, DeltaTime);
	Apply();
	UpdateExpression(DeltaTime);
}

void UVoxMouthComponent::Apply()
{
	if (USkeletalMeshComponent* Mesh = Face.Get())
	{
		Mesh->SetMorphTarget(MorphName, Held >= 0.f ? FMath::Min(Held, 1.f) : Follower.GetOpening());
	}
}
