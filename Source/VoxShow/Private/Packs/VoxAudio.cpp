#include "Packs/VoxAudio.h"

#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Packs/VoxVideo.h"

#include <atomic>

namespace
{
	uint32 ReadU32(const uint8* Data)
	{
		return Data[0] | (Data[1] << 8) | (Data[2] << 16) | (static_cast<uint32>(Data[3]) << 24);
	}

	uint16 ReadU16(const uint8* Data)
	{
		return static_cast<uint16>(Data[0] | (Data[1] << 8));
	}

	void WriteU32(TArray<uint8>& Out, uint32 Value)
	{
		for (int32 Shift = 0; Shift < 32; Shift += 8)
		{
			Out.Add(static_cast<uint8>((Value >> Shift) & 0xFF));
		}
	}

	void WriteU16(TArray<uint8>& Out, uint16 Value)
	{
		Out.Add(static_cast<uint8>(Value & 0xFF));
		Out.Add(static_cast<uint8>(Value >> 8));
	}

	void WriteTag(TArray<uint8>& Out, const char* Tag)
	{
		Out.Append(reinterpret_cast<const uint8*>(Tag), 4);
	}
}

bool FVoxPcm::LoadWav(const FString& File, FVoxPcm& Out, FString& OutError)
{
	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *File, FILEREAD_Silent))
	{
		OutError = FString::Printf(TEXT("non riesco a leggere %s"), *File);
		return false;
	}
	if (Bytes.Num() < 12 || FMemory::Memcmp(Bytes.GetData(), "RIFF", 4) != 0 || FMemory::Memcmp(Bytes.GetData() + 8, "WAVE", 4) != 0)
	{
		OutError = FString::Printf(TEXT("%s non è un WAV"), *FPaths::GetCleanFilename(File));
		return false;
	}
	bool bFormatOk = false;
	int64 At = 12;
	while (At + 8 <= Bytes.Num())
	{
		const uint8* Chunk = Bytes.GetData() + At;
		const int64 Size = ReadU32(Chunk + 4);
		const int64 Body = At + 8;
		if (FMemory::Memcmp(Chunk, "fmt ", 4) == 0 && Body + 16 <= Bytes.Num())
		{
			const uint16 Format = ReadU16(Bytes.GetData() + Body);
			const uint16 WavChannels = ReadU16(Bytes.GetData() + Body + 2);
			const uint32 WavRate = ReadU32(Bytes.GetData() + Body + 4);
			const uint16 Bits = ReadU16(Bytes.GetData() + Body + 14);
			// 1 = PCM; 0xFFFE = WAVE_FORMAT_EXTENSIBLE, che ffmpeg usa con più di due canali
			bFormatOk = (Format == 1 || Format == 0xFFFE) && WavChannels == FVoxPcm::Channels && WavRate == FVoxPcm::Rate && Bits == 16;
			if (!bFormatOk)
			{
				OutError = FString::Printf(TEXT("%s: formato %u, %u canali, %u Hz, %u bit invece di PCM stereo 48 kHz 16 bit"),
					*FPaths::GetCleanFilename(File), Format, WavChannels, WavRate, Bits);
				return false;
			}
		}
		else if (FMemory::Memcmp(Chunk, "data", 4) == 0)
		{
			if (!bFormatOk)
			{
				OutError = FString::Printf(TEXT("%s: i dati prima del formato"), *FPaths::GetCleanFilename(File));
				return false;
			}
			const int64 Available = FMath::Min<int64>(Size, Bytes.Num() - Body);
			const int64 Count = Available / sizeof(int16) / FVoxPcm::Channels * FVoxPcm::Channels;
			Out.Samples.SetNumUninitialized(Count);
			FMemory::Memcpy(Out.Samples.GetData(), Bytes.GetData() + Body, Count * sizeof(int16));
			return true;
		}
		At = Body + Size + (Size & 1);
	}
	OutError = FString::Printf(TEXT("%s: niente dati audio"), *FPaths::GetCleanFilename(File));
	return false;
}

bool FVoxPcm::SaveWav(const FString& File) const
{
	TArray<uint8> Out;
	const uint32 DataBytes = Samples.Num() * sizeof(int16);
	WriteTag(Out, "RIFF");
	WriteU32(Out, 36 + DataBytes);
	WriteTag(Out, "WAVE");
	WriteTag(Out, "fmt ");
	WriteU32(Out, 16);
	WriteU16(Out, 1);
	WriteU16(Out, Channels);
	WriteU32(Out, Rate);
	WriteU32(Out, Rate * Channels * sizeof(int16));
	WriteU16(Out, Channels * sizeof(int16));
	WriteU16(Out, 16);
	WriteTag(Out, "data");
	WriteU32(Out, DataBytes);
	Out.Append(reinterpret_cast<const uint8*>(Samples.GetData()), DataBytes);
	return FFileHelper::SaveArrayToFile(Out, *File);
}

FString FVoxAudio::DefaultCacheDir()
{
	return FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Cache"), TEXT("Audio")));
}

FVoxAudioResult FVoxAudio::Decode(const FString& Source, const FString& InCacheDir, const FString& InFfmpeg)
{
	FVoxAudioResult Result;
	if (!IFileManager::Get().FileExists(*Source))
	{
		Result.Error = FString::Printf(TEXT("suono del pack non trovato: %s"), *Source);
		return Result;
	}
	const FString CacheDir = InCacheDir.IsEmpty() ? DefaultCacheDir() : FPaths::ConvertRelativePathToFull(InCacheDir);
	IFileManager::Get().MakeDirectory(*CacheDir, true);
	const FString Hash = FVoxVideo::HashFile(Source);
	if (Hash.IsEmpty())
	{
		Result.Error = FString::Printf(TEXT("non riesco a leggere %s"), *Source);
		return Result;
	}
	// Il nome dice anche la ricetta: se cambia, i vecchi file non valgono più.
	const FString Base = Hash.Left(40) + TEXT("_48k16s");
	const FString Wav = FPaths::Combine(CacheDir, Base + TEXT(".wav"));
	const FString Mute = FPaths::Combine(CacheDir, Base + TEXT(".muto"));
	if (IFileManager::Get().FileExists(*Mute))
	{
		Result.bOk = true;
		Result.bNoAudio = true;
		Result.bFromCache = true;
		return Result;
	}
	if (IFileManager::Get().FileSize(*Wav) > 44)
	{
		Result.bOk = true;
		Result.bFromCache = true;
		Result.File = Wav;
		return Result;
	}
	const FString Ffmpeg = InFfmpeg.IsEmpty() ? FVoxVideo::FindFfmpeg() : InFfmpeg;
	if (!IFileManager::Get().FileExists(*Ffmpeg))
	{
		Result.Error = FVoxVideo::MissingFfmpegMessage();
		return Result;
	}
	// Due clip con lo stesso suono possono essere preparate insieme: ognuna scrive il suo pezzo, vince l'ultima.
	static std::atomic<uint32> PartNumber { 0 };
	const FString Part = FPaths::Combine(CacheDir, FString::Printf(TEXT("%s.%u-%u.part.wav"), *Base,
		FPlatformProcess::GetCurrentProcessId(), PartNumber.fetch_add(1)));
	// -map 0:a:0? prende il primo audio se c'è: un video senza audio dà un file senza stream, e ffmpeg lo rifiuta.
	const FString Params = FString::Printf(TEXT("-y -hide_banner -loglevel error -nostdin -i %s -map 0:a:0? -vn -sn -dn ")
		TEXT("-ac 2 -ar 48000 -c:a pcm_s16le -f wav %s"), *FVoxVideo::QuotePath(Source), *FVoxVideo::QuotePath(Part));
	FString Log;
	const FString Error = FVoxVideo::RunFfmpeg(Ffmpeg, Params, 120.0, &Log);
	if (!Error.IsEmpty())
	{
		IFileManager::Get().Delete(*Part, false, true, true);
		if (Log.Contains(TEXT("does not contain any stream")))
		{
			FFileHelper::SaveStringToFile(TEXT(""), *Mute);
			Result.bOk = true;
			Result.bNoAudio = true;
			return Result;
		}
		Result.Error = Error;
		return Result;
	}
	if (!IFileManager::Get().Move(*Wav, *Part, true, true))
	{
		IFileManager::Get().Delete(*Part, false, true, true);
		Result.Error = FString::Printf(TEXT("non riesco a salvare il suono in %s"), *CacheDir);
		return Result;
	}
	Result.bOk = true;
	Result.File = Wav;
	return Result;
}

bool FVoxAudio::Load(const FString& Source, FVoxPcm& Out, FString& OutError, bool* bOutNoAudio, const FString& CacheDir)
{
	const FVoxAudioResult Result = Decode(Source, CacheDir);
	if (bOutNoAudio)
	{
		*bOutNoAudio = Result.bNoAudio;
	}
	if (!Result.bOk)
	{
		OutError = Result.Error;
		return false;
	}
	if (Result.bNoAudio)
	{
		Out.Samples.Reset();
		return true;
	}
	return FVoxPcm::LoadWav(Result.File, Out, OutError);
}
