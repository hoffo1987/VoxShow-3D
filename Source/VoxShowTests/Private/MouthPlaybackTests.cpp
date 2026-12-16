#include "Character/VoxMouth.h"
#include "Components/AudioComponent.h"
#include "Misc/AutomationTest.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Character/VoxPuppet.h"
#include "Sound/SoundWave.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxMouthPlaybackTest, "VoxShow.Modelli.LetturaVoce",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxMouthPlaybackTest::RunTest(const FString& Parameters)
{
	// Vocali tra due silenzi. Le due tracce in opposizione di fase hanno energia anche se la somma è nulla.
	constexpr int32 Rate = 24000;
	TArray<float> Samples;
	Samples.SetNumZeroed((Rate + 96) * 2);
	for (int32 Frame = Rate / 4; Frame < Rate / 2; ++Frame)
	{
		Samples[Frame * 2] = .5f;
		Samples[Frame * 2 + 1] = -.5f;
	}
	Samples.Last() = 1.f;
	FVoxMouthTrack Track;
	Track.Build(Samples, Rate, 2);
	TestEqual(TEXT("durata reale con ultimo blocco parziale"), Track.GetDuration(), 1.004, 1.e-6);
	TestEqual(TEXT("inizio"), Track.LevelAt(0.1, false), 0.f);
	TestEqual(TEXT("voce stereo"), Track.LevelAt(0.3, false), .5f);
	TestTrue(TEXT("ultimo campione"), Track.LevelAt(1.002, false) > 0.f);
	TestEqual(TEXT("dopo la fine"), Track.LevelAt(1.257, false), 0.f);
	TestEqual(TEXT("secondo giro allineato al campione"), Track.LevelAt(1.257, true), .5f);

	// Senza dispositivo audio simuliamo lo stato attivo, non l'uscita del mixer.
	// Il secondo componente non riceve i callback della posizione.
	USoundWave* Wave = NewObject<USoundWave>();
	Wave->bLooping = true;
	UAudioComponent* Normal = NewObject<UAudioComponent>();
	UAudioComponent* Silent = NewObject<UAudioComponent>();
	Normal->SetSound(Wave);
	Silent->SetSound(Wave);
	Silent->SetVolumeMultiplier(0.f);
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaLetturaVoce"));
	GEngine->CreateNewWorldContext(EWorldType::Game).SetCurrentWorld(World);
	UVoxMouthComponent* First = World->SpawnActor<AVoxPuppet>()->GetMouth();
	UVoxMouthComponent* Second = World->SpawnActor<AVoxPuppet>()->GetMouth();
	First->ListenTo(Normal, Track);
	Second->ListenTo(Silent, Track);
	First->TickComponent(.30f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("prima di Play la traccia non avanza"), First->GetLevel(), 0.f);
	Normal->UActorComponent::Activate(true);
	Silent->UActorComponent::Activate(true);
	float MaxDifference = 0.f;
	for (int32 Step = 1; Step <= 90; ++Step)
	{
		const double Seconds = Step * .01 - .005;
		Normal->OnAudioPlaybackPercentNative.Broadcast(Normal, Wave, float(Seconds / Track.GetDuration()));
		First->TickComponent(.01f, LEVELTICK_All, nullptr);
		Second->TickComponent(Step == 1 ? .005f : .01f, LEVELTICK_All, nullptr);
		MaxDifference = FMath::Max(MaxDifference, FMath::Abs(First->GetOpening() - Second->GetOpening()));
		if (Step == 40)
		{
			TestTrue(TEXT("si apre col solo tempo trascorso"), Second->GetOpening() > .95f);
		}
	}
	TestTrue(TEXT("stessa apertura con e senza aggiornamenti della posizione"), MaxDifference < .001f);
	TestTrue(TEXT("si richiude nella pausa"), Second->GetOpening() < .01f);
	Normal->OnAudioPlaybackPercentNative.Broadcast(Normal, Wave, 1.32f);
	First->TickComponent(.01f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("segue il salto al secondo giro"), First->GetLevel(), .5f);
	Normal->SetPaused(true);
	First->TickComponent(.6f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("in pausa tace"), First->GetLevel(), 0.f);
	Normal->SetPaused(false);
	First->TickComponent(.01f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("riprende dalla vocale sospesa"), First->GetLevel(), .5f);
	Normal->UActorComponent::Deactivate();
	Silent->UActorComponent::Deactivate();
	Normal->OnAudioPlaybackPercentNative.Broadcast(Normal, Wave, 1.35f);
	float PeakAfterStop = 0.f;
	for (int32 I = 0; I < 140; ++I)
	{
		First->TickComponent(.01f, LEVELTICK_All, nullptr);
		PeakAfterStop = FMath::Max(PeakAfterStop, First->GetLevel());
	}
	TestEqual(TEXT("dopo lo stop nessun nuovo ciclo, anche con una notifica tardiva"), PeakAfterStop, 0.f);
	TestTrue(TEXT("dopo lo stop la bocca torna chiusa"), First->GetOpening() < .01f);
	First->ListenTo(nullptr, {});
	First->SetLevel(.08f);
	Normal->OnAudioPlaybackPercentNative.Broadcast(Normal, Wave, .95f);
	First->TickComponent(.01f, LEVELTICK_All, nullptr);
	TestEqual(TEXT("sganciata la voce, segue il livello di rete"), First->GetLevel(), .08f);
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}
