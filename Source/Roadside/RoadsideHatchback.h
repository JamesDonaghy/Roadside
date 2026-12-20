#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "RoadsideHatchback.generated.h"

/** Base for the fictional front-engine, front-wheel-drive hatchback. */
UCLASS(Blueprintable)
class ROADSIDE_API ARoadsideHatchback : public AWheeledVehiclePawn
{
	GENERATED_BODY()

public:
	ARoadsideHatchback();
};
