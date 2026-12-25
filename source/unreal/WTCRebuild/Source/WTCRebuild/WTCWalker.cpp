#include "WTCWalker.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/PlayerController.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/FileHelper.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "PipelineStateCache.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/ConfigCacheIni.h"
#include "WTCNet.h"
#include "WTCMenu.h"
#include "WTCPeople.h"
#include "WTCSound.h"
#include "WTCSky.h"
#include "WTCLifts.h"
#include "ImageUtils.h"
#include "ImageCore.h"
#include "Async/Async.h"
#include "Misc/App.h"
#include "ContentStreaming.h"

AWTCWalker::AWTCWalker()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(30.f, 88.f);
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
	Cam->SetupAttachment(GetCapsuleComponent());
	Cam->SetRelativeLocation(FVector(0, 0, 77.f)); // 88 + 77 = 165 cm eye height
	Cam->bUsePawnControlRotation = true;
	Cam->FieldOfView = 80.f;
	auto* M = GetCharacterMovement();
	M->MaxWalkSpeed = 160.f; M->MaxStepHeight = 32.f; M->SetWalkableFloorAngle(46.f);
	M->JumpZVelocity = 320.f; M->MaxFlySpeed = 3000.f; M->BrakingDecelerationFlying = 6000.f;
	AutoPossessPlayer = EAutoReceiveInput::Disabled;
}

void AWTCWalker::BeginPlay()
{
	Super::BeginPlay();
	Start = GetActorTransform();
	auto& Net = FWTCNet::Get(); const TCHAR* Sec = TEXT("WTC"); GConfig->GetInt(Sec, TEXT("Quality"), Quality, GGameUserSettingsIni); GConfig->GetFloat(Sec, TEXT("Music"), VolMusic, GGameUserSettingsIni); GConfig->GetFloat(Sec, TEXT("World"), VolWorld, GGameUserSettingsIni); GConfig->GetFloat(Sec, TEXT("Mouse"), Sens, GGameUserSettingsIni); GConfig->GetBool(Sec, TEXT("Crowd"), bCrowd, GGameUserSettingsIni); GConfig->GetFloat(Sec, TEXT("Time"), Tod, GGameUserSettingsIni); Tod = FMath::Clamp(Tod, 0.f, 24.f); GConfig->GetString(Sec, TEXT("Name"), Net.Name, GGameUserSettingsIni); GConfig->GetString(Sec, TEXT("Avatar"), Net.Avatar, GGameUserSettingsIni);
	Quality = FMath::Clamp(Quality, 0, 3); bool bKnown = false; for (auto* A : AWTCPeople::Avatars) bKnown |= Net.Avatar == A; if (!bKnown) Net.Avatar = AWTCPeople::Avatars[0];
	FParse::Value(FCommandLine::Get(), TEXT("WTCTime="), Tod); if (FCString::Strifind(FCommandLine::Get(), TEXT("WTCTour=")) || FCString::Strifind(FCommandLine::Get(), TEXT("WTCFilm="))) Tod = 11; Net.Tod = Tod; Sky = GetWorld()->SpawnActor<AWTCSky>(); Sky->Set(Tod, true); Net.OnTime = [this](float H) { Tod = H; if (Sky) Sky->Set(H); }; People = GetWorld()->SpawnActor<AWTCPeople>(); Sound = GetWorld()->SpawnActor<AWTCSound>(); Sound->Setup(People->Speakers, People->Fountain); GConfig->GetInt(Sec, TEXT("Theme"), Theme, GGameUserSettingsIni); GConfig->GetInt(Sec, TEXT("Song"), MusicMode, GGameUserSettingsIni); if (FCString::Strifind(FCommandLine::Get(), TEXT("WTCTour=")) || FCString::Strifind(FCommandLine::Get(), TEXT("WTCFilm="))) Theme = 0; FParse::Value(FCommandLine::Get(), TEXT("WTCTheme="), Theme); Theme = FMath::Clamp(Theme, 0, 1); bSnow = Theme == 1; MusicMode = FMath::Clamp(MusicMode, 0, 3);
	Net.Theme = Theme; Net.bSnow = bSnow; Sky->Season(Theme, bSnow, true); if (People) { People->SetTheme(Theme); People->bSnow = bSnow; People->Say = [this](const FString& N, const FVector& P, float Nr, float Fr, float G) { if (Sound) Sound->Once(*N, P, Nr, Fr, G); }; } Net.OnSeason = [this](int32 T, bool) { Theme = T; const bool B = bSnow = T == 1; if (Sky) Sky->Season(T, B); if (People) { People->SetTheme(T); People->bSnow = B; } if (Sound) Sound->SetTheme(T, MusicMode); };
	Lifts = GetWorld()->SpawnActor<AWTCLifts>(); Lifts->Setup(); Lifts->Play = [this](const TCHAR* N, FVector P) { if (Sound) Sound->Once(N, P); }; if (Sound) Sound->SetTheme(Theme, MusicMode); ApplySettings();
	Net.OnJoined = [this] { const float A = (FWTCNet::Get().Id - 1) * .785f; if (FWTCNet::Get().bRejoined) return; if (!Stops.Num()) { TeleportTo(Start.GetLocation() + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 150, Start.Rotator()); } if (Menu && Menu->IsMenu()) Resume(); };
	ApplyQuality();
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("WTCTour="), File))
	{
		TArray<FString> Lines; FFileHelper::LoadFileToStringArray(Lines, *File);
		for (const FString& L : Lines)
		{
			TArray<FString> A; L.ParseIntoArray(A, TEXT(","));
			if (A.Num() < 7) continue;
			FStop S; S.Name = A[0]; S.Mode = A[1];
			S.Pos = FVector(FCString::Atof(*A[2]), FCString::Atof(*A[3]), FCString::Atof(*A[4]));
			S.Rot = FRotator(FCString::Atof(*A[5]), FCString::Atof(*A[6]), 0); if (A.Num() > 7) S.Time = FCString::Atof(*A[7]);
			Stops.Add(S);
		}
		bHelp = false;
		int32 Q; if (FParse::Value(FCommandLine::Get(), TEXT("WTCQuality="), Q)) { Quality = Q; ApplyQuality(); }
	}
	else if (FParse::Value(FCommandLine::Get(), TEXT("WTCFilm="), File)) LoadFilm(File);
	else if (GEngine->GameViewport)
	{
		SAssignNew(Menu, SWTCMenu, this); GEngine->GameViewport->AddViewportWidgetContent(Menu.ToSharedRef(), 10);
		if (FParse::Value(FCommandLine::Get(), TEXT("WTCNetTest="), TestDur)) { int32 Q; if (FParse::Value(FCommandLine::Get(), TEXT("WTCQuality="), Q)) { Quality = Q; ApplyQuality(); } FParse::Value(FCommandLine::Get(), TEXT("WTCName="), Net.Name); FParse::Value(FCommandLine::Get(), TEXT("WTCAddress="), Net.Address); }
		else { Menu->Open(true); if (auto* PC = Cast<APlayerController>(Controller)) { FInputModeUIOnly M; M.SetWidgetToFocus(Menu); PC->SetInputMode(M); PC->SetShowMouseCursor(true); } }
	}
}

void AWTCWalker::SetupPlayerInputComponent(UInputComponent* In)
{
	Super::SetupPlayerInputComponent(In);
	auto Ax = [](const TCHAR* N, FKey K, float S) { UPlayerInput::AddEngineDefinedAxisMapping(FInputAxisKeyMapping(N, K, S)); };
	Ax(TEXT("WFwd"), EKeys::W, 1); Ax(TEXT("WFwd"), EKeys::S, -1); Ax(TEXT("WFwd"), EKeys::Up, 1); Ax(TEXT("WFwd"), EKeys::Down, -1);
	Ax(TEXT("WRight"), EKeys::D, 1); Ax(TEXT("WRight"), EKeys::A, -1);
	Ax(TEXT("WYaw"), EKeys::MouseX, 1); Ax(TEXT("WPitch"), EKeys::MouseY, -1);
	In->BindAxis(TEXT("WFwd"), this, &AWTCWalker::Fwd); In->BindAxis(TEXT("WRight"), this, &AWTCWalker::Right);
	In->BindAxis(TEXT("WYaw"), this, &AWTCWalker::Turn); In->BindAxis(TEXT("WPitch"), this, &AWTCWalker::Tilt);
	In->BindKey(EKeys::LeftShift, IE_Pressed, this, &AWTCWalker::FastOn); In->BindKey(EKeys::LeftShift, IE_Released, this, &AWTCWalker::FastOff);
	In->BindKey(EKeys::SpaceBar, IE_Pressed, this, &ACharacter::Jump);
	In->BindKey(EKeys::V, IE_Pressed, this, &AWTCWalker::ToggleFly); In->BindKey(EKeys::LeftMouseButton, IE_Pressed, this, &AWTCWalker::Click); In->BindKey(EKeys::E, IE_Pressed, this, &AWTCWalker::Click); In->BindKey(EKeys::B, IE_Pressed, this, &AWTCWalker::NextTheme);
	In->BindKey(EKeys::G, IE_Pressed, this, &AWTCWalker::NextQuality);
	In->BindKey(EKeys::N, IE_Pressed, this, &AWTCWalker::NextTime); In->BindKey(EKeys::H, IE_Pressed, this, &AWTCWalker::ToggleHelp);
	In->BindKey(EKeys::One, IE_Pressed, this, &AWTCWalker::Key1); In->BindKey(EKeys::Two, IE_Pressed, this, &AWTCWalker::Key2); In->BindKey(EKeys::Three, IE_Pressed, this, &AWTCWalker::Key3); In->BindKey(EKeys::Four, IE_Pressed, this, &AWTCWalker::Key4); In->BindKey(EKeys::Five, IE_Pressed, this, &AWTCWalker::Key5);
	In->BindKey(EKeys::R, IE_Pressed, this, &AWTCWalker::Home);
	In->BindKey(EKeys::Escape, IE_Pressed, this, &AWTCWalker::Pause); In->BindKey(EKeys::C, IE_Pressed, this, &AWTCWalker::ToggleThird); In->BindKey(EKeys::T, IE_Pressed, this, &AWTCWalker::Chat);
}
/** Click, E or the number keys press a floor button while standing in an elevator. */
void AWTCWalker::Click() { if (Lifts && !InMenu()) Lifts->PressAim(); }
void AWTCWalker::Ride(int32 I) { if (Lifts && !InMenu()) Lifts->Press(I); }
void AWTCWalker::Reseason() { if (Sky) Sky->Season(Theme, bSnow); if (People) { People->SetTheme(Theme); People->bSnow = bSnow; } if (Sound) Sound->SetTheme(Theme, MusicMode); FWTCNet::Get().SetSeason(Theme, bSnow); SaveSettings(); }
/** Christmas brings the snow with it, summer melts it. */
void AWTCWalker::NextTheme() { Theme = 1 - Theme; bSnow = Theme == 1; Reseason(); }
bool AWTCWalker::InMenu() const { return Menu && Menu->IsOpen(); }
void AWTCWalker::Turn(float V) { AddControllerYawInput(V * Sens); }
void AWTCWalker::Tilt(float V) { AddControllerPitchInput(V * Sens); }
void AWTCWalker::ToggleThird() { bThird = !bThird; }
void AWTCWalker::Pause() { if (!Menu) { Quit(); return; } FastOff(); Menu->Open(false); if (auto* PC = Cast<APlayerController>(Controller)) { FInputModeUIOnly M; M.SetWidgetToFocus(Menu); PC->SetInputMode(M); PC->SetShowMouseCursor(true); PC->FlushPressedKeys(); } }
void AWTCWalker::Chat() { if (!Menu || FWTCNet::Get().Room.IsEmpty()) return; if (auto* PC = Cast<APlayerController>(Controller)) { PC->FlushPressedKeys(); PC->SetInputMode(FInputModeUIOnly()); } Menu->OpenChat(); }
void AWTCWalker::Resume() { SaveSettings(); if (Menu) Menu->Hide(); if (auto* PC = Cast<APlayerController>(Controller)) { PC->SetInputMode(FInputModeGameOnly()); PC->SetShowMouseCursor(false); PC->FlushPressedKeys(); } }
void AWTCWalker::SetTime(float H) { Tod = H; ApplySettings(); }
void AWTCWalker::NextTime() { static const float P[] = { 6.5f, 11, 17.6f, 20.5f }; for (float H : P) if (H > Tod + .05f) { SetTime(H); SaveSettings(); return; } SetTime(P[0]); SaveSettings(); }
void AWTCWalker::ApplySettings() { if (Sky && Sky->Hours() != Tod) { Sky->Set(Tod); FWTCNet::Get().SetTime(Tod); } if (Sound) Sound->SetVolumes(VolMusic, VolWorld); if (People && People->bCrowd != bCrowd) People->ShowCrowd(bCrowd); }
void AWTCWalker::SaveSettings() { if (IsTour() || TestDur > 0) return; auto& N = FWTCNet::Get(); const TCHAR* Sec = TEXT("WTC"); GConfig->SetInt(Sec, TEXT("Quality"), Quality, GGameUserSettingsIni); GConfig->SetFloat(Sec, TEXT("Music"), VolMusic, GGameUserSettingsIni); GConfig->SetFloat(Sec, TEXT("World"), VolWorld, GGameUserSettingsIni); GConfig->SetFloat(Sec, TEXT("Mouse"), Sens, GGameUserSettingsIni); GConfig->SetFloat(Sec, TEXT("Time"), Tod, GGameUserSettingsIni); GConfig->SetBool(Sec, TEXT("Crowd"), bCrowd, GGameUserSettingsIni); GConfig->SetInt(Sec, TEXT("Theme"), Theme, GGameUserSettingsIni); GConfig->SetInt(Sec, TEXT("Song"), MusicMode, GGameUserSettingsIni); GConfig->SetString(Sec, TEXT("Name"), *N.Name, GGameUserSettingsIni); GConfig->SetString(Sec, TEXT("Avatar"), *N.Avatar, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); }
void AWTCWalker::SetAvatar(const FString& A) { FWTCNet::Get().SetAvatar(A); SaveSettings(); }
void AWTCWalker::EndPlay(const EEndPlayReason::Type R) { FWTCNet::Get().OnJoined = nullptr; FWTCNet::Get().OnTime = nullptr; FWTCNet::Get().OnSeason = nullptr; FWTCNet::Get().Close(); if (Menu && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Menu.ToSharedRef()); Menu.Reset(); Super::EndPlay(R); }
/** First person, or a camera behind the shoulder that stays out of walls. */
void AWTCWalker::Eye(float Dt)
{
	auto& Net = FWTCNet::Get(); const FVector E = GetActorLocation() + FVector(0, 0, 77);
	if (bThird) { if (BodyAvatar != Net.Avatar && People) { if (Body) Body->DestroyComponent(); BodyAvatar = Net.Avatar; Body = People->MakePlayer(this, GetCapsuleComponent(), BodyAvatar); } FHitResult H; const FVector B = -GetControlRotation().Vector(); FCollisionQueryParams Q(NAME_None, false, this); const float D = GetWorld()->SweepSingleByChannel(H, E, E + B * 280, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(12), Q) ? FMath::Max(30.f, H.Distance) : 280.f; Arm = D < Arm ? D : FMath::FInterpTo(Arm, D, Dt, 8.f); Cam->SetWorldLocation(E + B * Arm); }
	else { Arm = 0; Cam->SetRelativeLocation(FVector(0, 0, 77 + (Lifts ? Lifts->Shake : 0))); }
	if (Body)      // the body turns into the walking direction; stepping back plays the walk backwards instead of gliding
	{
		const FVector V = GetVelocity() * FVector(1, 1, 0); const bool bGo = V.Size() > 25 && !GetCharacterMovement()->IsFlying(); const float View = GetControlRotation().Yaw; float To = BodyYaw, Way = 1; if (bGo) { const float D = FMath::FindDeltaAngleDegrees(View, V.Rotation().Yaw); if (FMath::Abs(D) > 115) { Way = -1; To = View + FMath::FindDeltaAngleDegrees(180.f, D); } else To = View + D; } else if (FMath::Abs(FMath::FindDeltaAngleDegrees(BodyYaw, View)) > 60) To = View;
		BodyYaw += FMath::FindDeltaAngleDegrees(BodyYaw, To) * FMath::Min(1.f, Dt * (bGo ? 9 : 5)); Body->SetVisibility(bThird); Body->SetWorldLocationAndRotation(GetActorLocation() - FVector(0, 0, 88), FRotator(0, BodyYaw - 90, 0)); if (auto* G = Cast<UWTCGait>(Body->GetAnimInstance())) { G->Speed = bGo ? V.Size() / 100 : 0; G->Dir = Way; }
	}
	SendT += Dt; if (SendT > .066f) { SendT = 0; Net.Send(GetActorLocation() - FVector(0, 0, 88), GetControlRotation().Yaw, GetCharacterMovement()->IsFlying() ? 0 : GetVelocity().Size2D() / 100, GetCharacterMovement()->IsFlying() ? 1 : 0); }
}
/** -WTCNetTest=<seconds> [-WTCJoin=CODE]: joins or creates a room without a person at the keys, walks a little, photographs the other players and the pause menu, logs what it saw. */
void AWTCWalker::NetTest(float Dt)
{
	auto& Net = FWTCNet::Get(); TestT += Dt; auto Shot = [](const TCHAR* N) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Tour") / N, true, false); };
	if (TestStep == 0) { TestStep = 1; TestT = 0; FString C; if (FParse::Value(FCommandLine::Get(), TEXT("WTCJoin="), C)) Net.Join(C); else Net.Create(); }
	if (TestT < 5) AddMovementInput(FRotator(0, GetControlRotation().Yaw, 0).Vector(), 1.f);
	if (TestStep == 1 && TestT > 1 && !Net.Room.IsEmpty()) { TestStep = 2; UE_LOG(LogTemp, Display, TEXT("WTCNET room %s id %d"), *Net.Room, Net.Id); Net.Say(TEXT("hello from Windows")); }
	if (TestStep == 2 && TestT > TestDur * .5f) { TestStep = 3; FString S; for (auto& K : Net.Players) { FWTCNet::FState X; const bool b = Net.Sample(K.Value, X); S += FString::Printf(TEXT("%s@%s v%.1f; "), *K.Value.Name, b ? *X.Pos.ToCompactString() : TEXT("none"), X.Speed); if (b && Controller) { const FVector D = X.Pos + FVector(0, 0, 120) - GetActorLocation(); if (D.Size() > 200) Controller->SetControlRotation(D.Rotation()); } } UE_LOG(LogTemp, Display, TEXT("WTCNET players %d me %s: %s"), Net.Players.Num() + 1, *GetActorLocation().ToCompactString(), *S); }
	if (TestStep == 3 && TestT > TestDur * .5f + 1.5f) { TestStep = 4; Shot(TEXT("net_players.png")); }
	if (TestStep == 4 && TestT > TestDur * .5f + 2.5f) { TestStep = 5; bThird = true; } if (TestStep == 5 && TestT > TestDur * .5f + 4.f) { TestStep = 6; Shot(TEXT("net_self.png")); }
	if (TestStep == 6 && TestT > TestDur * .5f + 5.f) { TestStep = 7; Pause(); } if (TestStep == 7 && TestT > TestDur * .5f + 6.f) { TestStep = 8; Shot(TEXT("net_menu.png")); }
	if (TestStep == 8 && TestT > TestDur * .5f + 6.6f && Tod < 19) { SetTime(20.5f); } if (TestStep == 8 && TestT > TestDur * .5f + 7.f) { TestStep = 9; Resume(); UE_LOG(LogTemp, Display, TEXT("WTCNET resumed time=%.2f menu=%d music '%s'"), Tod, InMenu(), Sound ? *Sound->Title : TEXT("")); }
	if (TestT > TestDur) { for (auto& Q : Net.Log) UE_LOG(LogTemp, Display, TEXT("WTCNET log %s"), *Q.Key); if (!Net.Status.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("WTCNET status %s"), *Net.Status); TestDur = 0; Quit(); }
}
void AWTCWalker::Fwd(float V) { if (V) { FRotator R = GetControlRotation(); if (!GetCharacterMovement()->IsFlying()) R.Pitch = 0; AddMovementInput(R.Vector(), V); } }
void AWTCWalker::Right(float V) { if (V) AddMovementInput(FRotationMatrix(FRotator(0, GetControlRotation().Yaw, 0)).GetUnitAxis(EAxis::Y), V); }
void AWTCWalker::Up(float V) { if (V && GetCharacterMovement()->IsFlying()) AddMovementInput(FVector::UpVector, V); }
void AWTCWalker::FastOn() { GetCharacterMovement()->MaxWalkSpeed = 600.f; GetCharacterMovement()->MaxFlySpeed = 9000.f; }
void AWTCWalker::FastOff() { GetCharacterMovement()->MaxWalkSpeed = 160.f; GetCharacterMovement()->MaxFlySpeed = 3000.f; }
/** Noclip: moves where you look, through everything. */
void AWTCWalker::ToggleFly() { auto* M = GetCharacterMovement(); const bool b = !M->IsFlying(); SetActorEnableCollision(!b); M->bCheatFlying = b; M->StopMovementImmediately(); M->SetMovementMode(b ? MOVE_Flying : MOVE_Falling); }
void AWTCWalker::NextQuality() { Quality = (Quality + 1) % 4; ApplyQuality(); }
void AWTCWalker::ToggleHelp() { bHelp = !bHelp; }
void AWTCWalker::Home() { if (GetCharacterMovement()->IsFlying()) ToggleFly(); TeleportTo(Start.GetLocation(), Start.Rotator()); if (Controller) Controller->SetControlRotation(Start.Rotator()); }
void AWTCWalker::Quit() { UKismetSystemLibrary::QuitGame(this, Cast<APlayerController>(Controller), EQuitPreference::Quit, false); }

void AWTCWalker::ApplyQuality()
{
	// 0 Performance, 1 Balanced, 2 High = Lumen (GTX 1060 class), 3 Ultra (short-range AO off: it speckles on GTX 10 cards)
	static const TCHAR* Sets[4] = {
		TEXT("r.AntiAliasingMethod 2|r.DynamicGlobalIlluminationMethod 0|r.ReflectionMethod 2|r.ScreenPercentage 67|r.Shadow.CSM.MaxCascades 3|r.Shadow.MaxCSMResolution 1024|r.AmbientOcclusionLevels 1|r.VolumetricFog 0"),
		TEXT("r.AntiAliasingMethod 2|r.DynamicGlobalIlluminationMethod 0|r.ReflectionMethod 2|r.ScreenPercentage 85|r.Shadow.CSM.MaxCascades 4|r.Shadow.MaxCSMResolution 2048|r.AmbientOcclusionLevels 2|r.VolumetricFog 0"),
		TEXT("r.DynamicGlobalIlluminationMethod 1|r.ReflectionMethod 1|r.Lumen.ScreenProbeGather.ShortRangeAO 0|r.AntiAliasingMethod 2|r.Lumen.TraceMeshSDFs 0|r.LumenScene.SurfaceCache.CardCapturesPerFrame 60|r.ScreenPercentage 67|r.Shadow.CSM.MaxCascades 4|r.Shadow.MaxCSMResolution 2048|r.AmbientOcclusionLevels 2|r.VolumetricFog 0|r.Lumen.ScreenProbeGather.DownsampleFactor 16|r.Lumen.Reflections.DownsampleFactor 2|foliage.LODDistanceScale 1"),
		TEXT("r.DynamicGlobalIlluminationMethod 1|r.ReflectionMethod 1|r.Lumen.ScreenProbeGather.ShortRangeAO 0|r.AntiAliasingMethod 4|r.Lumen.TraceMeshSDFs 1|r.LumenScene.SurfaceCache.CardCapturesPerFrame 300|r.ScreenPercentage 100|r.Shadow.CSM.MaxCascades 4|r.Shadow.MaxCSMResolution 4096|r.AmbientOcclusionLevels 3|r.VolumetricFog 0|r.Lumen.ScreenProbeGather.DownsampleFactor 8|r.Lumen.Reflections.DownsampleFactor 1") };
	TArray<FString> C; FString(Sets[Quality]).ParseIntoArray(C, TEXT("|"));
	for (auto& S : C) GEngine->Exec(GetWorld(), *S); if (Sky) { static const int32 N[] = { 0, 2, 3, 4 }; Sky->Shadowers = N[Quality]; FParse::Value(FCommandLine::Get(), TEXT("WTCShadowers="), Sky->Shadowers); }
	FString Extra; // test hook: -WTCCvars="r.X=0|r.Y=1"
	if (FParse::Value(FCommandLine::Get(), TEXT("WTCCvars="), Extra)) { Extra.ParseIntoArray(C, TEXT("|")); for (auto& S : C) GEngine->Exec(GetWorld(), *S.Replace(TEXT("="), TEXT(" "))); }
}

void AWTCWalker::Tick(float Dt) { Super::Tick(Dt); if (GetActorLocation().Z < -5000 && !GetCharacterMovement()->IsFlying()) Home(); 
	if (!bReady)
	{
		LoadT += Dt; const bool bBusy = PipelineStateCache::NumActivePrecacheRequests() > 0;
		if (LoadT > 90.f || (LoadT > 2.5f && !bBusy)) { bReady = true; UE_LOG(LogTemp, Display, TEXT("WTC ready after %.1f s"), LoadT); }
		if (auto* PC = Cast<APlayerController>(Controller)) { PC->ResetIgnoreMoveInput(); if (!bReady) PC->SetIgnoreMoveInput(true); }
		return;
	}
	FWTCNet::Get().Tick(); if (Lifts) { Lifts->Night = Sky ? Sky->NightK() : 0; Lifts->Step(Dt, this); } Eye(Dt); if (Film.Num()) RunFilm(Dt); else if (Stops.Num()) RunTour(Dt); else if (TestDur > 0) NetTest(Dt);
}

void AWTCWalker::LoadFilm(const FString& File)
{
	TArray<FString> Lines; FFileHelper::LoadFileToStringArray(Lines, *File); FParse::Value(FCommandLine::Get(), TEXT("WTCFilmOut="), FilmOut); FParse::Value(FCommandLine::Get(), TEXT("WTCFilmWarm="), FilmWarmN);
	for (auto& L : Lines) { TArray<FString> A; L.ParseIntoArray(A, TEXT(",")); if (A.Num() < 11) continue; auto F = [&](int32 i) { return FCString::Atof(*A[i]); }; FPose P; P.Shot = F(0); P.N = F(1); P.Theme = F(2); P.Hour = F(3); P.Fov = F(4); P.P = FVector(F(5), F(6), F(7)); P.R = FRotator(F(8), F(9), F(10)); Film.Add(P); }
	bHelp = false; int32 Q; if (FParse::Value(FCommandLine::Get(), TEXT("WTCQuality="), Q)) { Quality = Q; ApplyQuality(); } SetActorEnableCollision(false);
	if (GEngine->GameViewport) GEngine->GameViewport->OnScreenshotCaptured().AddWeakLambda(this, [this](int32 W, int32 H, const TArray<FColor>& C) { if (!Film.IsValidIndex(FilmIx)) return; const FString Path = FilmOut / FString::Printf(TEXT("s%02d_%04d.jpg"), Film[FilmIx].Shot, Film[FilmIx].N); Async(EAsyncExecution::ThreadPool, [Path, W, H, C] { FImageUtils::SaveImageByExtension(*Path, FImageView(C.GetData(), W, H), 97); }); });
}
/** One line of the pose file per picture. A new shot first stands still until light and textures have settled. */
void AWTCWalker::RunFilm(float Dt)
{
	auto& Net = FWTCNet::Get(); if (!bFilmOn) { bFilmOn = true; FApp::SetFixedDeltaTime(1.0 / 30); FApp::SetUseFixedTimeStep(true); Net.FilmMs = 4.0e7; FilmIx = 0; FilmWarm = 0; } else { Net.FilmMs += 1000.0 / 30; if (FilmWarm > FilmWarmN) FilmIx++; }
	if (!Film.IsValidIndex(FilmIx)) { UE_LOG(LogTemp, Display, TEXT("WTCFILM done %d"), Film.Num()); Film.Empty(); Quit(); return; }
	const FPose& P = Film[FilmIx]; if (FilmIx > 0 && Film[FilmIx - 1].Shot != P.Shot && FilmWarm > FilmWarmN) FilmWarm = 0;
	if (P.Theme != Theme) { Theme = P.Theme; bSnow = Theme == 1; if (Sky) Sky->Season(Theme, bSnow, true); if (People) { People->SetTheme(Theme); People->bSnow = bSnow; } }
	if (Sky && FMath::Abs(Sky->Hours() - P.Hour) > .0004f) { Tod = P.Hour; Sky->Set(P.Hour, true); }
	GetCharacterMovement()->SetMovementMode(MOVE_Flying); GetCharacterMovement()->StopMovementImmediately(); SetActorLocation(P.P - FVector(0, 0, 77), false, nullptr, ETeleportType::TeleportPhysics); if (Controller) Controller->SetControlRotation(P.R); Cam->SetFieldOfView(P.Fov);
	if (FilmWarm == 0) UE_LOG(LogTemp, Display, TEXT("WTCFILM shot %d"), P.Shot);
	if (++FilmWarm > FilmWarmN) FScreenshotRequest::RequestScreenshot(TEXT("film.png"), false, false);
}

/** Each stop: "view" teleports, settles, shoots; "walk" walks forward for 6 s from the spot and logs the distance covered and the height change. */
void AWTCWalker::RunTour(float Dt)
{
	const float Settle = 3.5f, Dur = 6.f;
	const bool bWalk = Stops.IsValidIndex(StopIx) && Stops[StopIx].Mode == TEXT("walk");
	StopT += Dt; Frames++; const bool bLift = Stops.IsValidIndex(StopIx) && Stops[StopIx].Mode == TEXT("lift");
	if (bLift && Lifts)      // ride for real: wait, press, travel, then walk out through the open doors
	{
		LiftT += Dt; const int32 To = FMath::RoundToInt(Stops[StopIx].Time); auto Pic = [&](const TCHAR* X) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Tour") / (Stops[StopIx].Name + X + TEXT(".png")), false, false); };
		if (LiftStep == 0 && LiftT > 2.2f) { Pic(TEXT("_in")); LiftStep = 1; LiftT = 0; } if (LiftStep == 1 && LiftT > .5f) { Lifts->Press(To); LiftStep = 2; LiftT = 0; }
		if (LiftStep == 2 && Lifts->Inside >= 0 && Lifts->Cabs[Lifts->Inside].Stop == To && !Lifts->Moving()) { LiftStep = 3; LiftT = 0; } if (LiftStep == 2 && LiftT < 25) return;
		if (LiftStep == 3 && LiftT > 2.4f) { LiftStep = 4; LiftT = 0; Pic(TEXT("_out")); WalkFrom = GetActorLocation(); } if (LiftStep == 3) return; if (LiftStep == 4 && LiftT < 3.2f) { if (LiftT > .4f) AddMovementInput(FRotator(0, GetControlRotation().Yaw, 0).Vector(), 1.f); return; } if (LiftStep < 2) return; if (LiftStep == 2) UE_LOG(LogTemp, Error, TEXT("WTC lift ride failed: %s"), *Stops[StopIx].Name);
	}
	if (bWalk && StopT > 1.f) { GetCharacterMovement()->MaxWalkSpeed = 300.f; FRotator R = Stops[StopIx].Rot; R.Pitch = 0; AddMovementInput(R.Vector(), 1.f); }
	if (StopIx >= 0 && StopT > Settle && StopT - Dt <= Settle && !bWalk && !bLift)
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Tour") / (Stops[StopIx].Name + TEXT(".png")), false, false);
	if (StopIx >= 0 && !bLift && StopT < (bWalk ? Dur + 1.f : Settle + 0.7f)) return;
	if (StopIx >= 0)
	{
		const double Fps = Frames / FMath::Max(FPlatformTime::Seconds() - FrameT0, 0.001);
		const FVector D = GetActorLocation() - WalkFrom;
		Log += FString::Printf(TEXT("%s,%s,fps=%.1f,moved_m=%.2f,dz_m=%.2f,grounded=%d\n"), *Stops[StopIx].Name, *Stops[StopIx].Mode, Fps, D.Size2D() / 100, D.Z / 100, GetCharacterMovement()->IsMovingOnGround() ? 1 : 0);
		if (bWalk) { FHitResult H; const FVector A = GetActorLocation() + FVector(0, 0, 12); FRotator R = Stops[StopIx].Rot; R.Pitch = 0; if (GetWorld()->SweepSingleByChannel(H, A, A + R.Vector() * 40, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(30, 80), FCollisionQueryParams(NAME_None, false, this)) && H.GetComponent()) UE_LOG(LogTemp, Display, TEXT("WTCWALK %s ahead: %s %s at %s"), *Stops[StopIx].Name, *GetNameSafe(H.GetActor()), *(Cast<UStaticMeshComponent>(H.GetComponent()) ? GetNameSafe(Cast<UStaticMeshComponent>(H.GetComponent())->GetStaticMesh()) : H.GetComponent()->GetName()), *H.ImpactPoint.ToString()); }
	}
	if (++StopIx >= Stops.Num())
	{
		FFileHelper::SaveStringToFile(Log, *(FPaths::ProjectSavedDir() / TEXT("Tour/log.csv"))); Stops.Empty(); Quit(); return;
	}
	const FStop& S = Stops[StopIx];
	SetActorEnableCollision(S.Mode != TEXT("fly")); GetCharacterMovement()->SetMovementMode(S.Mode == TEXT("fly") ? MOVE_Flying : MOVE_Falling); GetCharacterMovement()->StopMovementImmediately();
	SetActorLocation(S.Pos, false, nullptr, ETeleportType::TeleportPhysics); if (Controller) Controller->SetControlRotation(S.Rot);
	LiftStep = 0; LiftT = 0; if (S.Mode == TEXT("lift") && Lifts) { const int32 C = Lifts->Find(FMath::RoundToInt(S.Pos.X) - 1, FMath::RoundToInt(S.Pos.Y), FMath::RoundToInt(S.Pos.Z)); if (C >= 0) { SetActorLocation(Lifts->At(C).TransformPosition(FVector(-120, -10, 92)), false, nullptr, ETeleportType::TeleportPhysics); if (Controller) Controller->SetControlRotation(FRotator(-8, Lifts->Cabs[C].Yaw + (S.Rot.Yaw), 0)); } } else if (S.Time >= 0 && Sky) Sky->Set(S.Time, true);
	WalkFrom = S.Pos; StopT = 0; Frames = 0; FrameT0 = FPlatformTime::Seconds();
}

void AWTCHUD::DrawHUD()
{
	Super::DrawHUD();
	auto* W = Cast<AWTCWalker>(GetOwningPawn()); if (!W) return;
	if (!W->bReady)
	{
		DrawRect(FLinearColor(.01f, .012f, .015f, 1), 0, 0, Canvas->SizeX, Canvas->SizeY);
		DrawText(TEXT("Preparing the World Trade Center...\nThe first start on a PC can take a minute."), FLinearColor::White, Canvas->SizeX * .5f - 190, Canvas->SizeY * .5f - 20, GEngine->GetMediumFont(), 1.4f); return;
	}
	if (W->InMenu()) return; auto& Net = FWTCNet::Get(); auto* F = GEngine->GetMediumFont();
	for (auto& K : Net.Players) { FWTCNet::FState S; if (!Net.Sample(K.Value, S)) continue; const FVector P = S.Pos + FVector(0, 0, 198), V = Project(P); if (V.Z <= 0 || FVector::Dist(P, GetOwningPawn()->GetActorLocation()) > 12000) continue; float TW, TH; GetTextSize(K.Value.Name, TW, TH, F, 1.1f); DrawRect(FLinearColor(.01f, .013f, .017f, .6f), V.X - TW / 2 - 8, V.Y - TH - 4, TW + 16, TH + 6); DrawText(K.Value.Name, FLinearColor::White, V.X - TW / 2, V.Y - TH - 1, F, 1.1f); }
	if (!Net.Room.IsEmpty()) DrawText(FString::Printf(TEXT("Room %s   %d of 8"), *Net.Room, Net.Players.Num() + 1), FLinearColor::White, Canvas->SizeX - 230, 30, F, 1.15f);
	{ float Y = Canvas->SizeY - 100; for (int32 i = Net.Log.Num() - 1; i >= 0; i--) { const double Age = FPlatformTime::Seconds() - Net.Log[i].Value; if (Age > 12) break; DrawText(Net.Log[i].Key, FLinearColor(1, 1, 1, Age > 9 ? .4f : 1.f), 32, Y, F, 1.15f); Y -= 24; } }
	if (W->Lifts && W->Lifts->Inside >= 0 && !W->GetCharacterMovement()->IsFlying()) { const float X = Canvas->SizeX * .5f, Y = Canvas->SizeY * .5f; const bool b = W->Lifts->Aim >= 0; if (!W->IsTour()) DrawRect(b ? FLinearColor(1, .62f, .2f, .95f) : FLinearColor(1, 1, 1, .7f), X - 3, Y - 3, 6, 6); const FString T = W->Lifts->Hint(); float TW, TH; GetTextSize(T, TW, TH, F, 1.25f); DrawRect(FLinearColor(.01f, .013f, .017f, .72f), X - TW / 2 - 16, Canvas->SizeY - 150, TW + 32, TH + 16); DrawText(T, FLinearColor::White, X - TW / 2, Canvas->SizeY - 142, F, 1.25f); }
	if (!W->bHelp || W->IsTour()) return;
	static const TCHAR* Q[4] = { TEXT("Performance"), TEXT("Balanced"), TEXT("High"), TEXT("Ultra (strong graphics card)") };
	const FString T = FString::Printf(TEXT("World Trade Center, about 2000\nWASD walk   Mouse look   Shift fast   Space jump   V noclip (fly where you look, through walls)\nB theme: %s   N time of day: %s   G graphics: %s\nElevators: walk in, click a floor button   C see yourself   R back to start   T chat   H hide this   Esc pause"), AWTCWalker::ThemeName(W->Theme), *AWTCSky::Label(W->Tod), Q[W->Quality]);
	DrawText(T, FLinearColor(1, 1, 1, .9f), 32, 32, GEngine->GetMediumFont(), 1.2f);
}

AWTCGameMode::AWTCGameMode() { DefaultPawnClass = AWTCWalker::StaticClass(); HUDClass = AWTCHUD::StaticClass(); }
