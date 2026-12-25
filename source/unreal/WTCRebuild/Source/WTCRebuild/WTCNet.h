#pragma once
#include "CoreMinimal.h"
class IWebSocket;
/** Room client. Speaks the same small JSON messages as the browser version, so both can share a room. */
class FWTCNet
{
public:
	static FWTCNet& Get();
	struct FState { double Time = 0; FVector Pos = FVector::ZeroVector; float Yaw = 0, Speed = 0; int32 Mode = 0; };
	struct FPlayer { int32 Id = 0; FString Name, Avatar; TArray<FState> Buf; };
	TMap<int32, FPlayer> Players; TArray<TPair<FString, double>> Log; FString Room, Status, Name, Avatar, Address = TEXT("localhost:8123"); int32 Id = 0; bool bLan = false;
	double Now() const; double FilmMs = -1; /* film camera: its own clock */ double Clock() const { return FMath::Fmod(Now() / 1000.0, 86400.0); }
	void Create(); void Join(const FString& Code); void Leave(); void Say(const FString& T); void SetAvatar(const FString& A); void Send(const FVector& P, float Yaw, float Speed, int32 Mode);
	bool Sample(const FPlayer& P, FState& Out) const; void Tick(); void Close();
	TFunction<void(float)> OnTime; float Tod = 11; void SetTime(float H); TFunction<void()> OnJoined; int32 Theme = 0; bool bSnow = false; TFunction<void(int32, bool)> OnSeason; void SetSeason(int32 T, bool S); bool bRejoined = false;
private:
	void Go(const FString& First); void Connect(); void Message(const FString& M); void Raw(const TSharedRef<class FJsonObject>& O); void Note(const FString& T) { Log.Add({ T, FPlatformTime::Seconds() }); if (Log.Num() > 7) Log.RemoveAt(0); }
	bool StartServer(); TSharedPtr<IWebSocket> Ws; FString Pending; double Offset = 0, Retry = 0, TodSent = 0; bool bTodDirty = false; int32 Tries = 0; bool bStarted = false, bRejoin = false; FString LastRoom; void Again(double Wait); FProcHandle Proc; TArray<TSharedPtr<IWebSocket>> Old;
};
