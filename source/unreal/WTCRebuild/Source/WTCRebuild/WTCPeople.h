#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "WTCWalker.h"
#include "WTCPeople.generated.h"

/** Idle, walk and run, blended by speed. */
USTRUCT() struct FWTCGaitProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FWTCGaitProxy() {} FWTCGaitProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual bool Evaluate(FPoseContext& Out) override;
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	UAnimSequence* A = nullptr; UAnimSequence* B = nullptr; float TA = 0, TB = 0, W = 0;
};
UCLASS(Transient) class UWTCGait : public UAnimInstance
{
	GENERATED_BODY()
public:
	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Seq; float Speed = 0, Smooth = 0, Dir = 1, T[3] = { 0, 0, 0 }, Pace[3] = { 0, 1.4f, 3.f }; int32 IA = 0, IB = 1; float W = 0;
	virtual void NativeUpdateAnimation(float Dt) override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FWTCGaitProxy(this); }
};

/** The plaza crowd (same crowd.json and clock as the browser version) and the other players. Models: Microsoft Rocketbox, MIT. */
UCLASS() class AWTCPeople : public AActor
{
	GENERATED_BODY()
public:
	AWTCPeople();
	virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	void ShowCrowd(bool b); void SetTheme(int32 T) { Theme = T; ShowCrowd(bCrowd); } int32 Theme = 0; bool bSnow = false; TFunction<void(const FString&, const FVector&, float, float, float)> Say;
	class USkeletalMeshComponent* MakePlayer(AActor* Owner, USceneComponent* Parent, const FString& Avatar);
	static const TCHAR* Avatars[8]; static const TCHAR* AvatarNames[8];
	TArray<FVector> Speakers; FVector Fountain; int32 Num = 0; bool bCrowd = true;
	TMap<int32, TObjectPtr<class USkeletalMeshComponent>> Remote; TMap<int32, FString> RemoteAvatar;
	double Clock = 0;
private:
	struct FTalk { FVector P; bool F, Summer; FString W; double Last = -99; }; struct FLine { FString F, W; bool Fe; float D; double Last = -999; }; TArray<FTalk> Talkers; TArray<FLine> Lines; float VoiceT = 4, PaT = 25; void Talk(float Dt); int32 Pick(const FString& W, bool F, bool bAny);
	struct FPerson { class USkeletalMeshComponent* C; float Lean = 0; TArray<FVector2D> P; TArray<float> Cum; double Off = 0, Speed = 0; float Z = 0, Yaw = 0; bool bFirst = true; };
	TArray<FPerson> Walkers; UPROPERTY() TArray<TObjectPtr<UPrimitiveComponent>> All;
	class UAnimSequence* Anim(const FString& N);
};
