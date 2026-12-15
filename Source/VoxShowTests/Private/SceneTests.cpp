#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Packs/VoxAudio.h"
#include "Packs/VoxVideo.h"
#include "Scene/VoxScene.h"
#include "Scene/VoxSceneMix.h"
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
	IFileManager::Get().DeleteDirectory(*Dir, false, true);
	return true;
}
