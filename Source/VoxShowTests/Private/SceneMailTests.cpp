#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Net/VoxSceneMail.h"
#include "Packs/VoxPacks.h"

// Compito 014: quello che l'ospite controlla prima di scrivere su disco i file che manda l'host, e la scena arrivata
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
