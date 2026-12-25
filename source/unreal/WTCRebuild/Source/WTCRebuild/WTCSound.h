#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Sound/SoundWaveProcedural.h"
#include "WTCSound.generated.h"
struct FWTCPcm { float Gain = 1; TArray<int16> D; int32 Rate = 44100, Ch = 1; int32 Frames() const { return D.Num() / Ch; } float Secs() const { return Frames() / (float)Rate; } };
/** One sound in the mix. The game only sets where the loudness should go; the mix glides there sample by sample, so nothing can click or drop out when the picture stutters. */
struct FWTCSrc { TSharedPtr<FWTCPcm> P; double Pos = 0; bool bLoop = false, bEnd = false; float L = 0, R = 0, ToL = 0, ToR = 0, Glide = .08f, Cut = 20000, ToCut = 20000, S[2] = { 0, 0 }; };
/** The whole sound of the game as one endless stream. The song used to be 15 separate voices in the engine, which fell out of step and were muted one by one. */
UCLASS() class UWTCMix : public USoundWaveProcedural
{
	GENERATED_BODY()
public:
	virtual int32 OnGeneratePCMAudio(TArray<uint8>& Out, int32 Num) override; virtual Audio::EAudioMixerStreamDataFormat::Type GetGeneratedPCMDataFormat() const override { return Audio::EAudioMixerStreamDataFormat::Float; }
	FCriticalSection Lock; TArray<TSharedPtr<FWTCSrc>> Src; TArray<float> Rec; bool bRec = false; int64 Made = 0;
};
/** Plaza speakers, rooftop music, fountain, city murmur, voices and elevators. Songs are the player's own files from the Music folder; only the project's own sounds are shipped. */
UCLASS() class AWTCSound : public AActor
{
	GENERATED_BODY()
public:
	AWTCSound(); void Setup(const TArray<FVector>& Speakers, const FVector& Fountain); virtual void Tick(float Dt) override; virtual void EndPlay(const EEndPlayReason::Type R) override;
	void Reload(); void SetVolumes(float Music, float World) { VM = Music; VW = World; } static FString MusicFolder(); FString Title, RoofTitle; bool bOwnSong = false; int32 Mode = 0, Theme = 0; void SetTheme(int32 T, int32 M); void Once(const TCHAR* Name, const FVector& At, float Near = 250, float Far = 2500, float Gain = 1); static const TCHAR* ModeNames[4]; int32 Sources = 0;
	static TSharedPtr<FWTCPcm> Decode(const FString& File, bool bStereo = false); bool OnRoof() const { return bRoof; }
private:
	void SaveRec(); struct FOne { TSharedPtr<FWTCSrc> S; FVector At; float Near, Far, Gain; }; TArray<FOne> Ones; TMap<FString, TSharedPtr<FWTCPcm>> Clips; TSharedPtr<FWTCSrc> Add(TSharedPtr<FWTCPcm> P, bool bLoop, double At, float Glide);
	UPROPERTY() TObjectPtr<class UAudioComponent> Out; UPROPERTY() TObjectPtr<UWTCMix> Mix; TArray<FVector> Speak; FVector Fountain; TSharedPtr<FWTCSrc> Song, Roof, Water, City; TSharedPtr<FWTCPcm> RoofPcm;
	float VM = .7f, VW = .7f, Cover = 0, CoverTo = 0, CoverT = 0, Duck = 1, RecT = 0; bool bRoof = false; int32 Load = 0; TQueue<TFunction<void()>, EQueueMode::Mpsc> Done; TSharedPtr<bool, ESPMode::ThreadSafe> Alive;
};
