#include "UI/VoxUiTokens.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VoxShow.h"

namespace VoxUiTokens
{
	/** Il colore del file (sRGB, #RRGGBB) come lo vuole Slate (lineare). */
	FLinearColor FromHex(const FString& Hex)
	{
		return FLinearColor(FColor::FromHex(Hex));
	}

	/** Le voci del file, nello stesso ordine dei campi. */
	struct FColorKey
	{
		const TCHAR* Key;
		FLinearColor FVoxUiTokens::* Field;
	};
	const FColorKey ColorKeys[] = {
		{ TEXT("background"), &FVoxUiTokens::Background }, { TEXT("surface"), &FVoxUiTokens::Surface },
		{ TEXT("raised"), &FVoxUiTokens::Raised }, { TEXT("outline"), &FVoxUiTokens::Outline },
		{ TEXT("text"), &FVoxUiTokens::Text }, { TEXT("textSecondary"), &FVoxUiTokens::TextSecondary },
		{ TEXT("action"), &FVoxUiTokens::Action }, { TEXT("onAction"), &FVoxUiTokens::OnAction },
		{ TEXT("focus"), &FVoxUiTokens::Focus }, { TEXT("recording"), &FVoxUiTokens::Recording },
		{ TEXT("ready"), &FVoxUiTokens::Ready }, { TEXT("paper"), &FVoxUiTokens::Paper }, { TEXT("ink"), &FVoxUiTokens::Ink } };

	struct FNumberKey
	{
		const TCHAR* Group;
		const TCHAR* Key;
		float FVoxUiTokens::* Field;
	};
	const FNumberKey NumberKeys[] = {
		{ TEXT("textSizes"), TEXT("label"), &FVoxUiTokens::Label }, { TEXT("textSizes"), TEXT("caption"), &FVoxUiTokens::Caption },
		{ TEXT("textSizes"), TEXT("body"), &FVoxUiTokens::Body }, { TEXT("textSizes"), TEXT("dialogue"), &FVoxUiTokens::Dialogue },
		{ TEXT("textSizes"), TEXT("title"), &FVoxUiTokens::Title }, { TEXT("textSizes"), TEXT("display"), &FVoxUiTokens::Display },
		{ TEXT("spacing"), TEXT("xs"), &FVoxUiTokens::Xs }, { TEXT("spacing"), TEXT("sm"), &FVoxUiTokens::Sm },
		{ TEXT("spacing"), TEXT("md"), &FVoxUiTokens::Md }, { TEXT("spacing"), TEXT("lg"), &FVoxUiTokens::Lg },
		{ TEXT("spacing"), TEXT("xl"), &FVoxUiTokens::Xl }, { TEXT("spacing"), TEXT("xxl"), &FVoxUiTokens::Xxl },
		{ TEXT("spacing"), TEXT("section"), &FVoxUiTokens::Section }, { TEXT("spacing"), TEXT("page"), &FVoxUiTokens::Page },
		{ TEXT("radii"), TEXT("tag"), &FVoxUiTokens::RadiusTag }, { TEXT("radii"), TEXT("control"), &FVoxUiTokens::RadiusControl },
		{ TEXT("radii"), TEXT("panel"), &FVoxUiTokens::RadiusPanel } };

	struct FDurationKey
	{
		const TCHAR* Key;
		int32 FVoxUiTokens::* Field;
	};
	const FDurationKey DurationKeys[] = {
		{ TEXT("press"), &FVoxUiTokens::PressMs }, { TEXT("transition"), &FVoxUiTokens::TransitionMs },
		{ TEXT("pageTurn"), &FVoxUiTokens::PageTurnMs } };
}

FVoxUiTokens FVoxUiTokens::Defaults()
{
	using VoxUiTokens::FromHex;
	FVoxUiTokens Tokens;
	Tokens.Background = FromHex(TEXT("#101C20"));
	Tokens.Surface = FromHex(TEXT("#192C30"));
	Tokens.Raised = FromHex(TEXT("#213A3C"));
	Tokens.Outline = FromHex(TEXT("#7D999A"));
	Tokens.Text = FromHex(TEXT("#FBF5E8"));
	Tokens.TextSecondary = FromHex(TEXT("#B9CCCA"));
	Tokens.Action = FromHex(TEXT("#F0A43A"));
	Tokens.OnAction = FromHex(TEXT("#1E1206"));
	Tokens.Focus = FromHex(TEXT("#FFD287"));
	Tokens.Recording = FromHex(TEXT("#FF8A7D"));
	Tokens.Ready = FromHex(TEXT("#57D38C"));
	Tokens.Paper = FromHex(TEXT("#ECE4D3"));
	Tokens.Ink = FromHex(TEXT("#1C1915"));
	Tokens.ScriptFont = TEXT("Courier Prime");
	return Tokens;
}

FString FVoxUiTokens::Parse(const FString& Json, FVoxUiTokens& Out)
{
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid())
	{
		return TEXT("non è un JSON");
	}
	FVoxUiTokens Tokens = Defaults();
	const TSharedPtr<FJsonObject>* Group = nullptr;
	if (!Root->TryGetObjectField(TEXT("colors"), Group))
	{
		return TEXT("mancano i colori");
	}
	for (const VoxUiTokens::FColorKey& Key : VoxUiTokens::ColorKeys)
	{
		FString Hex;
		if (!(*Group)->TryGetStringField(Key.Key, Hex) || !Hex.StartsWith(TEXT("#")) || Hex.Len() != 7)
		{
			return FString::Printf(TEXT("manca il colore %s"), Key.Key);
		}
		Tokens.*Key.Field = VoxUiTokens::FromHex(Hex);
	}
	if (Root->TryGetObjectField(TEXT("fonts"), Group))
	{
		(*Group)->TryGetStringField(TEXT("script"), Tokens.ScriptFont);
	}
	for (const VoxUiTokens::FNumberKey& Key : VoxUiTokens::NumberKeys)
	{
		double Value = 0.0;
		if (!Root->TryGetObjectField(Key.Group, Group) || !(*Group)->TryGetNumberField(Key.Key, Value) || Value <= 0.0)
		{
			return FString::Printf(TEXT("manca %s.%s"), Key.Group, Key.Key);
		}
		Tokens.*Key.Field = static_cast<float>(Value);
	}
	for (const VoxUiTokens::FDurationKey& Key : VoxUiTokens::DurationKeys)
	{
		int32 Value = 0;
		if (!Root->TryGetObjectField(TEXT("durationsMs"), Group) || !(*Group)->TryGetNumberField(Key.Key, Value) || Value <= 0)
		{
			return FString::Printf(TEXT("manca durationsMs.%s"), Key.Key);
		}
		Tokens.*Key.Field = Value;
	}
	Out = MoveTemp(Tokens);
	return FString();
}

FString FVoxUiTokens::FilePath()
{
	return FPaths::Combine(FPaths::ProjectDir(), TEXT("Data"), TEXT("ui-token.json"));
}

const FVoxUiTokens& FVoxUiTokens::Get()
{
	static const FVoxUiTokens Tokens = []()
	{
		FVoxUiTokens Read = Defaults();
		FString Json;
		if (FFileHelper::LoadFileToString(Json, *FilePath()))
		{
			const FString Error = Parse(Json, Read);
			if (!Error.IsEmpty())
			{
				UE_LOG(LogVoxShow, Warning, TEXT("interfaccia: %s non va (%s): uso i token del gioco"), *FilePath(), *Error);
				Read = Defaults();
			}
		}
		return Read;
	}();
	return Tokens;
}

FString FVoxUiTokens::Describe() const
{
	TArray<FString> Parts;
	for (const VoxUiTokens::FColorKey& Key : VoxUiTokens::ColorKeys)
	{
		Parts.Add(FString::Printf(TEXT("%s=%s"), Key.Key, *(this->*Key.Field).ToFColor(true).ToHex()));
	}
	Parts.Add(FString::Printf(TEXT("script=%s"), *ScriptFont));
	for (const VoxUiTokens::FNumberKey& Key : VoxUiTokens::NumberKeys)
	{
		Parts.Add(FString::Printf(TEXT("%s.%s=%g"), Key.Group, Key.Key, this->*Key.Field));
	}
	for (const VoxUiTokens::FDurationKey& Key : VoxUiTokens::DurationKeys)
	{
		Parts.Add(FString::Printf(TEXT("%s=%d"), Key.Key, this->*Key.Field));
	}
	return FString::Join(Parts, TEXT(" "));
}
