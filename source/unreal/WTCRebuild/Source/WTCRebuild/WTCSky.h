#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WTCSky.generated.h"
/** Time of day: moves the sun (New York latitude, equinox), swaps it for a moon at night, and turns every lamp, lobby and office light up or down. */
UCLASS()
class AWTCSky : public AActor
{
	GENERATED_BODY()
public:
	AWTCSky();
	virtual void BeginPlay() override; virtual void Tick(float Dt) override;
	/** Hours, 0 to 24. bNow skips the short glide. */
	void Set(float Hours, bool bNow = false); float Hours() const { return Target; }
	static FString Label(float H); void Season(int32 InTheme, bool bInSnow, bool bNow = false); int32 Theme = 0; bool bSnow = false; float NightK() const { return NightNow; } int32 Shadowers = 0; /* how many of the nearest room lamps throw shadows */ bool Festive() const { return Theme == 1 || bSnow; }
private:
	struct FGroup { TWeakObjectPtr<AActor> A; int32 Kind; }; TArray<FGroup> Groups; void Dress(); float SnowK = 0, NightNow = 0; UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Flakes; UPROPERTY() TObjectPtr<class UStaticMeshComponent> Dome; float Fresh = 8; FLinearColor FogOwn = FLinearColor::Black; TWeakObjectPtr<class UVolumetricCloudComponent> Cloud; TWeakObjectPtr<class AExponentialHeightFog> Fog;
	void NearLamps(float Dt); float NearT = 0; UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Fill; TArray<float> FillTo; float Room = 0, RoomTo = 0, RoomK = 4500; void Apply(float H); float Target = 11, Now = -1, Applied = -1;
	struct FLamp { TWeakObjectPtr<class UPointLightComponent> L; float Base; int32 Kind; }; TArray<FLamp> Lamps;
	UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Mpc; TWeakObjectPtr<class ADirectionalLight> Sun; TWeakObjectPtr<class APostProcessVolume> Post; TWeakObjectPtr<class ASkyLight> Sky; TWeakObjectPtr<AActor> Sphere; float SphereYaw = 0;
};
