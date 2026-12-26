#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "RoadsideVehiclePrompt.generated.h"

class UCanvasPanelSlot;
class UTextBlock;
class APlayerController;

/** Small, non-interactive vehicle hint or set of readings displayed on the local player's screen. */
UCLASS()
class ROADSIDE_API URoadsideVehiclePrompt : public UUserWidget
{
	GENERATED_BODY()

public:
	static URoadsideVehiclePrompt* CreateFor(APlayerController* PlayerController);
	virtual bool Initialize() override;
	void SetPrompt(const FText& Text);
	/** Moves the text from its usual place, low in the middle. Both run from 0 to 1 across the screen and the text box. */
	void SetPlacement(const FVector2D& ScreenPosition, const FVector2D& Alignment);

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> PromptText;
	UPROPERTY(Transient)
	TObjectPtr<UCanvasPanelSlot> PromptSlot;
};
