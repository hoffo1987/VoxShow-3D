#include "Take/VoxVoiceOnset.h"

#include "Algo/Sort.h"

// Riga per riga da analysis.js di VoxShow 2D (0.9.6). I conti si fanno in double come in JavaScript e si conservano in
// float dove lì c'è un Float32Array: così i tempi vengono uguali, fotogramma per fotogramma.

namespace
{
	double OnsetGain(double Decibels)
	{
		return FMath::Pow(10.0, Decibels / 20.0);
	}

	// Le correlazioni: lag da 32 a 230 campioni (500–70 Hz a 16 kHz).
	constexpr int32 MinLag = 32;
	constexpr int32 MaxLag = 230;
}

double FVoxVoiceAnalysis::FrameSeconds(int32 Index)
{
	return FMath::Max(0.0, Index * Frame + (Index > 0 ? FrameCenter - Frame : 0.0));
}

TArray<float> FVoxVoiceAnalysis::Resample(TConstArrayView<float> Samples, int32 FromRate, int32 ToRate)
{
	if (FromRate == ToRate)
	{
		return TArray<float>(Samples.GetData(), Samples.Num());
	}
	const double Ratio = static_cast<double>(FromRate) / ToRate;
	const int32 Count = Samples.Num();
	const int32 N = FMath::Max(1, FMath::FloorToInt32(Count / Ratio));
	TArray<float> Out;
	Out.SetNumZeroed(N);
	for (int32 I = 0; I < N; ++I)
	{
		const int32 A = FMath::FloorToInt32(I * Ratio);
		const int32 B = FMath::Min(Count, FMath::Max(A + 1, FMath::FloorToInt32((I + 1) * Ratio)));
		if (B <= A)
		{
			continue;
		}
		double Sum = 0.0;
		for (int32 J = A; J < B; ++J)
		{
			Sum += Samples[J];
		}
		Out[I] = static_cast<float>(Sum / (B - A));
	}
	return Out;
}

FVoxVoiceAnalysis FVoxVoiceAnalysis::Analyze(TConstArrayView<float> Samples)
{
	FVoxVoiceAnalysis An;
	const int32 Count = Samples.Num();
	const int32 N = FMath::Max(1, FMath::Max(0, Count - Window) / Hop + 1);
	An.Frames = N;
	An.Duration = static_cast<double>(Count) / Rate;
	An.Env.SetNumZeroed(N);
	TArray<float> Raw;
	Raw.SetNumZeroed(N);
	TArray<float> X;
	X.SetNumZeroed(Window);

	// Il volume: RMS del fotogramma senza la sua media.
	for (int32 F = 0; F < N; ++F)
	{
		const int32 Off = F * Hop;
		double Mean = 0.0;
		for (int32 I = 0; I < Window; ++I)
		{
			const float V = Off + I < Count ? Samples[Off + I] : 0.f;
			X[I] = V;
			Mean += V;
		}
		Mean /= Window;
		double Sum = 0.0;
		for (int32 I = 0; I < Window; ++I)
		{
			X[I] = static_cast<float>(X[I] - Mean);
			Sum += static_cast<double>(X[I]) * X[I];
		}
		An.Env[F] = static_cast<float>(FMath::Sqrt(Sum / Window));
		if (An.Env[F] > An.MaxEnv)
		{
			An.MaxEnv = An.Env[F];
		}
	}

	// L'intonazione: autocorrelazione normalizzata (70–500 Hz), solo dove c'è voce.
	const double Gate = FMath::Max(An.MaxEnv * 0.12, 0.004);
	float Corr[MaxLag + 2] = {};
	for (int32 F = 0; F < N; ++F)
	{
		if (An.Env[F] < Gate)
		{
			continue;
		}
		const int32 Off = F * Hop;
		double R0 = 0.0;
		for (int32 I = 0; I < Window; ++I)
		{
			const float V = Off + I < Count ? Samples[Off + I] : 0.f;
			X[I] = V;
			R0 += static_cast<double>(V) * V;
		}
		if (R0 <= 0.0)
		{
			continue;
		}
		double Best = 0.0;
		int32 BestLag = 0;
		for (int32 Lag = MinLag; Lag <= MaxLag; ++Lag)
		{
			double S = 0.0;
			for (int32 I = 0; I < Window - Lag; ++I)
			{
				S += static_cast<double>(X[I]) * X[I + Lag];
			}
			const double R = S / (R0 * (static_cast<double>(Window - Lag) / Window));
			Corr[Lag] = static_cast<float>(R);
			if (R > Best)
			{
				Best = R;
				BestLag = Lag;
			}
		}
		if (Best > 0.5)
		{
			// Evita l'ottava sotto: il primo picco quasi massimo.
			for (int32 Lag = MinLag + 1; Lag < BestLag; ++Lag)
			{
				if (Corr[Lag] >= Best * 0.9 && Corr[Lag] >= Corr[Lag - 1] && Corr[Lag] >= Corr[Lag + 1])
				{
					BestLag = Lag;
					break;
				}
			}
			// Interpolazione parabolica: meglio del singolo campione.
			double LagF = BestLag;
			if (BestLag > MinLag && BestLag < MaxLag)
			{
				const double Y0 = Corr[BestLag - 1];
				const double Y1 = Corr[BestLag];
				const double Y2 = Corr[BestLag + 1];
				const double Den = Y0 - 2.0 * Y1 + Y2;
				if (FMath::Abs(Den) > 1e-9)
				{
					LagF = BestLag + FMath::Clamp((0.5 * (Y0 - Y2)) / Den, -0.5, 0.5);
				}
			}
			Raw[F] = static_cast<float>(Rate / LagF);
		}
	}

	// Mediana a 5 per togliere i salti isolati.
	An.Pitch.SetNumZeroed(N);
	TArray<float> Voiced;
	for (int32 F = 0; F < N; ++F)
	{
		if (Raw[F] > 0.f)
		{
			float Near[5];
			int32 Num = 0;
			for (int32 K = -2; K <= 2; ++K)
			{
				const int32 Q = F + K;
				if (Q >= 0 && Q < N && Raw[Q] > 0.f)
				{
					Near[Num++] = Raw[Q];
				}
			}
			if (Num >= 3)
			{
				Algo::Sort(TArrayView<float>(Near, Num));
				An.Pitch[F] = Near[Num >> 1];
			}
		}
		if (An.Pitch[F] > 0.f)
		{
			Voiced.Add(An.Pitch[F]);
		}
	}
	Voiced.Sort();
	An.Median = Voiced.Num() > 0 ? Voiced[Voiced.Num() >> 1] : 0.f;

	const double Threshold = FMath::Max(An.MaxEnv * 0.1, 0.003);
	int32 On = 0;
	while (On < N - 1 && An.Env[On] < Threshold)
	{
		++On;
	}
	An.On = On;
	// L'istante reale dell'attacco: il fotogramma On è centrato 16 ms dopo il suo inizio.
	An.OnsetSec = FrameSeconds(On);
	return An;
}

int32 FVoxVoiceAnalysis::VoicedAnchor() const
{
	// Il primo tratto sostenuto (60 ms su 120) sopra -20 dB dal picco e con almeno 30 ms intonati: respiri, schiocchi e
	// clic non la fanno scattare.
	const double Threshold = MaxEnv * 0.1;
	for (int32 F = 0; F < Frames - 4; ++F)
	{
		if (Env[F] < Threshold)
		{
			continue;
		}
		int32 Loud = 0;
		int32 Voiced = 0;
		for (int32 Q = F; Q < FMath::Min(Frames, F + 12); ++Q)
		{
			Loud += Env[Q] >= Threshold ? 1 : 0;
			Voiced += Pitch[Q] > 0.f ? 1 : 0;
		}
		if (Loud >= 6 && Voiced >= 3)
		{
			return F;
		}
	}
	return INDEX_NONE;
}

double FVoxVoiceAnalysis::VoiceOnset() const
{
	const int32 F = VoicedAnchor();
	return F >= 0 ? FrameSeconds(F) : OnsetSec;
}

double FVoxVoiceAnalysis::VoiceStart(double MaxBack, bool bPhrases) const
{
	// Dall'ancora intonata si torna indietro finché la voce continua: tratti forti (fino a -16 dB dal picco, anche senza
	// intonazione: grida e voce roca) separati da meno di 80 ms di silenzio e da meno di 250 ms di voce debole; poi la
	// rampa d'attacco (al massimo 100 ms, 10 dB sopra il fondo che la precede). Mai più tardi dell'ancora.
	if (Frames <= 0 || Env.Num() < Frames)
	{
		return 0.0;
	}
	const int32 Anchor = VoicedAnchor();
	const int32 A = Anchor >= 0 ? Anchor : On;
	const double Peak = MaxEnv;
	const bool bLimited = MaxBack < TNumericLimits<double>::Max();
	const int64 Limit = bLimited ? FMath::FloorToInt64(MaxBack / Frame + 0.5) : TNumericLimits<int64>::Max();
	TArray<float> Sorted = Env;
	Sorted.Sort();
	const double Background = Sorted[FMath::FloorToInt32(Sorted.Num() * 0.1)];
	const double Strong = Peak * OnsetGain(-16.0);
	const double Quiet = FMath::Max(Peak * OnsetGain(-30.0), Background * OnsetGain(6.0));
	auto Walk = [this, A, Limit, Strong, Quiet](int32 From)
	{
		int32 Start = From;
		int32 Weak = 0;
		int32 Silent = 0;
		for (int32 F = From - 1; F >= 0 && A - F <= Limit; --F)
		{
			const double E = Env[F];
			if (E >= Strong)
			{
				Start = F;
				Weak = 0;
				Silent = 0;
				continue;
			}
			++Weak;
			Silent = E < Quiet ? Silent + 1 : 0;
			if (Silent > 8 || Weak > 25)
			{
				break;
			}
		}
		return Start;
	};
	int32 Start = Walk(A);
	for (int32 Jump = 0; bPhrases && Jump < 4; ++Jump)
	{
		int32 Found = INDEX_NONE;
		for (int32 F = Start - 1; F >= 11 && Start - F <= 60 && A - F <= Limit; --F)
		{
			if (Env[F] < Strong)
			{
				continue;
			}
			int32 Loud = 0;
			for (int32 Q = F - 11; Q <= F; ++Q)
			{
				Loud += Env[Q] >= Strong ? 1 : 0;
			}
			if (Loud >= 6)
			{
				Found = F;
				break;
			}
		}
		if (Found < 0)
		{
			break;
		}
		Start = Walk(Found);
	}
	double Floor = TNumericLimits<double>::Max();
	for (int32 F = FMath::Max(0, Start - 15); F < Start; ++F)
	{
		Floor = FMath::Min<double>(Floor, Env[F]);
	}
	const double Low = FMath::Max(Peak * OnsetGain(-32.0), (Floor < TNumericLimits<double>::Max() ? Floor : 0.0) * OnsetGain(10.0));
	// La rampa passa sopra una valle di 20 ms (un grido che riprende fiato).
	const int32 RampFrom = Start;
	int32 Dip = 0;
	for (int32 F = RampFrom - 1; F >= 0 && RampFrom - F <= 10 && A - F <= Limit; --F)
	{
		if (Env[F] >= Low)
		{
			Start = F;
			Dip = 0;
		}
		else if (++Dip > 2)
		{
			break;
		}
	}
	return FrameSeconds(Start);
}
