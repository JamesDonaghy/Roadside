// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#include "RoadsideCharacter.h"
#include "Animation/AnimInstance.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputMappingContext.h"
#include "InputActionValue.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Roadside.h"
#include "RoadsideHatchback.h"
#include "RoadsideVehiclePrompt.h"
#include "TimerManager.h"

namespace
{
	bool CanReattachPart(const ARoadsideHatchback& Vehicle, ERoadsideVehicleMountType PartType)
	{
		switch (PartType)
		{
		case ERoadsideVehicleMountType::Bonnet: return Vehicle.CanReattachBonnet();
		case ERoadsideVehicleMountType::FrontLeftDoor: return Vehicle.CanReattachFrontLeftDoor();
		case ERoadsideVehicleMountType::FrontRightDoor: return Vehicle.CanReattachFrontRightDoor();
		case ERoadsideVehicleMountType::RearLeftDoor: return Vehicle.CanReattachRearLeftDoor();
		case ERoadsideVehicleMountType::RearRightDoor: return Vehicle.CanReattachRearRightDoor();
		case ERoadsideVehicleMountType::RearHatch: return Vehicle.CanReattachRearHatch();
		case ERoadsideVehicleMountType::FrontLeftWheel: return Vehicle.CanReattachFrontLeftWheel();
		case ERoadsideVehicleMountType::FrontRightWheel: return Vehicle.CanReattachFrontRightWheel();
		case ERoadsideVehicleMountType::RearLeftWheel: return Vehicle.CanReattachRearLeftWheel();
		case ERoadsideVehicleMountType::RearRightWheel: return Vehicle.CanReattachRearRightWheel();
		default: return false;
		}
	}
}

ARoadsideCharacter::ARoadsideCharacter()
{
	// Set size for collision capsule
	GetCapsuleComponent()->InitCapsuleSize(55.f, 96.0f);
	
	// Create the first person mesh that will be viewed only by this character's owner
	FirstPersonMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("First Person Mesh"));

	FirstPersonMesh->SetupAttachment(GetMesh());
	FirstPersonMesh->SetOnlyOwnerSee(true);
	FirstPersonMesh->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson;
	FirstPersonMesh->SetCollisionProfileName(FName("NoCollision"));

	// Create the Camera Component	
	FirstPersonCameraComponent = CreateDefaultSubobject<UCameraComponent>(TEXT("First Person Camera"));
	FirstPersonCameraComponent->SetupAttachment(FirstPersonMesh, FName("head"));
	FirstPersonCameraComponent->SetRelativeLocationAndRotation(FVector(-2.8f, 5.89f, 0.0f), FRotator(0.0f, 90.0f, -90.0f));
	FirstPersonCameraComponent->bUsePawnControlRotation = true;
	FirstPersonCameraComponent->bEnableFirstPersonFieldOfView = true;
	FirstPersonCameraComponent->bEnableFirstPersonScale = true;
	FirstPersonCameraComponent->FirstPersonFieldOfView = 70.0f;
	FirstPersonCameraComponent->FirstPersonScale = 0.6f;

	// configure the character comps
	GetMesh()->SetOwnerNoSee(true);
	GetMesh()->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::WorldSpaceRepresentation;

	GetCapsuleComponent()->SetCapsuleSize(34.0f, 96.0f);

	// Configure character movement
	GetCharacterMovement()->BrakingDecelerationFalling = 1500.0f;
	GetCharacterMovement()->AirControl = 0.5f;
}

void ARoadsideCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{	
	// Set up action bindings
	if (UEnhancedInputComponent* EnhancedInputComponent = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Jumping
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Started, this, &ARoadsideCharacter::DoJumpStart);
		EnhancedInputComponent->BindAction(JumpAction, ETriggerEvent::Completed, this, &ARoadsideCharacter::DoJumpEnd);

		// Moving
		EnhancedInputComponent->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ARoadsideCharacter::MoveInput);

		// Looking/Aiming
		EnhancedInputComponent->BindAction(LookAction, ETriggerEvent::Triggered, this, &ARoadsideCharacter::LookInput);
		EnhancedInputComponent->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &ARoadsideCharacter::LookInput);

		APlayerController* PlayerController = Cast<APlayerController>(GetController());
		if (VehicleInteractAction && VehicleInteractContext && PlayerController && PlayerController->GetLocalPlayer())
		{
			VehicleInputSubsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer());
			if (VehicleInputSubsystem.IsValid())
			{
				FModifyContextOptions Options;
				Options.bIgnoreAllPressedKeysUntilRelease = true;
				VehicleInputSubsystem->AddMappingContext(VehicleInteractContext, 1, Options);
				EnhancedInputComponent->BindAction(VehicleInteractAction, ETriggerEvent::Started, this, &ARoadsideCharacter::StartVehicleInteract);
				EnhancedInputComponent->BindAction(VehicleInteractAction, ETriggerEvent::Triggered, this, &ARoadsideCharacter::HoldVehicleInteract);
				EnhancedInputComponent->BindAction(VehicleInteractAction, ETriggerEvent::Completed, this, &ARoadsideCharacter::ReleaseVehicleInteract);
				VehiclePrompt = URoadsideVehiclePrompt::CreateFor(PlayerController);
				if (VehiclePrompt)
				{
					UpdateVehiclePrompt();
					GetWorldTimerManager().SetTimer(VehiclePromptTimer, this, &ARoadsideCharacter::UpdateVehiclePrompt, 0.2f, true);
				}
			}
		}
	}
	else
	{
		UE_LOG(LogRoadside, Error, TEXT("'%s' Failed to find an Enhanced Input Component! This template is built to use the Enhanced Input system. If you intend to use the legacy system, then you will need to update this C++ file."), *GetNameSafe(this));
	}
}

void ARoadsideCharacter::StartVehicleInteract()
{
	UE_LOG(LogRoadside, Verbose, TEXT("Vehicle interaction pressed by %s"), *GetName());
	ResetVehicleInteract();
	if (!HasAuthority() || !GetController())
	{
		return;
	}

	ERoadsideVehicleMountType PartType;
	if (ARoadsideHatchback* Vehicle = FindTargetedVehiclePanel(PartType))
	{
		if (CanReattachPart(*Vehicle, PartType))
		{
			// Leave nothing pending, so holding on does not remove the part again.
			ToggleVehiclePart(Vehicle, PartType);
			return;
		}
		HeldPartVehicle = Vehicle;
		HeldPartType = PartType;
	}
	VehicleInteractStartTime = GetWorld()->GetTimeSeconds();
	bVehicleInteractPending = true;
}

void ARoadsideCharacter::HoldVehicleInteract()
{
	ARoadsideHatchback* Vehicle = HeldPartVehicle.Get();
	if (!bVehicleInteractPending || !Vehicle)
	{
		return;
	}

	// Looking away cancels the whole press, so letting go afterwards does nothing.
	ERoadsideVehicleMountType PartType;
	if (FindTargetedVehiclePanel(PartType) != Vehicle || PartType != HeldPartType)
	{
		ResetVehicleInteract();
		return;
	}
	if (GetWorld()->GetTimeSeconds() - VehicleInteractStartTime >= VehiclePartRemoveHoldTime)
	{
		ResetVehicleInteract();
		ToggleVehiclePart(Vehicle, PartType);
		UpdateVehiclePrompt();
	}
}

void ARoadsideCharacter::ReleaseVehicleInteract()
{
	const bool bShouldEnter = bVehicleInteractPending;
	ResetVehicleInteract();
	if (!bShouldEnter || !HasAuthority() || !GetController())
	{
		return;
	}
	if (ARoadsideHatchback* Vehicle = FindNearbyVehicle())
	{
		Vehicle->EnterVehicle(this);
	}
}

void ARoadsideCharacter::ResetVehicleInteract()
{
	bVehicleInteractPending = false;
	HeldPartVehicle.Reset();
	HeldPartType = ERoadsideVehicleMountType::None;
}

void ARoadsideCharacter::ToggleVehiclePart(ARoadsideHatchback* Vehicle, ERoadsideVehicleMountType PartType)
{
	if (PartType == ERoadsideVehicleMountType::FrontLeftDoor)
	{
		if (Vehicle->CanReattachFrontLeftDoor())
		{
			Vehicle->ReattachFrontLeftDoor();
		}
		else
		{
			Vehicle->RemoveFrontLeftDoor();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::FrontRightDoor)
	{
		if (Vehicle->CanReattachFrontRightDoor())
		{
			Vehicle->ReattachFrontRightDoor();
		}
		else
		{
			Vehicle->RemoveFrontRightDoor();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::RearLeftDoor)
	{
		if (Vehicle->CanReattachRearLeftDoor())
		{
			Vehicle->ReattachRearLeftDoor();
		}
		else
		{
			Vehicle->RemoveRearLeftDoor();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::RearRightDoor)
	{
		if (Vehicle->CanReattachRearRightDoor())
		{
			Vehicle->ReattachRearRightDoor();
		}
		else
		{
			Vehicle->RemoveRearRightDoor();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::RearHatch)
	{
		if (Vehicle->CanReattachRearHatch())
		{
			Vehicle->ReattachRearHatch();
		}
		else
		{
			Vehicle->RemoveRearHatch();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::FrontLeftWheel)
	{
		if (Vehicle->CanReattachFrontLeftWheel())
		{
			Vehicle->ReattachFrontLeftWheel();
		}
		else
		{
			Vehicle->RemoveFrontLeftWheel();
		}
	}
	else if (PartType == ERoadsideVehicleMountType::FrontRightWheel)
	{
		Vehicle->CanReattachFrontRightWheel() ? Vehicle->ReattachFrontRightWheel() : Vehicle->RemoveFrontRightWheel();
	}
	else if (PartType == ERoadsideVehicleMountType::RearLeftWheel)
	{
		Vehicle->CanReattachRearLeftWheel() ? Vehicle->ReattachRearLeftWheel() : Vehicle->RemoveRearLeftWheel();
	}
	else if (PartType == ERoadsideVehicleMountType::RearRightWheel)
	{
		Vehicle->CanReattachRearRightWheel() ? Vehicle->ReattachRearRightWheel() : Vehicle->RemoveRearRightWheel();
	}
	else if (Vehicle->CanReattachBonnet())
	{
		Vehicle->ReattachBonnet();
	}
	else
	{
		Vehicle->RemoveBonnet();
	}
}

ARoadsideHatchback* ARoadsideCharacter::FindNearbyVehicle() const
{
	// Search around the character so interaction also works beside the car.
	TArray<FOverlapResult> Overlaps;
	FCollisionObjectQueryParams ObjectTypes;
	ObjectTypes.AddObjectTypesToQuery(ECC_Vehicle);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VehicleInteraction), false, this);
	GetWorld()->OverlapMultiByObjectType(Overlaps, GetActorLocation(), FQuat::Identity,
		ObjectTypes, FCollisionShape::MakeSphere(250.0f), Params);

	ARoadsideHatchback* NearestVehicle = nullptr;
	double NearestDistance = TNumericLimits<double>::Max();
	for (const FOverlapResult& Overlap : Overlaps)
	{
		ARoadsideHatchback* Vehicle = Cast<ARoadsideHatchback>(Overlap.GetActor());
		if (Vehicle && Vehicle->IsAvailableForEntry())
		{
			const double Distance = FVector::DistSquared(GetActorLocation(), Vehicle->GetActorLocation());
			if (Distance < NearestDistance)
			{
				NearestDistance = Distance;
				NearestVehicle = Vehicle;
			}
		}
	}
	return NearestVehicle;
}

ARoadsideHatchback* ARoadsideCharacter::FindTargetedVehiclePanel(ERoadsideVehicleMountType& OutType) const
{
	OutType = ERoadsideVehicleMountType::None;
	ARoadsideHatchback* Vehicle = FindNearbyVehicle();
	if (!Vehicle || !FirstPersonCameraComponent)
	{
		return nullptr;
	}
	const FVector Start = FirstPersonCameraComponent->GetComponentLocation();
	const FVector End = Start + FirstPersonCameraComponent->GetForwardVector() * 300.0f;
	OutType = Vehicle->FindTargetedPanel(Start, End, this);
	return OutType != ERoadsideVehicleMountType::None ? Vehicle : nullptr;
}

void ARoadsideCharacter::UpdateVehiclePrompt()
{
	if (VehiclePrompt)
	{
		ERoadsideVehicleMountType PanelType;
		if (ARoadsideHatchback* Vehicle = FindTargetedVehiclePanel(PanelType))
		{
			if (PanelType == ERoadsideVehicleMountType::FrontLeftDoor)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachFrontLeftDoor()
					? NSLOCTEXT("RoadsideVehicle", "ReattachFrontLeftDoor", "[E] Reattach front left door")
					: NSLOCTEXT("RoadsideVehicle", "RemoveFrontLeftDoor", "[E] Enter vehicle\n[Hold E] Remove front left door"));
			}
			else if (PanelType == ERoadsideVehicleMountType::FrontRightDoor)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachFrontRightDoor()
					? NSLOCTEXT("RoadsideVehicle", "ReattachFrontRightDoor", "[E] Reattach front right door")
					: NSLOCTEXT("RoadsideVehicle", "RemoveFrontRightDoor", "[E] Enter vehicle\n[Hold E] Remove front right door"));
			}
			else if (PanelType == ERoadsideVehicleMountType::RearLeftDoor)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachRearLeftDoor()
					? NSLOCTEXT("RoadsideVehicle", "ReattachRearLeftDoor", "[E] Reattach rear left door")
					: NSLOCTEXT("RoadsideVehicle", "RemoveRearLeftDoor", "[E] Enter vehicle\n[Hold E] Remove rear left door"));
			}
			else if (PanelType == ERoadsideVehicleMountType::RearRightDoor)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachRearRightDoor()
					? NSLOCTEXT("RoadsideVehicle", "ReattachRearRightDoor", "[E] Reattach rear right door")
					: NSLOCTEXT("RoadsideVehicle", "RemoveRearRightDoor", "[E] Enter vehicle\n[Hold E] Remove rear right door"));
			}
			else if (PanelType == ERoadsideVehicleMountType::RearHatch)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachRearHatch()
					? NSLOCTEXT("RoadsideVehicle", "ReattachRearHatch", "[E] Reattach rear hatch")
					: NSLOCTEXT("RoadsideVehicle", "RemoveRearHatch", "[E] Enter vehicle\n[Hold E] Remove rear hatch"));
			}
			else if (PanelType == ERoadsideVehicleMountType::FrontLeftWheel)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachFrontLeftWheel()
					? NSLOCTEXT("RoadsideVehicle", "ReattachFrontLeftWheel", "[E] Reattach front left wheel")
					: NSLOCTEXT("RoadsideVehicle", "RemoveFrontLeftWheel", "[E] Enter vehicle\n[Hold E] Remove front left wheel"));
			}
			else if (PanelType == ERoadsideVehicleMountType::FrontRightWheel)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachFrontRightWheel()
					? NSLOCTEXT("RoadsideVehicle", "ReattachFrontRightWheel", "[E] Reattach front right wheel")
					: NSLOCTEXT("RoadsideVehicle", "RemoveFrontRightWheel", "[E] Enter vehicle\n[Hold E] Remove front right wheel"));
			}
			else if (PanelType == ERoadsideVehicleMountType::RearLeftWheel)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachRearLeftWheel()
					? NSLOCTEXT("RoadsideVehicle", "ReattachRearLeftWheel", "[E] Reattach rear left wheel")
					: NSLOCTEXT("RoadsideVehicle", "RemoveRearLeftWheel", "[E] Enter vehicle\n[Hold E] Remove rear left wheel"));
			}
			else if (PanelType == ERoadsideVehicleMountType::RearRightWheel)
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachRearRightWheel()
					? NSLOCTEXT("RoadsideVehicle", "ReattachRearRightWheel", "[E] Reattach rear right wheel")
					: NSLOCTEXT("RoadsideVehicle", "RemoveRearRightWheel", "[E] Enter vehicle\n[Hold E] Remove rear right wheel"));
			}
			else
			{
				VehiclePrompt->SetPrompt(Vehicle->CanReattachBonnet()
					? NSLOCTEXT("RoadsideVehicle", "ReattachBonnet", "[E] Reattach bonnet")
					: NSLOCTEXT("RoadsideVehicle", "RemoveBonnet", "[E] Enter vehicle\n[Hold E] Remove bonnet"));
			}
		}
		else
		{
			VehiclePrompt->SetPrompt(FindNearbyVehicle() ? NSLOCTEXT("RoadsideVehicle", "Enter", "[E] Enter vehicle") : FText::GetEmpty());
		}
	}
}

void ARoadsideCharacter::ClearVehiclePrompt()
{
	GetWorldTimerManager().ClearTimer(VehiclePromptTimer);
	if (VehiclePrompt)
	{
		VehiclePrompt->RemoveFromParent();
		VehiclePrompt = nullptr;
	}
}

void ARoadsideCharacter::RemoveVehicleInteractionMapping()
{
	ResetVehicleInteract();
	ClearVehiclePrompt();
	if (VehicleInputSubsystem.IsValid() && VehicleInteractContext)
	{
		VehicleInputSubsystem->RemoveMappingContext(VehicleInteractContext);
	}
	VehicleInputSubsystem.Reset();
}

void ARoadsideCharacter::UnPossessed()
{
	RemoveVehicleInteractionMapping();
	Super::UnPossessed();
}

void ARoadsideCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	RemoveVehicleInteractionMapping();
	Super::EndPlay(EndPlayReason);
}


void ARoadsideCharacter::MoveInput(const FInputActionValue& Value)
{
	// get the Vector2D move axis
	FVector2D MovementVector = Value.Get<FVector2D>();

	// pass the axis values to the move input
	DoMove(MovementVector.X, MovementVector.Y);

}

void ARoadsideCharacter::LookInput(const FInputActionValue& Value)
{
	// get the Vector2D look axis
	FVector2D LookAxisVector = Value.Get<FVector2D>();

	// pass the axis values to the aim input
	DoAim(LookAxisVector.X, LookAxisVector.Y);

}

void ARoadsideCharacter::DoAim(float Yaw, float Pitch)
{
	if (GetController())
	{
		// pass the rotation inputs
		AddControllerYawInput(Yaw);
		AddControllerPitchInput(Pitch);
	}
}

void ARoadsideCharacter::DoMove(float Right, float Forward)
{
	if (GetController())
	{
		// pass the move inputs
		AddMovementInput(GetActorRightVector(), Right);
		AddMovementInput(GetActorForwardVector(), Forward);
	}
}

void ARoadsideCharacter::DoJumpStart()
{
	// pass Jump to the character
	Jump();
}

void ARoadsideCharacter::DoJumpEnd()
{
	// pass StopJumping to the character
	StopJumping();
}
