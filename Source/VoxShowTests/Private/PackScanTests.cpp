#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Packs/VoxPacks.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#include <cmath>

// La scansione dei pack contro il suo riferimento, scanDubPacks di src/main/packs.js di VoxShow 2D.
// Source/VoxShowTests/Data/packs-finti.json descrive dei pack finti (file per file); Tools/vettori_packs.js li scrive su
// disco, li legge con il codice JS e salva il risultato in packs-casi.json. Il test fa lo stesso con FVoxPacks e
// confronta. Se c'è Saved/TestData/packs-reali.json (i pack veri del PC, mai nel repository) prova anche quelli.

namespace
{
	bool LoadJson(const FString& File, TSharedPtr<FJsonObject>& Out, FString& Error)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *File))
		{
			Error = FString::Printf(TEXT("non riesco a leggere %s"), *File);
			return false;
		}
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		if (!FJsonSerializer::Deserialize(Reader, Out) || !Out.IsValid())
		{
			Error = FString::Printf(TEXT("%s non è un JSON valido"), *File);
			return false;
		}
		return true;
	}

	bool Same(const TSharedPtr<FJsonValue>& A, const TSharedPtr<FJsonValue>& E, const FString& Path, FString& Diff)
	{
		const EJson TA = A.IsValid() ? A->Type : EJson::None;
		const EJson TE = E.IsValid() ? E->Type : EJson::None;
		if (TA != TE)
		{
			Diff = FString::Printf(TEXT("%s: tipo diverso"), *Path);
			return false;
		}
		switch (TE)
		{
		case EJson::Number:
			// -0 e 0 sono lo stesso tempo (JSON.stringify scrive 0).
			if (!(A->AsNumber() == E->AsNumber()))
			{
				Diff = FString::Printf(TEXT("%s: %.17g invece di %.17g"), *Path, A->AsNumber(), E->AsNumber());
				return false;
			}
			return true;
		case EJson::String:
			if (!A->AsString().Equals(E->AsString(), ESearchCase::CaseSensitive))
			{
				Diff = FString::Printf(TEXT("%s: «%s» invece di «%s»"), *Path, *A->AsString(), *E->AsString());
				return false;
			}
			return true;
		case EJson::Boolean:
			if (A->AsBool() != E->AsBool())
			{
				Diff = FString::Printf(TEXT("%s: bool diverso"), *Path);
				return false;
			}
			return true;
		case EJson::Array:
		{
			const TArray<TSharedPtr<FJsonValue>>& AA = A->AsArray();
			const TArray<TSharedPtr<FJsonValue>>& EA = E->AsArray();
			if (AA.Num() != EA.Num())
			{
				Diff = FString::Printf(TEXT("%s: %d elementi invece di %d"), *Path, AA.Num(), EA.Num());
				return false;
			}
			for (int32 K = 0; K < EA.Num(); ++K)
			{
				if (!Same(AA[K], EA[K], FString::Printf(TEXT("%s[%d]"), *Path, K), Diff))
				{
					return false;
				}
			}
			return true;
		}
		case EJson::Object:
		{
			const TSharedPtr<FJsonObject>& AO = A->AsObject();
			const TSharedPtr<FJsonObject>& EO = E->AsObject();
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : EO->Values)
			{
				if (!Same(AO->TryGetField(Pair.Key), Pair.Value, Path + TEXT(".") + Pair.Key, Diff))
				{
					return false;
				}
			}
			if (AO->Values.Num() != EO->Values.Num())
			{
				Diff = FString::Printf(TEXT("%s: %d campi invece di %d"), *Path, AO->Values.Num(), EO->Values.Num());
				return false;
			}
			return true;
		}
		default:
			return true;
		}
	}

	/** Confronta la scansione di FVoxPacks con quella di VoxShow 2D; dice quanti pack sono uguali. */
	int32 Compare(FAutomationTestBase& Test, const TArray<FVoxDubPack>& Packs, int32 LogLines, const TSharedPtr<FJsonObject>& Expected)
	{
		const TArray<TSharedPtr<FJsonValue>>& Want = Expected->GetArrayField(TEXT("packs"));
		TMap<FString, const FVoxDubPack*> ByKey;
		for (const FVoxDubPack& Pack : Packs)
		{
			ByKey.Add(Pack.Key, &Pack);
		}
		int32 Good = 0;
		for (const TSharedPtr<FJsonValue>& Value : Want)
		{
			const TSharedPtr<FJsonObject> Object = Value->AsObject();
			const FString Key = Object->GetStringField(TEXT("key"));
			const FVoxDubPack* const* Found = ByKey.Find(Key);
			if (!Found)
			{
				Test.AddError(FString::Printf(TEXT("manca il pack %s"), *Key));
				continue;
			}
			FString Diff;
			if (Same(MakeShared<FJsonValueObject>((*Found)->ToJson()), Value, Key, Diff))
			{
				++Good;
			}
			else
			{
				Test.AddError(Diff);
			}
		}
		Test.TestEqual(TEXT("quanti pack"), Packs.Num(), Want.Num());
		// L'ordine: a parità di titolo (senza maiuscole e accenti) JS non ne ha uno fisso, quindi si guardano i titoli.
		for (int32 K = 0; K < FMath::Min(Packs.Num(), Want.Num()); ++K)
		{
			const FString WantTitle = Want[K]->AsObject()->GetStringField(TEXT("title"));
			if (!Packs[K].Title.Equals(WantTitle, ESearchCase::CaseSensitive))
			{
				Test.AddError(FString::Printf(TEXT("ordine: al posto %d «%s» invece di «%s»"), K, *Packs[K].Title, *WantTitle));
				break;
			}
		}
		Test.TestEqual(TEXT("quanti avvisi"), LogLines, static_cast<int32>(Expected->GetNumberField(TEXT("log"))));
		return Good;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPackScanFakeTest, "VoxShow.Pack.Scansione.Finti",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPackScanFakeTest::RunTest(const FString& Parameters)
{
	const FString Data = FPaths::Combine(FPaths::ProjectDir(), TEXT("Source/VoxShowTests/Data"));
	TSharedPtr<FJsonObject> Recipe;
	TSharedPtr<FJsonObject> Expected;
	FString Error;
	if (!LoadJson(FPaths::Combine(Data, TEXT("packs-finti.json")), Recipe, Error)
		|| !LoadJson(FPaths::Combine(Data, TEXT("packs-casi.json")), Expected, Error))
	{
		AddError(Error);
		return false;
	}
	// I pack finti su disco, ogni volta da capo.
	const FString Root = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Temp/packs-finti"));
	IFileManager::Get().DeleteDirectory(*Root, false, true);
	for (const TPair<FString, TSharedPtr<FJsonValue>>& File : Recipe->GetObjectField(TEXT("files"))->Values)
	{
		if (!FFileHelper::SaveStringToFile(File.Value->AsString(), *FPaths::Combine(Root, File.Key),
			FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
		{
			AddError(FString::Printf(TEXT("non riesco a scrivere %s"), *File.Key));
			return false;
		}
	}
	TArray<FString> Log;
	const TArray<FVoxDubPack> Packs = FVoxPacks::Scan({ { Root, TEXT("prova") } }, &Log);
	const int32 Good = Compare(*this, Packs, Log.Num(), Expected);
	AddInfo(FString::Printf(TEXT("%d pack finti su %d letti come packs.js"), Good, Packs.Num()));
	IFileManager::Get().DeleteDirectory(*Root, false, true);
	return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPackScanRealTest, "VoxShow.Pack.Scansione.Veri",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPackScanRealTest::RunTest(const FString& Parameters)
{
	const FString File = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData/packs-reali.json"));
	if (!IFileManager::Get().FileExists(*File))
	{
		AddInfo(TEXT("nessun file dei pack veri: si genera con Tools/vettori_packs.js --pack-reali"));
		return true;
	}
	TSharedPtr<FJsonObject> Expected;
	FString Error;
	if (!LoadJson(File, Expected, Error))
	{
		AddError(Error);
		return false;
	}
	TArray<FString> Log;
	const double Start = FPlatformTime::Seconds();
	const TArray<FVoxDubPack> Packs = FVoxPacks::Scan(FVoxPacks::DefaultRoots(), &Log);
	const double Seconds = FPlatformTime::Seconds() - Start;
	const int32 Good = Compare(*this, Packs, Log.Num(), Expected);
	AddInfo(FString::Printf(TEXT("%d pack veri su %d letti come packs.js, in %.2f s"), Good, Packs.Num(), Seconds));
	return !HasAnyErrors();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxPackNumbersTest, "VoxShow.Pack.Scansione.Numeri",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxPackNumbersTest::RunTest(const FString& Parameters)
{
	// Come Number(testo) in JavaScript.
	struct FCase { const TCHAR* Text; double Want; };
	const FCase Cases[] = {
		{ TEXT(""), 0.0 }, { TEXT("  "), 0.0 }, { TEXT("1.5"), 1.5 }, { TEXT(" 2 "), 2.0 }, { TEXT("0x10"), 16.0 },
		{ TEXT("0b11"), 3.0 }, { TEXT("0o7"), 7.0 }, { TEXT("1e1"), 10.0 }, { TEXT(".5"), 0.5 }, { TEXT("5."), 5.0 },
		{ TEXT("+3"), 3.0 }, { TEXT("-2.5"), -2.5 }, { TEXT(" 3 "), 3.0 },
	};
	for (const FCase& Case : Cases)
	{
		TestEqual(FString::Printf(TEXT("Number(\"%s\")"), Case.Text), FVoxPacks::JsStringToNumber(Case.Text), Case.Want);
	}
	const TCHAR* NotNumbers[] = { TEXT("abc"), TEXT("1_000"), TEXT("0x"), TEXT("-0x10"), TEXT("1,5"), TEXT("Inf"), TEXT("e5") };
	for (const TCHAR* Text : NotNumbers)
	{
		TestTrue(FString::Printf(TEXT("Number(\"%s\") è NaN"), Text), std::isnan(FVoxPacks::JsStringToNumber(Text)));
	}
	TestTrue(TEXT("Number(\"Infinity\")"), std::isinf(FVoxPacks::JsStringToNumber(TEXT("Infinity"))));
	return !HasAnyErrors();
}
