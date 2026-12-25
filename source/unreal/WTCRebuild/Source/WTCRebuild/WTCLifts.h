#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WTCLifts.generated.h"
/** Elevators: every cab is a real little room with two sliding doors. Step in, click a floor button, the doors shut, the cab travels, the doors open on that floor. */
UCLASS() class AWTCLifts : public AActor
{
	GENERATED_BODY()
public:
	AWTCLifts();
	struct FStop { FString Btn, Name; }; struct FCab { int32 Tower = 0, Stop = 0, Slot = 0; FVector P; float Yaw = 0; float Open = 0; class UStaticMeshComponent* D[2] = { nullptr, nullptr }; };
	struct FTower { FString Name; TArray<FStop> Stops; }; TArray<FTower> Towers; TArray<FCab> Cabs;
	void Setup(); void Step(float Dt, class AWTCWalker* W); void Press(int32 Stop); void PressAim() { if (Aim >= 0) Press(Aim); }
	/** Inside: index of the cab the visitor stands in. Near: cab whose doors are in reach. Aim: button under the crosshair. */
	int32 Inside = -1, Near = -1, Aim = -1, Going = -1; bool Moving() const { return Phase == 2; } float Night = 0; FString Hint() const; float Shake = 0;
	FTransform At(int32 I) const { return FTransform(FRotator(0, Cabs[I].Yaw, 0), Cabs[I].P); } int32 Find(int32 Tower, int32 Stop, int32 Slot) const; TFunction<void(const TCHAR*, FVector)> Play;
private:
	int32 Phase = 0; float T = 0, Dur = 0; int32 Kit = -1; float ButtonZ(int32 I, int32 N) const { return 113.f + 14.5f * I; } void Dress(int32 I); int32 Shown = -99;
	UPROPERTY() TObjectPtr<class UStaticMesh> Leaf; UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Btns; UPROPERTY() TArray<TObjectPtr<class UTextRenderComponent>> Txt; UPROPERTY() TObjectPtr<class UTextRenderComponent> Floor; UPROPERTY() TObjectPtr<class UPointLightComponent> Lamp; UPROPERTY() TObjectPtr<class UMaterialInterface> Steel; UPROPERTY() TObjectPtr<class UMaterialInterface> Lit;
};
