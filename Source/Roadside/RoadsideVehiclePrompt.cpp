#include "RoadsideVehiclePrompt.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/TextBlock.h"
#include "GameFramework/PlayerController.h"
#include "Styling/CoreStyle.h"

URoadsideVehiclePrompt* URoadsideVehiclePrompt::CreateFor(APlayerController* PlayerController)
{
	if (!PlayerController || !PlayerController->IsLocalController() || !PlayerController->GetLocalPlayer())
	{
		return nullptr;
	}
	URoadsideVehiclePrompt* Prompt = CreateWidget<URoadsideVehiclePrompt>(PlayerController);
	if (Prompt)
	{
		Prompt->AddToPlayerScreen();
	}
	return Prompt;
}

bool URoadsideVehiclePrompt::Initialize()
{
	if (!Super::Initialize() || !WidgetTree)
	{
		return false;
	}

	UCanvasPanel* Canvas = WidgetTree->ConstructWidget<UCanvasPanel>();
	WidgetTree->RootWidget = Canvas;
	UBorder* Background = WidgetTree->ConstructWidget<UBorder>();
	Background->SetBrushColor(FLinearColor(0.025f, 0.025f, 0.025f, 0.8f));
	Background->SetPadding(FMargin(14.0f, 7.0f));
	PromptText = WidgetTree->ConstructWidget<UTextBlock>();
	PromptText->SetFont(FCoreStyle::GetDefaultFontStyle(TEXT("Regular"), 16));
	PromptText->SetColorAndOpacity(FSlateColor(FLinearColor::White));
	Background->SetContent(PromptText);
	PromptSlot = Canvas->AddChildToCanvas(Background);
	SetPlacement(FVector2D(0.5f, 0.82f), FVector2D(0.5f, 0.5f));
	PromptSlot->SetAutoSize(true);
	SetVisibility(ESlateVisibility::Collapsed);
	return true;
}

void URoadsideVehiclePrompt::SetPlacement(const FVector2D& ScreenPosition, const FVector2D& Alignment)
{
	if (PromptSlot)
	{
		PromptSlot->SetAnchors(FAnchors(ScreenPosition.X, ScreenPosition.Y));
		PromptSlot->SetAlignment(Alignment);
	}
}

void URoadsideVehiclePrompt::SetPrompt(const FText& Text)
{
	if (PromptText)
	{
		PromptText->SetText(Text);
	}
	SetVisibility(Text.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
}
