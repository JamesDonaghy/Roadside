#include "RoadsideHatchback.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "RoadsideVehicleWheels.h"

ARoadsideHatchback::ARoadsideHatchback()
{
	UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	Movement->Mass = 1100.0f;
	Movement->DifferentialSetup.DifferentialType = EVehicleDifferential::FrontWheelDrive;

	// These names must match the wheel bones on the assigned skeletal mesh.
	Movement->WheelSetups.SetNum(4);
	const FName WheelBones[] = { TEXT("wheel_fl"), TEXT("wheel_fr"), TEXT("wheel_rl"), TEXT("wheel_rr") };
	for (int32 Index = 0; Index < 4; ++Index)
	{
		Movement->WheelSetups[Index].WheelClass = Index < 2
			? TSubclassOf<UChaosVehicleWheel>(URoadsideFrontWheel::StaticClass())
			: TSubclassOf<UChaosVehicleWheel>(URoadsideRearWheel::StaticClass());
		Movement->WheelSetups[Index].BoneName = WheelBones[Index];
	}
}
