#include "RoadsideFuelCan.h"
#include "RoadsideHatchback.h"

ARoadsideFuelCan::ARoadsideFuelCan()
{
	PartType = ERoadsideVehicleMountType::None;
	FuelLitres = 10.0f;
}

FText ARoadsideFuelCan::GetPartDisplayName() const
{
	// Round up so that only an empty can says so.
	return FuelLitres > 0.0f
		? FText::Format(NSLOCTEXT("RoadsideVehicle", "FuelCanWithFuel", "fuel can ({0} L)"), FText::AsNumber(FMath::CeilToInt(FuelLitres)))
		: NSLOCTEXT("RoadsideVehicle", "FuelCanEmpty", "fuel can (empty)");
}

float ARoadsideFuelCan::GetMassKg() const
{
	constexpr float EmptyMassKg = 2.0f;
	constexpr float FuelKgPerLitre = 0.75f;
	return EmptyMassKg + FuelLitres * FuelKgPerLitre;
}

bool ARoadsideFuelCan::Pour(ARoadsideHatchback* Vehicle, float DeltaSeconds)
{
	if (!HasAuthority() || !Vehicle || FuelLitres <= 0.0f)
	{
		return false;
	}
	const float Poured = Vehicle->AddFuel(FMath::Min(PourLitresPerSecond * DeltaSeconds, FuelLitres));
	FuelLitres -= Poured;
	return Poured > 0.0f;
}
