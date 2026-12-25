#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "WTCWalker.generated.h"

/** First-person visitor. Eye height 1.65 m, walking 1.6 m/s, Shift for a fast walk. */
UCLASS()
class AWTCWalker : public ACharacter
{
	GENERATED_BODY()
public:
	AWTCWalker();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* In) override;
	virtual void EndPlay(const EEndPlayReason::Type R) override;
	int32 Quality = 2; float VolMusic = .7f, VolWorld = .7f, Sens = 1; bool bCrowd = true, bThird = false; float Tod = 11;
	UPROPERTY() TObjectPtr<class AWTCSound> Sound; UPROPERTY() TObjectPtr<class AWTCPeople> People; UPROPERTY() TObjectPtr<class AWTCSky> Sky; void SetTime(float H); void NextTime();
	void Pause(); void Resume(); void NextQuality(); void Home(); void Quit(); void ApplySettings(); void SaveSettings(); void SetAvatar(const FString& A); bool InMenu() const; bool IsTour() const { return Stops.Num() > 0 || Film.Num() > 0; }
	UPROPERTY() TObjectPtr<class AWTCLifts> Lifts; void Ride(int32 I); void Click(); int32 Theme = 1, MusicMode = 0; bool bSnow = true; void NextTheme(); void Reseason(); static const TCHAR* ThemeName(int32 T) { return T == 1 ? TEXT("Christmas (snow)") : TEXT("Summer"); }
	bool bHelp = true;
	/** False while the first launch still compiles pipeline states; the HUD covers the view meanwhile. */
	bool bReady = false; float LoadT = 0;
private:
	UPROPERTY() class UCameraComponent* Cam;
	void Fwd(float V); void Right(float V); void Up(float V);
	void Key1() { Ride(0); } void Key2() { Ride(1); } void Key3() { Ride(2); } void Key4() { Ride(3); } void Key5() { Ride(4); } void FastOn(); void FastOff(); void ToggleFly(); void ToggleHelp(); void ToggleThird(); void Chat(); void Turn(float V); void Tilt(float V); void Eye(float Dt); void NetTest(float Dt);
	TSharedPtr<class SWTCMenu> Menu; UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Body; FString BodyAvatar; float BodyYaw = 0, SendT = 0, TestT = 0, TestDur = 0; int32 TestStep = 0; float Arm = 0;
	void ApplyQuality();
	void RunTour(float Dt);
	// -WTCFilm=<poses.csv> -WTCFilmOut=<folder> [-WTCFilmWarm=90]: renders one picture per line at 30 pictures per second of game time
	struct FPose { int32 Shot, N, Theme; float Hour, Fov; FVector P; FRotator R; }; TArray<FPose> Film; int32 FilmIx = 0, FilmWarm = 0, FilmWarmN = 90; FString FilmOut; bool bFilmOn = false; void RunFilm(float Dt); void LoadFilm(const FString& File);
	FTransform Start;
	// -WTCTour=<file>: automated walk/screenshot test
	struct FStop { float Time = -1; FVector Pos; FRotator Rot; FString Name; FString Mode; };
	TArray<FStop> Stops; int32 StopIx = -1; float StopT = 0; int32 Frames = 0; double FrameT0 = 0; FVector WalkFrom; int32 LiftStep = 0; float LiftT = 0; FString Log;
};

UCLASS()
class AWTCHUD : public AHUD { GENERATED_BODY() public: virtual void DrawHUD() override; };

UCLASS()
class AWTCGameMode : public AGameModeBase { GENERATED_BODY() public: AWTCGameMode(); };
