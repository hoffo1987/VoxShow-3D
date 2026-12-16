#pragma once

#include "CoreMinimal.h"

#include <atomic>

namespace Audio
{
	class FAudioCapture;
}

/**
 * Il microfono della take, fuori dalla chat vocale (decisione 22): il microfono di sistema alla sua frequenza (quasi
 * sempre 48 kHz), mono. La chat vocale continua a usare il suo: Windows dà lo stesso microfono a tutti e due.
 *
 * Per le prove c'è il microfono finto: a Stop chiede a chi prova il suono di quello che si è «detto» da Start, quanto
 * è durato e da quando: così può mettere la voce dove la direbbe chi sente la scena.
 */
class VOXSHOW_API FVoxMic
{
public:
	FVoxMic();
	~FVoxMic();

	/** Apre il microfono di sistema (resta aperto fino a Close: la spia di Windows lo dice). */
	bool Open(FString& OutError);
	/** Il microfono finto: Voice(primo campione in FPlatformTime, quanti campioni) dà la registrazione, mono. */
	void OpenFake(TFunction<TArray<float>(double FirstSampleTime, int32 Count)> Voice, int32 SampleRate);
	void Close();

	bool IsOpen() const;
	bool IsFake() const { return bFake; }
	FString GetDeviceName() const { return DeviceName; }
	int32 GetSampleRate() const { return SampleRate; }

	/** Comincia a tenere quello che arriva. */
	bool Start();
	bool IsRecording() const { return bRecording.load(); }
	/** Smette e dà la registrazione; OutFirstSampleTime: quando è stato preso il primo campione (FPlatformTime). */
	TArray<float> Stop(double& OutFirstSampleTime);
	/** Quanti secondi sono stati registrati finora. */
	double GetRecordedSeconds() const;
	/** Il picco da dopo l'ultima lettura (0–1), per vedere che il microfono sente. */
	float TakePeak();

private:
	void OnAudio(const float* Audio, int32 Frames, int32 Channels);

	TUniquePtr<Audio::FAudioCapture> Capture;
	mutable FCriticalSection Lock;
	TArray<float> Recorded;
	double FirstSampleTime = 0.0;
	double StartTime = 0.0;
	int32 SampleRate = 0;
	FString DeviceName;
	std::atomic<bool> bRecording { false };
	std::atomic<float> Peak { 0.f };
	bool bFake = false;
	TFunction<TArray<float>(double, int32)> FakeVoice;
};
