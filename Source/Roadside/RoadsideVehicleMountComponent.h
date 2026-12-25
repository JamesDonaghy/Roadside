#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "RoadsideVehicleMountComponent.generated.h"

/** Identifies a removable vehicle part and its mount. */
UENUM(BlueprintType)
enum class ERoadsideVehicleMountType : uint8
{
	None,
	FrontLeftDoor,
	FrontRightDoor,
	RearLeftDoor,
	RearRightDoor,
	Bonnet,
	RearHatch,
	FrontLeftWheel,
	FrontRightWheel,
	RearLeftWheel,
	RearRightWheel,
	Battery,
	AirFilter,
	Radiator,
	FuelTank,
	Engine
};

/** A chassis-relative attachment transform for a vehicle part. */
UCLASS(ClassGroup=(Roadside), meta=(BlueprintSpawnableComponent))
class ROADSIDE_API URoadsideVehicleMountComponent : public USceneComponent
{
	GENERATED_BODY()

public:
	ERoadsideVehicleMountType GetMountType() const { return MountType; }
	void SetMountType(ERoadsideVehicleMountType InType) { MountType = InType; }

protected:
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle Mount")
	ERoadsideVehicleMountType MountType = ERoadsideVehicleMountType::None;
};
