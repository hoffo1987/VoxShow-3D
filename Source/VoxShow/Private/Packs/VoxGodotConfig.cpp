#include "Packs/VoxGodotConfig.h"

#include "Dom/JsonValue.h"

#include <charconv>
#include <cmath>
#include <limits>

// Porta di src/main/godotcfg.js (VoxShow 2D). I commenti con «JS:» dicono quale riga dell'originale si imita
// quando il comportamento non è ovvio. Senza eccezioni (UE le tiene spente): un errore ferma il valore con
// bFailed e Error, e il lettore ripiega sul testo della riga come fa il JS nel suo catch.

namespace
{
	// Gli spazi di \s in JavaScript, gli stessi che toglie String.prototype.trim.
	bool IsJsSpace(TCHAR C)
	{
		switch (C)
		{
		case 0x09: case 0x0A: case 0x0B: case 0x0C: case 0x0D: case 0x20:
		case 0xA0: case 0x1680: case 0x2028: case 0x2029: case 0x202F: case 0x205F: case 0x3000: case 0xFEFF:
			return true;
		default:
			return C >= 0x2000 && C <= 0x200A;
		}
	}

	bool IsDigit(TCHAR C) { return C >= TEXT('0') && C <= TEXT('9'); }
	bool IsIdentStart(TCHAR C) { return (C >= TEXT('A') && C <= TEXT('Z')) || (C >= TEXT('a') && C <= TEXT('z')) || C == TEXT('_'); }
	bool IsIdentChar(TCHAR C) { return IsIdentStart(C) || IsDigit(C); }

	int32 HexDigit(TCHAR C)
	{
		if (C >= TEXT('0') && C <= TEXT('9')) return C - TEXT('0');
		if (C >= TEXT('a') && C <= TEXT('f')) return C - TEXT('a') + 10;
		if (C >= TEXT('A') && C <= TEXT('F')) return C - TEXT('A') + 10;
		return -1;
	}

	FString JsTrim(const FString& S, int32 Begin, int32 End)
	{
		while (Begin < End && IsJsSpace(S[Begin])) ++Begin;
		while (End > Begin && IsJsSpace(S[End - 1])) --End;
		return S.Mid(Begin, End - Begin);
	}

	// JS: parseInt(testo, 16). Spazi in testa, segno, «0x» facoltativo, poi le cifre esadecimali che ci sono.
	bool JsParseIntHex(const FString& S, int32 Begin, int32 End, double& Out)
	{
		int32 P = Begin;
		while (P < End && IsJsSpace(S[P])) ++P;
		double Sign = 1;
		if (P < End && (S[P] == TEXT('-') || S[P] == TEXT('+')))
		{
			Sign = S[P] == TEXT('-') ? -1 : 1;
			++P;
		}
		if (P + 1 < End && S[P] == TEXT('0') && (S[P + 1] == TEXT('x') || S[P + 1] == TEXT('X')))
		{
			P += 2;
		}
		double Value = 0;
		bool bAny = false;
		while (P < End && HexDigit(S[P]) >= 0)
		{
			Value = Value * 16 + HexDigit(S[P]);
			bAny = true;
			++P;
		}
		Out = Sign * Value;
		return bAny;
	}

	void AppendCodePoint(FString& S, uint32 Code)
	{
		if (Code > 0xFFFF)
		{
			Code -= 0x10000;
			S.AppendChar(static_cast<TCHAR>(0xD800 + (Code >> 10)));
			S.AppendChar(static_cast<TCHAR>(0xDC00 + (Code & 0x3FF)));
		}
		else
		{
			S.AppendChar(static_cast<TCHAR>(Code));
		}
	}

	// JS: JSON.stringify di un carattere, per il messaggio «carattere inatteso».
	FString JsonQuoteChar(TCHAR C)
	{
		switch (C)
		{
		case TEXT('"'): return TEXT("\"\\\"\"");
		case TEXT('\\'): return TEXT("\"\\\\\"");
		case 0x08: return TEXT("\"\\b\"");
		case 0x0C: return TEXT("\"\\f\"");
		case 0x0A: return TEXT("\"\\n\"");
		case 0x0D: return TEXT("\"\\r\"");
		case 0x09: return TEXT("\"\\t\"");
		default: break;
		}
		if (C < 0x20 || (C >= 0xD800 && C <= 0xDFFF))
		{
			return FString::Printf(TEXT("\"\\u%04x\""), static_cast<uint32>(C));
		}
		return FString(TEXT("\"")) + C + TEXT("\"");
	}

	class FGodotParser
	{
	public:
		explicit FGodotParser(const FString& InText)
			: T(InText), N(InText.Len())
		{
		}

		TSharedRef<FJsonObject> Run(TArray<FString>* Warnings)
		{
			TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
			TMap<FString, TSharedPtr<FJsonObject>> Sections;
			auto SectionObject = [&Out, &Sections](const FString& Name) -> TSharedPtr<FJsonObject>
			{
				if (TSharedPtr<FJsonObject>* Found = Sections.Find(Name))
				{
					return *Found;
				}
				TSharedPtr<FJsonObject> Created = MakeShared<FJsonObject>();
				Sections.Add(Name, Created);
				Out->SetField(Name, MakeShared<FJsonValueObject>(Created));
				return Created;
			};

			if (N > 0 && T[0] == 0xFEFF)
			{
				I = 1;
			}
			FString Section;
			while (I < N)
			{
				SkipWsAll();
				if (I >= N)
				{
					break;
				}
				if (T[I] == TEXT('['))
				{
					const int32 End = FindFrom(TEXT(']'), I);
					const int32 Nl = FindFrom(TEXT('\n'), I);
					if (End != INDEX_NONE && (Nl == INDEX_NONE || End < Nl))
					{
						Section = JsTrim(T, I + 1, End);
						SectionObject(Section);
						I = End + 1;
						continue;
					}
				}
				// chiave=valore
				const int32 LineStart = I;
				const int32 Eq = FindFrom(TEXT('='), I);
				const int32 Nl = FindFrom(TEXT('\n'), I);
				if (Eq == INDEX_NONE || (Nl != INDEX_NONE && Nl < Eq))
				{
					ReadLineRest();
					continue;
				}
				const FString Key = JsTrim(T, LineStart, Eq);
				I = Eq + 1;
				SkipWsInline();
				const int32 ValueStart = I;
				bFailed = false;
				TSharedPtr<FJsonValue> Value = ParseValue(0);
				if (bFailed || !Value.IsValid())
				{
					I = ValueStart;
					Value = MakeShared<FJsonValueString>(ReadLineRest());
					if (Warnings)
					{
						Warnings->Add(FString::Printf(TEXT("chiave \"%s\": %s (letta come testo)"), *Key, *Error));
					}
				}
				TSharedPtr<FJsonObject> Target = SectionObject(Section);
				if (!Key.IsEmpty())
				{
					Target->SetField(Key, Value);
				}
			}
			return Out;
		}

	private:
		const FString& T;
		const int32 N;
		int32 I = 0;
		bool bFailed = false;
		FString Error;

		bool Is(int32 K, TCHAR C) const { return K >= 0 && K < N && T[K] == C; }

		int32 FindFrom(TCHAR C, int32 From) const
		{
			for (int32 K = From; K < N; ++K)
			{
				if (T[K] == C)
				{
					return K;
				}
			}
			return INDEX_NONE;
		}

		TSharedPtr<FJsonValue> Fail(const TCHAR* Message)
		{
			bFailed = true;
			Error = Message;
			return nullptr;
		}

		void SkipWsInline()
		{
			while (I < N && (T[I] == TEXT(' ') || T[I] == TEXT('\t'))) ++I;
		}

		void SkipWsAll()
		{
			for (;;)
			{
				while (I < N && IsJsSpace(T[I])) ++I;
				if (I < N && (T[I] == TEXT(';') || T[I] == TEXT('#')))
				{
					while (I < N && T[I] != TEXT('\n')) ++I;
					continue;
				}
				break;
			}
		}

		FString ReadLineRest()
		{
			const int32 Start = FMath::Min(I, N);
			while (I < N && T[I] != TEXT('\n')) ++I;
			return JsTrim(T, Start, FMath::Min(I, N));
		}

		TSharedPtr<FJsonValue> ParseString()
		{
			++I; // T[I] era la virgoletta
			FString S;
			while (I < N)
			{
				const TCHAR C = T[I++];
				if (C == TEXT('"'))
				{
					return MakeShared<FJsonValueString>(MoveTemp(S));
				}
				if (C != TEXT('\\'))
				{
					S.AppendChar(C);
					continue;
				}
				const bool bHasEscape = I < N; // JS: text[i++] può essere undefined in fondo al testo
				const TCHAR E = bHasEscape ? T[I] : 0;
				++I;
				if (!bHasEscape)
				{
					continue;
				}
				switch (E)
				{
				case TEXT('n'): S.AppendChar(TEXT('\n')); break;
				case TEXT('t'): S.AppendChar(TEXT('\t')); break;
				case TEXT('r'): S.AppendChar(TEXT('\r')); break;
				case TEXT('b'): S.AppendChar(TEXT('\b')); break;
				case TEXT('f'): S.AppendChar(TEXT('\f')); break;
				case TEXT('u'):
				case TEXT('U'):
				{
					const int32 Len = E == TEXT('u') ? 4 : 6;
					double Code = 0;
					const bool bOk = JsParseIntHex(T, FMath::Min(I, N), FMath::Min(I + Len, N), Code);
					I += Len;
					if (!bOk)
					{
						break; // JS: parseInt dà NaN, non si aggiunge niente
					}
					if (E == TEXT('u'))
					{
						// JS: String.fromCharCode tiene i 16 bit bassi (ToUint16)
						const double Wrapped = std::fmod(std::fmod(Code, 65536.0) + 65536.0, 65536.0);
						S.AppendChar(static_cast<TCHAR>(static_cast<uint32>(Wrapped)));
					}
					else if (Code >= 0 && Code <= 0x10FFFF)
					{
						AppendCodePoint(S, static_cast<uint32>(Code)); // JS: fromCodePoint, fuori intervallo si ignora
					}
					break;
				}
				default: S.AppendChar(E); break; // anche \" \\ \/ \' e gli escape sconosciuti
				}
			}
			return Fail(TEXT("stringa non chiusa"));
		}

		// JS: /^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?/ sui primi 64 caratteri. Restituisce la lunghezza, 0 se niente.
		int32 MatchNumber() const
		{
			const int32 L = FMath::Min(N, I + 64);
			int32 P = I;
			if (P < L && (T[P] == TEXT('-') || T[P] == TEXT('+'))) ++P;
			if (P < L && IsDigit(T[P]))
			{
				while (P < L && IsDigit(T[P])) ++P;
				if (P < L && T[P] == TEXT('.'))
				{
					++P;
					while (P < L && IsDigit(T[P])) ++P;
				}
			}
			else if (P + 1 < L && T[P] == TEXT('.') && IsDigit(T[P + 1]))
			{
				P += 2;
				while (P < L && IsDigit(T[P])) ++P;
			}
			else
			{
				return 0;
			}
			if (P < L && (T[P] == TEXT('e') || T[P] == TEXT('E')))
			{
				int32 Q = P + 1;
				if (Q < L && (T[Q] == TEXT('-') || T[Q] == TEXT('+'))) ++Q;
				if (Q < L && IsDigit(T[Q]))
				{
					while (Q < L && IsDigit(T[Q])) ++Q;
					P = Q;
				}
			}
			return P - I;
		}

		// Gli elementi di un array o gli argomenti di un costruttore, fino a Close. false se malformati.
		bool ParseList(TCHAR Close, int32 Depth, const TCHAR* Malformed, TArray<TSharedPtr<FJsonValue>>& Items)
		{
			for (;;)
			{
				SkipWsAll();
				if (Is(I, Close))
				{
					++I;
					return true;
				}
				TSharedPtr<FJsonValue> Item = ParseValue(Depth + 1);
				if (bFailed)
				{
					return false;
				}
				Items.Add(Item);
				SkipWsAll();
				if (Is(I, TEXT(',')))
				{
					++I;
					continue;
				}
				if (Is(I, Close))
				{
					++I;
					return true;
				}
				Fail(Malformed);
				return false;
			}
		}

		TSharedPtr<FJsonValue> ParseValue(int32 Depth)
		{
			if (Depth > 64)
			{
				return Fail(TEXT("annidamento eccessivo"));
			}
			SkipWsAll();
			if (I >= N)
			{
				return Fail(TEXT("valore mancante"));
			}
			const TCHAR C = T[I];
			if (C == TEXT('"'))
			{
				return ParseString();
			}
			if ((C == TEXT('&') || C == TEXT('^')) && Is(I + 1, TEXT('"')))
			{
				++I;
				return ParseString();
			}
			if (C == TEXT('['))
			{
				++I;
				TArray<TSharedPtr<FJsonValue>> Items;
				if (!ParseList(TEXT(']'), Depth, TEXT("array malformato"), Items))
				{
					return nullptr;
				}
				return MakeShared<FJsonValueArray>(MoveTemp(Items));
			}
			if (C == TEXT('{'))
			{
				++I;
				TSharedPtr<FJsonObject> Object = MakeShared<FJsonObject>();
				for (;;)
				{
					SkipWsAll();
					if (Is(I, TEXT('}')))
					{
						++I;
						return MakeShared<FJsonValueObject>(Object);
					}
					TSharedPtr<FJsonValue> Key = ParseValue(Depth + 1);
					if (bFailed)
					{
						return nullptr;
					}
					SkipWsAll();
					if (!Is(I, TEXT(':')))
					{
						return Fail(TEXT("dizionario malformato"));
					}
					++I;
					TSharedPtr<FJsonValue> Value = ParseValue(Depth + 1);
					if (bFailed)
					{
						return nullptr;
					}
					Object->SetField(FVoxGodotConfig::ToJsString(Key), Value);
					SkipWsAll();
					if (Is(I, TEXT(',')))
					{
						++I;
						continue;
					}
					if (Is(I, TEXT('}')))
					{
						++I;
						return MakeShared<FJsonValueObject>(Object);
					}
					return Fail(TEXT("dizionario malformato"));
				}
			}
			if (const int32 NumLen = MatchNumber())
			{
				const FString Literal = T.Mid(I, NumLen);
				I += NumLen;
				return MakeShared<FJsonValueNumber>(FCString::Atod(*Literal));
			}
			if (IsIdentStart(C))
			{
				const int32 L = FMath::Min(N, I + 128);
				int32 P = I + 1;
				while (P < L && IsIdentChar(T[P])) ++P;
				const FString Word = T.Mid(I, P - I);
				I = P;
				if (Word == TEXT("true")) return MakeShared<FJsonValueBoolean>(true);
				if (Word == TEXT("false")) return MakeShared<FJsonValueBoolean>(false);
				if (Word == TEXT("null") || Word == TEXT("nil")) return MakeShared<FJsonValueNull>();
				if (Word == TEXT("inf")) return MakeShared<FJsonValueNumber>(std::numeric_limits<double>::infinity());
				if (Word == TEXT("inf_neg")) return MakeShared<FJsonValueNumber>(-std::numeric_limits<double>::infinity());
				if (Word == TEXT("nan")) return MakeShared<FJsonValueNumber>(std::numeric_limits<double>::quiet_NaN());
				SkipWsInline();
				if (Is(I, TEXT('['))) // tipo generico: Array[String](...)
				{
					int32 D = 0;
					while (I < N)
					{
						if (T[I] == TEXT('['))
						{
							++D;
						}
						else if (T[I] == TEXT(']'))
						{
							--D;
							if (D == 0)
							{
								++I;
								break;
							}
						}
						++I;
					}
					SkipWsInline();
				}
				if (Is(I, TEXT('(')))
				{
					++I;
					TArray<TSharedPtr<FJsonValue>> Args;
					if (!ParseList(TEXT(')'), Depth, TEXT("costruttore malformato"), Args))
					{
						return nullptr;
					}
					if (Args.Num() == 1 && Args[0].IsValid() && Args[0]->Type == EJson::Array)
					{
						return Args[0];
					}
					return MakeShared<FJsonValueArray>(MoveTemp(Args));
				}
				return MakeShared<FJsonValueString>(Word);
			}
			bFailed = true;
			Error = FString(TEXT("carattere inatteso ")) + JsonQuoteChar(C);
			return nullptr;
		}
	};
}

TSharedRef<FJsonObject> FVoxGodotConfig::Parse(const FString& Text, TArray<FString>* OutWarnings)
{
	FGodotParser Parser(Text);
	return Parser.Run(OutWarnings);
}

FString FVoxGodotConfig::NumberToJsString(double Number)
{
	if (std::isnan(Number)) return TEXT("NaN");
	if (std::isinf(Number)) return Number > 0 ? TEXT("Infinity") : TEXT("-Infinity");
	if (Number == 0) return TEXT("0");
	if (Number < 0) return TEXT("-") + NumberToJsString(-Number);

	// Le cifre più corte che tornano allo stesso double, e l'esponente: 1.5e+00 -> "15", 0.
	char Buffer[64];
	const std::to_chars_result Result = std::to_chars(Buffer, Buffer + sizeof(Buffer) - 1, Number, std::chars_format::scientific);
	*Result.ptr = '\0'; // to_chars non chiude la stringa, Atoi sì la legge fino allo zero
	FString Digits;
	int32 Exponent = 0;
	for (char* P = Buffer; P < Result.ptr; ++P)
	{
		if (*P == 'e')
		{
			Exponent = FCStringAnsi::Atoi(P + 1);
			break;
		}
		if (*P != '.')
		{
			Digits.AppendChar(static_cast<TCHAR>(*P));
		}
	}
	// JS (Number::toString): k cifre, il punto decimale dopo n cifre.
	const int32 K = Digits.Len();
	const int32 NPos = Exponent + 1;
	if (K <= NPos && NPos <= 21)
	{
		return Digits + FString::ChrN(NPos - K, TEXT('0'));
	}
	if (0 < NPos && NPos <= 21)
	{
		return Digits.Left(NPos) + TEXT(".") + Digits.Mid(NPos);
	}
	if (-6 < NPos && NPos <= 0)
	{
		return TEXT("0.") + FString::ChrN(-NPos, TEXT('0')) + Digits;
	}
	const int32 E = NPos - 1;
	const FString ExponentText = FString::Printf(TEXT("e%s%d"), E < 0 ? TEXT("-") : TEXT("+"), FMath::Abs(E));
	return K == 1 ? Digits + ExponentText : Digits.Left(1) + TEXT(".") + Digits.Mid(1) + ExponentText;
}

FString FVoxGodotConfig::ToJsString(const TSharedPtr<FJsonValue>& Value)
{
	if (!Value.IsValid())
	{
		return TEXT("undefined");
	}
	switch (Value->Type)
	{
	case EJson::String: return Value->AsString();
	case EJson::Number: return NumberToJsString(Value->AsNumber());
	case EJson::Boolean: return Value->AsBool() ? TEXT("true") : TEXT("false");
	case EJson::Null: return TEXT("null");
	case EJson::Object: return TEXT("[object Object]");
	case EJson::Array:
	{
		// JS: Array.prototype.join(","): null diventa vuoto
		FString Joined;
		const TArray<TSharedPtr<FJsonValue>>& Items = Value->AsArray();
		for (int32 K = 0; K < Items.Num(); ++K)
		{
			if (K > 0) Joined += TEXT(",");
			if (Items[K].IsValid() && Items[K]->Type != EJson::Null) Joined += ToJsString(Items[K]);
		}
		return Joined;
	}
	default: return FString();
	}
}
