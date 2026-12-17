#include "Async/Async.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxVideo.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneMix.h"
#include "Scene/VoxSceneSound.h"
#include "Scene/VoxScreen.h"
#include "Scene/VoxVideoFollow.h"

// La scena del compito 009: il mix (musica e battute ai loro tempi), le regole con cui il video insegue l'audio, e i
// suoni dei pack decodificati con ffmpeg (senza ffmpeg quella parte non si fa e lo dice).

namespace
{
	using FPcmRef = TSharedPtr<const FVoxPcm, ESPMode::ThreadSafe>;

	/** Un suono costante: Frames fotogrammi a Value (16 bit), uguale nei due canali. */
	FPcmRef Constant(int64 Frames, int16 Value)
	{
		TSharedRef<FVoxPcm, ESPMode::ThreadSafe> Pcm = MakeShared<FVoxPcm, ESPMode::ThreadSafe>();
		Pcm->Samples.Init(Value, Frames * FVoxPcm::Channels);
		return Pcm;
	}

	float At(const FVoxSceneMix& Mix, int64 Frame)
	{
		float Out[2];
		Mix.Render(Frame, 1, Out);
		return Out[0];
	}

	FString Q(const FString& Path)
	{
		return FString::Printf(TEXT("\"%s\""), *FPaths::ConvertRelativePathToFull(Path));
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneMixTest, "VoxShow.Scena.Mix",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneMixTest::RunTest(const FString& Parameters)
{
	const int32 Rate = FVoxPcm::Rate;
	FVoxSceneMix Mix;
	// Musica: 3 s a 0,25 con volume 0,8. Battuta: 1 s a 0,5 al secondo 1. Take: 2 s a 0,5 al secondo 2, al massimo 0,5 s.
	Mix.Add({ Constant(3 * Rate, 8192), 0.0, 0.8f, 0.0 });
	Mix.Add({ Constant(Rate, 16384), 1.0, 1.f, 0.0 });
	Mix.Add({ Constant(2 * Rate, 16384), 2.0, 1.f, 0.5 });
	TestEqual(TEXT("tre suoni"), Mix.Num(), 3);
	TestEqual(TEXT("finisce con la musica"), Mix.Duration(), 3.0);

	TestEqual(TEXT("prima dello zero: silenzio"), At(Mix, -10), 0.f);
	TestTrue(TEXT("solo musica a 0,5 s"), FMath::IsNearlyEqual(At(Mix, Rate / 2), 0.2f, 1e-4f));
	TestTrue(TEXT("musica e battuta a 1,5 s"), FMath::IsNearlyEqual(At(Mix, Rate + Rate / 2), 0.7f, 1e-4f));
	TestTrue(TEXT("la battuta finisce a 2 s"), FMath::IsNearlyEqual(At(Mix, 2 * Rate - 1), 0.7f, 1e-4f));
	TestTrue(TEXT("la take parte a 2 s"), FMath::IsNearlyEqual(At(Mix, 2 * Rate), 0.7f, 1e-4f));
	// La take si ferma a 2,5 s con 60 ms di dissolvenza: a metà della dissolvenza vale metà.
	const int64 FadeMid = 2 * Rate + Rate / 2 - static_cast<int64>(FVoxSceneMix::FadeSeconds * Rate / 2);
	TestTrue(TEXT("dissolvenza a metà"), FMath::IsNearlyEqual(At(Mix, FadeMid), 0.2f + 0.25f, 2e-3f));
	TestTrue(TEXT("dopo 2,5 s la take tace"), FMath::IsNearlyEqual(At(Mix, 2 * Rate + Rate / 2 + 10), 0.2f, 1e-4f));
	TestEqual(TEXT("dopo la fine: silenzio"), At(Mix, 4 * Rate), 0.f);

	// Un blocco a cavallo dei tempi dà gli stessi valori dei fotogrammi letti uno per uno.
	TArray<float> Block;
	Block.SetNumZeroed(4096 * 2);
	Mix.Render(Rate - 2000, 4096, Block.GetData());
	bool bSame = true;
	for (int32 Index = 0; Index < 4096; Index += 97)
	{
		bSame &= Block[Index * 2] == At(Mix, Rate - 2000 + Index);
	}
	TestTrue(TEXT("a blocchi come uno per uno"), bSame);

	// Troppo forte: si ferma a 1.
	FVoxSceneMix Loud;
	Loud.Add({ Constant(100, 30000), 0.0, 1.f, 0.0 });
	Loud.Add({ Constant(100, 30000), 0.0, 1.f, 0.0 });
	TestEqual(TEXT("niente oltre 1"), At(Loud, 50), 1.f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxVideoFollowTest, "VoxShow.Scena.Inseguimento",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxVideoFollowTest::RunTest(const FString& Parameters)
{
	FVoxVideoFollow Follow;
	Follow.PlayLead = 0.0;
	Follow.SeekLead = 0.0;
	// Un video che va, assestato da tanto, con lo scarto appena misurato: OverFor e AverageFor dicono da quanto.
	auto State = [](double Clock, double Media, bool bPlaying, double SinceSeek = 10.0, double OverFor = 1.0)
	{
		FVoxVideoState Out;
		Out.Clock = Clock;
		Out.MediaTime = Media;
		Out.bPlaying = bPlaying;
		Out.VideoDuration = 60.0;
		Out.SinceSeek = SinceSeek;
		Out.OverFor = OverFor;
		Out.AverageDrift = Media - Clock;
		Out.AverageFor = 0.5;
		return Out;
	};
	auto Move = [&Follow](const FVoxVideoState& In) { return Follow.Decide(In).Move; };

	TestEqual(TEXT("prima della partenza, fermo"), Move(State(-0.5, 0.0, false)), EVoxVideoMove::Nothing);
	TestEqual(TEXT("prima della partenza, se va si ferma"), Move(State(-0.5, 0.0, true)), EVoxVideoMove::Pause);
	const FVoxVideoDecision Start = Follow.Decide(State(12.3, 0.0, false));
	TestEqual(TEXT("parte"), Start.Move, EVoxVideoMove::Play);
	TestEqual(TEXT("parte dal punto dell'orologio"), Start.Target, 12.3);
	TestEqual(TEXT("a tempo"), Move(State(12.3, 12.33, true)), EVoxVideoMove::Nothing);
	TestEqual(TEXT("indietro: salta"), Move(State(12.3, 12.0, true)), EVoxVideoMove::Seek);
	TestEqual(TEXT("avanti: salta"), Move(State(12.3, 12.6, true)), EVoxVideoMove::Seek);
	TestEqual(TEXT("appena saltato: aspetta"), Move(State(12.3, 12.0, true, 0.2)), EVoxVideoMove::Nothing);
	TestEqual(TEXT("scarto appena visto: aspetta che duri"), Move(State(12.3, 12.0, true, 10.0, 0.05)), EVoxVideoMove::Nothing);
	FVoxVideoState End = State(59.99, 59.9, true);
	TestEqual(TEXT("in fondo al video: si ferma"), Move(End), EVoxVideoMove::Pause);
	FVoxVideoState Unknown = State(100.0, 0.0, false);
	Unknown.VideoDuration = 0.0;
	TestEqual(TEXT("durata ancora ignota: va"), Move(Unknown), EVoxVideoMove::Play);

	// Scarto piccolo ma fisso: 70 ms di media. Dopo mezzo secondo niente; dopo 2 s, un salto.
	FVoxVideoState Slight = State(12.3, 12.23, true, 10.0, 0.0);
	TestEqual(TEXT("70 ms da poco: niente"), Move(Slight), EVoxVideoMove::Nothing);
	Slight.AverageFor = 2.5;
	TestEqual(TEXT("70 ms da 2 s: salta"), Move(Slight), EVoxVideoMove::Seek);
	Slight.AverageDrift = 0.02;
	TestEqual(TEXT("20 ms: va bene così"), Move(Slight), EVoxVideoMove::Nothing);

	Follow.PlayLead = 0.2;
	Follow.SeekLead = 0.1;
	TestEqual(TEXT("salta un filo avanti"), Follow.Decide(State(5.0, 4.0, true)).Target, 5.1);
	TestEqual(TEXT("parte più avanti"), Follow.Decide(State(5.0, 0.0, false)).Target, 5.2);
	TestEqual(TEXT("si parte con gli anticipi misurati su Protron"), FVoxVideoFollow().PlayLead + FVoxVideoFollow().SeekLead, 0.36);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneStartTest, "VoxShow.Scena.Partenza",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneStartTest::RunTest(const FString& Parameters)
{
	// Lo schermo come in AVoxScreen::Tick, a 60 fotogrammi al secondo: il video parte con StartOff di scarto e ci resta
	// finché un salto non lo rimette a posto.
	auto Run = [](double StartOff, FVoxDriftMeter& Meter)
	{
		FVoxVideoFollow Follow;
		double LastSeek = 0.0;
		bool bCorrected = false;
		Meter.OnMove(EVoxVideoMove::Play);
		for (int32 Frame = 0; Frame < 5 * 60; ++Frame)
		{
			const double Now = Frame / 60.0;
			const double Drift = bCorrected ? 0.0 : StartOff;
			Meter.Sample(Now, Drift, true, Now - LastSeek, Follow);
			FVoxVideoState State;
			State.Clock = 10.0 + Now;
			State.MediaTime = State.Clock + Drift;
			State.bPlaying = true;
			State.VideoDuration = 100.0;
			State.SinceSeek = Now - LastSeek;
			Meter.Fill(State, Now);
			const FVoxVideoDecision Decision = Follow.Decide(State);
			Meter.OnMove(Decision.Move);
			if (Decision.Move == EVoxVideoMove::Seek)
			{
				LastSeek = Now;
				bCorrected = true;
			}
		}
		return Follow.PlayLead;
	};
	// Il caso della revisione: 200 ms alla partenza, un salto appena assestato, poi tutto a posto. La partenza resta
	// quella di prima del salto, e la prova la boccia.
	FVoxDriftMeter Late;
	const double ReplayLead = Run(0.2, Late);
	TestTrue(TEXT("la replica recupera metà dello scarto prima del salto"), FMath::IsNearlyEqual(ReplayLead, 0.12, 1e-9));
	FVoxDriftMeter Behind;
	TestTrue(TEXT("ritardo iniziale, anticipo della replica aumentato"), FMath::IsNearlyEqual(Run(-0.2, Behind), 0.32, 1e-9));
	TestEqual(TEXT("un salto solo"), Late.Stats.Seeks, 1);
	TestTrue(TEXT("la partenza è misurata"), Late.Stats.bStartMeasured);
	TestTrue(FString::Printf(TEXT("la partenza è quella prima del salto (%.0f ms)"), Late.Stats.StartDrift * 1000.0),
		FMath::IsNearlyEqual(Late.Stats.StartDrift, 0.2, 1e-9));
	TestTrue(TEXT("dopo il salto a posto"), Late.Stats.Samples > 0 && Late.Stats.MeanAbsDrift() < 1e-9);
	const FString Problem = Late.Stats.Problem(0.04, 0.1, 0.15);
	TestTrue(FString::Printf(TEXT("la prova la boccia: «%s»"), *Problem), Problem.Contains(TEXT("partenza")));

	// Una partenza buona: niente salti, passa.
	FVoxDriftMeter Good;
	TestTrue(TEXT("con la misura intera corregge tutto lo scarto"), FMath::IsNearlyEqual(Run(0.02, Good), 0.2, 1e-9));
	TestEqual(TEXT("senza salti"), Good.Stats.Seeks, 0);
	TestTrue(TEXT("partenza 20 ms"), FMath::IsNearlyEqual(Good.Stats.StartDrift, 0.02, 1e-9));
	TestTrue(FString::Printf(TEXT("passa («%s»)"), *Good.Stats.Problem(0.04, 0.1, 0.15)), Good.Stats.Problem(0.04, 0.1, 0.15).IsEmpty());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneClockTest, "VoxShow.Scena.Orologio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneClockTest::RunTest(const FString& Parameters)
{
	FVoxSceneClock Clock;
	Clock.Restart(10.0, 0.05, 100.0);
	TestTrue(TEXT("prima del primo blocco: ferma alla partenza meno il ritardo"), FMath::IsNearlyEqual(Clock.GetPosition(100.5), 9.95, 1e-9));
	const FVoxSceneClock::FBlock A = Clock.BeginBlock(480);
	TestEqual(TEXT("il primo blocco comincia dalla partenza"), A.First, static_cast<int64>(10 * FVoxPcm::Rate));
	TestTrue(TEXT("il primo blocco conta"), Clock.EndBlock(A, 100.0));
	TestTrue(TEXT("poi l'orologio va"), FMath::IsNearlyEqual(Clock.GetPosition(100.1), 10.05, 1e-9));

	// Il caso della revisione: un blocco si sta calcolando e la scena riparte da un altro punto.
	const FVoxSceneClock::FBlock B = Clock.BeginBlock(480);
	Clock.Restart(30.0, 0.04, 100.2);
	TestFalse(TEXT("il blocco di prima non tocca più l'orologio"), Clock.EndBlock(B, 100.21));
	TestTrue(TEXT("l'orologio resta alla ripartenza"), FMath::IsNearlyEqual(Clock.GetPosition(100.3), 29.96, 1e-9));
	TestTrue(TEXT("con il ritardo nuovo"), FMath::IsNearlyEqual(Clock.GetLatency(), 0.04, 1e-12));
	const FVoxSceneClock::FBlock C = Clock.BeginBlock(480);
	TestEqual(TEXT("il blocco dopo comincia dal punto nuovo"), C.First, static_cast<int64>(30 * FVoxPcm::Rate));
	TestTrue(TEXT("con il suo ritardo"), FMath::IsNearlyEqual(C.Latency, 0.04, 1e-12));
	TestTrue(TEXT("e conta"), Clock.EndBlock(C, 100.22));
	TestTrue(TEXT("da lì l'orologio segue il punto nuovo"), FMath::IsNearlyEqual(Clock.GetPosition(100.22), 29.96, 1e-9));

	// Tanti blocchi su un altro thread mentre la scena riparte di continuo: alla fine l'orologio è sull'ultima partenza.
	std::atomic<bool> bStop { false };
	TFuture<void> Audio = Async(EAsyncExecution::Thread, [&Clock, &bStop]()
	{
		while (!bStop.load())
		{
			const FVoxSceneClock::FBlock Block = Clock.BeginBlock(256);
			FPlatformProcess::Sleep(0.f);
			Clock.EndBlock(Block, FPlatformTime::Seconds());
		}
	});
	double Last = 0.0;
	for (int32 Index = 0; Index < 2000; ++Index)
	{
		Last = 5.0 + (Index % 97) * 0.7;
		Clock.Restart(Last, 0.03, FPlatformTime::Seconds());
	}
	bStop.store(true);
	Audio.Wait();
	const FVoxSceneClock::FBlock After = Clock.BeginBlock(256);
	TestTrue(TEXT("il prossimo blocco viene dall'ultima partenza"), After.First >= FMath::RoundToInt64(Last * FVoxPcm::Rate));
	const double Now = FPlatformTime::Seconds();
	TestTrue(FString::Printf(TEXT("e l'orologio pure (%.3f, partenza %.3f)"), Clock.GetPosition(Now), Last),
		FMath::Abs(Clock.GetPosition(Now) - (Last - 0.03)) < 0.25);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneAnchorTest, "VoxShow.Scena.Aggancio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneAnchorTest::RunTest(const FString& Parameters)
{
	// Compito 021: il cinema fa partire la scena a un istante dell'orologio (lo zero si sente a LocalStart).
	FVoxSceneClock Clock;
	Clock.RestartAt(100.0, 0.05, 98.0);
	TestTrue(TEXT("prima del primo blocco la scena è dove deve essere adesso"), FMath::IsNearlyEqual(Clock.GetPosition(98.0), -2.0, 1e-9));
	// La scheda audio chiede il primo blocco mezzo secondo dopo: il punto si decide lì, non alla richiesta.
	const FVoxSceneClock::FBlock A = Clock.BeginBlock(480, 98.5);
	TestEqual(TEXT("il primo blocco comincia da dove sarà la scena quando si sente"), A.First, FMath::RoundToInt64((98.5 + 0.05 - 100.0) * FVoxPcm::Rate));
	TestTrue(TEXT("il primo blocco conta"), Clock.EndBlock(A, 98.5));
	TestTrue(TEXT("si sente un secondo e mezzo prima dello zero"), FMath::IsNearlyEqual(Clock.GetPosition(98.5), -1.5, 1e-6));
	TestTrue(TEXT("e lo zero arriva all'istante giusto"), FMath::IsNearlyEqual(Clock.GetPosition(100.0), 0.0, 1e-6));
	const FVoxSceneClock::FBlock B = Clock.BeginBlock(480, 98.51);
	TestEqual(TEXT("il blocco dopo segue il primo"), B.First, A.First + 480);

	// Chi entra in corsa: l'istante è passato da un pezzo, la scena parte dal punto in cui sono gli altri.
	Clock.RestartAt(100.0, 0.02, 160.0);
	const FVoxSceneClock::FBlock C = Clock.BeginBlock(256, 160.01);
	TestEqual(TEXT("in corsa: dal secondo giusto"), C.First, FMath::RoundToInt64((160.01 + 0.02 - 100.0) * FVoxPcm::Rate));
	TestTrue(TEXT("conta"), Clock.EndBlock(C, 160.01));
	TestTrue(TEXT("in corsa: l'orologio è con gli altri"), FMath::IsNearlyEqual(Clock.GetPosition(161.0), 61.0, 1e-6));

	// Una ripartenza normale dopo una agganciata non si aggancia più.
	Clock.Restart(5.0, 0.03, 200.0);
	const FVoxSceneClock::FBlock D = Clock.BeginBlock(256, 250.0);
	TestEqual(TEXT("una ripartenza normale parte dal suo punto"), D.First, static_cast<int64>(5 * FVoxPcm::Rate));

	// Il mix suona anche i suoni messi prima dello zero (i bip prima della proiezione).
	FVoxSceneMix Mix;
	Mix.Add({ Constant(4800, 8000), -1.0, 1.f, 0.0 });
	TArray<float> Out;
	Out.SetNumZeroed(480 * FVoxPcm::Channels);
	Mix.Render(-48000 + 100, 480, Out.GetData());
	TestTrue(TEXT("un suono a -1 s si sente a -1 s"), Out[0] > 0.2f);
	Mix.Render(-48000 + 4800 + 10, 480, Out.GetData());
	TestTrue(TEXT("e finisce quando deve"), FMath::Abs(Out[0]) < 1e-6f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneAudioTest, "VoxShow.Scena.Audio",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneAudioTest::RunTest(const FString& Parameters)
{
	const FString Ffmpeg = FVoxVideo::FindFfmpeg(true);
	if (Ffmpeg.IsEmpty())
	{
		AddInfo(TEXT("ffmpeg non c'è su questo PC: decodifica non provata"));
		return true;
	}
	const FString Dir = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Temp/scena-prova")));
	const FString Cache = FPaths::Combine(Dir, TEXT("cache"));
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	IFileManager::Get().MakeDirectory(*Dir, true);
	auto Make = [&Ffmpeg](const FString& Args) -> bool
	{
		int32 Code = -1;
		FString Out;
		FString Err;
		FPlatformProcess::ExecProcess(*Ffmpeg, *(TEXT("-y -hide_banner -loglevel error ") + Args), &Code, &Out, &Err);
		return Code == 0;
	};
	// Le clip dei pack: MP3 mono a 44,1 kHz, OGG stereo a 22 kHz; e un video muto.
	const FString Mp3 = FPaths::Combine(Dir, TEXT("clip.mp3"));
	const FString Ogg = FPaths::Combine(Dir, TEXT("clip.ogg"));
	const FString Mute = FPaths::Combine(Dir, TEXT("muto.ogv"));
	TestTrue(TEXT("MP3 fatto"), Make(FString::Printf(TEXT("-f lavfi -i sine=frequency=440:sample_rate=44100 -t 1.5 -ac 1 %s"), *Q(Mp3))));
	TestTrue(TEXT("OGG fatto"), Make(FString::Printf(TEXT("-f lavfi -i sine=frequency=660:sample_rate=22050 -t 0.75 -ac 2 -c:a libvorbis %s"), *Q(Ogg))));
	TestTrue(TEXT("video muto fatto"), Make(FString::Printf(TEXT("-f lavfi -i testsrc=size=320x240:rate=24 -t 1 -c:v libtheora %s"), *Q(Mute))));

	FVoxPcm Pcm;
	FString Error;
	TestTrue(TEXT("MP3 letto"), FVoxAudio::Load(Mp3, Pcm, Error, nullptr, Cache));
	TestTrue(FString::Printf(TEXT("MP3 dura 1,5 s (%.3f)"), Pcm.Duration()), FMath::Abs(Pcm.Duration() - 1.5) < 0.06);
	int16 Peak = 0;
	for (const int16 Sample : Pcm.Samples)
	{
		Peak = FMath::Max<int16>(Peak, FMath::Abs(Sample));
	}
	TestTrue(TEXT("MP3 suona"), Peak > 1000);
	const FVoxAudioResult Again = FVoxAudio::Decode(Mp3, Cache);
	TestTrue(TEXT("la seconda volta dalla cache"), Again.bOk && Again.bFromCache);

	TestTrue(TEXT("OGG letto"), FVoxAudio::Load(Ogg, Pcm, Error, nullptr, Cache));
	TestTrue(FString::Printf(TEXT("OGG dura 0,75 s (%.3f)"), Pcm.Duration()), FMath::Abs(Pcm.Duration() - 0.75) < 0.06);

	bool bNoAudio = false;
	TestTrue(TEXT("video muto: niente errore"), FVoxAudio::Load(Mute, Pcm, Error, &bNoAudio, Cache));
	TestTrue(TEXT("video muto: niente audio"), bNoAudio && Pcm.Frames() == 0);
	TestTrue(TEXT("video muto, la seconda volta: dalla cache"), FVoxAudio::Decode(Mute, Cache).bFromCache);

	const FVoxAudioResult Missing = FVoxAudio::Decode(FPaths::Combine(Dir, TEXT("non-c-e.mp3")), Cache);
	TestTrue(TEXT("file che manca: errore in italiano"), !Missing.bOk && Missing.Error.Contains(TEXT("non trovato")));
	const FString Broken = FPaths::Combine(Dir, TEXT("rotto.mp3"));
	FFileHelper::SaveStringToFile(TEXT("non sono un mp3"), *Broken);
	const FVoxAudioResult Bad = FVoxAudio::Decode(Broken, Cache);
	TestTrue(FString::Printf(TEXT("file rotto: errore (%s)"), *Bad.Error), !Bad.bOk && Bad.Error.StartsWith(TEXT("ffmpeg")));
	TArray<FString> Parts;
	IFileManager::Get().FindFiles(Parts, *FPaths::Combine(Cache, TEXT("*.part.wav")), true, false);
	TestEqual(TEXT("niente pezzi lasciati"), Parts.Num(), 0);

	// Un WAV scritto da qui si rilegge uguale.
	FVoxPcm Written;
	Written.Samples = { 1, -2, 300, -400, 32767, -32768 };
	const FString Wav = FPaths::Combine(Dir, TEXT("scritto.wav"));
	TestTrue(TEXT("WAV scritto"), Written.SaveWav(Wav));
	FVoxPcm Read;
	TestTrue(TEXT("WAV riletto"), FVoxPcm::LoadWav(Wav, Read, Error));
	TestTrue(TEXT("WAV uguale"), Read.Samples == Written.Samples);
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxScenePrepareTest, "VoxShow.Scena.Preparazione",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxScenePrepareTest::RunTest(const FString& Parameters)
{
	const FString Ffmpeg = FVoxVideo::FindFfmpeg(true);
	if (Ffmpeg.IsEmpty())
	{
		AddInfo(TEXT("ffmpeg non c'è su questo PC: preparazione non provata"));
		return true;
	}
	const FString Dir = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Temp/scena-pack")));
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	IFileManager::Get().MakeDirectory(*Dir, true);
	auto Make = [&Ffmpeg](const FString& Args) -> bool
	{
		int32 Code = -1;
		FString Out;
		FString Err;
		FPlatformProcess::ExecProcess(*Ffmpeg, *(TEXT("-y -hide_banner -loglevel error ") + Args), &Code, &Out, &Err);
		return Code == 0;
	};
	// Un pack finto: video di 4 s con il suo audio (niente musica a parte), due battute, una take lunga.
	FVoxDubPack Pack;
	Pack.Title = TEXT("Prova scena");
	Pack.Key = TEXT("prova-scena");
	Pack.Dir = Dir;
	Pack.VideoPath = FPaths::Combine(Dir, TEXT("dub_video.ogv"));
	TestTrue(TEXT("video fatto"), Make(FString::Printf(TEXT("-f lavfi -i testsrc=size=320x240:rate=24 -f lavfi -i sine=frequency=220:sample_rate=48000 -t 4 -c:v libtheora -c:a libvorbis %s"), *Q(Pack.VideoPath))));
	for (int32 Index = 0; Index < 2; ++Index)
	{
		FVoxPackClip& Clip = Pack.Clips.AddDefaulted_GetRef();
		Clip.Id = FString::Printf(TEXT("%d"), Index + 1);
		Clip.AudioPath = FPaths::Combine(Dir, Clip.Id + TEXT(".wav"));
		Clip.Timestamps = { 0.5 + Index * 2.0 };
		TestTrue(TEXT("clip fatta"), Make(FString::Printf(TEXT("-f lavfi -i sine=frequency=880:sample_rate=48000 -t 1 %s"), *Q(Clip.AudioPath))));
	}
	const FString Take = FPaths::Combine(Dir, TEXT("take.wav"));
	TestTrue(TEXT("take fatta"), Make(FString::Printf(TEXT("-f lavfi -i sine=frequency=330:sample_rate=48000 -t 3 %s"), *Q(Take))));

	FVoxSceneRequest Request;
	Request.Pack = Pack;
	Request.Takes.Add(TEXT("2"), Take);
	const FVoxSceneAssets Assets = FVoxScene::PrepareNow(Request);
	TestTrue(FString::Printf(TEXT("pronta (%s)"), *Assets.Error), Assets.bOk);
	if (!Assets.bOk)
	{
		return false;
	}
	TestEqual(TEXT("due battute"), Assets.Lines, 2);
	TestEqual(TEXT("nessun avviso"), Assets.Warnings.Num(), 0);
	// L'audio del video fa da musica (4 s); la take, lunga 3 s, si ferma a 2,5 + 1 + 0,25 = 3,75 s.
	TestTrue(FString::Printf(TEXT("dura quanto il video (%.2f)"), Assets.Mix->Duration()), FMath::Abs(Assets.Mix->Duration() - 4.0) < 0.06);
	TestTrue(TEXT("video convertito"), Assets.VideoFile.EndsWith(TEXT(".mp4")) && IFileManager::Get().FileExists(*Assets.VideoFile));
	float Frame[2];
	Assets.Mix->Render(static_cast<int64>(3.9 * FVoxPcm::Rate), 1, Frame);
	const float MusicOnly = FMath::Abs(Frame[0]);
	TestTrue(TEXT("a 3,9 s solo la musica (sotto 0,8)"), MusicOnly <= FVoxScene::BackingGain + 1e-3f);

	// La battuta di chi doppia non si sente: resta una sola battuta.
	Request.Muted.Add(TEXT("1"));
	const FVoxSceneAssets Muted = FVoxScene::PrepareNow(Request);
	TestEqual(TEXT("una battuta tolta"), Muted.Lines, 1);

	// Una clip che manca non ferma la scena: avviso.
	Request.Pack.Clips[1].AudioPath = FPaths::Combine(Dir, TEXT("manca.wav"));
	Request.Takes.Reset();
	const FVoxSceneAssets Partial = FVoxScene::PrepareNow(Request);
	TestTrue(TEXT("pronta lo stesso"), Partial.bOk);
	TestEqual(TEXT("un avviso"), Partial.Warnings.Num(), 1);

	// Una take la cui battuta originale non si legge: si ferma dove comincia la battuta dopo, con un avviso (revisione
	// di Astra: prima suonava tutta). La take dura 3 s da 0,5 s; la battuta dopo comincia a 2,5 s, anche se è muta.
	{
		FVoxSceneRequest Orphan;
		Orphan.Pack = Pack;
		Orphan.Pack.Clips[0].AudioPath = FPaths::Combine(Dir, TEXT("manca-anche.wav"));
		Orphan.Takes.Add(TEXT("1"), Take);
		Orphan.Muted.Add(TEXT("2"));
		const FVoxSceneAssets WithTake = FVoxScene::PrepareNow(Orphan);
		FVoxSceneRequest Silent = Orphan;
		Silent.Takes.Reset();
		Silent.Muted.Add(TEXT("1"));
		const FVoxSceneAssets Background = FVoxScene::PrepareNow(Silent);
		if (TestTrue(TEXT("pronte tutte e due"), WithTake.bOk && Background.bOk))
		{
			TestEqual(TEXT("un avviso"), WithTake.Warnings.Num(), 1);
			TestTrue(TEXT("che dice perché"), WithTake.Warnings.Num() == 1 && WithTake.Warnings[0].Contains(TEXT("battuta dopo")));
			auto Differs = [&](double Second)
			{
				TArray<float> X, Y;
				X.SetNumZeroed(480 * FVoxPcm::Channels);
				Y.SetNumZeroed(480 * FVoxPcm::Channels);
				WithTake.Mix->Render(FMath::RoundToInt64(Second * FVoxPcm::Rate), 480, X.GetData());
				Background.Mix->Render(FMath::RoundToInt64(Second * FVoxPcm::Rate), 480, Y.GetData());
				float Most = 0.f;
				for (int32 Index = 0; Index < X.Num(); ++Index)
				{
					Most = FMath::Max(Most, FMath::Abs(X[Index] - Y[Index]));
				}
				return Most > 1e-4f;
			};
			TestTrue(TEXT("a 1,5 s la take si sente"), Differs(1.5));
			TestFalse(TEXT("a 3 s non più: si è fermata a 2,5"), Differs(3.0));
		}
	}
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxScreenReopenTest, "VoxShow.Scena.VideoDaRiaprire",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxScreenReopenTest::RunTest(const FString& Parameters)
{
	// Revisione di Astra (#25): un video che non si è aperto non conta come aperto, anche con lo stesso nome; chi lo
	// vuole (il cinema, a ogni partenza) lo riapre.
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false, TEXT("VoxProvaSchermo"));
	FWorldContext& Context = GEngine->CreateNewWorldContext(EWorldType::Game);
	Context.SetCurrentWorld(World);
	AVoxScreen* Screen = World->SpawnActor<AVoxScreen>(FVector::ZeroVector, FRotator::ZeroRotator);
	if (TestNotNull(TEXT("lo schermo"), Screen))
	{
		const FString Missing = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData"), FGuid::NewGuid().ToString(EGuidFormats::Digits) + TEXT(".mp4"));
		TestFalse(TEXT("prima di aprire niente"), Screen->HasVideo(Missing));
		// Il lettore lo dice da sé: senza il file non apre niente.
		AddExpectedError(TEXT("Failed to validate media source"), EAutomationExpectedErrorFlags::Contains, 1);
		Screen->OpenVideo(Missing, 0.0);
		TestFalse(TEXT("un video che non si apre non è aperto, anche con lo stesso nome"), Screen->HasVideo(Missing));
		TestFalse(TEXT("e nemmeno un altro"), Screen->HasVideo(Missing + TEXT(".altro")));
	}
	GEngine->DestroyWorldContext(World);
	World->DestroyWorld(false);
	return true;
}
