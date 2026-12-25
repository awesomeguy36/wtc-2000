#include "WTCPeople.h"
#include "WTCNet.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "Animation/AnimNodeBase.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

const TCHAR* AWTCPeople::Avatars[8] = { TEXT("Business_Male_01"), TEXT("Business_Male_02"), TEXT("Business_Male_03"), TEXT("Business_Male_05"), TEXT("Business_Female_01"), TEXT("Business_Female_02"), TEXT("Business_Female_03"), TEXT("Business_Female_04") };
const TCHAR* AWTCPeople::AvatarNames[8] = { TEXT("Black suit, red tie"), TEXT("Navy suit"), TEXT("Charcoal suit"), TEXT("Check suit"), TEXT("Navy trouser suit"), TEXT("Burgundy jacket"), TEXT("Taupe skirt suit"), TEXT("Pinstripe suit") };

void FWTCGaitProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimInstanceProxy::PreUpdate(I, Dt); auto* G = CastChecked<UWTCGait>(I); if (G->Seq.Num() < 3) { A = B = nullptr; return; }
	A = G->Seq[G->IA]; B = G->Seq[G->IB]; TA = G->T[G->IA]; TB = G->T[G->IB]; W = G->W;
}
bool FWTCGaitProxy::Evaluate(FPoseContext& Out)
{
	if (!A || !B) { Out.ResetToRefPose(); return true; }
	FAnimationPoseData O(Out); const FAnimExtractContext XA((double)TA, true), XB((double)TB, true);
	if (W < .01f) { A->GetAnimationPose(O, XA); return true; } if (W > .99f) { B->GetAnimationPose(O, XB); return true; }
	FPoseContext P(Out), Q(Out); FAnimationPoseData DP(P), DQ(Q); A->GetAnimationPose(DP, XA); B->GetAnimationPose(DQ, XB); FAnimationRuntime::BlendTwoPosesTogether(DP, DQ, 1 - W, O); return true;
}
void UWTCGait::NativeUpdateAnimation(float Dt)
{
	Super::NativeUpdateAnimation(Dt); if (Seq.Num() < 3 || !Seq[0] || !Seq[1] || !Seq[2]) return;
	Smooth = FMath::FInterpTo(Smooth, Speed, Dt, 8.f); const float Vw = Pace[1], Vr = Pace[2], Run = FMath::Clamp((Smooth - Vw * 1.3f) / (Vr - Vw * 1.3f), 0.f, 1.f);
	if (Run > 0) { IA = 1; IB = 2; W = Run; } else { IA = 0; IB = 1; W = FMath::Clamp(Smooth / .7f, 0.f, 1.f); }
	const float Rate[3] = { 1.f, FMath::Clamp(Smooth, .5f, Vw * 1.6f) / Vw, FMath::Max(.6f, Smooth / Vr) };
	for (int32 i = 0; i < 3; i++) { const float Ln = FMath::Max(.1f, Seq[i]->GetPlayLength()); T[i] = FMath::Fmod(T[i] + Dt * Rate[i] * (i == 1 ? Dir : 1.f) + Ln, Ln); }
}

AWTCPeople::AWTCPeople() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
UAnimSequence* AWTCPeople::Anim(const FString& N) { return LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/People/Anim/%s.%s"), *N, *N)); }
static double Mod(double A, double B) { A = FMath::Fmod(A, B); return A < 0 ? A + B : A; }

void AWTCPeople::BeginPlay()
{
	Super::BeginPlay(); FString S; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/crowd.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Error, TEXT("WTC crowd.json missing")); return; }
	const double T = FWTCNet::Get().Clock();
	auto V = [](const TArray<TSharedPtr<FJsonValue>>& A) { return FVector(A[0]->AsNumber() * 100, -A[1]->AsNumber() * 100, A[2]->AsNumber() * 100); };
	for (auto& A : J->GetArrayField(TEXT("speakers"))) Speakers.Add(V(A->AsArray())); Fountain = V(J->GetArrayField(TEXT("fountain")));
	for (auto& E : J->GetArrayField(TEXT("people")))
	{
		auto O = E->AsObject(); const FString A = O->GetStringField(TEXT("a")); auto* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/Mesh/%s.%s"), *A, *A)); auto* Q = Anim(O->GetStringField(TEXT("anim"))); if (!M || !Q) { UE_LOG(LogTemp, Error, TEXT("WTC missing person %s"), *A); continue; }
		auto* C = NewObject<USkeletalMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetSkeletalMeshAsset(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false);
		C->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; C->bEnableUpdateRateOptimizations = !O->HasField(TEXT("path")); C->LDMaxDrawDistance = 24000.f; C->bCastFarShadow = false; C->RegisterComponent();
		C->PlayAnimation(Q, true); { double Rt = 1; O->TryGetNumberField(TEXT("rate"), Rt); C->SetPlayRate(Rt); } C->SetPosition(Mod(T + O->GetNumberField(TEXT("t")), Q->GetPlayLength()), false); All.Add(C); Num++; const bool bSummer = O->HasField(TEXT("g")); if (bSummer) C->ComponentTags.Add(TEXT("summer"));
		const FVector L(O->GetNumberField(TEXT("x")) * 100, -O->GetNumberField(TEXT("y")) * 100, O->GetNumberField(TEXT("z")) * 100); C->SetWorldLocationAndRotation(L, FRotator(0, -O->GetNumberField(TEXT("yaw")) - 90, 0));
		{ FString Wh; if (O->TryGetStringField(TEXT("say"), Wh)) { FTalk X; X.P = L + FVector(0, 0, O->GetStringField(TEXT("k")) == TEXT("sit") ? 118 : 163); X.F = A.Contains(TEXT("Female")); X.Summer = bSummer; X.W = Wh; Talkers.Add(X); } }
		const TArray<TSharedPtr<FJsonValue>>* P;
		if (O->TryGetArrayField(TEXT("path"), P))
		{
			FPerson W; W.C = C; W.Z = L.Z; W.Off = O->GetNumberField(TEXT("off")); W.Speed = O->GetNumberField(TEXT("speed")); for (auto& X : *P) W.P.Add(FVector2D(X->AsArray()[0]->AsNumber(), X->AsArray()[1]->AsNumber()));
			W.Cum.Add(0); for (int32 i = 0; i < W.P.Num(); i++) W.Cum.Add(W.Cum[i] + (W.P[(i + 1) % W.P.Num()] - W.P[i]).Size()); Walkers.Add(MoveTemp(W));
		}
		else { auto* K = NewObject<UCapsuleComponent>(this); K->SetupAttachment(RootComponent); K->SetCapsuleSize(26.f, 84.f); K->SetCollisionProfileName(TEXT("BlockAllDynamic")); K->CanCharacterStepUpOn = ECB_No; K->RegisterComponent(); K->SetWorldLocation(L + FVector(0, 0, 86)); if (bSummer) K->ComponentTags.Add(TEXT("summer")); All.Add(K); }
	}
	{ FString Txt; TArray<TSharedPtr<FJsonValue>> A; if (FFileHelper::LoadFileToString(Txt, *(FPaths::ProjectContentDir() / TEXT("Data/snd/voice/voices.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Txt), A)) for (auto& E : A) { auto O = E->AsObject(); FLine X; X.F = TEXT("voice/") + O->GetStringField(TEXT("f")); X.W = O->GetStringField(TEXT("p")); X.Fe = O->GetStringField(TEXT("s")) == TEXT("f"); X.D = O->GetNumberField(TEXT("d")); Lines.Add(X); } UE_LOG(LogTemp, Display, TEXT("WTC voices: %d lines, %d people who talk"), Lines.Num(), Talkers.Num()); }
	UE_LOG(LogTemp, Display, TEXT("WTC crowd %d, walking %d, speakers %d"), Num, Walkers.Num(), Speakers.Num());
}
void AWTCPeople::ShowCrowd(bool b) { bCrowd = b; for (auto& C : All) if (C) { const bool v = b && (Theme == 0 || !C->ComponentHasTag(TEXT("summer"))); C->SetVisibility(v); if (Cast<UCapsuleComponent>(C)) C->SetCollisionEnabled(v ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); } }

USkeletalMeshComponent* AWTCPeople::MakePlayer(AActor* Own, USceneComponent* Parent, const FString& A)
{
	auto* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/Mesh/%s.%s"), *A, *A)); if (!M) return nullptr; auto* C = NewObject<USkeletalMeshComponent>(Own); C->SetupAttachment(Parent); C->SetSkeletalMeshAsset(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetAnimInstanceClass(UWTCGait::StaticClass()); C->RegisterComponent();
	if (auto* G = Cast<UWTCGait>(C->GetAnimInstance())) { const bool F = A.Contains(TEXT("Female")); const FString X = F ? TEXT("f_") : TEXT("m_"); G->Seq = { Anim(X + TEXT("idle_neutral_01")), Anim(X + TEXT("walk_neutral")), Anim(X + TEXT("run_neutral")) }; G->Pace[1] = F ? 1.295f : 1.4025f; G->Pace[2] = F ? 3.157f : 3.074f; }
	return C;
}
/** The line that was heard longest ago, with some luck in it. */
int32 AWTCPeople::Pick(const FString& W, bool F, bool bAny)
{
	int32 B = -1; double Best = -1e9; const double T = FPlatformTime::Seconds(); const bool bOut = W == TEXT("plaza") || W == TEXT("lobby"); for (int32 i = 0; i < Lines.Num(); i++) { auto& L = Lines[i]; const bool bW = L.W == W || (bSnow && ((bOut && L.W == TEXT("winter")) || (W == TEXT("vendor") && L.W == TEXT("chestnut")))); if (!bW || (!bAny && L.Fe != F)) continue; const double S = FMath::Min(T - L.Last, 900.) + FMath::FRandRange(0., 300.); if (S > Best) { Best = S; B = i; } } return B;
}
/** Now and then somebody near you says something; behind a wall you hear nobody. */
void AWTCPeople::Talk(float Dt)
{
	auto* PC = GetWorld()->GetFirstPlayerController(); if (!Say || !PC || !PC->PlayerCameraManager || !Lines.Num()) return; const FVector C = PC->PlayerCameraManager->GetCameraLocation(); const double T = FPlatformTime::Seconds();
	if ((PaT -= Dt) < 0) { const FTalk* N = nullptr; for (auto& X : Talkers) if (FMath::Abs(X.P.Z - C.Z) < 700 && FVector::DistSquared2D(X.P, C) < 1.6e7 && (X.W.StartsWith(TEXT("lobby")) || X.W == TEXT("deck"))) { N = &X; break; } if (N) { PaT = FMath::FRandRange(110.f, 220.f); const int32 i = Pick(TEXT("pa"), true, true); if (i >= 0) { Lines[i].Last = T; Say(Lines[i].F, C + FVector(300, 200, 500), 1500, 6000, .55f); } } else PaT = 6; }
	if (!bCrowd || (VoiceT -= Dt) > 0) return; VoiceT = .7f; TArray<int32> R; FCollisionQueryParams Q; Q.AddIgnoredActor(this); Q.AddIgnoredActor(PC->GetPawn());
	for (int32 i = 0; i < Talkers.Num(); i++) { auto& X = Talkers[i]; if (FVector::DistSquared(X.P, C) > 1.1e6 || T - X.Last < 45 || (X.Summer && Theme)) continue; R.Add(i); }
	while (R.Num()) { const int32 k = FMath::RandRange(0, R.Num() - 1); auto& X = Talkers[R[k]]; R.RemoveAt(k); FHitResult H; if (GetWorld()->LineTraceSingleByChannel(H, C, X.P, ECC_Visibility, Q)) continue; const int32 i = Pick(X.W, X.F, false); if (i < 0) continue; Lines[i].Last = X.Last = T; Say(Lines[i].F, X.P, 160, 2200, 1); VoiceT = Lines[i].D + FMath::FRandRange(2.5f, 7.f); break; }
}
void AWTCPeople::Tick(float Dt)
{
	Super::Tick(Dt); Talk(Dt); auto& Net = FWTCNet::Get(); const double T = Net.Clock();
	if (bCrowd) for (auto& W : Walkers)
	{
		const int32 N = W.P.Num(); const double S = Mod(W.Off + W.Speed * T, W.Cum[N]); int32 a = 0, b = N; while (b - a > 1) { const int32 m = (a + b) / 2; (W.Cum[m] <= S ? a : b) = m; }
		const FVector2D P = W.P[a], Q = W.P[(a + 1) % N]; const FVector2D R = FMath::Lerp(P, Q, (S - W.Cum[a]) / FMath::Max(1e-6f, W.Cum[a + 1] - W.Cum[a])); const FVector2D Q2 = W.P[(a + 2) % N], Dv = FMath::Lerp((Q - P).GetSafeNormal(), (Q2 - Q).GetSafeNormal(), (S - W.Cum[a]) / FMath::Max(1e-6f, W.Cum[a + 1] - W.Cum[a])); const float H = -FMath::RadiansToDegrees(FMath::Atan2(Dv.Y, Dv.X)) - 90;
		const float Y0 = W.Yaw; W.Yaw = W.bFirst ? H : W.Yaw + FMath::FindDeltaAngleDegrees(W.Yaw, H) * FMath::Min(1.f, Dt * 5); W.Lean = W.bFirst ? 0 : FMath::FInterpTo(W.Lean, FMath::Clamp(FMath::FindDeltaAngleDegrees(Y0, W.Yaw) / FMath::Max(Dt, .001f) * .05f, -4.f, 4.f), Dt, 4); W.bFirst = false; W.C->SetWorldLocationAndRotation(FVector(R.X * 100, -R.Y * 100, W.Z), FRotator(W.Lean, W.Yaw, 0));
	}
	for (auto It = Remote.CreateIterator(); It; ++It) { auto* P = Net.Players.Find(It.Key()); if (!P || P->Avatar != RemoteAvatar.FindRef(It.Key())) { if (It.Value()) It.Value()->DestroyComponent(); RemoteAvatar.Remove(It.Key()); It.RemoveCurrent(); } }
	for (auto& K : Net.Players)
	{
		auto& P = K.Value; FWTCNet::FState S; const bool bAt = Net.Sample(P, S); auto* F = Remote.Find(K.Key); if (!F) { if (!bAt) continue; auto* C = MakePlayer(this, RootComponent, P.Avatar); if (!C) continue; Remote.Add(K.Key, C); RemoteAvatar.Add(K.Key, P.Avatar); F = Remote.Find(K.Key); }
		if (!bAt || !*F) continue; (*F)->SetWorldLocationAndRotation(S.Pos, FRotator(0, S.Yaw - 90, 0)); if (auto* G = Cast<UWTCGait>((*F)->GetAnimInstance())) G->Speed = S.Mode ? 0 : S.Speed;
	}
}
