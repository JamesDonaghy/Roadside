// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Engine/TimerHandle.h"
#include "Logging/LogMacros.h"
#include "RoadsideCharacter.generated.h"

class UInputComponent;
class USkeletalMeshComponent;
class UCameraComponent;
class UInputAction;
class UInputMappingContext;
class UEnhancedInputLocalPlayerSubsystem;
class URoadsideVehiclePrompt;
class ARoadsideHatchback;
class ARoadsideVehiclePart;
class ARoadsideFuelCan;
enum class ERoadsideVehicleMountType : uint8;
struct FInputActionValue;

DECLARE_LOG_CATEGORY_EXTERN(LogTemplateCharacter, Log, All);

/**
 *  A basic first person character
 */
UCLASS(abstract)
class ARoadsideCharacter : public ACharacter
{
	GENERATED_BODY()

	/** Pawn mesh: first person view (arms; seen only by self) */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	USkeletalMeshComponent* FirstPersonMesh;

	/** First person camera */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FirstPersonCameraComponent;

protected:

	/** Jump Input Action */
	UPROPERTY(EditAnywhere, Category ="Input")
	UInputAction* JumpAction;

	/** Move Input Action */
	UPROPERTY(EditAnywhere, Category ="Input")
	UInputAction* MoveAction;

	/** Look Input Action */
	UPROPERTY(EditAnywhere, Category ="Input")
	class UInputAction* LookAction;

	/** Mouse Look Input Action */
	UPROPERTY(EditAnywhere, Category ="Input")
	class UInputAction* MouseLookAction;

	UPROPERTY(EditDefaultsOnly, Category="Input|Vehicle")
	TObjectPtr<UInputAction> VehicleInteractAction;

	UPROPERTY(EditDefaultsOnly, Category="Input|Vehicle")
	TObjectPtr<UInputMappingContext> VehicleInteractContext;

	/** Seconds interact must be held on a fitted part to remove it. A shorter press enters the vehicle. */
	UPROPERTY(EditDefaultsOnly, Category="Input|Vehicle", meta=(ClampMin="0.1", ForceUnits="s"))
	float VehiclePartRemoveHoldTime = 0.5f;
	
public:
	ARoadsideCharacter();

protected:

	/** Called from Input Actions for movement input */
	void MoveInput(const FInputActionValue& Value);

	/** Called from Input Actions for looking input */
	void LookInput(const FInputActionValue& Value);

	/** Handles aim inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoAim(float Yaw, float Pitch);

	/** Handles move inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoMove(float Right, float Forward);

	/** Handles jump start inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoJumpStart();

	/** Handles jump end inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoJumpEnd();

protected:

	/** Set up input action bindings */
	virtual void SetupPlayerInputComponent(UInputComponent* InputComponent) override;
	virtual void UnPossessed() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void StartVehicleInteract();
	void HoldVehicleInteract();
	void ReleaseVehicleInteract();
	void ResetVehicleInteract();
	ARoadsideHatchback* FindNearbyVehicle() const;
	/**
	 * Finds the part under the crosshair: fitted to a nearby vehicle, or lying loose anywhere in reach.
	 * Returns the vehicle it belongs to, or null with OutLoosePart set if it belongs to none.
	 */
	ARoadsideHatchback* FindTargetedVehiclePanel(ERoadsideVehicleMountType& OutType, ARoadsideVehiclePart*& OutLoosePart) const;
	/** Vehicle the carried part belongs to, or null when not carrying such a part. */
	ARoadsideHatchback* GetCarriedPartVehicle() const;
	/** The carried part if it belongs to no vehicle, or null. */
	ARoadsideVehiclePart* GetCarriedLoosePart() const;
	bool IsCarryingPart() const;
	/** The carried fuel can, or null. */
	ARoadsideFuelCan* GetCarriedFuelCan() const;
	/** Vehicle whose fuel filler the player stands at and faces, or null. */
	ARoadsideHatchback* FindFuelFillerVehicle() const;
	/** Whether the player stands at this place on a vehicle and faces it. */
	bool IsAtPlace(const FVector& Place) const;
	/** Vehicle at which the carried part would go, even if something is in its way, or null. */
	ARoadsideHatchback* FindCarriedPartPlace() const;
	void FitOrPutDownCarriedPart();
	void UpdateVehiclePrompt();
	void ClearVehiclePrompt();
	void RemoveVehicleInteractionMapping();
	UPROPERTY(Transient)
	TObjectPtr<URoadsideVehiclePrompt> VehiclePrompt;
	FTimerHandle VehiclePromptTimer;
	TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> VehicleInputSubsystem;

	/** True while a press can still enter the vehicle or remove a part. */
	bool bVehicleInteractPending = false;
	double VehicleInteractStartTime = 0.0;
	/** True while interact is held to pour from the carried fuel can. */
	bool bPouringFuel = false;
	/** Fitted part under the crosshair when the press began. Unset if there was none. */
	TWeakObjectPtr<ARoadsideHatchback> HeldPartVehicle;
	ERoadsideVehicleMountType HeldPartType{};

	/** The part last picked up. It may since have been fitted or put down. */
	TWeakObjectPtr<ARoadsideHatchback> CarriedPartVehicle;
	ERoadsideVehicleMountType CarriedPartType{};
	TWeakObjectPtr<ARoadsideVehiclePart> CarriedLoosePart;
	/** World time until which the prompt says there was no room to put the carried part down. */
	double NoRoomMessageEndTime = 0.0;
	

public:

	/** Returns the first person mesh **/
	USkeletalMeshComponent* GetFirstPersonMesh() const { return FirstPersonMesh; }

	/** Returns first person camera component **/
	UCameraComponent* GetFirstPersonCameraComponent() const { return FirstPersonCameraComponent; }

};

