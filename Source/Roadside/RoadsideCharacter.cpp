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
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputMappingContext.h"
#include "InputActionValue.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Roadside.h"
#include "RoadsideFuelCan.h"
#include "RoadsideHatchback.h"
#include "RoadsideVehiclePart.h"
#include "RoadsideVehiclePrompt.h"
#include "TimerManager.h"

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

	// Carrying and picking up leave nothing pending, so holding on or letting go
	// afterwards does not also remove a part or enter the vehicle.
	if (IsCarryingPart())
	{
		const ARoadsideFuelCan* FuelCan = GetCarriedFuelCan();
		const ARoadsideHatchback* FillerVehicle = FuelCan && FuelCan->GetFuelLitres() > 0.0f ? FindFuelFillerVehicle() : nullptr;
		if (FillerVehicle && FillerVehicle->CanRefuel())
		{
			bPouringFuel = true;
			return;
		}
		FitOrPutDownCarriedPart();
		return;
	}
	ERoadsideVehicleMountType PartType;
	ARoadsideVehiclePart* LoosePart;
	ARoadsideHatchback* Vehicle = FindTargetedVehiclePanel(PartType, LoosePart);
	if (LoosePart)
	{
		if (LoosePart->PickUp(this))
		{
			CarriedLoosePart = LoosePart;
			UpdateVehiclePrompt();
		}
		return;
	}
	if (Vehicle)
	{
		if (Vehicle->CanPickUpPart(PartType))
		{
			if (Vehicle->PickUpPart(PartType, this))
			{
				CarriedPartVehicle = Vehicle;
				CarriedPartType = PartType;
				UpdateVehiclePrompt();
			}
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
	if (bPouringFuel)
	{
		// Walking or looking away, an empty can or a full tank ends this press.
		ARoadsideFuelCan* FuelCan = GetCarriedFuelCan();
		bPouringFuel = FuelCan && FuelCan->Pour(FindFuelFillerVehicle(), GetWorld()->GetDeltaSeconds());
		if (!bPouringFuel)
		{
			UpdateVehiclePrompt();
		}
		return;
	}
	ARoadsideHatchback* Vehicle = HeldPartVehicle.Get();
	if (!bVehicleInteractPending || !Vehicle)
	{
		return;
	}

	// Looking away cancels the whole press, so letting go afterwards does nothing.
	ERoadsideVehicleMountType PartType;
	ARoadsideVehiclePart* LoosePart;
	if (FindTargetedVehiclePanel(PartType, LoosePart) != Vehicle || PartType != HeldPartType)
	{
		ResetVehicleInteract();
		return;
	}
	if (GetWorld()->GetTimeSeconds() - VehicleInteractStartTime >= VehiclePartRemoveHoldTime)
	{
		ResetVehicleInteract();
		Vehicle->RemovePart(PartType);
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
	bPouringFuel = false;
	HeldPartVehicle.Reset();
	HeldPartType = ERoadsideVehicleMountType::None;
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

ARoadsideHatchback* ARoadsideCharacter::FindTargetedVehiclePanel(ERoadsideVehicleMountType& OutType, ARoadsideVehiclePart*& OutLoosePart) const
{
	OutLoosePart = nullptr;
	OutType = ERoadsideVehicleMountType::None;
	if (!FirstPersonCameraComponent)
	{
		return nullptr;
	}
	const FVector Start = FirstPersonCameraComponent->GetComponentLocation();
	const FVector End = Start + FirstPersonCameraComponent->GetForwardVector() * 300.0f;
	// A loose part can be far from the vehicle it belongs to, so ask every vehicle.
	ARoadsideHatchback* NearestVehicle = nullptr;
	float NearestDistance = TNumericLimits<float>::Max();
	for (TActorIterator<ARoadsideHatchback> It(GetWorld()); It; ++It)
	{
		float Distance = 0.0f;
		const ERoadsideVehicleMountType PartType = It->FindTargetedPanel(Start, End, this, Distance);
		if (Distance < NearestDistance)
		{
			// The nearest part counts even when it is unavailable, so it blocks those behind it.
			NearestVehicle = PartType != ERoadsideVehicleMountType::None ? *It : nullptr;
			NearestDistance = Distance;
			OutType = PartType;
		}
	}
	for (TActorIterator<ARoadsideVehiclePart> It(GetWorld()); It; ++It)
	{
		float Distance = 0.0f;
		if (It->CanPickUp() && It->IsInSight(Start, End, this, Distance) && Distance < NearestDistance)
		{
			OutLoosePart = *It;
			NearestDistance = Distance;
		}
	}
	if (OutLoosePart)
	{
		OutType = ERoadsideVehicleMountType::None;
		return nullptr;
	}
	if (NearestVehicle && !NearestVehicle->CanPickUpPart(OutType) && NearestVehicle != FindNearbyVehicle())
	{
		OutType = ERoadsideVehicleMountType::None;
		return nullptr;
	}
	return NearestVehicle;
}

ARoadsideHatchback* ARoadsideCharacter::GetCarriedPartVehicle() const
{
	ARoadsideHatchback* Vehicle = CarriedPartVehicle.Get();
	return Vehicle && Vehicle->IsPartCarriedBy(CarriedPartType, this) ? Vehicle : nullptr;
}

ARoadsideVehiclePart* ARoadsideCharacter::GetCarriedLoosePart() const
{
	ARoadsideVehiclePart* LoosePart = CarriedLoosePart.Get();
	return LoosePart && ARoadsideVehiclePart::GetMeshCarrier(LoosePart->GetPartMesh()) == this ? LoosePart : nullptr;
}

bool ARoadsideCharacter::IsCarryingPart() const
{
	return GetCarriedLoosePart() || GetCarriedPartVehicle();
}

ARoadsideFuelCan* ARoadsideCharacter::GetCarriedFuelCan() const
{
	return Cast<ARoadsideFuelCan>(GetCarriedLoosePart());
}

ARoadsideHatchback* ARoadsideCharacter::FindFuelFillerVehicle() const
{
	ARoadsideHatchback* NearestVehicle = nullptr;
	double NearestDistance = TNumericLimits<double>::Max();
	for (TActorIterator<ARoadsideHatchback> It(GetWorld()); It; ++It)
	{
		const FVector Filler = It->GetFuelFillerLocation();
		const double Distance = FVector::DistSquared(GetActorLocation(), Filler);
		if (Distance < NearestDistance && IsAtPlace(Filler))
		{
			NearestVehicle = *It;
			NearestDistance = Distance;
		}
	}
	return NearestVehicle;
}

bool ARoadsideCharacter::IsAtPlace(const FVector& Place) const
{
	// Ignore height, so the player need not look down at a wheel or the engine bay.
	const FVector ToPlace = Place - GetActorLocation();
	return ToPlace.SizeSquared() <= FMath::Square(220.0f)
		&& FVector::DotProduct(ToPlace.GetSafeNormal2D(), GetActorForwardVector()) >= 0.85f;
}

ARoadsideHatchback* ARoadsideCharacter::FindCarriedPartPlace() const
{
	const ARoadsideVehiclePart* LoosePart = GetCarriedLoosePart();
	if (GetCarriedFuelCan())
	{
		return nullptr;
	}
	if (!LoosePart)
	{
		ARoadsideHatchback* Vehicle = GetCarriedPartVehicle();
		return Vehicle && IsAtPlace(Vehicle->GetPartPlaceLocation(CarriedPartType)) ? Vehicle : nullptr;
	}
	// A separate part fits any vehicle, so use the closest one the player faces.
	ARoadsideHatchback* NearestVehicle = nullptr;
	double NearestDistance = TNumericLimits<double>::Max();
	for (TActorIterator<ARoadsideHatchback> It(GetWorld()); It; ++It)
	{
		const FVector Place = It->GetPartPlaceLocation(LoosePart->GetPartType());
		const double Distance = FVector::DistSquared(GetActorLocation(), Place);
		if (Distance < NearestDistance && IsAtPlace(Place))
		{
			NearestVehicle = *It;
			NearestDistance = Distance;
		}
	}
	return NearestVehicle;
}

void ARoadsideCharacter::FitOrPutDownCarriedPart()
{
	ARoadsideHatchback* PlaceVehicle = FindCarriedPartPlace();
	bool bReleased = true;
	if (ARoadsideVehiclePart* LoosePart = GetCarriedLoosePart())
	{
		if (!PlaceVehicle || !PlaceVehicle->FitPart(LoosePart))
		{
			bReleased = LoosePart->PutDown(false);
		}
	}
	else if (ARoadsideHatchback* Vehicle = GetCarriedPartVehicle())
	{
		if (!PlaceVehicle || !PlaceVehicle->ReattachPart(CarriedPartType))
		{
			bReleased = Vehicle->PutDownPart(CarriedPartType, false);
		}
	}
	constexpr double NoRoomMessageTime = 2.0;
	NoRoomMessageEndTime = bReleased ? 0.0 : GetWorld()->GetTimeSeconds() + NoRoomMessageTime;
	UpdateVehiclePrompt();
}

void ARoadsideCharacter::UpdateVehiclePrompt()
{
	if (!VehiclePrompt)
	{
		return;
	}
	if (IsCarryingPart())
	{
		const ARoadsideVehiclePart* CarriedPart = GetCarriedLoosePart();
		const ERoadsideVehicleMountType CarriedType = CarriedPart ? CarriedPart->GetPartType() : CarriedPartType;
		const FText PartName = CarriedPart ? CarriedPart->GetPartDisplayName() : GetCarriedPartVehicle()->GetPartDisplayName(CarriedType);
		const ARoadsideFuelCan* FuelCan = GetCarriedFuelCan();
		const ARoadsideHatchback* FillerVehicle = FuelCan ? FindFuelFillerVehicle() : nullptr;
		if (FillerVehicle && FuelCan->GetFuelLitres() > 0.0f && FillerVehicle->CanRefuel())
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "PourFuel", "[Hold E] Pour from {0}\n{1}"),
				PartName, FillerVehicle->GetPartDisplayName(ERoadsideVehicleMountType::FuelTank)));
			return;
		}
		const ARoadsideHatchback* PlaceVehicle = FindCarriedPartPlace();
		const FText BlockingName = PlaceVehicle ? PlaceVehicle->GetBlockingPartName(CarriedType) : FText::GetEmpty();
		if (PlaceVehicle && (CarriedPart ? PlaceVehicle->CanFitPart(CarriedPart) : PlaceVehicle->CanReattachPart(CarriedType)))
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "FitPart", "[E] Fit {0}"), PartName));
		}
		else if (GetWorld()->GetTimeSeconds() < NoRoomMessageEndTime)
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "NoRoom", "No room to put this down\n[E] Put down {0}"), PartName));
		}
		else if (!BlockingName.IsEmpty())
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "PartBlocked", "Remove the {1} first\n[E] Put down {0}"), PartName, BlockingName));
		}
		else if (FillerVehicle && FillerVehicle->IsFuelTankFull())
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "FuelTankFull", "Fuel tank full\n[E] Put down {0}"), PartName));
		}
		else if (FillerVehicle && !FillerVehicle->IsFuelTankFitted())
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "FillerNoTank", "No fuel tank\n[E] Put down {0}"), PartName));
		}
		else
		{
			VehiclePrompt->SetPrompt(FText::Format(NSLOCTEXT("RoadsideVehicle", "PutDownPart", "[E] Put down {0}"), PartName));
		}
		return;
	}
	const FText PickUpFormat = NSLOCTEXT("RoadsideVehicle", "PickUpPart", "[E] Pick up {0}");
	ERoadsideVehicleMountType PartType;
	ARoadsideVehiclePart* LoosePart;
	const ARoadsideHatchback* Vehicle = FindTargetedVehiclePanel(PartType, LoosePart);
	if (LoosePart)
	{
		VehiclePrompt->SetPrompt(FText::Format(PickUpFormat, LoosePart->GetPartDisplayName()));
	}
	else if (Vehicle)
	{
		VehiclePrompt->SetPrompt(FText::Format(Vehicle->CanPickUpPart(PartType)
			? PickUpFormat
			: NSLOCTEXT("RoadsideVehicle", "RemovePart", "[E] Enter vehicle\n[Hold E] Remove {0}"),
			Vehicle->GetPartDisplayName(PartType)));
	}
	else
	{
		VehiclePrompt->SetPrompt(FindNearbyVehicle() ? NSLOCTEXT("RoadsideVehicle", "Enter", "[E] Enter vehicle") : FText::GetEmpty());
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
	if (ARoadsideHatchback* Vehicle = GetCarriedPartVehicle())
	{
		Vehicle->PutDownPart(CarriedPartType, true);
	}
	if (ARoadsideVehiclePart* LoosePart = GetCarriedLoosePart())
	{
		LoosePart->PutDown(true);
	}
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
