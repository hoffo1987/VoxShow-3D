#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "HAL/FileManager.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Packs/VoxGodotConfig.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#include <cmath>
#include <limits>

// Il lettore dei pack contro il suo riferimento, src/main/godotcfg.js di VoxShow 2D.
// I casi stanno in Source/VoxShowTests/Data/godotcfg-casi.json e li genera Tools/vettori_godotcfg.js dal codice JS:
// per ogni testo, quello che ne ricava il JS e quanti avvisi dà. Se c'è anche Saved/TestData/godotcfg-pack-reali.json
// (i file veri dei pack sul PC, mai nel repository) si provano anche quelli.

namespace
{
	const TCHAR* EJsonName(EJson Type)
	{
		switch (Type)
		{
		case EJson::Null: return TEXT("null");
		case EJson::String: return TEXT("stringa");
		case EJson::Number: return TEXT("numero");
		case EJson::Boolean: return TEXT("bool");
		case EJson::Array: return TEXT("array");
		case EJson::Object: return TEXT("oggetto");
		default: return TEXT("niente");
		}
	}

	// Nei casi, i numeri che JSON non sa scrivere sono {"$number": "NaN" | "Infinity" | "-Infinity"}.
	bool SpecialNumber(const TSharedPtr<FJsonValue>& Value, double& Out)
	{
		if (!Value.IsValid() || Value->Type != EJson::Object)
		{
			return false;
		}
		const TSharedPtr<FJsonObject>& Object = Value->AsObject();
		FString Name;
		if (Object->Values.Num() != 1 || !Object->TryGetStringField(TEXT("$number"), Name))
		{
			return false;
		}
		if (Name == TEXT("NaN")) Out = std::numeric_limits<double>::quiet_NaN();
		else if (Name == TEXT("Infinity")) Out = std::numeric_limits<double>::infinity();
		else if (Name == TEXT("-Infinity")) Out = -std::numeric_limits<double>::infinity();
		else return false;
		return true;
	}

	// Confronto profondo; la prima differenza finisce in Diff con il percorso.
	bool SameValue(const TSharedPtr<FJsonValue>& Actual, const TSharedPtr<FJsonValue>& Expected, const FString& Path, FString& Diff)
	{
		double Special = 0;
		if (SpecialNumber(Expected, Special))
		{
			const bool bSame = Actual.IsValid() && Actual->Type == EJson::Number
				&& ((std::isnan(Special) && std::isnan(Actual->AsNumber())) || Actual->AsNumber() == Special);
			if (!bSame) Diff = FString::Printf(TEXT("%s: atteso %s"), *Path, *FVoxGodotConfig::NumberToJsString(Special));
			return bSame;
		}
		if (!Actual.IsValid() || !Expected.IsValid() || Actual->Type != Expected->Type)
		{
			Diff = FString::Printf(TEXT("%s: atteso %s, letto %s"), *Path,
				Expected.IsValid() ? EJsonName(Expected->Type) : TEXT("niente"), Actual.IsValid() ? EJsonName(Actual->Type) : TEXT("niente"));
			return false;
		}
		switch (Expected->Type)
		{
		case EJson::String:
			if (Actual->AsString() != Expected->AsString())
			{
				Diff = FString::Printf(TEXT("%s: atteso «%s», letto «%s»"), *Path, *Expected->AsString(), *Actual->AsString());
				return false;
			}
			return true;
		case EJson::Number:
			if (Actual->AsNumber() != Expected->AsNumber())
			{
				Diff = FString::Printf(TEXT("%s: atteso %s, letto %s"), *Path,
					*FVoxGodotConfig::NumberToJsString(Expected->AsNumber()), *FVoxGodotConfig::NumberToJsString(Actual->AsNumber()));
				return false;
			}
			return true;
		case EJson::Boolean:
			if (Actual->AsBool() != Expected->AsBool())
			{
				Diff = FString::Printf(TEXT("%s: bool diverso"), *Path);
				return false;
			}
			return true;
		case EJson::Array:
		{
			const TArray<TSharedPtr<FJsonValue>>& A = Actual->AsArray();
			const TArray<TSharedPtr<FJsonValue>>& E = Expected->AsArray();
			if (A.Num() != E.Num())
			{
				Diff = FString::Printf(TEXT("%s: attesi %d elementi, letti %d"), *Path, E.Num(), A.Num());
				return false;
			}
			for (int32 K = 0; K < E.Num(); ++K)
			{
				if (!SameValue(A[K], E[K], FString::Printf(TEXT("%s[%d]"), *Path, K), Diff)) return false;
			}
			return true;
		}
		case EJson::Object:
		{
			const TSharedPtr<FJsonObject>& A = Actual->AsObject();
			const TSharedPtr<FJsonObject>& E = Expected->AsObject();
			if (A->Values.Num() != E->Values.Num())
			{
				Diff = FString::Printf(TEXT("%s: attese %d chiavi, lette %d"), *Path, E->Values.Num(), A->Values.Num());
				return false;
			}
			for (const auto& Pair : E->Values)
			{
				const FString Key(Pair.Key);
				const TSharedPtr<FJsonValue> Other = A->TryGetField(Key);
				if (!Other.IsValid())
				{
					Diff = FString::Printf(TEXT("%s: manca la chiave «%s»"), *Path, *Key);
					return false;
				}
				if (!SameValue(Other, Pair.Value, Path + TEXT(".") + Key, Diff)) return false;
			}
			return true;
		}
		default:
			return true;
		}
	}

	bool LoadCases(const FString& File, TArray<TSharedPtr<FJsonValue>>& OutCases, FString& OutError)
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *File))
		{
			OutError = TEXT("non riesco a leggere ") + File;
			return false;
		}
		TSharedPtr<FJsonObject> Root;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
		{
			OutError = TEXT("JSON non valido in ") + File;
			return false;
		}
		const TArray<TSharedPtr<FJsonValue>>* Cases = nullptr;
		if (!Root->TryGetArrayField(TEXT("cases"), Cases) || Cases->Num() == 0)
		{
			OutError = TEXT("nessun caso in ") + File;
			return false;
		}
		OutCases = *Cases;
		return true;
	}

	// Prova tutti i casi di un file; restituisce quanti ne sono andati male.
	int32 RunCases(FAutomationTestBase& Test, const TArray<TSharedPtr<FJsonValue>>& Cases)
	{
		int32 Bad = 0;
		for (const TSharedPtr<FJsonValue>& CaseValue : Cases)
		{
			const TSharedPtr<FJsonObject>& Case = CaseValue->AsObject();
			const FString Name = Case->GetStringField(TEXT("name"));
			TArray<FString> Warnings;
			const TSharedRef<FJsonObject> Parsed = FVoxGodotConfig::Parse(Case->GetStringField(TEXT("text")), &Warnings);
			FString Diff;
			const bool bSame = SameValue(MakeShared<FJsonValueObject>(Parsed), Case->TryGetField(TEXT("expected")), TEXT("risultato"), Diff);
			const int32 ExpectedWarnings = static_cast<int32>(Case->GetNumberField(TEXT("warnings")));
			if (!bSame)
			{
				Test.AddError(FString::Printf(TEXT("%s: %s"), *Name, *Diff));
			}
			else if (Warnings.Num() != ExpectedWarnings)
			{
				Test.AddError(FString::Printf(TEXT("%s: attesi %d avvisi, dati %d"), *Name, ExpectedWarnings, Warnings.Num()));
			}
			Bad += (!bSame || Warnings.Num() != ExpectedWarnings) ? 1 : 0;
		}
		return Bad;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxGodotConfigCasesTest, "VoxShow.Pack.GodotConfig.CasiDelRiferimento",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxGodotConfigCasesTest::RunTest(const FString& Parameters)
{
	TArray<TSharedPtr<FJsonValue>> Cases;
	FString Error;
	const FString File = FPaths::Combine(FPaths::ProjectDir(), TEXT("Source/VoxShowTests/Data/godotcfg-casi.json"));
	if (!LoadCases(File, Cases, Error))
	{
		AddError(Error);
		return false;
	}
	const int32 Bad = RunCases(*this, Cases);
	AddInfo(FString::Printf(TEXT("%d casi su %d uguali a godotcfg.js"), Cases.Num() - Bad, Cases.Num()));
	return Bad == 0;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxGodotConfigRealPacksTest, "VoxShow.Pack.GodotConfig.PackVeri",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxGodotConfigRealPacksTest::RunTest(const FString& Parameters)
{
	const FString File = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("TestData/godotcfg-pack-reali.json"));
	if (!IFileManager::Get().FileExists(*File))
	{
		AddInfo(TEXT("nessun file dei pack veri: si generano con Tools/vettori_godotcfg.js --pack-reali"));
		return true;
	}
	TArray<TSharedPtr<FJsonValue>> Cases;
	FString Error;
	if (!LoadCases(File, Cases, Error))
	{
		AddError(Error);
		return false;
	}
	const int32 Bad = RunCases(*this, Cases);
	AddInfo(FString::Printf(TEXT("%d file veri su %d letti come godotcfg.js"), Cases.Num() - Bad, Cases.Num()));
	return Bad == 0;
}

// I casi di test/scan-check.js scritti per esteso, da leggere come esempio d'uso.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxGodotConfigBasicsTest, "VoxShow.Pack.GodotConfig.CasiBase",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxGodotConfigBasicsTest::RunTest(const FString& Parameters)
{
	TArray<FString> Warnings;
	const TSharedRef<FJsonObject> C = FVoxGodotConfig::Parse(
		TEXT("[data]\r\n\r\ncaption=\"[A] \\\"ciao\\\"\\n\"\r\nimage=\"x.png\"\r\ndub_timestamps=[0.320, 2]\r\n")
		TEXT("dub_characters=PackedStringArray(\"A\", \"B\")\r\nflag=true\r\nbad=@@@\r\n"), &Warnings);
	const TSharedPtr<FJsonObject> Data = C->GetObjectField(TEXT("data"));
	TestEqual(TEXT("caption"), Data->GetStringField(TEXT("caption")), FString(TEXT("[A] \"ciao\"\n")));
	TestEqual(TEXT("image"), Data->GetStringField(TEXT("image")), FString(TEXT("x.png")));
	const TArray<TSharedPtr<FJsonValue>>& Times = Data->GetArrayField(TEXT("dub_timestamps"));
	TestEqual(TEXT("due tempi"), Times.Num(), 2);
	if (Times.Num() == 2)
	{
		TestEqual(TEXT("primo tempo"), Times[0]->AsNumber(), 0.32);
		TestEqual(TEXT("secondo tempo"), Times[1]->AsNumber(), 2.0);
	}
	const TArray<TSharedPtr<FJsonValue>>& Characters = Data->GetArrayField(TEXT("dub_characters"));
	TestTrue(TEXT("personaggi A e B"), Characters.Num() == 2 && Characters[0]->AsString() == TEXT("A") && Characters[1]->AsString() == TEXT("B"));
	TestTrue(TEXT("flag"), Data->GetBoolField(TEXT("flag")));
	TestEqual(TEXT("un valore illeggibile diventa testo"), Data->GetStringField(TEXT("bad")), FString(TEXT("@@@")));
	TestEqual(TEXT("con un avviso"), Warnings.Num(), 1);

	const TSharedRef<FJsonObject> D = FVoxGodotConfig::Parse(TEXT("[data]\ntags=Array[String]([\"x\", \"y\"])\nd={\n\"a\": 1,\n\"b\": [1, 2]\n}\n"));
	const TSharedPtr<FJsonObject> DData = D->GetObjectField(TEXT("data"));
	TestEqual(TEXT("tipo generico"), DData->GetArrayField(TEXT("tags")).Num(), 2);
	TestEqual(TEXT("dizionario"), DData->GetObjectField(TEXT("d"))->GetNumberField(TEXT("a")), 1.0);

	TestEqual(TEXT("numeri come JS"), FVoxGodotConfig::NumberToJsString(1e21), FString(TEXT("1e+21")));
	TestEqual(TEXT("numeri piccoli come JS"), FVoxGodotConfig::NumberToJsString(1.5e-7), FString(TEXT("1.5e-7")));
	TestEqual(TEXT("decimali come JS"), FVoxGodotConfig::NumberToJsString(0.000001), FString(TEXT("0.000001")));
	TestEqual(TEXT("interi come JS"), FVoxGodotConfig::NumberToJsString(123456789012345680000.0), FString(TEXT("123456789012345680000")));
	return true;
}
