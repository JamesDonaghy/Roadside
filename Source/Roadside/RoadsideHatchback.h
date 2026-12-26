#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "Engine/TimerHandle.h"
#include "RoadsideVehicleMountComponent.h"
#include "RoadsideHatchback.generated.h"

class UCameraComponent;
class UChaosVehicleWheel;
class ARoadsideCharacter;
class ARoadsideVehiclePart;
class UInputAction;
class UInputMappingContext;
class UMaterialInstanceDynamic;
class UEnhancedInputLocalPlayerSubsystem;
class USpotLightComponent;
class USpringArmComponent;
class UStaticMeshComponent;
class URoadsideVehiclePrompt;
struct FInputActionValue;

/** Base for the fictional front-engine, front-wheel-drive hatchback. */
UCLASS(Blueprintable)
class ROADSIDE_API ARoadsideHatchback : public AWheeledVehiclePawn
{
	GENERATED_BODY()

public:
	ARoadsideHatchback();
	virtual void Tick(float DeltaSeconds) override;
	void EnterVehicle(ARoadsideCharacter* Character);
	bool IsAvailableForEntry() const { return !GetController() && !Driver.IsValid(); }

	/** Whether this part is fitted and the vehicle is parked and unoccupied. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	bool CanRemovePart(ERoadsideVehicleMountType PartType) const;

	/** Whether this part is loose or carried near its place on the parked, unoccupied vehicle. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	bool CanReattachPart(ERoadsideVehicleMountType PartType) const;

	/** Whether this separate loose part can go in its empty place on the parked, unoccupied vehicle. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	bool CanFitPart(const ARoadsideVehiclePart* LoosePart) const;

	/** Takes over a separate loose part's mesh and condition, and destroys the loose actor. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Parts")
	bool FitPart(ARoadsideVehiclePart* LoosePart);

	/** Takes a fitted part off with physics on. Interchangeable parts become an ARoadsideVehiclePart. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Parts")
	bool RemovePart(ERoadsideVehicleMountType PartType);

	/** Snaps a nearby loose or carried part back into its place on the vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Parts")
	bool ReattachPart(ERoadsideVehicleMountType PartType);

	/** Whether this part is lying loose, neither fitted nor carried. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	bool CanPickUpPart(ERoadsideVehicleMountType PartType) const;

	/** Attaches a loose part in front of the character. The part still belongs to this vehicle. */
	bool PickUpPart(ERoadsideVehicleMountType PartType, ARoadsideCharacter* Carrier);

	/** Drops a carried part in clear space around its carrier. Without space it fails, unless forced. */
	bool PutDownPart(ERoadsideVehicleMountType PartType, bool bForce);

	bool IsPartCarriedBy(ERoadsideVehicleMountType PartType, const ARoadsideCharacter* Character) const;

	/** World position of this part's place on the vehicle. */
	FVector GetPartPlaceLocation(ERoadsideVehicleMountType PartType) const;

	/** Name of the fitted part that must come off before one of this type can be fitted, or empty. */
	FText GetBlockingPartName(ERoadsideVehicleMountType PartType) const;

	/** Name with condition for any part of this type, such as "battery (80%)". Only fuel tanks show the fuel. */
	static FText FormatPartName(ERoadsideVehicleMountType PartType, float Condition, float Fuel);
	static float GetPartMass(ERoadsideVehicleMountType PartType);

	/** Name for use in prompts, with the condition if the part has one, such as "battery (80%)". */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	FText GetPartDisplayName(ERoadsideVehicleMountType PartType) const;

	/** Gets a part's condition from 0 to 100. Returns false if the part has none or took it along when removed. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Parts")
	bool GetPartCondition(ERoadsideVehicleMountType PartType, float& OutCondition) const;

	/** Sets a part's condition, clamped from 0 to 100. Returns false if the part has none or took it along when removed. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Parts")
	bool SetPartCondition(ERoadsideVehicleMountType PartType, float NewCondition);

	/** Whether a battery with some charge is fitted. The car cannot drive without it. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool HasBatteryPower() const;

	/** Whether a fuel tank is fitted and has fuel in it. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool HasFuel() const;

	/** Most fuel the tank holds, in litres. */
	static constexpr float FuelTankCapacity = 40.0f;

	bool IsFuelTankFitted() const { return IsPartFitted(ERoadsideVehicleMountType::FuelTank); }

	/** Whether the fitted tank has no room for more fuel. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool IsFuelTankFull() const;

	/** Whether fuel can be poured in: parked and unoccupied, with a fuel tank that is not full. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool CanRefuel() const;

	/** Adds fuel to the tank and returns the litres that went in. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Mechanical")
	float AddFuel(float Litres);

	/** Where the player pours fuel in. */
	FVector GetFuelFillerLocation() const;

	/** Whether the engine has everything it needs to run. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool CanEngineRun() const;

	/** Whether the engine is on. It stalls as soon as it loses anything it needs. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool IsEngineRunning() const { return bEngineRunning && CanEngineRun(); }

	/** Starts the engine at once for the current driver, without cranking. Returns false if it cannot run. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Mechanical")
	bool StartEngine();

	UFUNCTION(BlueprintCallable, Category="Vehicle|Mechanical")
	void StopEngine();

	/** Whether the headlights are switched on and have battery power. They work without the engine. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Lights")
	bool AreHeadlightsLit() const { return bHeadlightsOn && HasBatteryPower(); }

	/** Litres per minute currently leaking from the fitted fuel tank. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	float GetFuelLeakPerMinute() const;

	/** Whether the engine has overheated and not yet cooled down enough to recover. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	bool IsEngineOverheated() const { return bEngineOverheated; }

	/** Share of full engine power available, from 0 to 1, based on the engine, air filter and overheating. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mechanical")
	float GetEnginePowerScale() const;

	/** Returns the closest part along the view line, or None if it can be neither removed nor picked up. */
	ERoadsideVehicleMountType FindTargetedPanel(const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const;

	/** Returns the first mount of this type, or null if none is configured. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mounts")
	URoadsideVehicleMountComponent* FindVehicleMount(ERoadsideVehicleMountType MountType) const;

protected:
	virtual void PostInitializeComponents() override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void UnPossessed() override;
	virtual void NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved,
		FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Separate visual bonnet attached to BonnetMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> BonnetPanel;

	/** Separate door attached to FrontLeftDoorMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> FrontLeftDoorPanel;

	/** Separate door attached to FrontRightDoorMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> FrontRightDoorPanel;

	/** Separate door attached to RearLeftDoorMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> RearLeftDoorPanel;

	/** Separate door attached to RearRightDoorMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> RearRightDoorPanel;

	/** Separate hatch attached to RearHatchMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Panels")
	TObjectPtr<UStaticMeshComponent> RearHatchPanel;

	/** Visual wheel follows the Chaos-driven front left wheel bone. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Wheels")
	TObjectPtr<UStaticMeshComponent> FrontLeftWheelVisual;

	/** Visual wheel follows the Chaos-driven front right wheel bone. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Wheels")
	TObjectPtr<UStaticMeshComponent> FrontRightWheelVisual;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Wheels")
	TObjectPtr<UStaticMeshComponent> RearLeftWheelVisual;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Wheels")
	TObjectPtr<UStaticMeshComponent> RearRightWheelVisual;

	/** Battery under the bonnet, attached to BatteryMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> BatteryPart;

	/** Battery condition from 0 (dead) to 100 (new). Goes with the battery when it is removed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float BatteryCondition = 80.0f;

	/** Battery condition lost per minute while the engine runs. Zero turns draining off. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float BatteryDrainPerMinute = 2.0f;

	/** Seconds of cranking needed to start with a full battery and a new engine. Weaker ones take longer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ForceUnits="s"))
	float EngineStartTime = 0.75f;

	/** Battery condition lost per second of cranking. Zero makes starting free. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float CrankingBatteryDrainPerSecond = 2.0f;

	/** Air filter under the bonnet, attached to AirFilterMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> AirFilterPart;

	/** Air filter condition from 0 (clogged) to 100 (clean). Goes with the filter when it is removed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float AirFilterCondition = 80.0f;

	/** Air filter condition lost per minute while driving. Zero turns wear off. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float AirFilterWearPerMinute = 1.0f;

	/** Share of engine power left with a clogged or missing air filter. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="1"))
	float MinimumAirFilterPower = 0.6f;

	/** Radiator at the front of the engine bay, attached to RadiatorMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> RadiatorPart;

	/** Radiator condition from 0 (no cooling) to 100 (new). Goes with the radiator when it is removed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float RadiatorCondition = 80.0f;

	/** Engine temperature in Celsius. */
	UPROPERTY(VisibleAnywhere, Transient, BlueprintReadOnly, Category="Vehicle|Mechanical")
	float EngineTemperature = 20.0f;

	/** How slowly a running engine changes temperature. Lower values overheat sooner. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="1", ForceUnits="s"))
	float EngineHeatingTime = 60.0f;

	/** Share of engine power left while the engine is overheated. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="1"))
	float OverheatedEnginePower = 0.25f;

	/** Fuel tank under the rear hatch, attached to FuelTankMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> FuelTankPart;

	/** Fuel cap on the side of the car, in chassis-local space. Move it in the Blueprint to suit the car's body. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> FuelFiller;

	/** Fuel tank condition from 0 (badly holed) to 100 (new). Goes with the tank when it is removed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float FuelTankCondition = 80.0f;

	/** Fuel in the tank, in litres. Goes with the tank when it is removed, leaving none in the car. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="40"))
	float FuelLitres = 30.0f;

	/** Litres used per minute at full throttle. Idling uses a fifth of this. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float FuelUsePerMinute = 1.0f;

	/** The tank leaks below this condition. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float FuelLeakCondition = 50.0f;

	/** Litres lost per minute from a tank at 0% condition. Better tanks leak more slowly. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float MaximumFuelLeakPerMinute = 5.0f;

	/** Engine block under the bonnet, attached to EngineMount. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical")
	TObjectPtr<UStaticMeshComponent> EnginePart;

	/** Engine condition from 0 (worn out) to 100 (new). Goes with the engine when it is removed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="100", Units="Percent"))
	float EngineCondition = 80.0f;

	/** Engine condition lost per minute while it runs overheated. Zero turns wear off. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float OverheatedEngineWearPerMinute = 10.0f;

	/** Share of engine power left when the engine is worn out. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ClampMax="1"))
	float WornEnginePower = 0.5f;

	/** Impacts that change the car's speed by less than this do no damage. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0", ForceUnits="km/h"))
	float CrashDamageMinimumSpeed = 15.0f;

	/** Condition lost for each km/h of impact above the minimum. Zero turns crash damage off. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Mechanical", meta=(ClampMin="0"))
	float CrashDamagePerKmh = 1.0f;

	/** Headlights, in chassis-local space. Move them in the Blueprint to suit the car's body. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Lights")
	TObjectPtr<USpotLightComponent> LeftHeadlight;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Lights")
	TObjectPtr<USpotLightComponent> RightHeadlight;

	/** Position of the headlight switch. It stays on when the driver gets out or the battery dies. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Lights")
	bool bHeadlightsOn = false;

	/** Battery condition lost per minute while the headlights are lit, on top of the running engine's use. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Lights", meta=(ClampMin="0"))
	float HeadlightBatteryDrainPerMinute = 2.0f;

	/** Turns with the front wheels. Optional, and placed in the Blueprint like the needles below. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard")
	TObjectPtr<UStaticMeshComponent> SteeringWheel;

	/** Degrees the steering wheel turns for each degree of the front wheels. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard", meta=(ClampMin="0"))
	float SteeringWheelRatio = 3.5f;

	/** Dial needles, modelled pointing at the start of the dial. Without a speed needle the car shows its readings as text. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard")
	TObjectPtr<UStaticMeshComponent> SpeedNeedle;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard")
	TObjectPtr<UStaticMeshComponent> TemperatureNeedle;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard")
	TObjectPtr<UStaticMeshComponent> FuelNeedle;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Dashboard")
	TObjectPtr<UStaticMeshComponent> BatteryNeedle;

	/** Chase view for driving tests. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> DrivingCamera;

	/** Fixed view from the driver's seat, in chassis-local space. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> DriverCamera;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Camera")
	bool bUseFirstPersonDrivingCamera = true;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> VehicleMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> ThrottleAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> BrakeReverseAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> SteeringAction;

	/** Hold to crank the engine until it starts. Press to stop it. */
	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> IgnitionAction;

	/** Switches the headlights on or off. */
	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> HeadlightsAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Vehicle")
	TObjectPtr<UInputAction> VehicleInteractAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Vehicle")
	TObjectPtr<UInputMappingContext> VehicleInteractContext;

private:
	/** Settings for one removable part. Defined with the part list in the source file. */
	struct FVehiclePart;
	static TConstArrayView<FVehiclePart> GetVehicleParts();
	static const FVehiclePart* FindVehiclePart(ERoadsideVehicleMountType PartType);
	/** The chassis mesh for wheels, or the matching mount for body panels. */
	USceneComponent* GetPartParent(const FVehiclePart& Part) const;
	bool IsParkedAndUnoccupied() const;
	bool HasPartCondition(const FVehiclePart& Part) const;
	/** Whether the part covering this one, such as the bonnet, has been removed. */
	bool IsPartUncovered(const FVehiclePart& Part) const;
	/** Finds clear ground around the car for a removed part: beside it for doors, otherwise at the nearest end. */
	bool FindSetDownLocation(const UStaticMeshComponent* Component, FVector& OutLocation, FRotator& OutRotation) const;
	bool IsPartInSight(UStaticMeshComponent* Component, const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const;
	void SetPartInstalledCollision(UStaticMeshComponent* Component);
	UChaosVehicleWheel* FindChaosWheel(int32 WheelIndex) const;
	/** Disables a missing wheel in Chaos, or restores its configured values. */
	void SetChaosWheelInstalled(int32 WheelIndex, bool bInstalled);
	bool IsPartFitted(ERoadsideVehicleMountType PartType) const;
	void DrainBattery(float DeltaSeconds);
	void WearAirFilter(float DeltaSeconds);
	void UpdateEngineTemperature(float DeltaSeconds);
	void UpdateFuel(float DeltaSeconds);
	void WearEngine(float DeltaSeconds);
	/** How hard a running engine is working, from idle to 1 at full power. */
	float GetEngineLoad() const;
	bool bEngineOverheated = false;
	bool bEngineRunning = false;
	/** Whether the driver is holding the ignition to start the engine. */
	bool bCranking = false;
	/** Share of the current start attempt completed, from 0 to 1. */
	float CrankingProgress = 0.0f;
	void PressIgnition();
	void ReleaseIgnition();
	void CrankEngine(float DeltaSeconds);
	void ToggleHeadlights();
	/** Drains the battery while the headlights are lit, and shows or hides them. */
	void UpdateHeadlights(float DeltaSeconds);
	/** Finds the lamp and dial materials that light up, if the car's meshes have any. */
	void CreateGlowMaterials();
	/** Lamp and dial materials that glow while the headlights are lit. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UMaterialInstanceDynamic>> GlowMaterials;
	bool bGlowing = false;
	bool HasDials() const;
	void UpdateSteeringWheel();
	void UpdateDials(float DeltaSeconds);
	/** Passes the current power scale to Chaos when it has changed. */
	void UpdateEnginePower();
	float AppliedEnginePowerScale = 1.0f;
	/** Lets the brake input also select reverse only while the engine runs. */
	void UpdateReverseAsBrake();
	void ThrottleInput(const FInputActionValue& Value);
	void BrakeReverseInput(const FInputActionValue& Value);
	void SteeringInput(const FInputActionValue& Value);
	void ResetThrottle();
	void ResetBrakeReverse();
	void ResetSteering();
	void ClearDrivingInput();
	void RemoveVehicleMapping();
	void ExitVehicle();
	bool FindExitPosition(FVector& OutPosition) const;
	void UpdateVehiclePrompt();
	void ClearVehiclePrompt();
	/** Speed, fuel, engine temperature and battery. All but the speed need battery power. */
	FText GetDashboardText() const;
	UPROPERTY(Transient)
	TObjectPtr<URoadsideVehiclePrompt> VehiclePrompt;
	/** Plain text for a car without dials. */
	UPROPERTY(Transient)
	TObjectPtr<URoadsideVehiclePrompt> Dashboard;
	FTimerHandle VehiclePromptTimer;
	TWeakObjectPtr<ARoadsideCharacter> Driver;

	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> InputSubsystem;
};
