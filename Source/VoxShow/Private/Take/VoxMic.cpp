#include "Take/VoxMic.h"

#include "AudioCaptureCore.h"

namespace
{
	// Prima del primo blocco del microfono: si sa solo quando è cominciata la registrazione.
	constexpr double NoSampleYet = TNumericLimits<double>::Max();
}

FVoxMic::FVoxMic() = default;

FVoxMic::~FVoxMic()
{
	Close();
}

bool FVoxMic::Open(FString& OutError)
{
	Close();
	TUniquePtr<Audio::FAudioCapture> NewCapture = MakeUnique<Audio::FAudioCapture>();
	Audio::FCaptureDeviceInfo Info;
	if (!NewCapture->GetCaptureDeviceInfo(Info, Audio::DefaultDeviceIndex))
	{
		OutError = TEXT("nessun microfono: collegane uno o sceglilo nelle impostazioni audio di Windows");
		return false;
	}
	Audio::FAudioCaptureDeviceParams Params;
	Params.DeviceIndex = Audio::DefaultDeviceIndex;
	Params.PCMAudioEncoding = Audio::EPCMAudioEncoding::FLOATING_POINT_32;
	const bool bOpened = NewCapture->OpenAudioCaptureStream(Params,
		[this](const void* InAudio, int32 Frames, int32 Channels, int32, double, bool)
		{
			OnAudio(static_cast<const float*>(InAudio), Frames, Channels);
		}, 480);
	if (!bOpened)
	{
		OutError = FString::Printf(TEXT("il microfono «%s» non si apre: forse lo usa un altro programma in modo esclusivo"), *Info.DeviceName);
		return false;
	}
	SampleRate = NewCapture->GetSampleRate() > 0 ? NewCapture->GetSampleRate() : Info.PreferredSampleRate;
	DeviceName = Info.DeviceName;
	bFake = false;
	Capture = MoveTemp(NewCapture);
	if (!Capture->StartStream())
	{
		Close();
		OutError = FString::Printf(TEXT("il microfono «%s» non parte"), *Info.DeviceName);
		return false;
	}
	return true;
}

void FVoxMic::OpenFake(TFunction<TArray<float>(double FirstSampleTime, int32 Count)> Voice, int32 InSampleRate)
{
	Close();
	FScopeLock Guard(&Lock);
	FakeVoice = MoveTemp(Voice);
	SampleRate = InSampleRate;
	DeviceName = TEXT("microfono finto");
	bFake = true;
}

void FVoxMic::Close()
{
	bRecording.store(false);
	if (Capture.IsValid())
	{
		// Ferma il thread del microfono prima di lasciare la classe: le sue chiamate usano this.
		Capture->AbortStream();
		Capture.Reset();
	}
	FScopeLock Guard(&Lock);
	bFake = false;
	FakeVoice = nullptr;
	Recorded.Reset();
}

bool FVoxMic::IsOpen() const
{
	return bFake || (Capture.IsValid() && Capture->IsStreamOpen());
}

bool FVoxMic::Start()
{
	if (!IsOpen() || SampleRate <= 0)
	{
		return false;
	}
	FScopeLock Guard(&Lock);
	Recorded.Reset();
	StartTime = FPlatformTime::Seconds();
	FirstSampleTime = bFake ? StartTime : NoSampleYet;
	Peak.store(0.f);
	bRecording.store(true);
	return true;
}

TArray<float> FVoxMic::Stop(double& OutFirstSampleTime)
{
	FScopeLock Guard(&Lock);
	bRecording.store(false);
	if (bFake)
	{
		// Quello che il microfono finto ha «detto» da Start a adesso.
		const int32 Count = FMath::Max(0, FMath::RoundToInt32((FPlatformTime::Seconds() - StartTime) * SampleRate));
		Recorded = FakeVoice ? FakeVoice(StartTime, Count) : TArray<float>();
		Recorded.SetNumZeroed(Count);
	}
	OutFirstSampleTime = FirstSampleTime < NoSampleYet ? FirstSampleTime : StartTime;
	TArray<float> Out = MoveTemp(Recorded);
	Recorded.Reset();
	return Out;
}

double FVoxMic::GetRecordedSeconds() const
{
	if (!bRecording.load() || SampleRate <= 0)
	{
		return 0.0;
	}
	if (bFake)
	{
		return FPlatformTime::Seconds() - StartTime;
	}
	FScopeLock Guard(&Lock);
	return static_cast<double>(Recorded.Num()) / SampleRate;
}

float FVoxMic::TakePeak()
{
	// Il microfono finto non ha un volume dal vivo.
	return bFake ? 0.f : Peak.exchange(0.f);
}

void FVoxMic::OnAudio(const float* InAudio, int32 Frames, int32 Channels)
{
	if (!InAudio || Frames <= 0 || Channels <= 0)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	float BlockPeak = 0.f;
	{
		FScopeLock Guard(&Lock);
		const bool bKeep = bRecording.load();
		if (bKeep)
		{
			Recorded.Reserve(Recorded.Num() + Frames);
		}
		for (int32 Frame = 0; Frame < Frames; ++Frame)
		{
			float Sum = 0.f;
			for (int32 Channel = 0; Channel < Channels; ++Channel)
			{
				Sum += InAudio[Frame * Channels + Channel];
			}
			const float Mono = Sum / Channels;
			BlockPeak = FMath::Max(BlockPeak, FMath::Abs(Mono));
			if (bKeep)
			{
				Recorded.Add(Mono);
			}
		}
		if (bKeep && SampleRate > 0)
		{
			// L'ultimo campione è appena arrivato: il primo è di tanti campioni prima. I blocchi arrivano a volte in
			// ritardo, mai in anticipo: la stima più presto è la più vicina al vero.
			FirstSampleTime = FMath::Min(FirstSampleTime, Now - static_cast<double>(Recorded.Num()) / SampleRate);
		}
	}
	float Old = Peak.load();
	while (BlockPeak > Old && !Peak.compare_exchange_weak(Old, BlockPeak))
	{
	}
}
