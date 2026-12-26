#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RoadsideVehicleMountComponent.h"
#include "RoadsideVehiclePart.generated.h"

class ARoadsideCharacter;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * A loose part that belongs to no vehicle and fits any hatchback. Removing an interchangeable
 * part from a vehicle creates one, and fitting it hands its mesh and condition to the vehicle.
 */
UCLASS(Blueprintable)
class ROADSIDE_API ARoadsideVehiclePart : public AActor
{
	GENERATED_BODY()

public:
	ARoadsideVehiclePart();

	/** Sets what this part is. Call before it finishes spawning. */
	void InitializePart(ERoadsideVehicleMountType InType, UStaticMesh* InMesh, float InCondition);

	/** Sets a fuel tank's contents and how it leaks. Call before it finishes spawning. */
	void InitializeFuel(float InLitres, float InLeakCondition, float InMaximumLeakPerMinute);

	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	ERoadsideVehicleMountType GetPartType() const { return PartType; }

	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	float GetCondition() const { return Condition; }

	/** Litres in this part. Only fuel tanks and cans use it. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	float GetFuelLitres() const { return FuelLitres; }

	/** Litres lost per minute by a tank in this state, whether or not it is fitted to a vehicle. */
	static float CalculateFuelLeak(float Litres, float TankCondition, float LeakCondition, float MaximumLeakPerMinute);

	/** Name for use in prompts, such as "battery (80%)". */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	virtual FText GetPartDisplayName() const;

	UStaticMeshComponent* GetPartMesh() const { return PartMesh; }

	/** Whether this part is lying loose rather than being carried. */
	bool CanPickUp() const;
	bool PickUp(ARoadsideCharacter* Carrier);
	/** Drops the part in clear space around its carrier. Without space it fails, unless forced. */
	bool PutDown(bool bForce);
	/** Whether the view line reaches this part. Vehicles do not block it, so a part under a car stays reachable. */
	bool IsInSight(const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const;

	/** Shared by these parts and by loose parts that still belong to a vehicle. */
	static void DropMesh(UStaticMeshComponent* Mesh, float MassKg, const FVector& Velocity);
	static void CarryMesh(UStaticMeshComponent* Mesh, ARoadsideCharacter* Carrier);
	static bool PutDownMesh(UStaticMeshComponent* Mesh, float MassKg, bool bForce);
	static bool IsMeshLoose(const UStaticMeshComponent* Mesh);
	static ARoadsideCharacter* GetMeshCarrier(const UStaticMeshComponent* Mesh);

protected:
	virtual void BeginPlay() override;
	virtual float GetMassKg() const;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle Part")
	TObjectPtr<UStaticMeshComponent> PartMesh;

	/** Which place on a vehicle this fits. Only parts under the bonnet and the fuel tank are interchangeable so far. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Vehicle Part")
	ERoadsideVehicleMountType PartType = ERoadsideVehicleMountType::Battery;

	/** Condition from 0 (worn out) to 100 (new). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle Part", meta=(ClampMin="0", ClampMax="100", Units="Percent", EditCondition="PartType != ERoadsideVehicleMountType::None", EditConditionHides))
	float Condition = 80.0f;

	/** Fuel in the tank or can, in litres. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle Part", meta=(ClampMin="0", ClampMax="40", EditCondition="PartType == ERoadsideVehicleMountType::FuelTank || PartType == ERoadsideVehicleMountType::None", EditConditionHides))
	float FuelLitres = 30.0f;

	/** The tank leaks below this condition. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle Part", meta=(ClampMin="0", ClampMax="100", Units="Percent", EditCondition="PartType == ERoadsideVehicleMountType::FuelTank", EditConditionHides))
	float FuelLeakCondition = 50.0f;

	/** Litres lost per minute from a tank at 0% condition. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle Part", meta=(ClampMin="0", EditCondition="PartType == ERoadsideVehicleMountType::FuelTank", EditConditionHides))
	float MaximumFuelLeakPerMinute = 5.0f;

private:
	/** Where a carried part sits relative to its carrier: low enough to see over, longest side across. */
	static FTransform GetCarryTransform(const UStaticMeshComponent* Mesh);
};
