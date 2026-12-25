#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "Engine/TimerHandle.h"
#include "RoadsideVehicleMountComponent.h"
#include "RoadsideHatchback.generated.h"

class UCameraComponent;
class ARoadsideCharacter;
class UInputAction;
class UInputMappingContext;
class UEnhancedInputLocalPlayerSubsystem;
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

	/** Whether the parked vehicle has a bonnet that can be removed. */
	bool CanRemoveBonnet() const;
	bool CanReattachBonnet() const;
	bool CanRemoveFrontLeftDoor() const;
	bool CanReattachFrontLeftDoor() const;
	bool CanRemoveFrontRightDoor() const;
	bool CanReattachFrontRightDoor() const;
	bool CanRemoveRearLeftDoor() const;
	bool CanReattachRearLeftDoor() const;
	bool CanRemoveRearRightDoor() const;
	bool CanReattachRearRightDoor() const;
	bool CanRemoveRearHatch() const;
	bool CanReattachRearHatch() const;
	bool CanRemoveFrontLeftWheel() const;
	bool CanReattachFrontLeftWheel() const;
	bool CanRemoveFrontRightWheel() const;
	bool CanReattachFrontRightWheel() const;
	bool CanRemoveRearLeftWheel() const;
	bool CanReattachRearLeftWheel() const;
	bool CanRemoveRearRightWheel() const;
	bool CanReattachRearRightWheel() const;
	/** Returns the closest part along the view line, or None if that part is unavailable. */
	ERoadsideVehicleMountType FindTargetedPanel(const FVector& Start, const FVector& End, const AActor* Observer) const;

	/** Detaches the bonnet in world space and enables its physics. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveBonnet();

	/** Snaps a nearby loose bonnet back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachBonnet();

	/** Detaches the front left door of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveFrontLeftDoor();

	/** Snaps the nearby front left door back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachFrontLeftDoor();

	/** Detaches the front right door of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveFrontRightDoor();

	/** Snaps the nearby front right door back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachFrontRightDoor();

	/** Detaches the rear left door of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveRearLeftDoor();

	/** Snaps the nearby rear left door back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachRearLeftDoor();

	/** Detaches the rear right door of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveRearRightDoor();

	/** Snaps the nearby rear right door back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachRearRightDoor();

	/** Detaches the rear hatch of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool RemoveRearHatch();

	/** Snaps the nearby rear hatch back onto its original mount. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Panels")
	bool ReattachRearHatch();

	/** Detaches the front left wheel of a parked vehicle. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool RemoveFrontLeftWheel();

	/** Snaps a nearby front left wheel back onto its Chaos wheel bone. */
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool ReattachFrontLeftWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool RemoveFrontRightWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool ReattachFrontRightWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool RemoveRearLeftWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool ReattachRearLeftWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool RemoveRearRightWheel();
	UFUNCTION(BlueprintCallable, Category="Vehicle|Wheels")
	bool ReattachRearRightWheel();

	/** Returns the first mount of this type, or null if none is configured. */
	UFUNCTION(BlueprintPure, Category="Vehicle|Mounts")
	URoadsideVehicleMountComponent* FindVehicleMount(ERoadsideVehicleMountType MountType) const;

protected:
	virtual void PostInitializeComponents() override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void UnPossessed() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

	/** Panel attachment transforms in chassis space. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Vehicle|Mounts")
	TArray<TObjectPtr<URoadsideVehicleMountComponent>> BodyPanelMounts;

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

	UPROPERTY(EditDefaultsOnly, Category = "Input|Vehicle")
	TObjectPtr<UInputAction> VehicleInteractAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input|Vehicle")
	TObjectPtr<UInputMappingContext> VehicleInteractContext;

private:
	void SetPanelInstalledCollision(UStaticMeshComponent* Panel);
	bool IsPanelInSight(UStaticMeshComponent* Panel, const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const;
	void DetachPanel(UStaticMeshComponent* Panel, float MassKg);
	bool CanReattachPanel(UStaticMeshComponent* Panel, ERoadsideVehicleMountType Type) const;
	bool ReattachPanel(UStaticMeshComponent* Panel, ERoadsideVehicleMountType Type);
	UStaticMeshComponent* GetWheelVisual(int32 WheelIndex) const;
	FName GetWheelBoneName(int32 WheelIndex) const;
	bool CanRemoveWheel(int32 WheelIndex) const;
	bool CanReattachWheel(int32 WheelIndex) const;
	bool RemoveWheel(int32 WheelIndex);
	bool ReattachWheel(int32 WheelIndex);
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
	UPROPERTY(Transient)
	TObjectPtr<URoadsideVehiclePrompt> VehiclePrompt;
	FTimerHandle VehiclePromptTimer;
	TWeakObjectPtr<ARoadsideCharacter> Driver;

	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> InputSubsystem;
};
