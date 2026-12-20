#pragma once

#include "CoreMinimal.h"
#include "ChaosVehicleWheel.h"
#include "RoadsideVehicleWheels.generated.h"

/** Front axle wheels steer and receive engine torque. */
UCLASS(Blueprintable)
class ROADSIDE_API URoadsideFrontWheel : public UChaosVehicleWheel
{
	GENERATED_BODY()

public:
	URoadsideFrontWheel();
};

/** Rear axle wheels provide braking without steering or engine torque. */
UCLASS(Blueprintable)
class ROADSIDE_API URoadsideRearWheel : public UChaosVehicleWheel
{
	GENERATED_BODY()

public:
	URoadsideRearWheel();
};
