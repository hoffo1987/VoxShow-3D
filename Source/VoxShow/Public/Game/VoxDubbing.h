#pragma once

#include "CoreMinimal.h"
#include "Game/VoxDubDesk.h"
#include "Subsystems/WorldSubsystem.h"
#include "Take/VoxTake.h"
#include "VoxDubbing.generated.h"

class AVoxDubStation;
class AVoxRoom;
class AVoxScreen;
class FVoxMic;
class FVoxSceneMix;
class FVoxTakeRecording;
class FVoxVideoJob;
struct FVoxDubPack;
struct FVoxDubSign;
struct FVoxEveningView;
struct FVoxPcm;
struct FVoxTakeRecordingStats;

/** Cosa sta suonando lo schermo della stanza. */
enum class EVoxDubPlay : uint8
{
	Nothing,
	/** O: la scena con la voce originale della battuta. */
	Original,
	/** P: la scena con la propria take al posto dell'originale. */
	Mine,
};

/**
 * Il doppiaggio nella stanza (compito 025), su ogni PC: ognuno doppia le sue battute nella sua stanza, sullo schermo
 * della stanza e al microfono. Come il doppiaggio di VoxShow 2D 0.9.6 (app.js: Dub, recStart, recStop, playPreview,
 * playMyTake, goNext, goPrev, dropTake), sopra la take del 010 (FVoxTakeRecording), l'invio del 012 (UVoxTakeMail) e
 * la serata del 015 (UVoxEveningClient).
 *
 * - Mette una postazione (AVoxDubStation) in ogni stanza di doppiaggio che non ne ha una.
 * - Chi non ha una stanza prende la prima libera in cui entra (EVoxEveningAsk::Stanza); la targhetta della porta dice
 *   di chi è.
 * - Durante il doppiaggio, nella propria stanza: la scena senza le proprie battute sullo schermo, il registratore sul
 *   cartello e i tasti (AVoxPlayerController): R registra, ferma e rifà; O l'originale; P la propria take; Invio manda
 *   e va avanti, all'ultima «ho finito»; frecce: battuta prima e dopo; Backspace scarta.
 *
 * Il registro: «stanza: …». Comandi: Vox.Stanza [id|lascio], Vox.Doppia registra|originale|mia|invio|indietro|avanti|scarta.
 */
UCLASS()
class VOXSHOW_API UVoxDubbing : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static UVoxDubbing* Get(const UObject* WorldContext);

	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override;
	virtual TStatId GetStatId() const override;

	// ---------------------------------------------------------------- i tasti

	/** Vero se i tasti del doppiaggio valgono: durante il doppiaggio, con delle battute, nella propria stanza. */
	bool IsActive() const;
	void Record();
	void PlayOriginal();
	void PlayMine();
	void Enter();
	void Prev();
	void Next();
	void Drop();
	/** Sul computer e al microfono vale lo stesso «Ho finito». */
	void SetDoneFromComputer(bool bDone);
	/** Il montaggio deve aspettare anche la rifinitura e le conferme dell'host. */
	bool HasWorkForRound(int32 Round) const { return DeskRound == Round && (Desk.IsBusy() || Desk.HasUnsent()); }

	/** Chiede all'host una stanza (vuoto: la lascia). */
	void AskRoom(const FString& RoomId);

	// ---------------------------------------------------------------- quello che si vede (e le prove)

	const FVoxDubDesk& GetDesk() const { return Desk; }
	/** La stanza di questo giocatore per l'host; NAME_None se non ne ha. */
	FName GetMyRoom() const { return MyRoom; }
	AVoxDubStation* FindStation(FName RoomId) const;
	AVoxRoom* FindRoom(FName RoomId) const;
	/** La stanza in cui è il personaggio di questo PC, se è di doppiaggio. */
	AVoxRoom* GetRoomHere() const;
	AVoxScreen* GetScreen() const { return Screen; }
	AVoxScreen* GetVisitScreen() const { return VisitScreen; }
	/** La scena delle proprie battute è pronta (schermo, originali e attacchi). */
	bool IsReady() const { return bReady; }
	bool IsRecording() const;
	EVoxDubPlay GetPlaying() const { return Playing; }
	/** L'ultima cosa detta a chi doppia. */
	const FString& GetLastNotice() const { return LastNotice; }
	/** La take di questo PC per una battuta (mono, 48 kHz): quella nuova, o quella mandata; nulla se non c'è. */
	const TArray<float>* FindTake(const FString& Clip) const;

	// ---------------------------------------------------------------- per le prove

	/** Il microfono finto (FVoxMic::OpenFake): se c'è, non si apre quello vero. */
	TFunction<TArray<float>(double FirstSampleTime, int32 Count)> FakeVoice;
	/** Se nella stanza tace tutto (FVoxTakeRecordingSetup::IsQuiet); senza, la chat vocale. */
	TFunction<bool()> FakeQuiet;
	/** Il suono della stanza si calcola (fa da orologio) ma non arriva alle casse. */
	bool bMute = false;

private:
	/** Una battuta di chi doppia: dove sta nella scena e il suo originale. */
	struct FLineAudio
	{
		double At = 0.0;
		FString Caption;
		FString Character;
		TSharedPtr<const FVoxPcm, ESPMode::ThreadSafe> Original;
		FVoxTakeReference Reference;
	};

	void MakeStations(UWorld& World);
	void UpdatePlates(const FVoxEveningView& View);
	void ClaimRoom(const FVoxEveningView& View);
	void Follow(const FVoxEveningView& View, const TArray<FString>& Lines);
	void Prepare(const FVoxDubPack& Pack, const TArray<FString>& Lines, const FString& Key);
	void EnsureScreen();
	AVoxScreen* MakeScreen(const AVoxDubStation& Station);
	bool FollowVisit(const FVoxEveningView& View);
	void EndVisit();
	void ShowLine();
	void StopPlaying();
	void StopAll(const TCHAR* Why);
	void SyncSends();
	void UpdateSign(const FVoxEveningView* View);
	void FillSign(FVoxDubSign& Sign, const FVoxDubLine& Line, const FLineAudio* Audio, bool bMontage) const;
	void Play(EVoxDubPlay What);
	void SendCurrent(const FString& Clip);
	void OnTake(const FString& Clip, int32 Serial, const FVoxTakeResult& Result, const FVoxTakeRecordingStats& Stats);
	void UndoDone();
	bool IsAtMyMic() const;
	APawn* GetMyPawn() const;
	void Say(const FString& Text, float Seconds = 4.f);

	FVoxDubDesk Desk;
	/** Il giro della serata delle battute del registratore. */
	int32 DeskRound = -1;
	FName MyRoom;
	bool bStationsMade = false;
	double LastLook = -1000.0;
	int32 PlatesRev = -1;
	double LastRoomAsk = -1000.0;
	FString LastRoomAsked;

	/** La scena preparata: per quale scena, giro e battute; il mix senza le proprie battute; le battute. */
	FString PreparedKey;
	bool bPreparing = false;
	bool bReady = false;
	int32 PrepareSerial = 0;
	double FailedAt = -1000.0;
	TSharedPtr<FVoxSceneMix, ESPMode::ThreadSafe> BaseMix;
	FString VideoFile;
	TMap<FString, FLineAudio> LineAudio;

	/** Le take di questo PC (mono, 48 kHz): quella nuova da mandare e quella già mandata. */
	TMap<FString, TArray<float>> Fresh;
	TMap<FString, TArray<float>> Kept;

	TSharedPtr<FVoxTakeRecording> Recording;
	FString RecordingClip;
	int32 RecordSerial = 0;
	int32 AnnouncedRecord = -1;
	/** Invio durante la registrazione la ferma e manda solo se la rifinitura riesce. */
	bool bEnterAfterTake = false;
	TSharedPtr<FVoxMic> Mic;

	UPROPERTY(Transient)
	TObjectPtr<AVoxScreen> Screen;
	FName ScreenRoom;
	FString ShownClip;
	EVoxDubPlay Playing = EVoxDubPlay::Nothing;
	double PlayUntil = 0.0;

	/** Un solo studio in vista per PC, anche per chi non ha battute né stanza propria. */
	UPROPERTY(Transient)
	TObjectPtr<AVoxScreen> VisitScreen;
	TSharedPtr<FVoxVideoJob, ESPMode::ThreadSafe> VisitVideo;
	double VisitRetryAt = 0.0;
	FName VisitRoom;
	FString VisitRole;
	double VisitStarted = -1.0;
	double VisitDelay = 0.0;
	double VisitCheck = 0.0;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<AVoxDubStation>> Stations;

	FString LastNotice;
	bool bWasActive = false;
	/** Il benvenuto nella stanza si dice una volta a giro, non a ogni rientro. */
	bool bWelcomed = false;
	/**
	 * Arrivando al microfono senza take, un avviso con i tasti: dal microfono leggio e braccio coprono una parte del
	 * cartello. Non prima che il benvenuto sia finito, e non più spesso di MicHintEvery.
	 */
	bool bWasAtMic = false;
	double QuietUntil = 0.0;
	double LastMicHint = -1000.0;
};
