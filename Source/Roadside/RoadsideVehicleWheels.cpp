#include "RoadsideVehicleWheels.h"

URoadsideFrontWheel::URoadsideFrontWheel()
{
	AxleType = EAxleType::Front;
	WheelRadius = 29.0f;
	WheelWidth = 17.0f;
	MaxSteerAngle = 32.0f;
	SpringRate = 180.0f;
	SpringPreload = 20.0f;
	SuspensionDampingRatio = 0.75f;
	bAffectedBySteering = true;
	bAffectedByEngine = true;
	bAffectedByBrake = true;
	bAffectedByHandbrake = false;
}

URoadsideRearWheel::URoadsideRearWheel()
{
	AxleType = EAxleType::Rear;
	WheelRadius = 29.0f;
	WheelWidth = 17.0f;
	MaxSteerAngle = 0.0f;
	SpringRate = 160.0f;
	SpringPreload = 15.0f;
	SuspensionDampingRatio = 0.75f;
	bAffectedBySteering = false;
	bAffectedByEngine = false;
	bAffectedByBrake = true;
	bAffectedByHandbrake = true;
}
