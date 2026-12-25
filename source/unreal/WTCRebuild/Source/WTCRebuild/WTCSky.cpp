#include "WTCSky.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/DirectionalLight.h"
#include "Engine/PointLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "UObject/ConstructorHelpers.h"
#include "Components/VolumetricCloudComponent.h"

AWTCSky::AWTCSky() { PrimaryActorTick.bCanEverTick = true; static ConstructorHelpers::FObjectFinder<UMaterialParameterCollection> F(TEXT("/Game/Materials/MPC_WTC")); if (F.Succeeded()) Mpc = F.Object; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	for (int32 i = 0; i < 6; i++) { auto* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Fill%d"), i)); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->IntensityUnits = ELightUnits::Lumens; L->Intensity = 0; L->AttenuationRadius = 1500; L->SourceRadius = 200; L->CastShadows = false; L->SpecularScale = 0; L->bUseTemperature = true; L->bAffectsWorld = true; L->SetVisibility(false); Fill.Add(L); } static ConstructorHelpers::FObjectFinder<UStaticMesh> S(TEXT("/Game/Meshes/SM_SnowFlakes")); for (int32 i = 0; i < 2; i++) { auto* C = CreateDefaultSubobject<UStaticMeshComponent>(i ? TEXT("FlakesFar") : TEXT("FlakesNear")); C->SetupAttachment(RootComponent); C->SetStaticMesh(S.Object); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetVisibility(false); C->SetBoundsScale(4); C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false; Flakes.Add(C); }
	static ConstructorHelpers::FObjectFinder<UStaticMesh> D(TEXT("/Game/Meshes/SM_StarDome")); static ConstructorHelpers::FObjectFinder<UMaterialInterface> O(TEXT("/Game/Materials/M_Overcast")); Dome = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Dome")); Dome->SetupAttachment(RootComponent); Dome->SetStaticMesh(D.Object); Dome->SetMaterial(0, O.Object); Dome->SetMobility(EComponentMobility::Movable); Dome->SetRelativeScale3D(FVector(.96f)); Dome->SetCollisionEnabled(ECollisionEnabled::NoCollision); Dome->SetCastShadow(false); Dome->bAffectDistanceFieldLighting = false; Dome->bAffectDynamicIndirectLighting = false; Dome->SetVisibility(false); }
void AWTCSky::BeginPlay()
{
	Super::BeginPlay(); auto* W = GetWorld(); static const TCHAR* Kinds[] = { TEXT("Lobby"), TEXT("Hotel"), TEXT("Green"), TEXT("Lamp"), TEXT("Street"), TEXT("Spill"), TEXT("Office"), TEXT("Dine"), TEXT("Bar"), TEXT("Deck"), TEXT("Fest"), TEXT("Room"), TEXT("Stage") }; for (TActorIterator<AExponentialHeightFog> I(W); I; ++I) { Fog = *I; FogOwn = I->GetComponent()->FogInscatteringLuminance; } for (TActorIterator<AVolumetricCloud> I(W); I; ++I) Cloud = I->FindComponentByClass<UVolumetricCloudComponent>(); for (TActorIterator<AActor> I(W); I; ++I) for (int32 k = 0; k < 3; k++) { static const TCHAR* G[] = { TEXT("G_summer"), TEXT("G_xmas"), TEXT("G_lights") }; if (I->ActorHasTag(G[k])) Groups.Add({ *I, k }); }
	for (int32 i = 0; i < 2; i++) { const float B = i ? 7800.f : 2600.f; Flakes[i]->SetWorldScale3D(FVector(B / 2600)); if (auto* M = Flakes[i]->CreateDynamicMaterialInstance(0)) M->SetScalarParameterValue(TEXT("Box"), B); }
	for (TActorIterator<ADirectionalLight> I(W); I; ++I) Sun = *I; for (TActorIterator<APostProcessVolume> I(W); I; ++I) Post = *I; for (TActorIterator<ASkyLight> I(W); I; ++I) Sky = *I;
	for (TActorIterator<APointLight> I(W); I; ++I) for (int32 k = 0; k < 13; k++) if (I->ActorHasTag(Kinds[k])) Lamps.Add({ I->PointLightComponent, I->PointLightComponent->Intensity, k });
	for (TActorIterator<AActor> I(W); I; ++I) if (I->ActorHasTag(TEXT("Sphere"))) { Sphere = *I; SphereYaw = I->GetActorRotation().Yaw; }
	UE_LOG(LogTemp, Display, TEXT("WTC sky: %d lamps, collection %d, sun %d, sphere %d"), Lamps.Num(), Mpc != nullptr, Sun.IsValid(), Sphere.IsValid()); if (Now < 0) Now = Target; Dress(); Apply(Now);
}
/** Summer or Christmas dress, and snowfall with its white ground and grey sky. */
void AWTCSky::Season(int32 T, bool bS, bool bNow) { Theme = T; bSnow = bS; if (bNow) SnowK = bS ? 1 : 0; if (HasActorBegunPlay()) { Dress(); Apply(Now); } }
void AWTCSky::Dress() { for (auto& G : Groups) if (auto* A = G.A.Get()) { const bool b = G.Kind == 0 ? Theme == 0 : G.Kind == 1 ? Theme == 1 : Festive(); A->SetActorHiddenInGame(!b); A->SetActorEnableCollision(b); } }
/** Direction towards the sun in Unreal axes. The street grid stands 30.5 degrees clockwise of true north. */
static FVector SunAt(float H) { const double A = FMath::DegreesToRadians((H - 12) * 15), Lat = FMath::DegreesToRadians(40.71), G = FMath::DegreesToRadians(30.54), E = -FMath::Sin(A), N = -FMath::Sin(Lat) * FMath::Cos(A), U = FMath::Cos(Lat) * FMath::Cos(A); return FVector(E * FMath::Cos(G) - N * FMath::Sin(G), -(E * FMath::Sin(G) + N * FMath::Cos(G)), U); }
void AWTCSky::Set(float H, bool bNow) { Target = FMath::Clamp(H, 0.f, 24.f); if (bNow || Now < 0) { Now = Target; if (HasActorBegunPlay()) Apply(Now); } }
/** Only the few room lamps nearest to the eye throw shadows, so tables and people stand on the floor without a high price. */
void AWTCSky::NearLamps(float Dt)
{
	// light thrown back by floor and furniture: soft lamps near the floor under the nearest room lamps. They glide, so nothing jumps while you walk
	for (int32 i = 0; i < FillTo.Num(); i++) { const float V = FMath::FInterpTo(Fill[i]->Intensity, FillTo[i], Dt, 5.f); Fill[i]->SetIntensity(V); Fill[i]->SetVisibility(V > 50.f); }
	if (Room != RoomTo) Room = FMath::FInterpTo(Room, RoomTo, Dt, 2.5f); if (Post.IsValid()) { auto& S = Post->Settings; S.WhiteTemp = FMath::Lerp(6500.f, FMath::Clamp(RoomK + 1400.f, 4300.f, 6500.f), Room); S.AutoExposureBias = FMath::Lerp(-.35f, .25f, Room); }
	if ((NearT -= Dt) > 0) return; NearT = .3f; auto* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return; const FVector C = PC->PlayerCameraManager->GetCameraLocation();
	if (FillTo.Num() == 0) FillTo.Init(0, Fill.Num());
	{ TArray<TPair<float, UPointLightComponent*>> N; for (auto& L : Lamps) if (L.Kind == 1 || (L.Kind > 5 && L.Kind != 10 && L.Kind != 12)) if (auto* P = L.L.Get()) { const FVector A = P->GetComponentLocation(); const float Z = A.Z - C.Z; if (Z < -200 || Z > 700) continue; const float D = FVector::Dist2D(A, C); if (D < 2300.f && P->Intensity > 100) N.Emplace(D, P); }
	  N.Sort([](const TPair<float, UPointLightComponent*>& A, const TPair<float, UPointLightComponent*>& B) { return A.Key < B.Key; }); RoomTo = N.Num() ? 1 - FMath::SmoothStep(900.f, 1700.f, N[0].Key) : 0; if (N.Num()) RoomK = FMath::Lerp(RoomK, N[0].Value->Temperature, .5f);
	  TArray<UPointLightComponent*> Want; for (int32 i = 0; i < N.Num() && i < Fill.Num(); i++) Want.Add(N[i].Value); TArray<bool> Kept; Kept.Init(false, Fill.Num());
	  auto Spot = [](UPointLightComponent* P) { const FVector A = P->GetComponentLocation(); return FVector(A.X, A.Y, A.Z - 215.f); };
	  for (int32 i = 0; i < Fill.Num(); i++) { FillTo[i] = 0; for (auto* P : Want) if (P && FVector::Dist(Fill[i]->GetComponentLocation(), Spot(P)) < 5.f) { FillTo[i] = P->Intensity * .5f; Kept[i] = true; Want.Remove(P); break; } }
	  for (auto* P : Want) for (int32 i = 0; i < Fill.Num(); i++) if (!Kept[i] && Fill[i]->Intensity < 60.f) { Fill[i]->SetWorldLocation(Spot(P)); Fill[i]->SetTemperature(P->Temperature + 500.f); Fill[i]->SetAttenuationRadius(FMath::Min(1700.f, P->AttenuationRadius)); FillTo[i] = P->Intensity * .5f; Kept[i] = true; break; } }
	TArray<TPair<float, UPointLightComponent*>> Q; for (auto& L : Lamps) if (L.Kind < 2 || (L.Kind > 5 && L.Kind != 10 && L.Kind != 12)) if (auto* P = L.L.Get()) { const FVector A = P->GetComponentLocation(); const float D = FVector::Dist(A, C) - (P->CastShadows ? 250.f : 0.f); if (Shadowers > 0 && P->IsVisible() && D < 1900.f && FMath::Abs(A.Z - C.Z) < 1500.f) Q.Emplace(D, P); else if (P->CastShadows) P->SetCastShadows(false); }
	Q.Sort([](const TPair<float, UPointLightComponent*>& A, const TPair<float, UPointLightComponent*>& B) { return A.Key < B.Key; }); for (int32 i = 0; i < Q.Num(); i++) if (bool(Q[i].Value->CastShadows) != (i < Shadowers)) Q[i].Value->SetCastShadows(i < Shadowers);
}
void AWTCSky::Tick(float Dt) { Super::Tick(Dt); NearLamps(Dt); if (FMath::Abs(Now - Target) > .0005f) { Now = FMath::FInterpTo(Now, Target, Dt, 7.f); if (FMath::Abs(Now - Target) < .004f) Now = Target; } if (SnowK != (bSnow ? 1.f : 0.f)) { SnowK = FMath::FInterpConstantTo(SnowK, bSnow ? 1.f : 0.f, Dt, .16f); Apply(Now); } if (Now != Applied) Apply(Now);
	// after a change of hour or weather the bounced light may catch up quickly
	if (Post.IsValid()) { Fresh = FMath::Max(0.f, Fresh - Dt); auto& P = Post->Settings; const float V = Fresh > 0 ? 4.f : 1.f; P.bOverride_LumenSceneLightingUpdateSpeed = P.bOverride_LumenFinalGatherLightingUpdateSpeed = true; P.LumenSceneLightingUpdateSpeed = P.LumenFinalGatherLightingUpdateSpeed = V; }
	if (auto* PC = GetWorld()->GetFirstPlayerController()) if (PC->PlayerCameraManager) for (auto& F : Flakes) { if (SnowK > .01f) { const FVector C = PC->PlayerCameraManager->GetCameraLocation(); Dome->SetWorldLocation(FVector(C.X, C.Y, FMath::Min(0., C.Z - 50000.))); } F->SetVisibility(SnowK > .15f); if (SnowK > .15f) F->SetWorldLocation(PC->PlayerCameraManager->GetCameraLocation()); }
	// high above the street the only light at night is the city itself, so the eye opens further
	if (Post.IsValid()) if (auto* PC = GetWorld()->GetFirstPlayerController()) if (PC->PlayerCameraManager) { const float N = 1 - FMath::SmoothStep(-5.f, 7.f, float(180. / PI * FMath::Asin(SunAt(Now).Z))), Up = FMath::SmoothStep(8000.f, 25000.f, (float)PC->PlayerCameraManager->GetCameraLocation().Z); Post->Settings.AutoExposureMinBrightness = FMath::Lerp(6.f, FMath::Lerp(4.9f, FMath::Lerp(2.2f, 3.3f, SnowK), Up), N); if (Sky.IsValid()) Sky->GetLightComponent()->SetIntensity(FMath::Lerp(1.f, FMath::Lerp(2.2f, .4f, Up * SnowK), N)); } }
FString AWTCSky::Label(float H) { const int32 M = FMath::RoundToInt(H * 12) * 5 % 1440, h = M / 60; return FString::Printf(TEXT("%d:%02d %s"), h % 12 ? h % 12 : 12, M % 60, h < 12 ? TEXT("am") : TEXT("pm")); }
void AWTCSky::Apply(float H)
{
	Applied = H; Dome->SetVisibility(SnowK > .01f); if (Cloud.IsValid()) Cloud->SetVisibility(SnowK < .5f); Fresh = 8; if (Fog.IsValid()) { auto* F = Fog->GetComponent(); F->SetFogDensity(FMath::Lerp(.004f, .011f, SnowK)); F->SetStartDistance(FMath::Lerp(15000.f, 4000.f, SnowK)); F->SetFogHeightFalloff(FMath::Lerp(.05f, .004f, SnowK)); const float Nf = 1 - FMath::SmoothStep(-5.f, 7.f, (float)FMath::RadiansToDegrees(FMath::Asin(SunAt(H).Z))); auto Mix = [Nf](float D, float E) { return FMath::Exp(FMath::Lerp(FMath::Loge(D), FMath::Loge(E), Nf)); }; F->SetFogInscatteringColor(FMath::Lerp(FogOwn, FLinearColor(Mix(2820, 3.5f), Mix(2995, 2.53f), Mix(3210, 1.8f)), SnowK)); } auto* W = GetWorld(); FVector S = SunAt(H); const float Alt = FMath::RadiansToDegrees(FMath::Asin(S.Z)); const float N = 1 - FMath::SmoothStep(-5.f, 7.f, Alt), Lamp = 1 - FMath::SmoothStep(-2.f, 4.f, Alt);
	static const float K[][2] = { { 0, .26f }, { 3, .13f }, { 5.5f, .20f }, { 7.5f, .60f }, { 17, .74f }, { 19.5f, .62f }, { 21.5f, .42f }, { 24, .26f } }; float Lit = .5f; for (int32 i = 0; i < 7; i++) if (H >= K[i][0] && H <= K[i + 1][0]) Lit = FMath::Lerp(K[i][1], K[i + 1][1], (H - K[i][0]) / (K[i + 1][0] - K[i][0]));
	if (Mpc) if (auto* I = W->GetParameterCollectionInstance(Mpc)) { I->SetScalarParameterValue(TEXT("Night"), N); I->SetScalarParameterValue(TEXT("Snow"), FMath::SmoothStep(0.f, 1.f, SnowK)); I->SetScalarParameterValue(TEXT("Lit"), Lit); }
	if (Sun.IsValid())
	{
		auto* C = Sun->GetLightComponent(); float I = 95000, T = 5500; if (Alt < -9) { S = SunAt(FMath::Fmod(H + 12, 24.f)); S.Z = FMath::Max(S.Z, .5); S.Normalize(); I = 3.5f * FMath::SmoothStep(9.f, 13.f, -Alt); T = 7600; } // the same light becomes the moon
		NightNow = N; C->SetIntensity(I * (1 - .965f * SnowK)); C->SetTemperature(FMath::Lerp(T, 6800.f, SnowK * .8f)); Sun->SetActorRotation((-S).Rotation());
	}
	for (auto& L : Lamps) if (auto* C = L.L.Get()) { static const float Day[] = { 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 0 }, Nig[] = { .085f, .12f, .16f, 1, 1, 1, .11f, .10f, .10f, .07f, 1, .10f, 1 }; const float M = L.Kind == 10 ? (Festive() ? Lamp : 0.f) : L.Kind == 12 ? (Theme == 0 ? Lamp : 0.f) : L.Kind < 3 || L.Kind > 5 ? FMath::Lerp(Day[L.Kind], Nig[L.Kind], N) : Lamp; C->SetVisibility(M > .002f); if (M > .002f) C->SetIntensity(L.Base * M); }
	if (Post.IsValid()) { auto& P = Post->Settings; P.AutoExposureMinBrightness = FMath::Lerp(6.f, 4.9f, N); P.AutoExposureMaxBrightness = FMath::Lerp(15.6f, 8.2f, N); P.AutoExposureBias = FMath::Lerp(-.35f + .5f * SnowK, -.55f, N); P.BloomIntensity = FMath::Lerp(.3f, .55f, N); }
	if (Sphere.IsValid()) Sphere->SetActorRotation(FRotator(0, SphereYaw + (H - 11) * 15, 0)); // the real one was built to turn once in 24 hours
}
