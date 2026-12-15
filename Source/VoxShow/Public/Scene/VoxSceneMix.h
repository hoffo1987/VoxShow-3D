#pragma once

#include "CoreMinimal.h"
#include "Packs/VoxAudio.h"

/** Un suono messo nella scena: la musica dall'inizio, una battuta al suo tempo. */
struct FVoxMixTrack
{
	TSharedPtr<const FVoxPcm, ESPMode::ThreadSafe> Pcm;
	/** Secondi della scena in cui comincia. */
	double At = 0.0;
	float Gain = 1.f;
	/** Più di così non suona, e chiude con 60 ms di dissolvenza (una take non sborda nella battuta dopo); 0 = tutto. */
	double MaxDuration = 0.0;
};

/**
 * Il suono di una scena: musica, battute originali e take messe ai loro tempi e sommate. Si legge da qualunque punto,
 * a blocchi, come fa la scheda audio. È il mix di WatchPlayer.start di VoxShow 2D (watch.js) senza Web Audio: lo stesso
 * mix suona nella stanza di doppiaggio e al cinema, e fa da orologio al video.
 */
class VOXSHOW_API FVoxSceneMix
{
public:
	static constexpr double FadeSeconds = 0.06;

	void Add(const FVoxMixTrack& Track);
	int32 Num() const { return Tracks.Num(); }

	/** Dove finisce l'ultimo suono, in secondi. */
	double Duration() const;

	/**
	 * Scrive in Out Frames fotogrammi stereo (float, canali alternati) a partire dal fotogramma StartFrame della scena,
	 * a 48 kHz. Prima dello zero e dopo la fine c'è silenzio. Il risultato resta tra -1 e 1.
	 */
	void Render(int64 StartFrame, int32 Frames, float* Out) const;

private:
	struct FPlaced
	{
		FVoxMixTrack Track;
		int64 StartFrame = 0;
		int64 Length = 0;
		int64 FadeFrames = 0;
	};
	TArray<FPlaced> Tracks;
};
