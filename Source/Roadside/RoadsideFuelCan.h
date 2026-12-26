#pragma once

#include "CoreMinimal.h"
#include "RoadsideVehiclePart.h"
#include "RoadsideFuelCan.generated.h"

class ARoadsideHatchback;

/** A can the player carries like a loose part. It fits nowhere, but pours its fuel into a hatchback's tank. */
UCLASS(Blueprintable)
class ROADSIDE_API ARoadsideFuelCan : public ARoadsideVehiclePart
{
	GENERATED_BODY()

public:
	ARoadsideFuelCan();

	virtual FText GetPartDisplayName() const override;

	/** Pours for this long. Returns false if nothing could be poured. */
	bool Pour(ARoadsideHatchback* Vehicle, float DeltaSeconds);

protected:
	virtual float GetMassKg() const override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Fuel Can", meta=(ClampMin="0.1"))
	float PourLitresPerSecond = 1.0f;
};
