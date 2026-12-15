#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"

/**
 * Lettore tollerante dei file in formato ConfigFile di Godot: _pack_info.ini e i .txt/.ini delle clip
 * nei pack di The Choicer Voicer.
 *
 * È src/main/godotcfg.js di VoxShow 2D portato in C++ con le stesse regole, caso limite per caso limite:
 * stringhe con escape, numeri, bool, null, array, dizionari, costruttori come PackedStringArray("a", "b"),
 * Array[String](["a"]) e Vector2(1, 2) (diventano array). Non fallisce mai: un valore che non si legge
 * diventa il testo della riga, con un avviso. I casi di prova vengono dal codice JS (Tools/vettori_godotcfg.js).
 *
 * Il risultato è un oggetto JSON: sezione -> chiave -> valore. I numeri sono double, come in JavaScript;
 * inf, inf_neg e nan restano infiniti e NaN.
 */
struct VOXSHOW_API FVoxGodotConfig
{
	/** Legge il testo di un file; gli avvisi (in italiano) finiscono in OutWarnings, se c'è. */
	static TSharedRef<FJsonObject> Parse(const FString& Text, TArray<FString>* OutWarnings = nullptr);

	/** Come String(valore) in JavaScript: serve per le chiavi dei dizionari che non sono stringhe. */
	static FString ToJsString(const TSharedPtr<FJsonValue>& Value);

	/** Come Number.prototype.toString() in JavaScript (la rappresentazione più corta che torna uguale). */
	static FString NumberToJsString(double Number);
};
