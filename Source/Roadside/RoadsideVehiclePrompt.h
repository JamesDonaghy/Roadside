#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "RoadsideVehiclePrompt.generated.h"

class UTextBlock;
class APlayerController;

/** Small, non-interactive vehicle hint displayed on the local player's screen. */
UCLASS()
class ROADSIDE_API URoadsideVehiclePrompt : public UUserWidget
{
	GENERATED_BODY()

public:
	static URoadsideVehiclePrompt* CreateFor(APlayerController* PlayerController);
	virtual bool Initialize() override;
	void SetPrompt(const FText& Text);

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> PromptText;
};
