#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryWriter.h"
#include "Math/RandomStream.h"
#include "Net/VoxSceneMail.h"
#include "Net/VoxTakeMail.h"
#include "Packs/VoxPacks.h"

// Compito 016: quello che l'ospite controlla prima di scrivere su disco i file che manda l'host, e la scena arrivata
// letta come un pack (video già convertito, suono a parte).

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneNamesTest, "VoxShow.Rete.Scena.Nomi",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneNamesTest::RunTest(const FString& Parameters)
{
	for (const TCHAR* Good : { TEXT("01_Uno.wav"), TEXT("_pack_info.ini"), TEXT("dub_video.mp4"), TEXT("Battuta è 2.txt") })
	{
		TestTrue(FString::Printf(TEXT("«%s» va bene"), Good), UVoxSceneMail::IsSafeName(Good));
	}
	for (const TCHAR* Bad : { TEXT(""), TEXT("."), TEXT(".."), TEXT("a/b.wav"), TEXT("..\\x.wav"), TEXT("c:x.wav"), TEXT("x."), TEXT("x "),
		TEXT("chi?.txt"), TEXT("a*b"), TEXT("a|b"), TEXT("<a>"), TEXT("\"a\""), TEXT("a\tb") })
	{
		TestFalse(FString::Printf(TEXT("«%s» no"), Bad), UVoxSceneMail::IsSafeName(Bad));
	}
	TestFalse(TEXT("un nome lunghissimo no"), UVoxSceneMail::IsSafeName(FString::ChrN(121, TEXT('a'))));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneReceivedPackTest, "VoxShow.Pack.Ricevuto",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneReceivedPackTest::RunTest(const FString& Parameters)
{
	const FString Root = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData"), TEXT("Ricevuto"), FGuid::NewGuid().ToString(EGuidFormats::Digits));
	auto Write = [](const FString& Dir, bool bSound)
	{
		IFileManager::Get().MakeDirectory(*Dir, true);
		FFileHelper::SaveStringToFile(TEXT("[data]\n\ntitle=\"Arrivata\"\n"), *FPaths::Combine(Dir, TEXT("_pack_info.ini")));
		FFileHelper::SaveStringToFile(TEXT("[data]\n\ncaption=\"[Uno] Ciao\"\ndub_timestamps=[1.5]\ndub_characters=PackedStringArray(\"Uno\")\n"),
			*FPaths::Combine(Dir, TEXT("01_Uno.txt")));
		FFileHelper::SaveStringToFile(TEXT("RIFF finto"), *FPaths::Combine(Dir, TEXT("01_Uno.wav")));
		FFileHelper::SaveStringToFile(TEXT("mp4 finto"), *FPaths::Combine(Dir, TEXT("dub_video.mp4")));
		if (bSound)
		{
			FFileHelper::SaveStringToFile(TEXT("m4a finto"), *FPaths::Combine(Dir, TEXT("dub_video.m4a")));
		}
	};
	Write(FPaths::Combine(Root, TEXT("con-suono")), true);
	Write(FPaths::Combine(Root, TEXT("senza-suono")), false);
	FVoxPackRoot PackRoot;
	PackRoot.Dir = Root;
	PackRoot.Source = TEXT("serata");
	const TArray<FVoxDubPack> Packs = FVoxPacks::Scan({ PackRoot });
	TestEqual(TEXT("due scene arrivate"), Packs.Num(), 2);
	for (const FVoxDubPack& Pack : Packs)
	{
		const bool bSound = Pack.Dir.EndsWith(TEXT("con-suono"));
		TestTrue(Pack.Dir + TEXT(": video pronto"), Pack.bVideoReady);
		TestTrue(Pack.Dir + TEXT(": il video è l'MP4"), Pack.VideoPath.EndsWith(TEXT("dub_video.mp4")));
		TestEqual(Pack.Dir + TEXT(": il suono a parte"), Pack.VideoSoundPath.EndsWith(TEXT("dub_video.m4a")), bSound);
		TestEqual(Pack.Dir + TEXT(": una battuta"), Pack.Clips.Num(), 1);
	}
	IFileManager::Get().DeleteDirectory(*Root, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneManifestSizeTest, "VoxShow.Rete.Scena.Elenco",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneManifestSizeTest::RunTest(const FString& Parameters)
{
	// Revisione di Astra (#20): l'elenco va in un messaggio solo, e il motore butta quelli sopra i 64 KB.
	const FString Hash = FString::ChrN(64, TEXT('a'));
	auto Make = [&Hash](int32 Count, const FString& Stem)
	{
		FVoxSceneManifest Manifest;
		Manifest.Print = FString::ChrN(24, TEXT('b'));
		Manifest.Title = TEXT("Prova");
		Manifest.SourceHash = Hash;
		for (int32 Index = 0; Index < Count; ++Index)
		{
			FVoxSceneFile& File = Manifest.Files.AddDefaulted_GetRef();
			File.Name = FString::Printf(TEXT("%03d_%s.wav"), Index, *Stem);
			File.Size = 1000 + Index;
			File.Hash = Hash;
		}
		return Manifest;
	};
	// La stima non sta mai sotto quello che scrive FArchive per i testi, più 8 byte per ogni misura.
	for (const FString& Stem : { FString(TEXT("Uno")), FString(TEXT("Città è là")), FString(TEXT("声の練習")) })
	{
		const FVoxSceneManifest Manifest = Make(20, Stem);
		TArray<uint8> Bytes;
		FMemoryWriter Ar(Bytes);
		FString Print = Manifest.Print, Title = Manifest.Title, Error = Manifest.Error, Source = Manifest.SourceHash;
		Ar << Print << Title << Error << Source;
		for (const FVoxSceneFile& File : Manifest.Files)
		{
			FString Name = File.Name, FileHash = File.Hash;
			int64 Size = File.Size;
			Ar << Name << Size << FileHash;
		}
		TestTrue(FString::Printf(TEXT("«%s»: la stima (%d) copre quello che si scrive (%d)"), *Stem, Manifest.WireBytes(), Bytes.Num()),
			Manifest.WireBytes() >= Bytes.Num());
	}
	TestTrue(TEXT("un nome con lettere accentate conta il doppio"), Make(1, TEXT("Città")).WireBytes() > Make(1, TEXT("Citta")).WireBytes());
	// Un pack normale passa; 400 nomi corti passano; 400 nomi lunghi con lettere accentate no, e l'errore è corto.
	TestTrue(TEXT("80 file con nomi normali vanno"), UVoxSceneMail::ManifestProblem(Make(80, TEXT("Sue Storm"))).IsEmpty());
	TestTrue(TEXT("400 file con nomi corti vanno"), UVoxSceneMail::ManifestProblem(Make(400, TEXT("Uno"))).IsEmpty());
	const FString Long = FString::ChrN(100, TEXT('à'));
	const FVoxSceneManifest Heavy = Make(400, Long);
	const FString Problem = UVoxSceneMail::ManifestProblem(Heavy);
	TestTrue(FString::Printf(TEXT("400 nomi lunghi accentati (%d KB) no"), Heavy.WireBytes() / 1024), !Problem.IsEmpty());
	TestTrue(TEXT("e il perché sta in una riga"), Problem.Len() < 200);
	TestFalse(TEXT("più di 400 file no, comunque"), UVoxSceneMail::ManifestProblem(Make(401, TEXT("a"))).IsEmpty());
	// Dove la stima passa, anche il limite del motore.
	TestTrue(TEXT("il limite lascia margine sotto i 64 KB"), FVoxSceneManifest::MaxWireBytes + 4096 < 65536);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPackUsedFilesTest, "VoxShow.Pack.FileUsati",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPackUsedFilesTest::RunTest(const FString& Parameters)
{
	// Revisione di Astra (#20): l'host manda solo i file che il pack usa; letti da soli, danno lo stesso pack.
	const FString Root = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData"), TEXT("Usati"), FGuid::NewGuid().ToString(EGuidFormats::Digits));
	const FString Dir = FPaths::Combine(Root, TEXT("pack"));
	IFileManager::Get().MakeDirectory(*Dir, true);
	auto Put = [&Dir](const TCHAR* Name, const FString& Text) { FFileHelper::SaveStringToFile(Text, *FPaths::Combine(Dir, Name)); };
	Put(TEXT("dub_video.ogv"), TEXT("ogv finto"));
	Put(TEXT("_pack_info.ini"), TEXT("[data]\n\ntitle=\"Usati\"\nicon=\"copertina.png\"\n"));
	Put(TEXT("copertina.png"), TEXT("png finto"));
	Put(TEXT("_author.txt"), TEXT("Chi l'ha fatto"));
	Put(TEXT("_backing_track.ogg"), TEXT("ogg finto"));
	Put(TEXT("01_Uno.wav"), TEXT("RIFF finto"));
	Put(TEXT("01_Uno.txt"), TEXT("[data]\n\ncaption=\"[Uno] Ciao\"\ndub_timestamps=[1.5]\ndub_characters=PackedStringArray(\"Uno\")\n"));
	Put(TEXT("01_Uno.png"), TEXT("png finto"));
	Put(TEXT("02_Due.ogg"), TEXT("ogg finto"));
	Put(TEXT("02_Due.txt"), TEXT("Una battuta senza tempi"));
	// Quello che il pack non usa: appunti, una copia, una battuta senza tempi.
	Put(TEXT("appunti.txt"), TEXT("da non mandare"));
	Put(TEXT("01_Uno (copia).bak"), TEXT("copia"));
	const TOptional<FVoxDubPack> Pack = FVoxPacks::LoadDubPack(Dir, TEXT("prova"), Root);
	if (!TestTrue(TEXT("il pack si legge"), Pack.IsSet()))
	{
		IFileManager::Get().DeleteDirectory(*Root, false, true);
		return false;
	}
	TArray<FString> Files = Pack->Files;
	Files.Sort([](const FString& A, const FString& B) { return A.Compare(B, ESearchCase::CaseSensitive) < 0; });
	TestEqual(TEXT("i file usati"), FString::Join(Files, TEXT(",")),
		FString(TEXT("01_Uno.png,01_Uno.txt,01_Uno.wav,_author.txt,_backing_track.ogg,_pack_info.ini,copertina.png")));
	// Solo quei file (e il video), in un'altra cartella: lo stesso pack.
	const FString Copy = FPaths::Combine(Root, TEXT("copia"));
	IFileManager::Get().MakeDirectory(*Copy, true);
	for (const FString& Name : Files)
	{
		IFileManager::Get().Copy(*FPaths::Combine(Copy, Name), *FPaths::Combine(Dir, Name));
	}
	IFileManager::Get().Copy(*FPaths::Combine(Copy, TEXT("dub_video.ogv")), *FPaths::Combine(Dir, TEXT("dub_video.ogv")));
	const TOptional<FVoxDubPack> Again = FVoxPacks::LoadDubPack(Copy, TEXT("prova"), Root);
	if (TestTrue(TEXT("la copia si legge"), Again.IsSet()))
	{
		TestEqual(TEXT("stesso titolo"), Again->Title, Pack->Title);
		TestEqual(TEXT("stessi autori"), FString::Join(Again->Authors, TEXT(",")), FString::Join(Pack->Authors, TEXT(",")));
		TestEqual(TEXT("stesse battute"), Again->Clips.Num(), Pack->Clips.Num());
		TestTrue(TEXT("la musica c'è"), !Again->BackingPath.IsEmpty());
		TestTrue(TEXT("l'icona c'è"), Again->IconPath.EndsWith(TEXT("copertina.png")));
		TestEqual(TEXT("stessi file usati"), Again->Files.Num(), Pack->Files.Num());
	}
	IFileManager::Get().DeleteDirectory(*Root, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxSceneSameAsHostTest, "VoxShow.Rete.Scena.UgualeAllHost",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxSceneSameAsHostTest::RunTest(const FString& Parameters)
{
	// Revisione di Astra (#25): un pack con le stesse battute vale come la scena dell'host solo con gli stessi file.
	const FString Root = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData"), TEXT("Uguale"), FGuid::NewGuid().ToString(EGuidFormats::Digits));
	auto Write = [&Root](const TCHAR* Folder, const TCHAR* Music, const TCHAR* Video, bool bIcon)
	{
		const FString Dir = FPaths::Combine(Root, Folder);
		IFileManager::Get().MakeDirectory(*Dir, true);
		auto Put = [&Dir](const TCHAR* Name, const FString& Text) { FFileHelper::SaveStringToFile(Text, *FPaths::Combine(Dir, Name)); };
		Put(TEXT("dub_video.ogv"), Video);
		Put(TEXT("_pack_info.ini"), bIcon ? TEXT("[data]\n\ntitle=\"Uguale\"\nicon=\"copertina.png\"\n") : TEXT("[data]\n\ntitle=\"Uguale\"\n"));
		if (bIcon)
		{
			Put(TEXT("copertina.png"), TEXT("png finto"));
		}
		if (Music)
		{
			Put(TEXT("_backing_track.ogg"), Music);
		}
		Put(TEXT("01_Uno.wav"), TEXT("RIFF finto"));
		Put(TEXT("01_Uno.txt"), TEXT("[data]\n\ncaption=\"[Uno] Ciao\"\ndub_timestamps=[1.5]\ndub_characters=PackedStringArray(\"Uno\")\n"));
		return FVoxPacks::LoadDubPack(Dir, TEXT("prova"), Root);
	};
	const TOptional<FVoxDubPack> Host = Write(TEXT("host"), TEXT("musica A"), TEXT("ogv A"), false);
	if (!TestTrue(TEXT("il pack dell'host si legge"), Host.IsSet()))
	{
		IFileManager::Get().DeleteDirectory(*Root, false, true);
		return false;
	}
	// L'elenco come lo fa l'host: i file usati con misura e impronta, il video di partenza a parte.
	FVoxSceneManifest Manifest;
	for (const FString& Name : Host->Files)
	{
		FVoxSceneFile& File = Manifest.Files.AddDefaulted_GetRef();
		File.Name = Name;
		File.Size = IFileManager::Get().FileSize(*FPaths::Combine(Host->Dir, Name));
		File.Hash = FVoxVideo::HashFile(FPaths::Combine(Host->Dir, Name)).ToLower();
	}
	Manifest.SourceHash = FVoxVideo::HashFile(Host->VideoPath).ToLower();
	Manifest.SourceSize = IFileManager::Get().FileSize(*Host->VideoPath);
	FVoxSceneFile& Converted = Manifest.Files.AddDefaulted_GetRef();
	Converted.Name = TEXT("dub_video.mp4");
	Converted.Size = 10;
	Converted.Hash = FString::ChrN(64, TEXT('a'));

	TestTrue(TEXT("lo stesso pack è uguale"), UVoxSceneMail::SameAsHost(Manifest, *Host));
	const TOptional<FVoxDubPack> Same = Write(TEXT("copia"), TEXT("musica A"), TEXT("ogv A"), false);
	TestTrue(TEXT("una copia in un'altra cartella è uguale"), Same.IsSet() && UVoxSceneMail::SameAsHost(Manifest, *Same));
	// Stesse battute, ma: un'altra musica della stessa lunghezza, niente musica, un altro video, un file in più.
	const TOptional<FVoxDubPack> Music = Write(TEXT("musica"), TEXT("musica B"), TEXT("ogv A"), false);
	TestFalse(TEXT("un'altra musica no"), !Music.IsSet() || UVoxSceneMail::SameAsHost(Manifest, *Music));
	const TOptional<FVoxDubPack> Silent = Write(TEXT("senza"), nullptr, TEXT("ogv A"), false);
	TestFalse(TEXT("senza musica no"), !Silent.IsSet() || UVoxSceneMail::SameAsHost(Manifest, *Silent));
	const TOptional<FVoxDubPack> Video = Write(TEXT("video"), TEXT("musica A"), TEXT("ogv B"), false);
	TestFalse(TEXT("un altro video no"), !Video.IsSet() || UVoxSceneMail::SameAsHost(Manifest, *Video));
	const TOptional<FVoxDubPack> More = Write(TEXT("icona"), TEXT("musica A"), TEXT("ogv A"), true);
	TestFalse(TEXT("un file usato in più no"), !More.IsSet() || UVoxSceneMail::SameAsHost(Manifest, *More));
	// Un'altra musica dell'host (l'host ha scelto l'altro pack): il primo non va più bene.
	FVoxSceneManifest Other = Manifest;
	for (FVoxSceneFile& File : Other.Files)
	{
		if (File.Name == TEXT("_backing_track.ogg") && Music.IsSet())
		{
			File.Hash = FVoxVideo::HashFile(FPaths::Combine(Music->Dir, File.Name)).ToLower();
		}
	}
	TestFalse(TEXT("se l'host ha l'altra musica, questo no"), UVoxSceneMail::SameAsHost(Other, *Host));
	TestTrue(TEXT("e quello con la sua musica sì"), Music.IsSet() && UVoxSceneMail::SameAsHost(Other, *Music));
	IFileManager::Get().DeleteDirectory(*Root, false, true);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxTakeStoreTest, "VoxShow.Rete.Take.FileGiusto",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxTakeStoreTest::RunTest(const FString& Parameters)
{
	// Revisione di Astra (#25): un file con il nome della take ma con altri byte non conta come la take.
	TArray<uint8> Wav;
	Wav.SetNumUninitialized(48000);
	FRandomStream Random(static_cast<int32>(FGuid::NewGuid().A));
	for (uint8& Byte : Wav)
	{
		Byte = static_cast<uint8>(Random.RandRange(0, 255));
	}
	const FString Hash = UVoxTakeMail::TakeHash(Wav);
	const FString File = UVoxTakeMail::TakeFile(Hash);
	IFileManager::Get().MakeDirectory(*UVoxTakeMail::TakeDir(), true);
	TestFalse(TEXT("un'impronta che non è la sua no"), UVoxTakeMail::StoreTake(Wav, FString::ChrN(40, TEXT('0'))));

	// Troncata (un invio rimasto a metà): si sostituisce.
	FFileHelper::SaveArrayToFile(TArrayView<const uint8>(Wav.GetData(), Wav.Num() / 2), *File);
	TestFalse(TEXT("la take troncata non è la take"), UVoxTakeMail::IsTakeStored(Hash));
	TestTrue(TEXT("si sostituisce"), UVoxTakeMail::StoreTake(Wav, Hash));
	TArray<uint8> Read;
	TestTrue(TEXT("e dentro c'è la take"), FFileHelper::LoadFileToArray(Read, *File) && Read == Wav);

	// Stessa lunghezza, altri byte, e il file aperto da un altro (la sostituzione non riesce): non vale.
	TArray<uint8> Wrong = Wav;
	Wrong[100] ^= 0xFF;
	FFileHelper::SaveArrayToFile(Wrong, *File);
	{
		TUniquePtr<FArchive> Holder(IFileManager::Get().CreateFileReader(*File));
		TestNotNull(TEXT("il file è aperto"), Holder.Get());
		TestFalse(TEXT("la stessa lunghezza non basta: non si conferma"), UVoxTakeMail::StoreTake(Wav, Hash));
	}
	TestTrue(TEXT("chiuso il file, si sostituisce"), UVoxTakeMail::StoreTake(Wav, Hash));
	TestTrue(TEXT("e dentro c'è la take"), FFileHelper::LoadFileToArray(Read, *File) && Read == Wav);
	TestTrue(TEXT("già giusta: va bene così"), UVoxTakeMail::StoreTake(Wav, Hash));
	IFileManager::Get().Delete(*File, false, true, true);
	return true;
}
