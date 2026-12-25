#include "WTCLifts.h"
#include "WTCWalker.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "UObject/ConstructorHelpers.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
static const float Ft = 30.48f, Deep = 6.9f * Ft, Half = 3.55f * Ft, Jamb = .55f * Ft;
AWTCLifts::AWTCLifts()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); static ConstructorHelpers::FObjectFinder<UStaticMesh> M(TEXT("/Game/Meshes/SM_LiftLeaf")), Cy(TEXT("/Engine/BasicShapes/Cylinder")); Leaf = M.Object;
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> A(TEXT("/Game/Materials/M_BrushedSteel")), B(TEXT("/Game/Materials/M_FestiveWarm")); Steel = A.Object; Lit = B.Object;
	for (int32 i = 0; i < 5; i++) { auto* C = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Btn%d"), i)); C->SetupAttachment(RootComponent); C->SetStaticMesh(Cy.Object); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(false); C->SetWorldScale3D(FVector(.092f, .092f, .02f)); Btns.Add(C); auto* X = CreateDefaultSubobject<UTextRenderComponent>(*FString::Printf(TEXT("Txt%d"), i)); X->SetupAttachment(RootComponent); X->SetWorldSize(7.5f); X->SetHorizontalAlignment(EHTA_Left); X->SetVerticalAlignment(EVRTA_TextCenter); X->SetTextRenderColor(FColor(240, 236, 224)); X->SetCastShadow(false); Txt.Add(X); }
	Floor = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Floor")); Floor->SetupAttachment(RootComponent); Floor->SetWorldSize(12); Floor->SetHorizontalAlignment(EHTA_Center); Floor->SetVerticalAlignment(EVRTA_TextCenter); Floor->SetTextRenderColor(FColor(255, 150, 30)); Floor->SetCastShadow(false);
	Lamp = CreateDefaultSubobject<UPointLightComponent>(TEXT("Lamp")); Lamp->SetupAttachment(RootComponent); Lamp->SetMobility(EComponentMobility::Movable); Lamp->SetIntensityUnits(ELightUnits::Lumens); Lamp->SetCastShadows(false); Lamp->SetAttenuationRadius(330); Lamp->SetSourceRadius(40); Lamp->SetSpecularScale(.05f); Lamp->bUseTemperature = true; Lamp->SetTemperature(4300);
}
void AWTCLifts::Setup()
{
	FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/crowd.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) return; const TArray<TSharedPtr<FJsonValue>>* L; if (!J->TryGetArrayField(TEXT("lifts"), L)) return;
	for (auto& E : *L)
	{
		auto O = E->AsObject(); FTower K; K.Name = O->GetStringField(TEXT("name")); for (auto& X : O->GetArrayField(TEXT("stops"))) K.Stops.Add({ X->AsObject()->GetStringField(TEXT("b")), X->AsObject()->GetStringField(TEXT("n")) }); TMap<int32, int32> N;
		for (auto& X : O->GetArrayField(TEXT("cabs"))) { auto& A = X->AsArray(); FCab C; C.Tower = Towers.Num(); C.Stop = (int32)A[0]->AsNumber(); C.Slot = N.FindOrAdd(C.Stop)++; C.P = FVector(A[1]->AsNumber(), -A[2]->AsNumber(), A[3]->AsNumber()) * 100; C.Yaw = -A[4]->AsNumber();
			for (int32 i = 0; i < 2; i++) { auto* M = NewObject<UStaticMeshComponent>(this); M->SetupAttachment(RootComponent); M->SetMobility(EComponentMobility::Movable); M->SetStaticMesh(Leaf); M->SetCollisionProfileName(TEXT("BlockAll")); M->LDMaxDrawDistance = 9000; M->SetCastShadow(false); M->RegisterComponent(); C.D[i] = M; }
			Cabs.Add(C); }
		Towers.Add(K);
	}
	for (int32 i = 0; i < Cabs.Num(); i++) { auto& C = Cabs[i]; for (int32 k = 0; k < 2; k++) C.D[k]->SetWorldLocationAndRotation(At(i).TransformPosition(FVector(-.32f * Ft, 0, 0)), FRotator(0, C.Yaw + 180 * k, 0)); }
	UE_LOG(LogTemp, Display, TEXT("WTC lifts: %d towers, %d cabs"), Towers.Num(), Cabs.Num());
}
int32 AWTCLifts::Find(int32 Tw, int32 St, int32 Slot) const { TArray<int32> R; for (int32 i = 0; i < Cabs.Num(); i++) if (Cabs[i].Tower == Tw && Cabs[i].Stop == St) R.Add(i); return R.Num() ? R[Slot % R.Num()] : -1; }
/** Moves the one set of buttons, labels and lamp to the cab that matters. Project left of the door is Unreal's -Y. */
void AWTCLifts::Dress(int32 I)
{
	if (Kit == I) return; Kit = I; Shown = -99; const FTransform X = At(I); const auto& S = Towers[Cabs[I].Tower].Stops; const float YP = 2.62f * Ft, XP = -Jamb - 2.2f;
	for (int32 i = 0; i < 5; i++) { const bool b = i < S.Num(); Btns[i]->SetVisibility(b); Txt[i]->SetVisibility(b); if (!b) continue; const float Z = ButtonZ(i, S.Num()); Btns[i]->SetWorldLocationAndRotation(X.TransformPosition(FVector(XP, YP, Z)), (X.GetRotation() * FRotator(90, 0, 0).Quaternion()).Rotator()); Btns[i]->SetMaterial(0, Steel); Txt[i]->SetText(FText::FromString(S[i].Btn)); Txt[i]->SetWorldLocationAndRotation(X.TransformPosition(FVector(XP + .4f, YP + 6.5f, Z)), FRotator(0, Cabs[I].Yaw + 180, 0)); }
	Floor->SetWorldLocationAndRotation(X.TransformPosition(FVector(-Jamb - 2.4f, 0, 7.95f * Ft)), FRotator(0, Cabs[I].Yaw + 180, 0)); Lamp->SetWorldLocation(X.TransformPosition(FVector(-3.7f * Ft, 0, 6.6f * Ft)));
}
void AWTCLifts::Press(int32 St)
{
	if (Inside < 0 || Phase != 0 || !Towers[Cabs[Inside].Tower].Stops.IsValidIndex(St)) return; if (Play) Play(TEXT("lift_click"), At(Inside).TransformPosition(FVector(-60, 80, 160))); if (St == Cabs[Inside].Stop) { return; } Going = St; Phase = 1; T = 0; if (Btns.IsValidIndex(St)) Btns[St]->SetMaterial(0, Lit); if (Play) Play(TEXT("lift_door"), Cabs[Inside].P + FVector(0, 0, 150));
}
FString AWTCLifts::Hint() const
{
	if (Inside >= 0) { const auto& C = Cabs[Inside]; const auto& S = Towers[C.Tower].Stops; if (Phase) return TEXT("Going to ") + S[Going].Name; if (Aim >= 0) return Aim == C.Stop ? S[Aim].Name + TEXT(": you are here") : S[Aim].Btn + TEXT("   ") + S[Aim].Name + TEXT("   (click)"); return TEXT("Look at a button beside the door and click it"); }
	return FString();
}
void AWTCLifts::Step(float Dt, AWTCWalker* W)
{
	if (!Cabs.Num() || !W) return; const FVector P = W->GetActorLocation() - FVector(0, 0, 88); const bool bFly = W->GetCharacterMovement()->IsFlying(); int32 In = -1, Nr = -1; float Best = 420;
	for (int32 i = 0; i < Cabs.Num(); i++)
	{
		if (FMath::Abs(P.Z - Cabs[i].P.Z) > 200 || FVector::DistSquared2D(P, Cabs[i].P) > 1000000) continue; const FVector L = At(i).InverseTransformPosition(P);
		if (L.X < -10 && L.X > -Deep && FMath::Abs(L.Y) < Half) In = i; const float D = FMath::Max(0.f, (float)L.X) + FMath::Max(0.f, FMath::Abs((float)L.Y) - 70); if (L.X > -Deep - 10 && FMath::Abs(L.Y) < 230 && D < Best) { Best = D; Nr = i; }
	}
	Inside = In; Near = Nr; if (Phase && Inside < 0) { Phase = 0; Going = -1; Kit = -1; }
	const int32 K = Inside >= 0 ? Inside : Near; if (K >= 0) Dress(K); Lamp->SetVisibility(K >= 0); Lamp->SetIntensity(FMath::Lerp(26000.f, 2600.f, Night));
	const bool bWant = !Phase && !bFly;
	for (int32 i = 0; i < Cabs.Num(); i++)
	{
		auto& C = Cabs[i]; const float Aimed = bWant && (i == Inside || (i == Near && Best < 300)) ? 1.f : 0.f; if (C.Open == Aimed) continue; if (Aimed > 0 && C.Open == 0 && Play) Play(TEXT("lift_door"), C.P + FVector(0, 0, 150)); C.Open = FMath::FInterpConstantTo(C.Open, Aimed, Dt, .62f); const float E = FMath::SmoothStep(0.f, 1.f, C.Open) * 2.26f * Ft; const FTransform X = At(i);
		for (int32 k = 0; k < 2; k++) { C.D[k]->SetWorldLocation(X.TransformPosition(FVector(-.32f * Ft, k ? E : -E, 0))); }
	}
	const float Eye = K >= 0 ? Cabs[K].P.Z : 0; float Now = Eye; Shake = 0;
	if (Phase == 1 && Cabs[Inside].Open <= 0) { const int32 To = Find(Cabs[Inside].Tower, Going, Cabs[Inside].Slot); if (To < 0) { Phase = 0; return; } Phase = 2; T = 0; Dur = FMath::Clamp(FMath::Abs(Cabs[To].P.Z - Cabs[Inside].P.Z) / 100.f / 38.f, 4.f, 11.f); if (Play) Play(TEXT("lift_run"), Cabs[Inside].P + FVector(0, 0, 200)); }
	else if (Phase == 2)
	{
		T += Dt; const int32 To = Find(Cabs[Inside].Tower, Going, Cabs[Inside].Slot); const float A = FMath::Clamp(T / Dur, 0.f, 1.f); Now = FMath::Lerp((float)Cabs[Inside].P.Z, (float)Cabs[To].P.Z, FMath::SmoothStep(0.f, 1.f, A)); Shake = FMath::Sin(A * PI) * (.28f * FMath::Sin(T * 23) + .2f * FMath::Sin(T * 37.7f));
		if (T >= Dur)
		{
			const FVector L = At(Inside).InverseTransformPosition(W->GetActorLocation()); const float Turn = Cabs[To].Yaw - Cabs[Inside].Yaw; W->GetCharacterMovement()->StopMovementImmediately(); W->SetActorLocation(At(To).TransformPosition(FVector(L.X, L.Y, FMath::Max(L.Z, 90.))), false, nullptr, ETeleportType::TeleportPhysics); if (W->Controller) { FRotator R = W->Controller->GetControlRotation(); R.Yaw += Turn; W->Controller->SetControlRotation(R); }
			UE_LOG(LogTemp, Display, TEXT("WTC lift to %s %s"), *Towers[Cabs[To].Tower].Name, *Towers[Cabs[To].Tower].Stops[Going].Name); Inside = Near = To; Phase = 0; Going = -1; T = 0; Dress(To); if (Play) Play(TEXT("lift_ding"), Cabs[To].P + FVector(0, 0, 220)); Now = Cabs[To].P.Z;
		}
	}
	if (K >= 0) { const float M = Now / 100; int32 Fl = M < 6 ? 0 : M < 30 ? 1 : FMath::Clamp(FMath::RoundToInt(9 + (M - 31.7f) / 3.78f), 9, 110); if (Towers[Cabs[Kit].Tower].Stops.Num() < 3) Fl = M < 7.5f ? 0 : FMath::Clamp(FMath::RoundToInt(8 - (34.14f - M) / 3.92f), 2, 8); if (!Phase) Fl = -1 - Cabs[Kit].Stop; if (Fl != Shown) { Shown = Fl; Floor->SetText(FText::FromString(Fl == 0 ? FString(TEXT("L")) : Fl < 0 ? Towers[Cabs[Kit].Tower].Stops[Cabs[Kit].Stop].Btn : FString::FromInt(Fl))); } }
	Aim = -1; if (Inside >= 0 && Phase == 0 && W->Controller) { const FTransform X = At(Inside); const FVector O = X.InverseTransformPosition(W->GetActorLocation() + FVector(0, 0, 77)), D = X.InverseTransformVectorNoScale(W->Controller->GetControlRotation().Vector()); if (D.X > .05f) { const float t = (-Jamb - 2 - O.X) / D.X; const FVector H = O + D * t; float B = 12; if (t > 0) for (int32 i = 0; i < Towers[Cabs[Inside].Tower].Stops.Num(); i++) { const float dz = FMath::Abs(H.Z - ButtonZ(i, 5)), dy = FMath::Max(0.f, FMath::Abs((float)H.Y - 2.85f * Ft) - 11); const float d = FMath::Max(dz * 1.3f, dy); if (d < B) { B = d; Aim = i; } } } }
}
