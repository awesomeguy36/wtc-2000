#include "WTCMenu.h"
#include "WTCWalker.h"
#include "WTCNet.h"
#include "WTCSound.h"
#include "WTCPeople.h"
#include "WTCSky.h"
#include "ImageUtils.h"
#include "Engine/Texture2D.h"
#include "Misc/Paths.h"
#include "HAL/PlatformApplicationMisc.h"
#include "HAL/FileManager.h"
#include "Framework/Application/SlateApplication.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "Brushes/SlateColorBrush.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SCheckBox.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Text/STextBlock.h"
#define T_(x) FText::FromString(x)
static FLinearColor Hex(uint32 C, float A = 1) { return FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)).CopyWithNewOpacity(A); }
static FSlateFontInfo Fnt(int32 S, const TCHAR* W = TEXT("Regular")) { return FCoreStyle::GetDefaultFontStyle(W, FMath::RoundToInt(S * 1.2f)); }
struct FLook { FSlateColorBrush Shade{ Hex(0x0E1216, .5f) }, Panel{ Hex(0x161B20, .94f) }, Line{ Hex(0x3A4248) }, Steel{ Hex(0xC9CFD2) }, SteelHi{ FLinearColor::White }, Dark{ Hex(0x22292F) }, DarkHi{ Hex(0x343D45) }, Rose{ Hex(0xB8674F) }, None{ FLinearColor::Transparent }; FButtonStyle Main, Plain, Face; FLook() { auto P = FMargin(18, 9); Main.SetNormal(Steel).SetHovered(SteelHi).SetPressed(Steel).SetNormalPadding(P).SetPressedPadding(P); Plain.SetNormal(Dark).SetHovered(DarkHi).SetPressed(Dark).SetNormalPadding(P).SetPressedPadding(P); Face.SetNormal(None).SetHovered(DarkHi).SetPressed(None).SetNormalPadding(FMargin(3)).SetPressedPadding(FMargin(3)); } };
static FLook& L() { static FLook* K = new FLook(); return *K; }

TSharedRef<SWidget> SWTCMenu::Btn(TAttribute<FText> T, TFunction<void()> F, bool bMain) { return SNew(SButton).ButtonStyle(bMain ? &L().Main : &L().Plain).HAlign(HAlign_Center).VAlign(VAlign_Center).OnClicked_Lambda([F] { F(); return FReply::Handled(); })[SNew(STextBlock).Text(T).Font(Fnt(13, TEXT("Bold"))).ColorAndOpacity(bMain ? Hex(0x14191D) : Hex(0xECEAE4))]; }
TSharedRef<SWidget> SWTCMenu::Head(const FString& T) { return SNew(STextBlock).Text(T_(T)).Font(Fnt(15, TEXT("Bold"))).ColorAndOpacity(Hex(0xECEAE4)); }
TSharedRef<SWidget> SWTCMenu::Slider(const FString& N, float* V, float Lo, float Hi)
{
	return SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(.45f).VAlign(VAlign_Center)[SNew(STextBlock).Text(T_(N)).Font(Fnt(12)).ColorAndOpacity(Hex(0xAEB4B8))] + SHorizontalBox::Slot().FillWidth(.55f).VAlign(VAlign_Center)[SNew(SSlider).SliderBarColor(Hex(0x59636B)).SliderHandleColor(Hex(0xB8674F)).Value_Lambda([V, Lo, Hi] { return (*V - Lo) / (Hi - Lo); }).OnValueChanged_Lambda([this, V, Lo, Hi](float X) { *V = Lo + X * (Hi - Lo); if (W.IsValid()) W->ApplySettings(); })];
}
void SWTCMenu::Construct(const FArguments&, AWTCWalker* InW)
{
	W = InW; auto& N = FWTCNet::Get(); const FSlateColor Dim = Hex(0xAEB4B8); auto Line = [&](TSharedPtr<SEditableTextBox>& B, const FString& Hint) { return SAssignNew(B, SEditableTextBox).Font(Fnt(14)).HintText(T_(Hint)).Padding(FMargin(10, 8)); };
	auto Rooms = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[Head(TEXT("Play together"))]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8)[SNew(SBox).Visibility_Lambda([] { return FWTCNet::Get().Room.IsEmpty() ? EVisibility::Collapsed : EVisibility::Visible; })[SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Fnt(30, TEXT("Light"))).ColorAndOpacity(Hex(0xECEAE4)).Text_Lambda([] { return T_(FWTCNet::Get().Room); })]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 10)[SNew(STextBlock).Font(Fnt(12)).ColorAndOpacity(Dim).AutoWrapText(true).Text_Lambda([] { auto& M = FWTCNet::Get(); FString S = FString::Printf(TEXT("%d of 8 players: %s (you)"), M.Players.Num() + 1, *(M.Name.IsEmpty() ? FString(TEXT("You")) : M.Name)); for (auto& P : M.Players) S += TEXT(", ") + P.Value.Name; return T_(S); })]
			+ SVerticalBox::Slot().AutoHeight()[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[Btn(T_("Copy room code"), [] { FPlatformApplicationMisc::ClipboardCopy(*FWTCNet::Get().Room); })] + SHorizontalBox::Slot().FillWidth(1).Padding(8, 0, 0, 0)[Btn(T_("Leave room"), [] { FWTCNet::Get().Leave(); })]]]]
		+ SVerticalBox::Slot().AutoHeight()[SNew(SBox).Visibility_Lambda([] { return FWTCNet::Get().Room.IsEmpty() ? EVisibility::Visible : EVisibility::Collapsed; })[SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()[Line(NameBox, TEXT("Your name"))]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 8)[Btn(T_("Create a room"), [this] { FWTCNet::Get().Name = NameBox->GetText().ToString(); W->SaveSettings(); FWTCNet::Get().Create(); })]
			+ SVerticalBox::Slot().AutoHeight()[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[Line(Code, TEXT("4-letter code"))] + SHorizontalBox::Slot().FillWidth(1).Padding(8, 0, 0, 0)[Btn(T_("Join room"), [this] { auto& M = FWTCNet::Get(); M.Name = NameBox->GetText().ToString(); W->SaveSettings(); if (Code->GetText().ToString().TrimStartAndEnd().Len() == 4) M.Join(Code->GetText().ToString()); else M.Status = TEXT("Type the 4-letter room code."); })]]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 10, 0, 0)[SNew(STextBlock).Font(Fnt(11)).ColorAndOpacity(Dim).Text(T_("Room server. Leave as it is to host on this computer."))]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)[SNew(SEditableTextBox).Font(Fnt(12)).Padding(FMargin(10, 6)).Text(T_(N.Address)).OnTextChanged_Lambda([](const FText& X) { FWTCNet::Get().Address = X.ToString(); })]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)[SNew(SCheckBox).IsChecked(N.bLan ? ECheckBoxState::Checked : ECheckBoxState::Unchecked).OnCheckStateChanged_Lambda([](ECheckBoxState X) { FWTCNet::Get().bLan = X == ECheckBoxState::Checked; })[SNew(STextBlock).Font(Fnt(12)).ColorAndOpacity(Dim).Text(T_("Let people on my home network join"))]]]]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6)[SNew(STextBlock).Font(Fnt(12)).ColorAndOpacity(Hex(0xFFB39E)).AutoWrapText(true).Text_Lambda([] { return T_(FWTCNet::Get().Status); })];
	auto Grid = SNew(SWrapBox).UseAllottedSize(true);
	for (int32 i = 0; i < 8; i++) { auto B = MakeShared<FSlateBrush>(); if (auto* X = FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir() / TEXT("Data/img") / AWTCPeople::Avatars[i] + TEXT(".png"))) { X->AddToRoot(); B->SetResourceObject(X); B->ImageSize = FVector2D(98, 98); } Faces.Add(B); Grid->AddSlot().Padding(0, 0, 6, 6)[SNew(SBorder).Padding(2).BorderImage_Lambda([i] { return FWTCNet::Get().Avatar == AWTCPeople::Avatars[i] ? (const FSlateBrush*)&L().Rose : (const FSlateBrush*)&L().Line; })[SNew(SButton).ButtonStyle(&L().Face).ToolTipText(T_(AWTCPeople::AvatarNames[i])).OnClicked_Lambda([this, i] { if (W.IsValid()) W->SetAvatar(AWTCPeople::Avatars[i]); return FReply::Handled(); })[SNew(SImage).Image((const FSlateBrush*)&B.Get())]]]; }
	static const TCHAR* Q[4] = { TEXT("Performance"), TEXT("Balanced"), TEXT("High"), TEXT("Ultra (strong graphics card)") };
	auto Hour = [this](const TCHAR* T, float H) { return Btn(T_(T), [this, H] { W->SetTime(H); }); };
	auto Right = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()[SNew(STextBlock).Font(Fnt(15, TEXT("Bold"))).ColorAndOpacity(Hex(0xECEAE4)).Text_Lambda([this] { return T_(TEXT("Time of day: ") + AWTCSky::Label(W.IsValid() ? W->Tod : 11)); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 6)[SNew(SSlider).SliderBarColor(Hex(0x59636B)).SliderHandleColor(Hex(0xB8674F)).Value_Lambda([this] { return W.IsValid() ? W->Tod / 24 : .5f; }).OnValueChanged_Lambda([this](float X) { W->SetTime(FMath::Min(23.99f, X * 24)); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 16)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[Hour(TEXT("Sunrise"), 6.5f)] + SHorizontalBox::Slot().FillWidth(1).Padding(6, 0, 0, 0)[Hour(TEXT("Day"), 11)] + SHorizontalBox::Slot().FillWidth(1).Padding(6, 0, 0, 0)[Hour(TEXT("Sunset"), 17.6f)] + SHorizontalBox::Slot().FillWidth(1).Padding(6, 0, 0, 0)[Hour(TEXT("Night"), 20.5f)]]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 14)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[Btn(TAttribute<FText>::CreateLambda([this] { return T_(FString(TEXT("Theme: ")) + AWTCWalker::ThemeName(W.IsValid() ? W->Theme : 0)); }), [this] { W->NextTheme(); })]]
		+ SVerticalBox::Slot().AutoHeight()[Head(TEXT("Music"))]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 0)[Btn(TAttribute<FText>::CreateLambda([this] { return T_(FString(TEXT("Music: ")) + AWTCSound::ModeNames[W.IsValid() ? W->MusicMode : 0]); }), [this] { W->MusicMode = (W->MusicMode + 1) % 4; W->Reseason(); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6)[SNew(STextBlock).Font(Fnt(12)).ColorAndOpacity(Dim).AutoWrapText(true).Text_Lambda([this] { auto* S = W.IsValid() ? W->Sound.Get() : nullptr; if (!S) return FText(); if (S->OnRoof() && !S->RoofTitle.IsEmpty()) return T_(TEXT("Now playing: ") + S->RoofTitle); return T_(S->bOwnSong ? TEXT("Now playing: ") + S->Title : S->Title + TEXT(". Put your songs in the music folder (Christmas songs in its Christmas folder, the rooftop song in Rooftop), then press Reload.")); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 8)[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1.5f)[Btn(T_("Open music folder"), [] { const FString D = AWTCSound::MusicFolder(); IFileManager::Get().MakeDirectory(*D, true); FPlatformProcess::ExploreFolder(*D); })] + SHorizontalBox::Slot().FillWidth(1).Padding(8, 0, 0, 0)[Btn(T_("Reload"), [this] { if (W->Sound) W->Sound->Reload(); })]]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)[Slider(TEXT("Music"), &InW->VolMusic, 0, 1)] + SVerticalBox::Slot().AutoHeight().Padding(0, 4)[Slider(TEXT("Voices, fountain, city"), &InW->VolWorld, 0, 1)]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 6)[Head(TEXT("Settings"))]
		+ SVerticalBox::Slot().AutoHeight()[Btn(TAttribute<FText>::CreateLambda([this] { return T_(FString(TEXT("Graphics: ")) + Q[W.IsValid() ? W->Quality : 2]); }), [this] { W->NextQuality(); W->SaveSettings(); })]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8)[Slider(TEXT("Mouse speed"), &InW->Sens, .2f, 3)]
		+ SVerticalBox::Slot().AutoHeight()[SNew(SCheckBox).IsChecked(InW->bCrowd ? ECheckBoxState::Checked : ECheckBoxState::Unchecked).OnCheckStateChanged_Lambda([this](ECheckBoxState X) { W->bCrowd = X == ECheckBoxState::Checked; W->ApplySettings(); })[SNew(STextBlock).Font(Fnt(12)).ColorAndOpacity(Dim).Text(T_("Show people"))]]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 14, 0, 0)[SNew(STextBlock).Font(Fnt(11)).ColorAndOpacity(Dim).AutoWrapText(true).Text(T_("WASD walk, Shift faster, Space jump, V noclip, C see yourself, B theme, N time of day, G graphics, T chat, R start point, Esc pause. Elevators: walk in and click a floor button"))];
	ChildSlot[SNew(SOverlay)
		+ SOverlay::Slot()[SNew(SBorder).BorderImage(&L().Shade).Visibility_Lambda([this] { return IsMenu() ? EVisibility::Visible : EVisibility::Collapsed; }).HAlign(HAlign_Center).VAlign(VAlign_Center)
			[SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)[SNew(SBox).WidthOverride(1180)[SNew(SBorder).BorderImage(&L().Panel).Padding(FMargin(34, 28))[SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 22)[SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[SNew(STextBlock).Font(Fnt(26, TEXT("Light"))).ColorAndOpacity(Hex(0xECEAE4)).Text_Lambda([this] { return T_(Mode == 1 ? "World Trade Center, about 2000" : "Paused"); })]
					+ SHorizontalBox::Slot().AutoWidth()[SAssignNew(First, SButton).ButtonStyle(&L().Main).VAlign(VAlign_Center).OnClicked_Lambda([this] { FWTCNet::Get().Name = NameBox->GetText().ToString(); W->Resume(); return FReply::Handled(); })[SNew(STextBlock).Font(Fnt(13, TEXT("Bold"))).ColorAndOpacity(Hex(0x14191D)).Text_Lambda([this] { return T_(Mode == 1 ? "Start walking" : "Resume"); })]]
					+ SHorizontalBox::Slot().AutoWidth().Padding(8, 0, 0, 0)[SNew(SBox).Visibility_Lambda([this] { return Mode == 2 ? EVisibility::Visible : EVisibility::Collapsed; })[Btn(T_("Back to start point"), [this] { W->Home(); W->Resume(); })]]
					+ SHorizontalBox::Slot().AutoWidth().Padding(8, 0, 0, 0)[Btn(T_("Quit"), [this] { W->Quit(); })]]
				+ SVerticalBox::Slot().AutoHeight()[SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 22, 0)[SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[Rooms] + SVerticalBox::Slot().AutoHeight().Padding(0, 10, 0, 8)[Head(TEXT("Your character"))] + SVerticalBox::Slot().AutoHeight()[Grid]] + SHorizontalBox::Slot().FillWidth(1).Padding(22, 0, 0, 0)[Right]]]]]]]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(32, 0, 0, 60)[SNew(SBox).WidthOverride(460).Visibility_Lambda([this] { return Mode == 3 ? EVisibility::Visible : EVisibility::Collapsed; })[SAssignNew(Chat, SEditableTextBox).Font(Fnt(14)).Padding(FMargin(10, 8)).HintText(T_("Message to the room")).OnTextCommitted_Lambda([this](const FText& X, ETextCommit::Type C) { if (Mode != 3) return; if (C == ETextCommit::OnEnter && !X.IsEmpty()) FWTCNet::Get().Say(X.ToString()); if (C != ETextCommit::Default) W->Resume(); })]]];
	NameBox->SetText(T_(N.Name)); SetVisibility(EVisibility::Collapsed);
}
void SWTCMenu::Open(bool bStart) { Mode = bStart ? 1 : 2; SetVisibility(EVisibility::Visible); FSlateApplication::Get().SetKeyboardFocus(First); }
void SWTCMenu::OpenChat() { Mode = 3; Chat->SetText(FText()); SetVisibility(EVisibility::SelfHitTestInvisible); FSlateApplication::Get().SetKeyboardFocus(Chat); }
void SWTCMenu::Hide() { Mode = 0; SetVisibility(EVisibility::Collapsed); }
FReply SWTCMenu::OnKeyDown(const FGeometry& G, const FKeyEvent& E) { if (E.GetKey() == EKeys::Escape && Mode != 1) { W->Resume(); return FReply::Handled(); } return FReply::Unhandled(); }
