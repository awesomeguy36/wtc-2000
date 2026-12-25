#include "WTCNet.h"
#include "WebSocketsModule.h"
#include "IWebSocket.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Misc/Paths.h"
#include "HAL/PlatformProcess.h"
#include "HAL/FileManager.h"

FWTCNet& FWTCNet::Get() { static FWTCNet N; return N; }
double FWTCNet::Now() const { if (FilmMs >= 0) return FilmMs; return (FDateTime::UtcNow() - FDateTime(1970, 1, 1)).GetTotalMilliseconds() + Offset; }
static TSharedRef<FJsonObject> Msg(const TCHAR* T) { auto O = MakeShared<FJsonObject>(); O->SetStringField(TEXT("t"), T); return O; }
static FString Str(const TSharedRef<FJsonObject>& O) { FString S; FJsonSerializer::Serialize(O, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S)); return S; }
void FWTCNet::Raw(const TSharedRef<FJsonObject>& O) { if (Ws && Ws->IsConnected()) Ws->Send(Str(O)); }
void FWTCNet::Create() { auto O = Msg(TEXT("create")); O->SetStringField(TEXT("name"), Name); O->SetStringField(TEXT("avatar"), Avatar); O->SetNumberField(TEXT("tod"), Tod); O->SetNumberField(TEXT("theme"), Theme); O->SetBoolField(TEXT("snow"), bSnow); Go(Str(O)); }
void FWTCNet::SetSeason(int32 T, bool S) { if (T == Theme && S == bSnow) return; Theme = T; bSnow = S; if (!Room.IsEmpty()) { auto O = Msg(TEXT("season")); O->SetNumberField(TEXT("theme"), T); O->SetBoolField(TEXT("snow"), S); Raw(O); } }
void FWTCNet::SetTime(float H) { Tod = H; bTodDirty = true; }
void FWTCNet::Join(const FString& C) { auto O = Msg(TEXT("join")); O->SetStringField(TEXT("room"), C.TrimStartAndEnd().ToUpper()); O->SetStringField(TEXT("name"), Name); O->SetStringField(TEXT("avatar"), Avatar); Go(Str(O)); }
/** After a dropped connection: ask for the same room again, for about half a minute. */
void FWTCNet::Again(double Wait) { if (++Tries > 15) { bRejoin = false; Pending.Empty(); Status = TEXT("The connection to the room was lost."); Note(Status); return; } auto O = Msg(TEXT("join")); O->SetStringField(TEXT("room"), LastRoom); O->SetStringField(TEXT("name"), Name); O->SetStringField(TEXT("avatar"), Avatar); Pending = Str(O); Retry = FPlatformTime::Seconds() + Wait; }
void FWTCNet::Go(const FString& F) { bRejoin = false; Retry = 0; Status = TEXT("Connecting..."); if (Ws && Ws->IsConnected()) { Ws->Send(F); return; } Pending = F; Tries = 0; bStarted = false; Connect(); }
void FWTCNet::Connect()
{
	if (Ws) { Ws->OnConnected().Clear(); Ws->OnConnectionError().Clear(); Ws->OnClosed().Clear(); Ws->OnMessage().Clear(); Old.Add(Ws); }
	FString A = Address.TrimStartAndEnd(); A.RemoveFromStart(TEXT("http://")); A.RemoveFromStart(TEXT("ws://")); int32 S; if (A.FindChar('/', S)) A.LeftInline(S); if (!A.Contains(TEXT(":"))) A += TEXT(":8123"); A.ReplaceInline(TEXT("localhost"), TEXT("127.0.0.1"));
	Ws = FWebSocketsModule::Get().CreateWebSocket(TEXT("ws://") + A + TEXT("/ws"), TEXT(""));
	Ws->OnConnected().AddLambda([this] { if (!Pending.IsEmpty()) { Ws->Send(Pending); Pending.Empty(); } });
	Ws->OnMessage().AddLambda([this](const FString& M) { Message(M); });
	Ws->OnConnectionError().AddLambda([this, A](const FString&) { if (bRejoin) { Again(2); return; } if (A.StartsWith(TEXT("127.0.0.1")) && !bStarted) bStarted = StartServer(); if (bStarted && ++Tries < 14) Retry = FPlatformTime::Seconds() + .5; else { Pending.Empty(); Status = TEXT("The room server is not answering at ") + Address; } });
	Ws->OnClosed().AddLambda([this](int32, const FString&, bool) { const bool bHad = !Room.IsEmpty(); if (bHad) { LastRoom = Room; Tries = 0; Note(TEXT("Connection lost. Joining the room again...")); Status = TEXT("Joining the room again..."); } Room.Empty(); Players.Empty(); if (bHad || bRejoin) { bRejoin = true; Again(1); } });
	Ws->Connect();
}
/** Starts the bundled room server hidden, on this computer only unless the player ticked the home network box. */
bool FWTCNet::StartServer()
{
	FString D = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../Browser")); FParse::Value(FCommandLine::Get(), TEXT("WTCServer="), D); const FString N = D / TEXT("node.exe"), J = D / TEXT("server.mjs"); if (!FPaths::FileExists(N) || !FPaths::FileExists(J)) return false;
	Proc = FPlatformProcess::CreateProc(*N, *FString::Printf(TEXT("\"%s\" --quiet%s"), *J, bLan ? TEXT(" --lan") : TEXT("")), true, true, true, nullptr, 0, *D, nullptr); return Proc.IsValid();
}
void FWTCNet::Tick() { Old.Empty(); if (bTodDirty && FPlatformTime::Seconds() - TodSent > .12) { bTodDirty = false; TodSent = FPlatformTime::Seconds(); if (!Room.IsEmpty()) { auto O = Msg(TEXT("tod")); O->SetNumberField(TEXT("v"), Tod); Raw(O); } } if (Retry > 0 && FPlatformTime::Seconds() > Retry) { Retry = 0; if (bRejoin && Ws && Ws->IsConnected()) { Ws->Send(Pending); Pending.Empty(); } else Connect(); } }
void FWTCNet::Close() { Retry = 0; if (Ws) { Ws->OnClosed().Clear(); Ws->OnConnectionError().Clear(); Ws->OnMessage().Clear(); Ws->OnConnected().Clear(); if (Ws->IsConnected()) Ws->Close(); Ws.Reset(); } Room.Empty(); Players.Empty(); if (Proc.IsValid()) { FPlatformProcess::TerminateProc(Proc, true); FPlatformProcess::CloseProc(Proc); } }
void FWTCNet::Leave() { Raw(Msg(TEXT("leave"))); bRejoin = false; Retry = 0; Room.Empty(); Players.Empty(); Status.Empty(); }
void FWTCNet::Say(const FString& T) { auto O = Msg(TEXT("chat")); O->SetStringField(TEXT("text"), T.Left(140)); Raw(O); }
void FWTCNet::SetAvatar(const FString& A) { Avatar = A; if (Room.IsEmpty()) return; auto O = Msg(TEXT("avatar")); O->SetStringField(TEXT("avatar"), A); Raw(O); }
void FWTCNet::Send(const FVector& P, float Yaw, float Speed, int32 Mode) { if (!Room.IsEmpty() && Ws && Ws->IsConnected()) Ws->Send(FString::Printf(TEXT("{\"t\":\"s\",\"p\":[%.3f,%.3f,%.3f,%.1f,%.2f,%d]}"), P.X / 100, -P.Y / 100, P.Z / 100, FRotator::ClampAxis(-Yaw), Speed, Mode)); }
static bool ReadState(const TArray<TSharedPtr<FJsonValue>>& A, int32 i, double Time, FWTCNet::FState& S) { if (A.Num() < i + 6) return false; S.Time = Time; S.Pos = FVector(A[i]->AsNumber() * 100, -A[i + 1]->AsNumber() * 100, A[i + 2]->AsNumber() * 100); S.Yaw = -A[i + 3]->AsNumber(); S.Speed = A[i + 4]->AsNumber(); S.Mode = (int32)A[i + 5]->AsNumber(); return true; }
void FWTCNet::Message(const FString& M)
{
	TSharedPtr<FJsonObject> J; if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(M), J) || !J) return; const FString T = J->GetStringField(TEXT("t"));
	auto Add = [&](const TSharedPtr<FJsonObject>& O, double Time) { FPlayer P; P.Id = (int32)O->GetNumberField(TEXT("id")); P.Name = O->GetStringField(TEXT("name")); P.Avatar = O->GetStringField(TEXT("avatar")); const TArray<TSharedPtr<FJsonValue>>* A; FState S; if (O->TryGetArrayField(TEXT("p"), A) && ReadState(*A, 0, Time, S)) P.Buf.Add(S); Players.Add(P.Id, P); return P.Name; };
	if (T == TEXT("joined")) { const double Tm = J->GetNumberField(TEXT("time")); Offset = 0; Offset = Tm - Now(); Room = J->GetStringField(TEXT("room")); Id = (int32)J->GetNumberField(TEXT("id")); { double V; if (J->TryGetNumberField(TEXT("tod"), V)) { Tod = V; bTodDirty = false; if (OnTime) OnTime(V); } } { double V; bool B; if (J->TryGetNumberField(TEXT("theme"), V) && J->TryGetBoolField(TEXT("snow"), B)) { Theme = (int32)V; bSnow = B; if (OnSeason) OnSeason(Theme, B); } } Players.Empty(); for (auto& E : J->GetArrayField(TEXT("players"))) Add(E->AsObject(), Tm); Status.Empty(); bRejoined = bRejoin; bRejoin = false; Note((bRejoined ? TEXT("Back in room ") : TEXT("Room ")) + Room); if (OnJoined) OnJoined(); }
	else if (T == TEXT("error")) { Status = J->GetStringField(TEXT("msg")); if (bRejoin) { if (J->GetStringField(TEXT("code")) == TEXT("full")) Again(3); else { bRejoin = false; Note(TEXT("The room has closed.")); } } } else if (T == TEXT("enter")) Note(Add(J->GetObjectField(TEXT("player")), 0) + TEXT(" joined"));
	else if (T == TEXT("exit")) { const int32 I = (int32)J->GetNumberField(TEXT("id")); if (auto* P = Players.Find(I)) Note(P->Name + TEXT(" left")); Players.Remove(I); } else if (T == TEXT("avatar")) { if (auto* P = Players.Find((int32)J->GetNumberField(TEXT("id")))) P->Avatar = J->GetStringField(TEXT("avatar")); }
	else if (T == TEXT("season")) { Theme = (int32)J->GetNumberField(TEXT("theme")); bSnow = J->GetBoolField(TEXT("snow")); if (OnSeason) OnSeason(Theme, bSnow); }
	else if (T == TEXT("tod")) { Tod = J->GetNumberField(TEXT("v")); bTodDirty = false; if (OnTime) OnTime(Tod); }
	else if (T == TEXT("chat")) Note(J->GetStringField(TEXT("name")) + TEXT(": ") + J->GetStringField(TEXT("text")));
	else if (T == TEXT("st")) { const double Tm = J->GetNumberField(TEXT("time")); for (auto& E : J->GetArrayField(TEXT("s"))) { auto& A = E->AsArray(); FState S; if (A.Num() < 7) continue; if (auto* P = Players.Find((int32)A[0]->AsNumber())) if (ReadState(A, 1, Tm, S)) { P->Buf.Add(S); if (P->Buf.Num() > 20) P->Buf.RemoveAt(0); } } }
}
bool FWTCNet::Sample(const FPlayer& P, FState& O) const
{
	const auto& B = P.Buf; if (!B.Num()) return false; const double T = Now() - 150; int32 i = B.Num() - 1; while (i > 0 && B[i].Time > T) i--; const FState& A = B[i];
	if (i + 1 >= B.Num() || A.Time > T) { O = A; if (T - A.Time > 400) O.Speed = 0; return true; }
	const FState& C = B[i + 1]; const float K = (T - A.Time) / FMath::Max(1.0, C.Time - A.Time); O.Pos = FMath::Lerp(A.Pos, C.Pos, K); O.Yaw = A.Yaw + FMath::FindDeltaAngleDegrees(A.Yaw, C.Yaw) * K; O.Speed = FMath::Lerp(A.Speed, C.Speed, K); O.Mode = C.Mode; return true;
}
