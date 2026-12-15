#include "Scene/VoxSceneMix.h"

void FVoxSceneMix::Add(const FVoxMixTrack& Track)
{
	if (!Track.Pcm.IsValid() || Track.Pcm->Frames() == 0)
	{
		return;
	}
	FPlaced Placed;
	Placed.Track = Track;
	Placed.StartFrame = FMath::RoundToInt64(Track.At * FVoxPcm::Rate);
	Placed.Length = Track.Pcm->Frames();
	if (Track.MaxDuration > 0.0)
	{
		const int64 Max = FMath::RoundToInt64(Track.MaxDuration * FVoxPcm::Rate);
		if (Max < Placed.Length)
		{
			Placed.Length = Max;
			Placed.FadeFrames = FMath::Min<int64>(Max, FMath::RoundToInt64(FadeSeconds * FVoxPcm::Rate));
		}
	}
	Tracks.Add(MoveTemp(Placed));
}

double FVoxSceneMix::Duration() const
{
	int64 End = 0;
	for (const FPlaced& Placed : Tracks)
	{
		End = FMath::Max(End, Placed.StartFrame + Placed.Length);
	}
	return static_cast<double>(End) / FVoxPcm::Rate;
}

void FVoxSceneMix::Render(int64 StartFrame, int32 Frames, float* Out) const
{
	FMemory::Memzero(Out, sizeof(float) * Frames * FVoxPcm::Channels);
	const int64 EndFrame = StartFrame + Frames;
	constexpr float Scale = 1.f / 32768.f;
	for (const FPlaced& Placed : Tracks)
	{
		const int64 From = FMath::Max(StartFrame, Placed.StartFrame);
		const int64 To = FMath::Min(EndFrame, Placed.StartFrame + Placed.Length);
		if (From >= To)
		{
			continue;
		}
		const int16* Source = Placed.Track.Pcm->Samples.GetData();
		const float Gain = Placed.Track.Gain * Scale;
		const int64 FadeStart = Placed.Length - Placed.FadeFrames;
		for (int64 Frame = From; Frame < To; ++Frame)
		{
			const int64 Local = Frame - Placed.StartFrame;
			float FrameGain = Gain;
			if (Placed.FadeFrames > 0 && Local >= FadeStart)
			{
				FrameGain *= static_cast<float>(Placed.Length - Local) / static_cast<float>(Placed.FadeFrames);
			}
			float* Dest = Out + (Frame - StartFrame) * FVoxPcm::Channels;
			const int16* Src = Source + Local * FVoxPcm::Channels;
			Dest[0] += Src[0] * FrameGain;
			Dest[1] += Src[1] * FrameGain;
		}
	}
	for (int32 Index = 0; Index < Frames * FVoxPcm::Channels; ++Index)
	{
		Out[Index] = FMath::Clamp(Out[Index], -1.f, 1.f);
	}
}
