#pragma once
#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
class AWTCWalker;
/** Start and pause menu, plus the one-line chat box. */
class SWTCMenu : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SWTCMenu) {} SLATE_END_ARGS()
	void Construct(const FArguments& A, AWTCWalker* W); void Open(bool bStart); void OpenChat(); void Hide(); bool IsOpen() const { return Mode > 0; } bool IsMenu() const { return Mode == 1 || Mode == 2; }
	virtual bool SupportsKeyboardFocus() const override { return true; } virtual FReply OnKeyDown(const FGeometry& G, const FKeyEvent& E) override;
private:
	int32 Mode = 0; TWeakObjectPtr<AWTCWalker> W; TSharedPtr<class SEditableTextBox> Code, Chat, NameBox; TSharedPtr<class SButton> First; TArray<TSharedPtr<struct FSlateBrush>> Faces;
	TSharedRef<SWidget> Btn(TAttribute<FText> T, TFunction<void()> F, bool bMain = false); TSharedRef<SWidget> Slider(const FString& L, float* V, float Lo, float Hi); TSharedRef<SWidget> Head(const FString& T);
};
