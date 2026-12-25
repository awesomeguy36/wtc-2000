#include "WTCSound.h"
#include "WTCNet.h"
#include "Components/AudioComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Async/Async.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "Windows/AllowWindowsPlatformTypes.h"
#include <mfapi.h>
#include <mfidl.h>
#include <mfreadwrite.h>
#include "Windows/HideWindowsPlatformTypes.h"

AWTCSound::AWTCSound() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Alive = MakeShared<bool, ESPMode::ThreadSafe>(true); }
FString AWTCSound::MusicFolder() { FString D = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../Music")); FParse::Value(FCommandLine::Get(), TEXT("WTCMusic="), D); return D; }

/** Any format Windows itself can play (MP3, M4A, WAV, WMA, FLAC), mixed down to one channel, or two for music. */
TSharedPtr<FWTCPcm> AWTCSound::Decode(const FString& File, bool bStereo)
{
	TSharedPtr<FWTCPcm> P = MakeShared<FWTCPcm>(); const HRESULT Co = CoInitializeEx(nullptr, COINIT_MULTITHREADED); if (FAILED(MFStartup(MF_VERSION, MFSTARTUP_LITE))) { if (SUCCEEDED(Co)) CoUninitialize(); return nullptr; }
	{
		TRefCountPtr<IMFSourceReader> R; TRefCountPtr<IMFMediaType> T, O; bool bOk = SUCCEEDED(MFCreateSourceReaderFromURL(*FPaths::ConvertRelativePathToFull(File), nullptr, R.GetInitReference())) && SUCCEEDED(MFCreateMediaType(T.GetInitReference()));
		bOk = bOk && SUCCEEDED(T->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Audio)) && SUCCEEDED(T->SetGUID(MF_MT_SUBTYPE, MFAudioFormat_PCM)) && SUCCEEDED(T->SetUINT32(MF_MT_AUDIO_BITS_PER_SAMPLE, 16)) && SUCCEEDED(R->SetCurrentMediaType((DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, nullptr, T)) && SUCCEEDED(R->GetCurrentMediaType((DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, O.GetInitReference()));
		UINT32 Ch = 0, Hz = 0; if (bOk) { O->GetUINT32(MF_MT_AUDIO_NUM_CHANNELS, &Ch); O->GetUINT32(MF_MT_AUDIO_SAMPLES_PER_SECOND, &Hz); bOk = Ch > 0 && Hz > 0; }
		if (bOk) { P->Rate = Hz; P->Ch = bStereo && Ch > 1 ? 2 : 1; while (P->Frames() < (int32)Hz * 1200) { DWORD Fl = 0; TRefCountPtr<IMFSample> Sm; if (FAILED(R->ReadSample((DWORD)MF_SOURCE_READER_FIRST_AUDIO_STREAM, 0, nullptr, &Fl, nullptr, Sm.GetInitReference())) || (Fl & MF_SOURCE_READERF_ENDOFSTREAM)) break; if (!Sm) continue; TRefCountPtr<IMFMediaBuffer> B; if (FAILED(Sm->ConvertToContiguousBuffer(B.GetInitReference()))) break; BYTE* D = nullptr; DWORD L = 0; if (FAILED(B->Lock(&D, nullptr, &L))) break; const int16* I = (const int16*)D; const int32 N = L / 2 / Ch, K = P->Ch, At = P->D.AddUninitialized(N * K); for (int32 i = 0; i < N; i++) { if (K == 2) { P->D[At + i * 2] = I[i * Ch]; P->D[At + i * 2 + 1] = I[i * Ch + 1]; continue; } int32 V = 0; for (UINT32 c = 0; c < Ch; c++) V += I[i * Ch + c]; P->D[At + i] = (int16)(V / (int32)Ch); } B->Unlock(); } }
	}
	MFShutdown(); if (SUCCEEDED(Co)) CoUninitialize(); return P->D.Num() > 1000 ? P : nullptr;
}
/** All songs about equally loud: the level of their sounding parts, half-second blocks. */
static void Level(FWTCPcm& P) { const int32 B = P.Rate / 2 * P.Ch; double S = 0; int32 n = 0; for (int32 a = 0; a + B <= P.D.Num(); a += B) { double Q = 0; for (int32 i = a; i < a + B; i += 7) Q += FMath::Square(P.D[i] / 32768.); Q /= B / 7; if (Q > 1e-4) { S += Q; n++; } } if (n) P.Gain = FMath::Clamp((float)(.14 / FMath::Sqrt(S / n)), .5f, 3.f); }
/** Runs on the audio thread: adds up everything that sounds, always for exactly as long as asked. */
int32 UWTCMix::OnGeneratePCMAudio(TArray<uint8>& Out, int32 Num)
{
	Out.Reset(); Out.AddZeroed(Num * sizeof(float)); float* O = (float*)Out.GetData(); const int32 N = Num / 2; const float Hz = SampleRate;
	{
		FScopeLock K(&Lock);
		for (auto& Sp : Src)
		{
			auto& S = *Sp; const int16* D = S.P->D.GetData(); const int32 F = S.P->Frames(), C = S.P->Ch; if (F < 4) { S.bEnd = true; continue; } const double Step = S.P->Rate / (double)Hz; const float G = 1 - FMath::Exp(-1.f / (Hz * S.Glide)); S.Cut += (S.ToCut - S.Cut) * FMath::Min(1.f, N / (Hz * .25f)); const bool bLp = S.Cut < 15000; const float A = bLp ? 1 - FMath::Exp(-2 * PI * S.Cut / Hz) : 1;
			auto At = [&](int32 i, int32 c) { if (S.bLoop) { if (i >= F) i -= F; else if (i < 0) i += F; } else if (i < 0 || i >= F) return 0.f; return D[i * C + c] * (1 / 32768.f); };
			for (int32 i = 0; i < N && !S.bEnd; i++)
			{
				const int32 I = (int32)S.Pos; const float t = (float)(S.Pos - I); float V[2]; for (int32 c = 0; c < C; c++) { if (t < 1e-5f) V[c] = At(I, c); else { const float a = At(I - 1, c), b = At(I, c), d = At(I + 1, c), e = At(I + 2, c); V[c] = b + .5f * t * (d - a + t * (2 * a - 5 * b + 4 * d - e + t * (3 * (b - d) + e - a))); } if (bLp) { S.S[c] += A * (V[c] - S.S[c]); V[c] = S.S[c]; } }
				S.L += (S.ToL - S.L) * G; S.R += (S.ToR - S.R) * G; O[i * 2] += V[0] * S.L; O[i * 2 + 1] += V[C - 1] * S.R; S.Pos += Step; if (S.Pos >= F) { if (S.bLoop) S.Pos -= F; else S.bEnd = true; }
			}
		}
		for (int32 i = 0; i < Num; i++) { const float X = O[i], Y = FMath::Abs(X); if (Y > .7f) O[i] = FMath::Sign(X) * (.7f + .29f * FMath::Tanh((Y - .7f) / .29f)); }      // soft ceiling instead of hard clipping
		if (bRec) { Rec.Append(O, Num); FMemory::Memzero(O, Num * sizeof(float)); } Made += N;
	}
	return Num;
}
TSharedPtr<FWTCSrc> AWTCSound::Add(TSharedPtr<FWTCPcm> P, bool bLoop, double At, float Glide) { if (!P || !Mix) return nullptr; auto S = MakeShared<FWTCSrc>(); S->P = P; S->bLoop = bLoop; S->Glide = Glide; S->Pos = bLoop ? FMath::Fmod(FMath::Max(0., At), (double)P->Secs()) * P->Rate : 0; FScopeLock K(&Mix->Lock); Mix->Src.Add(S); return S; }
void AWTCSound::Setup(const TArray<FVector>& Sp, const FVector& F)
{
	if (!GetWorld()->GetAudioDeviceRaw()) { Title = TEXT("Sound is off"); return; } Speak = Sp; Fountain = F; Sources = Sp.Num(); FApp::SetUnfocusedVolumeMultiplier(1);
	Mix = NewObject<UWTCMix>(this); Mix->SetSampleRate(48000); Mix->NumChannels = 2; Mix->Duration = INDEFINITELY_LOOPING_DURATION; Mix->SoundGroup = SOUNDGROUP_Default; Mix->bLooping = false; Mix->VirtualizationMode = EVirtualizationMode::PlayWhenSilent; Mix->Priority = 100; FParse::Value(FCommandLine::Get(), TEXT("WTCRec="), RecT); Mix->bRec = RecT > 0;
	Out = NewObject<UAudioComponent>(this); Out->bAutoActivate = false; Out->bAllowSpatialization = false; Out->bIsUISound = true; Out->bAutoDestroy = false; Out->Priority = 100; Out->bAlwaysPlay = true; Out->SetupAttachment(RootComponent); Out->RegisterComponent(); Out->SetSound(Mix); Out->Play();
	const FString D = FPaths::ProjectContentDir() / TEXT("Data/snd/"); auto Al = Alive;
	Async(EAsyncExecution::ThreadPool, [this, Al, D]
	{
		auto A = Decode(D + TEXT("fountain.wav")), B = Decode(D + TEXT("city.wav")); if (*Al) Done.Enqueue([this, A, B] { Water = Add(A, true, 0, .2f); City = Add(B, true, 0, .4f); });
		TArray<FString> F, V; IFileManager::Get().FindFiles(F, *(D + TEXT("*.wav")), true, false); IFileManager::Get().FindFiles(V, *(D + TEXT("voice/*.wav")), true, false); for (auto& X : V) F.Add(TEXT("voice/") + X); auto M = MakeShared<TMap<FString, TSharedPtr<FWTCPcm>>, ESPMode::ThreadSafe>();
		for (auto& X : F) if (*Al && X != TEXT("plaza_theme.wav") && X != TEXT("fountain.wav") && X != TEXT("city.wav")) if (auto P = Decode(D + X)) M->Add(X.LeftChop(4), P); if (*Al) Done.Enqueue([this, M] { Clips = *M; UE_LOG(LogTemp, Display, TEXT("WTC sound clips ready: %d"), Clips.Num()); });      // all voices are in memory before anybody speaks
	});
	Reload();
}
const TCHAR* AWTCSound::ModeNames[4] = { TEXT("follow the season"), TEXT("summer song"), TEXT("Christmas song"), TEXT("both in turn") };
void AWTCSound::SetTheme(int32 T, int32 M) { if (T == Theme && M == Mode) return; const bool b = (M == Mode && M > 0); Theme = T; Mode = M; if (!b) Reload(); }
/** Songs in Music play in summer, songs in Music/Christmas at Christmas, the first song in Music/Rooftop on top of 2 WTC; each loops without a pause, day and night. */
void AWTCSound::Reload()
{
	if (!Mix) return; const int32 L = ++Load; TArray<FString> F; const FString Dir = MusicFolder(); auto List = [&](const FString& D) { TArray<FString> A; for (const TCHAR* X : { TEXT("mp3"), TEXT("m4a"), TEXT("wav"), TEXT("wma"), TEXT("flac") }) { TArray<FString> G; IFileManager::Get().FindFiles(G, *(D / TEXT("*.") + X), true, false); for (auto& Q : G) A.Add(D / Q); } A.Sort(); return A; };
	const auto Su = List(Dir), Xm = List(Dir / TEXT("Christmas")); const bool bX = Mode == 2 || (Mode == 0 && Theme == 1), bAll = Mode == 3; if (bAll) { F = Su; F.Append(Xm); } else F = bX ? (Xm.Num() ? Xm : Su) : (Su.Num() ? Su : Xm); auto Al = Alive; const FString Own = FPaths::ProjectContentDir() / TEXT("Data/snd/plaza_theme.wav"); const auto Rf = List(Dir / TEXT("Rooftop")); Title = TEXT("Loading music...");
	Async(EAsyncExecution::ThreadPool, [this, Al, F, Rf, Own, L, bAll]
	{
		TSharedPtr<FWTCPcm> P, Q; FString N, M; for (auto& X : F) { auto S = Decode(X, true); if (!S.IsValid()) continue; if (!P) { P = S; N = FPaths::GetBaseFilename(X); if (!bAll) break; } else { const double Rt = S->Rate / (double)P->Rate; const int32 K = (int32)(S->Frames() / Rt) - 1, C = P->Ch, At = P->Frames() + P->Rate * 2; P->D.SetNumZeroed((At + K) * C); for (int32 i = 0; i < K; i++) { const double T = i * Rt; const int32 a = FMath::Min((int32)T, S->Frames() - 2); for (int32 c = 0; c < C; c++) { const int32 k = FMath::Min(c, S->Ch - 1); P->D[(At + i) * C + c] = (int16)FMath::Lerp((double)S->D[a * S->Ch + k], (double)S->D[(a + 1) * S->Ch + k], T - a); } } N += TEXT(" + ") + FPaths::GetBaseFilename(X); } }
		for (auto& X : Rf) if ((Q = Decode(X, true)).IsValid()) { M = FPaths::GetBaseFilename(X); break; }
		const bool bO = P.IsValid(); if (!bO) { P = Decode(Own); N = TEXT("Our own piano piece"); }
		if (P) Level(*P); if (Q) Level(*Q); if (*Al) Done.Enqueue([this, P, Q, N, M, bO, L] { if (L != Load) return; Title = N; RoofTitle = M; bOwnSong = bO; RoofPcm = Q; if (Song) { Song->bLoop = false; Song->bEnd = true; } if (Roof) { Roof->bEnd = true; Roof = nullptr; } Song = Add(P, true, FWTCNet::Get().Clock(), .35f); UE_LOG(LogTemp, Display, TEXT("WTC music '%s' own=%d %.1f s, %d Hz, %d channels; rooftop '%s' %.1f s; gains %.2f %.2f"), *N, bO, P ? P->Secs() : 0.f, P ? P->Rate : 0, P ? P->Ch : 0, *M, Q ? Q->Secs() : 0.f, P ? P->Gain : 0.f, Q ? Q->Gain : 0.f); });
	});
}
/** One short sound at a place, for example a spoken line or the elevator bell. */
void AWTCSound::Once(const TCHAR* Name, const FVector& At, float Near, float Far, float Gain) { auto* P = Clips.Find(Name); if (!P || !Mix) return; FOne O{ Add(*P, false, 0, .03f), At, Near, Far, Gain }; Ones.Add(O); }
void AWTCSound::Tick(float Dt)
{
	Super::Tick(Dt); TFunction<void()> Fn; while (Done.Dequeue(Fn)) Fn(); auto* PC = GetWorld()->GetFirstPlayerController(); if (!Mix || !PC || !PC->PlayerCameraManager) return; const FVector C = PC->PlayerCameraManager->GetCameraLocation(), Rt = FRotationMatrix(PC->PlayerCameraManager->GetCameraRotation()).GetUnitAxis(EAxis::Y);
	// a roof overhead muffles what plays outside: one ray up and four slanted ones
	if ((CoverT -= Dt) < 0) { CoverT = .2f; FCollisionQueryParams Q(NAME_None, false, PC->GetPawn()); int32 n = 0; for (const FVector& V : { FVector(0, 0, 1), FVector(.6, 0, .8), FVector(-.6, 0, .8), FVector(0, .6, .8), FVector(0, -.6, .8) }) { FHitResult H; n += GetWorld()->LineTraceSingleByChannel(H, C, C + V * 6000, ECC_Visibility, Q); } CoverTo = n >= 5 ? 1 : n == 4 ? .6f : 0; } Cover = FMath::FInterpTo(Cover, CoverTo, Dt, 2.f);
	bRoof = FMath::Abs(C.X - 3477) < 3330 && FMath::Abs(C.Y - 5164) < 3330 && C.Z > 39650;      // 2 WTC from the 107th floor up
	float Pw = 0, Mn = 1e9; for (auto& S : Speak) { const float D = FVector::Dist(S, C) / 100; Pw += 1 / (1 + FMath::Square(D / 13)); Mn = FMath::Min(Mn, D); } const float Pl = FMath::Min(1.f, FMath::Sqrt(Pw)) * (1 - FMath::SmoothStep(55.f, 170.f, Mn));
	bool bTalk = false; FScopeLock K(&Mix->Lock);
	auto Put = [&](FWTCSrc& S, const FVector& At, float Near, float Far, float G) { const FVector V = At - C; const float D = V.Size(), E = FMath::Clamp(Near / FMath::Max(D, Near), 0.f, 1.f) * (1 - FMath::SmoothStep(Far * .7f, Far, D)) * G, Pn = .65f * FVector::DotProduct(V, Rt) / FMath::Max(D, Near); S.ToL = E * FMath::Sqrt(1 - Pn); S.ToR = E * FMath::Sqrt(1 + Pn); return E; };
	for (int32 i = Ones.Num() - 1; i >= 0; i--) { auto& O = Ones[i]; const float E = Put(*O.S, O.At, O.Near, O.Far, O.Gain * 1.5f * FMath::Min(1.f, VW * 1.3f)); if (O.S->Pos == 0) { O.S->L = O.S->ToL; O.S->R = O.S->ToR; } O.S->ToCut = FMath::Lerp(9500.f, 3500.f, FMath::Clamp(FVector::Dist(O.At, C) / O.Far, 0.f, 1.f)); if (O.S->Pos == 0) O.S->Cut = O.S->ToCut; bTalk |= E > .15f && O.S->P->Secs() > 1.5f; if (O.S->bEnd) Ones.RemoveAt(i); }
	Duck = FMath::FInterpTo(Duck, bTalk ? .55f : 1.f, Dt, bTalk ? 5.f : 1.5f);      // the music steps back while somebody near you speaks
	if (Song) { Song->ToL = Song->ToR = bRoof ? 0 : Song->P->Gain * VM * .62f * Pl * Duck * FMath::Lerp(1.f, .32f, Cover); Song->ToCut = FMath::Lerp(16000.f, 1100.f, FMath::Sqrt(Cover)); }
	if (bRoof && !Roof && RoofPcm) { auto S = MakeShared<FWTCSrc>(); S->P = RoofPcm; S->bLoop = true; S->Glide = .8f; Mix->Src.Add(S); Roof = S; UE_LOG(LogTemp, Display, TEXT("WTC rooftop music on")); }      // starts from the beginning on every visit
	if (Roof) { Roof->ToL = Roof->ToR = bRoof ? Roof->P->Gain * VM * .62f * Duck : 0; if (!bRoof && Roof->L < .002f) { Roof->bEnd = true; Roof = nullptr; UE_LOG(LogTemp, Display, TEXT("WTC rooftop music off")); } }
	if (Water) { Put(*Water, Fountain, 900, 11000, VW * .9f * FMath::Lerp(1.f, .25f, Cover)); Water->ToCut = FMath::Lerp(16000.f, 1200.f, Cover); } if (City) { City->ToL = City->ToR = VW * .16f * FMath::Lerp(1.f, .3f, Cover) * (1 - .6f * FMath::SmoothStep(5000.f, 35000.f, (float)C.Z)); City->ToCut = FMath::Lerp(16000.f, 900.f, Cover); }
	Mix->Src.RemoveAll([](const TSharedPtr<FWTCSrc>& S) { return S->bEnd; });
	if (RecT > 0 && (RecT -= Dt) <= 0) SaveRec();
}
/** -WTCRec=<seconds>: test recording of exactly what would be heard, silent on the speakers. */
void AWTCSound::SaveRec() { if (!Mix || !Mix->Rec.Num()) return; TArray<uint8> W; const int32 B = Mix->Rec.Num() * 2; auto U = [&W](uint32 v, int32 n) { for (int32 i = 0; i < n; i++) W.Add((v >> (8 * i)) & 255); }; W.Append((const uint8*)"RIFF", 4); U(36 + B, 4); W.Append((const uint8*)"WAVEfmt ", 8); U(16, 4); U(1, 2); U(2, 2); U(48000, 4); U(192000, 4); U(4, 2); U(16, 2); W.Append((const uint8*)"data", 4); U(B, 4); for (float X : Mix->Rec) U((uint16)(int16)FMath::Clamp(X * 32767, -32767.f, 32767.f), 2); FFileHelper::SaveArrayToFile(W, *(FPaths::ProjectSavedDir() / TEXT("rec.wav"))); Mix->Rec.Empty(); UE_LOG(LogTemp, Display, TEXT("WTC recorded")); }
void AWTCSound::EndPlay(const EEndPlayReason::Type R) { *Alive = false; SaveRec(); if (Out) Out->Stop(); Super::EndPlay(R); }
