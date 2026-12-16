#include "Packs/VoxPacks.h"

#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Async/ParallelFor.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Packs/VoxGodotConfig.h"

#include <limits>

namespace
{
	// Priorità WAV > MP3 > OGG, come AUDIO_EXT di packs.js.
	const TCHAR* const AudioExt[] = { TEXT(".wav"), TEXT(".mp3"), TEXT(".ogg") };
	const TCHAR* const ImageExt[] = { TEXT(".png"), TEXT(".jpg"), TEXT(".jpeg"), TEXT(".webp") };

	bool IsIgnored(const FString& Name)
	{
		const FString Lower = Name.ToLower();
		return Lower == TEXT("__macosx") || Lower == TEXT(".ds_store") || Lower == TEXT("thumbs.db") || Lower == TEXT("desktop.ini");
	}

	/** Gli spazi che toglie String.prototype.trim in JavaScript. */
	bool IsTrimSpace(TCHAR C)
	{
		return C == 0x09 || C == 0x0A || C == 0x0B || C == 0x0C || C == 0x0D || C == 0x20 || C == 0xA0 || C == 0x1680
			|| (C >= 0x2000 && C <= 0x200A) || C == 0x2028 || C == 0x2029 || C == 0x202F || C == 0x205F || C == 0x3000
			|| C == 0xFEFF;
	}

	FString JsTrim(const FString& Text)
	{
		int32 Start = 0;
		int32 End = Text.Len();
		while (Start < End && IsTrimSpace(Text[Start])) ++Start;
		while (End > Start && IsTrimSpace(Text[End - 1])) --End;
		return Text.Mid(Start, End - Start);
	}

	/** Nome in minuscolo -> nome vero, dei file di una cartella. */
	using FLowerMap = TMap<FString, FString>;

	const FString* Pick(const FLowerMap& Lower, const FString& Base, TArrayView<const TCHAR* const> Exts)
	{
		for (const TCHAR* Ext : Exts)
		{
			if (const FString* Hit = Lower.Find((Base + Ext).ToLower()))
			{
				return Hit;
			}
		}
		return nullptr;
	}

	FString FindName(const FLowerMap& Lower, const FString& Name)
	{
		const FString* Hit = Lower.Find(Name.ToLower());
		return Hit ? *Hit : FString();
	}

	bool ReadText(const FString& Path, FString& Out)
	{
		return FFileHelper::LoadFileToString(Out, *Path);
	}

	/** asStringArray di packs.js. */
	TArray<FString> AsStringArray(const TSharedPtr<FJsonValue>& Value)
	{
		TArray<FString> Out;
		if (!Value.IsValid())
		{
			return Out;
		}
		if (Value->Type == EJson::Array)
		{
			for (const TSharedPtr<FJsonValue>& Item : Value->AsArray())
			{
				if (!Item.IsValid() || Item->Type == EJson::Null)
				{
					continue;
				}
				const FString Text = JsTrim(FVoxGodotConfig::ToJsString(Item));
				if (!Text.IsEmpty())
				{
					Out.Add(Text);
				}
			}
		}
		else if (Value->Type == EJson::String)
		{
			const FString Text = JsTrim(Value->AsString());
			if (!Text.IsEmpty())
			{
				Out.Add(Text);
			}
		}
		return Out;
	}

	/** asNumberArray di packs.js: i numeri finiti e non negativi, in ordine. */
	TArray<double> AsNumberArray(const TSharedPtr<FJsonValue>& Value)
	{
		TArray<TSharedPtr<FJsonValue>> Items;
		if (Value.IsValid() && Value->Type == EJson::Array)
		{
			Items = Value->AsArray();
		}
		else if (Value.IsValid() && Value->Type != EJson::Null)
		{
			Items.Add(Value);
		}
		TArray<double> Out;
		for (const TSharedPtr<FJsonValue>& Item : Items)
		{
			const double Number = FVoxPacks::JsNumber(Item);
			if (FMath::IsFinite(Number) && Number >= 0.0)
			{
				Out.Add(Number);
			}
		}
		Out.Sort();
		return Out;
	}

	FString StringField(const TSharedPtr<FJsonObject>& Object, const TCHAR* Name, bool* bOutIsString = nullptr)
	{
		const TSharedPtr<FJsonValue> Value = Object.IsValid() ? Object->TryGetField(Name) : nullptr;
		const bool bIsString = Value.IsValid() && Value->Type == EJson::String;
		if (bOutIsString)
		{
			*bOutIsString = bIsString;
		}
		return bIsString ? Value->AsString() : FString();
	}

	TSharedPtr<FJsonObject> DataOf(const FString& Text, TArray<FString>& Warnings)
	{
		const TSharedRef<FJsonObject> Parsed = FVoxGodotConfig::Parse(Text, &Warnings);
		const TSharedPtr<FJsonValue> Data = Parsed->TryGetField(TEXT("data"));
		return Data.IsValid() && Data->Type == EJson::Object ? Data->AsObject() : MakeShared<FJsonObject>();
	}

	bool IsAsciiDigit(TCHAR C)
	{
		return C >= TEXT('0') && C <= TEXT('9');
	}

	bool IsLineBreak(TCHAR C)
	{
		return C == TEXT('\n') || C == TEXT('\r') || C == 0x2028 || C == 0x2029;
	}

	bool IsWordChar(TCHAR C)
	{
		// \w di JavaScript: solo ASCII.
		return (C >= TEXT('a') && C <= TEXT('z')) || (C >= TEXT('A') && C <= TEXT('Z')) || (C >= TEXT('0') && C <= TEXT('9')) || C == TEXT('_');
	}

	/**
	 * Il testo di una clip è un ConfigFile? Sono le due espressioni regolari di packs.js, /^\s*\[[^\]\n]+\]/ e
	 * /^\s*\w+\s*=/m, scritte a mano: compilate con ICU a ogni clip costavano 6 ms l'una.
	 */
	bool LooksLikeConfig(const FString& Text)
	{
		const int32 N = Text.Len();
		int32 I = 0;
		while (I < N && IsTrimSpace(Text[I])) ++I;
		if (I < N && Text[I] == TEXT('['))
		{
			int32 J = I + 1;
			while (J < N && Text[J] != TEXT(']') && Text[J] != TEXT('\n')) ++J;
			if (J > I + 1 && J < N && Text[J] == TEXT(']'))
			{
				return true;
			}
		}
		for (int32 Start = 0; Start < N; ++Start)
		{
			if (Start > 0 && !IsLineBreak(Text[Start - 1]))
			{
				continue;
			}
			int32 J = Start;
			while (J < N && IsTrimSpace(Text[J])) ++J;
			const int32 WordStart = J;
			while (J < N && IsWordChar(Text[J])) ++J;
			if (J == WordStart)
			{
				continue;
			}
			while (J < N && IsTrimSpace(Text[J])) ++J;
			if (J < N && Text[J] == TEXT('='))
			{
				return true;
			}
		}
		return false;
	}

	/** /^[+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?$/: un numero decimale scritto per intero. */
	bool IsDecimalLiteral(const FString& Text)
	{
		const int32 N = Text.Len();
		int32 I = 0;
		if (I < N && (Text[I] == TEXT('+') || Text[I] == TEXT('-'))) ++I;
		int32 Digits = 0;
		while (I < N && IsAsciiDigit(Text[I])) { ++I; ++Digits; }
		if (I < N && Text[I] == TEXT('.'))
		{
			++I;
			while (I < N && IsAsciiDigit(Text[I])) { ++I; ++Digits; }
		}
		if (Digits == 0)
		{
			return false;
		}
		if (I < N && (Text[I] == TEXT('e') || Text[I] == TEXT('E')))
		{
			++I;
			if (I < N && (Text[I] == TEXT('+') || Text[I] == TEXT('-'))) ++I;
			int32 ExpDigits = 0;
			while (I < N && IsAsciiDigit(Text[I])) { ++I; ++ExpDigits; }
			if (ExpDigits == 0)
			{
				return false;
			}
		}
		return I == N;
	}

	FString Relative(const FString& Path, const FString& Dir)
	{
		FString Normal = Path;
		FPaths::NormalizeFilename(Normal);
		FString Base = Dir;
		FPaths::NormalizeDirectoryName(Base);
		if (Base.IsEmpty() || !Normal.StartsWith(Base + TEXT("/"), ESearchCase::IgnoreCase))
		{
			return Normal;
		}
		return Normal.RightChop(Base.Len() + 1);
	}

	TSharedPtr<FJsonValue> PathOrNull(const FString& Path, const FString& Dir)
	{
		if (Path.IsEmpty())
		{
			return MakeShared<FJsonValueNull>();
		}
		return MakeShared<FJsonValueString>(Relative(Path, Dir));
	}

	TArray<TSharedPtr<FJsonValue>> Strings(const TArray<FString>& Items)
	{
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FString& Item : Items)
		{
			Out.Add(MakeShared<FJsonValueString>(Item));
		}
		return Out;
	}

	void ScanRoot(const FString& RootDir, const FString& Source, const FString& Base, int32 Depth, TArray<FVoxDubPack>& Out,
		TArray<FString>* OutLog)
	{
		TArray<FString> Dirs;
		IFileManager::Get().IterateDirectory(*RootDir, [&Dirs](const TCHAR* Name, bool bIsDirectory)
		{
			if (bIsDirectory && !IsIgnored(FPaths::GetCleanFilename(Name)))
			{
				Dirs.Add(Name);
			}
			return true;
		});
		Dirs.Sort();
		// Le cartelle di un livello si leggono insieme: la prima volta dopo l'accensione il disco (e l'antivirus su ogni
		// file aperto) costa più del resto, e tanti file piccoli in fila sono lenti. Il risultato è lo stesso di packs.js.
		TArray<TOptional<FVoxDubPack>> Loaded;
		TArray<TArray<FString>> Logs;
		Loaded.SetNum(Dirs.Num());
		Logs.SetNum(Dirs.Num());
		ParallelFor(Dirs.Num(), [&](int32 Index)
		{
			Loaded[Index] = FVoxPacks::LoadDubPack(Dirs[Index], Source, Base, &Logs[Index]);
		});
		for (int32 Index = 0; Index < Dirs.Num(); ++Index)
		{
			if (OutLog)
			{
				OutLog->Append(Logs[Index]);
			}
			if (Loaded[Index].IsSet())
			{
				Out.Add(MoveTemp(Loaded[Index].GetValue()));
			}
			else if (Depth < 3)
			{
				ScanRoot(Dirs[Index], Source, Base, Depth + 1, Out, OutLog);
			}
		}
	}
}

TSharedRef<FJsonObject> FVoxDubPack::ToJson() const
{
	TSharedRef<FJsonObject> Json = MakeShared<FJsonObject>();
	Json->SetStringField(TEXT("key"), Key);
	Json->SetStringField(TEXT("source"), Source);
	Json->SetStringField(TEXT("title"), Title);
	Json->SetArrayField(TEXT("authors"), Strings(Authors));
	Json->SetStringField(TEXT("subtitle"), Subtitle);
	Json->SetStringField(TEXT("readme"), Readme);
	Json->SetField(TEXT("icon"), PathOrNull(IconPath, Dir));
	Json->SetField(TEXT("video"), PathOrNull(VideoPath, Dir));
	Json->SetNumberField(TEXT("videoSize"), static_cast<double>(VideoSize));
	Json->SetField(TEXT("backing"), PathOrNull(BackingPath, Dir));
	TArray<TSharedPtr<FJsonValue>> ClipValues;
	for (const FVoxPackClip& Clip : Clips)
	{
		TSharedRef<FJsonObject> C = MakeShared<FJsonObject>();
		C->SetStringField(TEXT("id"), Clip.Id);
		C->SetField(TEXT("audio"), PathOrNull(Clip.AudioPath, Dir));
		C->SetField(TEXT("image"), PathOrNull(Clip.ImagePath, Dir));
		C->SetStringField(TEXT("caption"), Clip.Caption);
		TArray<TSharedPtr<FJsonValue>> Times;
		for (const double Time : Clip.Timestamps)
		{
			Times.Add(MakeShared<FJsonValueNumber>(Time));
		}
		C->SetArrayField(TEXT("timestamps"), Times);
		C->SetArrayField(TEXT("characters"), Strings(Clip.Characters));
		ClipValues.Add(MakeShared<FJsonValueObject>(C));
	}
	Json->SetArrayField(TEXT("clips"), ClipValues);
	TArray<TSharedPtr<FJsonValue>> CharacterValues;
	for (const FVoxPackCharacter& Character : Characters)
	{
		TSharedRef<FJsonObject> C = MakeShared<FJsonObject>();
		C->SetStringField(TEXT("name"), Character.Name);
		C->SetNumberField(TEXT("lines"), Character.Lines);
		C->SetBoolField(TEXT("preselected"), Character.bPreselected);
		CharacterValues.Add(MakeShared<FJsonValueObject>(C));
	}
	Json->SetArrayField(TEXT("characters"), CharacterValues);
	return Json;
}

TArray<FVoxPackRoot> FVoxPacks::DefaultRoots()
{
	const FString AppData = FPlatformMisc::GetEnvironmentVariable(TEXT("APPDATA"));
	TArray<FVoxPackRoot> Roots;
	if (!AppData.IsEmpty())
	{
		Roots.Add({ FPaths::Combine(AppData, TEXT("VoxShow"), TEXT("game"), TEXT("packs_voice")), TEXT("voxshow") });
		Roots.Add({ FPaths::Combine(AppData, TEXT("YeahMaybe"), TEXT("ChoicerVoicer"), TEXT("game"), TEXT("packs_voice")), TEXT("originale") });
	}
	// Per le prove (Tools/rete.ps1): -VoxPacks=<cartella> aggiunge una cartella di pack.
	FString Extra;
	if (FParse::Value(FCommandLine::Get(), TEXT("VoxPacks="), Extra) && !Extra.IsEmpty())
	{
		Roots.Add({ Extra, TEXT("prova") });
	}
	Roots.Add({ ReceivedDir(), TEXT("serata") });
	return Roots;
}

FString FVoxPacks::ReceivedDir()
{
	FString Dir;
	if (FParse::Value(FCommandLine::Get(), TEXT("VoxSceneDir="), Dir) && !Dir.IsEmpty())
	{
		return Dir;
	}
	return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Serata"), TEXT("Scene"));
}

FString FVoxPacks::ArrivingDir()
{
	FString Dir = ReceivedDir();
	FPaths::NormalizeDirectoryName(Dir);
	return Dir + TEXT("-in-arrivo");
}

double FVoxPacks::JsStringToNumber(const FString& Raw)
{
	const FString Text = JsTrim(Raw);
	if (Text.IsEmpty())
	{
		return 0.0;
	}
	if (Text == TEXT("Infinity") || Text == TEXT("+Infinity"))
	{
		return std::numeric_limits<double>::infinity();
	}
	if (Text == TEXT("-Infinity"))
	{
		return -std::numeric_limits<double>::infinity();
	}
	// 0x, 0o, 0b: senza segno, come in JavaScript.
	if (Text.Len() > 2 && Text[0] == TEXT('0'))
	{
		const TCHAR Kind = FChar::ToLower(Text[1]);
		const int32 Radix = Kind == TEXT('x') ? 16 : Kind == TEXT('o') ? 8 : Kind == TEXT('b') ? 2 : 0;
		if (Radix > 0)
		{
			double Value = 0.0;
			for (int32 I = 2; I < Text.Len(); ++I)
			{
				const TCHAR C = FChar::ToLower(Text[I]);
				const int32 Digit = IsAsciiDigit(C) ? C - TEXT('0') : (C >= TEXT('a') && C <= TEXT('f')) ? C - TEXT('a') + 10 : 99;
				if (Digit >= Radix)
				{
					return std::numeric_limits<double>::quiet_NaN();
				}
				Value = Value * Radix + Digit;
			}
			return Value;
		}
	}
	return IsDecimalLiteral(Text) ? FCString::Atod(*Text) : std::numeric_limits<double>::quiet_NaN();
}

double FVoxPacks::JsNumber(const TSharedPtr<FJsonValue>& Value)
{
	if (!Value.IsValid())
	{
		return std::numeric_limits<double>::quiet_NaN();
	}
	switch (Value->Type)
	{
	case EJson::Number: return Value->AsNumber();
	case EJson::String: return JsStringToNumber(Value->AsString());
	case EJson::Boolean: return Value->AsBool() ? 1.0 : 0.0;
	case EJson::Null: return 0.0;
	case EJson::Array: return JsStringToNumber(FVoxGodotConfig::ToJsString(Value));
	default: return std::numeric_limits<double>::quiet_NaN();
	}
}

TOptional<FVoxDubPack> FVoxPacks::LoadDubPack(const FString& InDir, const FString& Source, const FString& RootDir, TArray<FString>* OutLog)
{
	FString Dir = InDir;
	FPaths::NormalizeDirectoryName(Dir);
	TArray<FString> Files;
	IFileManager::Get().IterateDirectory(*Dir, [&Files](const TCHAR* Name, bool bIsDirectory)
	{
		const FString Clean = FPaths::GetCleanFilename(Name);
		if (!bIsDirectory && !IsIgnored(Clean))
		{
			Files.Add(Clean);
		}
		return true;
	});
	FLowerMap Lower;
	for (const FString& File : Files)
	{
		Lower.Add(File.ToLower(), File);
	}
	FString Video = FindName(Lower, TEXT("dub_video.ogv"));
	// Una scena ricevuta dall'host: il video è già l'MP4 per Unreal, con il suono a parte.
	bool bReady = false;
	if (Video.IsEmpty())
	{
		Video = FindName(Lower, TEXT("dub_video.mp4"));
		bReady = !Video.IsEmpty();
	}
	if (Video.IsEmpty())
	{
		return {};
	}
	const FString Folder = FPaths::GetCleanFilename(Dir);
	TArray<FString> Warnings;
	auto Flush = [&Warnings, &Folder, OutLog]()
	{
		if (OutLog)
		{
			for (const FString& Warning : Warnings)
			{
				OutLog->Add(FString::Printf(TEXT("[pack %s] %s"), *Folder, *Warning));
			}
		}
		Warnings.Reset();
	};
	auto In = [&Dir](const FString& Name) { return Name.IsEmpty() ? FString() : FPaths::Combine(Dir, Name); };
	TArray<FString> Used;
	auto Use = [&Used](const FString& Name)
	{
		if (!Name.IsEmpty())
		{
			Used.AddUnique(Name);
		}
	};

	// Info del pack (v0.5), con quello che c'era nella v0.4.
	TSharedPtr<FJsonObject> Info = MakeShared<FJsonObject>();
	FString InfoName = FindName(Lower, TEXT("_pack_info.ini"));
	if (InfoName.IsEmpty())
	{
		InfoName = FindName(Lower, TEXT("_pack_info.cfg"));
	}
	FString Text;
	Use(InfoName);
	if (!InfoName.IsEmpty() && ReadText(In(InfoName), Text) && !Text.IsEmpty())
	{
		Info = DataOf(Text, Warnings);
		Flush();
	}
	FVoxDubPack Pack;
	Pack.Source = Source;
	Pack.Dir = Dir;
	Pack.Title = JsTrim(StringField(Info, TEXT("title")));
	if (Pack.Title.IsEmpty())
	{
		Pack.Title = Folder;
	}
	Pack.Authors = AsStringArray(Info->TryGetField(TEXT("authors")));
	if (Pack.Authors.Num() == 0)
	{
		const FString AuthorFile = FindName(Lower, TEXT("_author.txt"));
		Use(AuthorFile);
		if (!AuthorFile.IsEmpty() && ReadText(In(AuthorFile), Text) && !JsTrim(Text).IsEmpty())
		{
			Pack.Authors.Add(JsTrim(Text));
		}
	}
	Pack.Subtitle = StringField(Info, TEXT("subtitle"));
	if (Pack.Subtitle.IsEmpty())
	{
		const FString SubtitleFile = FindName(Lower, TEXT("_subtitle.txt"));
		Use(SubtitleFile);
		if (!SubtitleFile.IsEmpty() && ReadText(In(SubtitleFile), Text))
		{
			Pack.Subtitle = JsTrim(Text);
		}
	}
	Pack.Readme = StringField(Info, TEXT("readme"));
	FString IconName;
	const FString IconField = StringField(Info, TEXT("icon"));
	if (!IconField.IsEmpty())
	{
		IconName = FindName(Lower, IconField);
	}
	if (IconName.IsEmpty()) IconName = FindName(Lower, TEXT("icon.png"));
	if (IconName.IsEmpty()) IconName = FindName(Lower, TEXT("_icon.png"));
	if (IconName.IsEmpty())
	{
		const FString* Hit = Pick(Lower, TEXT("_icon"), MakeArrayView(ImageExt));
		IconName = Hit ? *Hit : FString();
	}
	const FString* Filler = Pick(Lower, TEXT("_pack_filler_image"), MakeArrayView(ImageExt));
	const FString* Backing = Pick(Lower, TEXT("_backing_track"), MakeArrayView(AudioExt));
	const TArray<FString> Preselected = AsStringArray(Info->TryGetField(TEXT("preselected_dub_characters")));

	// Le clip: raggruppate per nome base, nell'ordine in cui si incontrano.
	TArray<FString> Bases;
	TSet<FString> Seen;
	for (const FString& File : Files)
	{
		const int32 Dot = File.Find(TEXT("."), ESearchCase::CaseSensitive, ESearchDir::FromEnd);
		if (Dot <= 0)
		{
			continue;
		}
		const FString Ext = File.Mid(Dot).ToLower();
		if (Ext != AudioExt[0] && Ext != AudioExt[1] && Ext != AudioExt[2])
		{
			continue;
		}
		const FString Base = File.Left(Dot);
		if (Base.StartsWith(TEXT("_")) || Base.ToLower() == TEXT("dub_video"))
		{
			continue;
		}
		if (!Seen.Contains(Base.ToLower()))
		{
			Seen.Add(Base.ToLower());
			Bases.Add(Base);
		}
	}
	for (const FString& Base : Bases)
	{
		const FString* Audio = Pick(Lower, Base, MakeArrayView(AudioExt));
		if (!Audio)
		{
			continue;
		}
		TSharedPtr<FJsonObject> Meta = MakeShared<FJsonObject>();
		FString TextName = FindName(Lower, Base + TEXT(".txt"));
		if (TextName.IsEmpty()) TextName = FindName(Lower, Base + TEXT(".ini"));
		if (TextName.IsEmpty()) TextName = FindName(Lower, Base + TEXT(".cfg"));
		if (!TextName.IsEmpty() && ReadText(In(TextName), Text))
		{
			if (LooksLikeConfig(Text))
			{
				Meta = DataOf(Text, Warnings);
				Flush();
			}
			else
			{
				Meta->SetStringField(TEXT("caption"), JsTrim(Text));
			}
		}
		FVoxPackClip Clip;
		Clip.Timestamps = AsNumberArray(Meta->TryGetField(TEXT("dub_timestamps")));
		if (Clip.Timestamps.Num() == 0)
		{
			continue; // senza tempi non serve al doppiaggio
		}
		FString ImageName;
		const FString ImageField = StringField(Meta, TEXT("image"));
		if (!ImageField.IsEmpty())
		{
			ImageName = FindName(Lower, ImageField);
		}
		if (ImageName.IsEmpty())
		{
			const FString* Hit = Pick(Lower, Base, MakeArrayView(ImageExt));
			ImageName = Hit ? *Hit : FString();
		}
		if (ImageName.IsEmpty())
		{
			ImageName = Filler ? *Filler : IconName;
		}
		Use(*Audio);
		Use(TextName);
		Use(ImageName);
		Clip.Id = Base;
		Clip.AudioPath = In(*Audio);
		Clip.ImagePath = In(ImageName);
		Clip.Caption = StringField(Meta, TEXT("caption"));
		Clip.Characters = AsStringArray(Meta->TryGetField(TEXT("dub_characters")));
		Pack.Clips.Add(MoveTemp(Clip));
	}
	if (Pack.Clips.Num() == 0)
	{
		if (OutLog)
		{
			OutLog->Add(FString::Printf(TEXT("[pack %s] nessuna clip con dub_timestamps: pack ignorato"), *Folder));
		}
		return {};
	}
	Pack.Clips.StableSort([](const FVoxPackClip& A, const FVoxPackClip& B)
	{
		if (A.Timestamps[0] != B.Timestamps[0])
		{
			return A.Timestamps[0] < B.Timestamps[0];
		}
		return FText::FromString(A.Id).CompareTo(FText::FromString(B.Id)) < 0;
	});

	// I personaggi, nell'ordine in cui parlano la prima volta.
	for (FVoxPackClip& Clip : Pack.Clips)
	{
		if (Clip.Characters.Num() == 0)
		{
			Clip.Characters.Add(TEXT("(senza nome)"));
		}
		for (const FString& Name : Clip.Characters)
		{
			FVoxPackCharacter* Character = Pack.Characters.FindByPredicate([&Name](const FVoxPackCharacter& C) { return C.Name == Name; });
			if (!Character)
			{
				Character = &Pack.Characters.AddDefaulted_GetRef();
				Character->Name = Name;
				Character->bPreselected = Preselected.Contains(Name);
			}
			++Character->Lines;
		}
	}

	Pack.VideoPath = In(Video);
	Pack.VideoSize = FMath::Max<int64>(0, IFileManager::Get().FileSize(*Pack.VideoPath));
	Pack.VideoTime = IFileManager::Get().GetTimeStamp(*Pack.VideoPath);
	Pack.BackingPath = Backing ? In(*Backing) : FString();
	Pack.bVideoReady = bReady;
	Pack.VideoSoundPath = bReady ? In(FindName(Lower, TEXT("dub_video.m4a"))) : FString();
	Pack.IconPath = In(IconName);
	Use(IconName);
	if (Backing)
	{
		Use(*Backing);
	}
	Pack.Files = MoveTemp(Used);
	FString Root = RootDir;
	FPaths::NormalizeDirectoryName(Root);
	FString Rel = Dir.StartsWith(Root + TEXT("/"), ESearchCase::IgnoreCase) ? Dir.RightChop(Root.Len() + 1) : Folder;
	Pack.Key = Source + TEXT(":") + Rel;
	return Pack;
}

TArray<FVoxDubPack> FVoxPacks::Scan(const TArray<FVoxPackRoot>& Roots, TArray<FString>* OutLog)
{
	TArray<FVoxDubPack> All;
	for (const FVoxPackRoot& Root : Roots)
	{
		FString Dir = Root.Dir;
		FPaths::NormalizeDirectoryName(Dir);
		if (Dir.IsEmpty() || !IFileManager::Get().DirectoryExists(*Dir))
		{
			continue;
		}
		ScanRoot(Dir, Root.Source, Dir, 0, All, OutLog);
	}
	// Come localeCompare(…, 'it', { sensitivity: 'base' }): senza maiuscole e senza accenti. A parità, la chiave.
	All.StableSort([](const FVoxDubPack& A, const FVoxDubPack& B)
	{
		const int32 Order = FText::FromString(A.Title).CompareTo(FText::FromString(B.Title), ETextComparisonLevel::Primary);
		return Order != 0 ? Order < 0 : A.Key < B.Key;
	});
	return All;
}
