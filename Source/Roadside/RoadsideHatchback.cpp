#include "RoadsideHatchback.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "ChaosVehicleWheel.h"
#include "RoadsideVehicleWheels.h"
#include "Camera/CameraComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "RoadsideCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "RoadsideVehiclePrompt.h"
#include "TimerManager.h"

struct ARoadsideHatchback::FVehiclePart
{
	ERoadsideVehicleMountType Type;
	TObjectPtr<UStaticMeshComponent> ARoadsideHatchback::* Component;
	/** Saved in the Blueprints and maps, so existing names must not change. */
	const TCHAR* ComponentName;
	FText DisplayName;
	float MassKg;
	/** Wheels only. Panels attach to the mount matching their type. */
	int32 WheelIndex = INDEX_NONE;
	FName WheelBone;
};

TConstArrayView<ARoadsideHatchback::FVehiclePart> ARoadsideHatchback::GetVehicleParts()
{
	using EType = ERoadsideVehicleMountType;
	static const FVehiclePart Parts[] = {
		{ EType::Bonnet, &ARoadsideHatchback::BonnetPanel, TEXT("BonnetPanel"), NSLOCTEXT("RoadsideVehicle", "BonnetName", "bonnet"), 18.0f },
		{ EType::FrontLeftDoor, &ARoadsideHatchback::FrontLeftDoorPanel, TEXT("FrontLeftDoorPanel"), NSLOCTEXT("RoadsideVehicle", "FrontLeftDoorName", "front left door"), 30.0f },
		{ EType::FrontRightDoor, &ARoadsideHatchback::FrontRightDoorPanel, TEXT("FrontRightDoorPanel"), NSLOCTEXT("RoadsideVehicle", "FrontRightDoorName", "front right door"), 30.0f },
		{ EType::RearLeftDoor, &ARoadsideHatchback::RearLeftDoorPanel, TEXT("RearLeftDoorPanel"), NSLOCTEXT("RoadsideVehicle", "RearLeftDoorName", "rear left door"), 30.0f },
		{ EType::RearRightDoor, &ARoadsideHatchback::RearRightDoorPanel, TEXT("RearRightDoorPanel"), NSLOCTEXT("RoadsideVehicle", "RearRightDoorName", "rear right door"), 30.0f },
		{ EType::RearHatch, &ARoadsideHatchback::RearHatchPanel, TEXT("RearHatchPanel"), NSLOCTEXT("RoadsideVehicle", "RearHatchName", "rear hatch"), 40.0f },
		{ EType::FrontLeftWheel, &ARoadsideHatchback::FrontLeftWheelVisual, TEXT("FrontLeftWheelVisual"), NSLOCTEXT("RoadsideVehicle", "FrontLeftWheelName", "front left wheel"), 18.0f, 0, TEXT("wheel_fl") },
		{ EType::FrontRightWheel, &ARoadsideHatchback::FrontRightWheelVisual, TEXT("FrontRightWheelVisual"), NSLOCTEXT("RoadsideVehicle", "FrontRightWheelName", "front right wheel"), 18.0f, 1, TEXT("wheel_fr") },
		{ EType::RearLeftWheel, &ARoadsideHatchback::RearLeftWheelVisual, TEXT("RearLeftWheelVisual"), NSLOCTEXT("RoadsideVehicle", "RearLeftWheelName", "rear left wheel"), 18.0f, 2, TEXT("wheel_rl") },
		{ EType::RearRightWheel, &ARoadsideHatchback::RearRightWheelVisual, TEXT("RearRightWheelVisual"), NSLOCTEXT("RoadsideVehicle", "RearRightWheelName", "rear right wheel"), 18.0f, 3, TEXT("wheel_rr") }
	};
	return Parts;
}

ARoadsideHatchback::ARoadsideHatchback()
{
	PrimaryActorTick.bCanEverTick = true;
	// Placed vehicles must remain available for the player to possess.
	AutoPossessAI = EAutoPossessAI::Disabled;
	UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	Movement->Mass = 1100.0f;
	// Chassis-local coordinates in the aligned rig, in centimetres.
	Movement->bEnableCenterOfMassOverride = true;
	Movement->CenterOfMassOverride = FVector(10.0f, 0.0f, 55.0f);
	GetMesh()->BodyInstance.bSimulatePhysics = true;
	Movement->bReverseAsBrake = true;
	Movement->bThrottleAsBrake = true;
	Movement->DifferentialSetup.DifferentialType = EVehicleDifferential::FrontWheelDrive;

	// Chaos disables the mechanical drivetrain when the torque curve is empty.
	Movement->EngineSetup.MaxTorque = 145.0f;
	Movement->EngineSetup.MaxRPM = 5500.0f;
	Movement->EngineSetup.EngineIdleRPM = 850.0f;
	FRichCurve* TorqueCurve = Movement->EngineSetup.TorqueCurve.GetRichCurve();
	TorqueCurve->Reset();
	TorqueCurve->AddKey(0.0f, 0.55f);
	TorqueCurve->AddKey(1000.0f, 0.68f);
	TorqueCurve->AddKey(2500.0f, 0.95f);
	TorqueCurve->AddKey(4000.0f, 1.0f);
	TorqueCurve->AddKey(5500.0f, 0.72f);

	// Chaos evaluates this curve in MPH. Soften low-speed steering and retain
	// more steering authority at road speeds.
	FRichCurve* SteeringCurve = Movement->SteeringSetup.SteeringCurve.GetRichCurve();
	SteeringCurve->Reset();
	const FVector2D SteeringKeys[] = {
		FVector2D(0.0f, 0.85f), FVector2D(20.0f, 0.85f), FVector2D(40.0f, 0.8f),
		FVector2D(65.0f, 0.6f), FVector2D(100.0f, 0.4f)
	};
	for (const FVector2D& Key : SteeringKeys)
	{
		const FKeyHandle Handle = SteeringCurve->AddKey(Key.X, Key.Y);
		SteeringCurve->SetKeyInterpMode(Handle, RCIM_Linear);
	}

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

	// Panel mounts share the mesh's chassis coordinate space.
	auto AddPanelMount = [this](FName Name, ERoadsideVehicleMountType Type, const FVector& Location)
	{
		URoadsideVehicleMountComponent* Mount = CreateDefaultSubobject<URoadsideVehicleMountComponent>(Name);
		Mount->SetupAttachment(GetMesh());
		Mount->SetRelativeLocation(Location);
		Mount->SetMountType(Type);
		BodyPanelMounts.Add(Mount);
	};
	AddPanelMount(TEXT("FrontLeftDoorMount"), ERoadsideVehicleMountType::FrontLeftDoor, FVector(23, -75, 110));
	AddPanelMount(TEXT("FrontRightDoorMount"), ERoadsideVehicleMountType::FrontRightDoor, FVector(23, 75, 110));
	AddPanelMount(TEXT("RearLeftDoorMount"), ERoadsideVehicleMountType::RearLeftDoor, FVector(-90, -75, 110));
	AddPanelMount(TEXT("RearRightDoorMount"), ERoadsideVehicleMountType::RearRightDoor, FVector(-90, 75, 110));
	AddPanelMount(TEXT("BonnetMount"), ERoadsideVehicleMountType::Bonnet, FVector(145, 0, 101));
	AddPanelMount(TEXT("RearHatchMount"), ERoadsideVehicleMountType::RearHatch, FVector(-173, 0, 119));
	// Chaos suspension and wheel traces remain responsible for driving physics.
	for (const FVehiclePart& Part : GetVehicleParts())
	{
		UStaticMeshComponent* Component = CreateDefaultSubobject<UStaticMeshComponent>(Part.ComponentName);
		Component->SetupAttachment(GetPartParent(Part), Part.WheelBone);
		SetPartInstalledCollision(Component);
		this->*Part.Component = Component;
	}

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(GetMesh());
	CameraBoom->SetRelativeLocation(FVector(0.0f, 0.0f, 120.0f));
	CameraBoom->SetRelativeRotation(FRotator(-12.0f, 0.0f, 0.0f));
	CameraBoom->TargetArmLength = 470.0f;
	CameraBoom->bInheritPitch = false;
	CameraBoom->bInheritRoll = false;

	DrivingCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("DrivingCamera"));
	DrivingCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);

	DriverCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("DriverCamera"));
	DriverCamera->SetupAttachment(GetMesh());
	DriverCamera->SetRelativeLocation(FVector(-5.0f, -35.0f, 140.0f));
	DriverCamera->SetRelativeRotation(FRotator(-2.0f, 0.0f, 0.0f));
}

void ARoadsideHatchback::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	// The prototype has no vehicle animation blueprint. Apply Chaos wheel data
	// to the separate visual until a wheel animation graph drives the bone.
	UChaosWheeledVehicleMovementComponent* Movement = Cast<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	if (!Movement || GetMesh()->GetAnimInstance() || !Movement->PhysicsVehicleOutput())
	{
		return;
	}
	for (const FVehiclePart& Part : GetVehicleParts())
	{
		const int32 WheelIndex = Part.WheelIndex;
		UStaticMeshComponent* Visual = this->*Part.Component;
		if (WheelIndex == INDEX_NONE || !Visual || Visual->GetAttachParent() != GetMesh()
			|| !Movement->PhysicsVehicleOutput()->Wheels.IsValidIndex(WheelIndex)
			|| !Movement->Wheels.IsValidIndex(WheelIndex) || !Movement->Wheels[WheelIndex])
		{
			continue;
		}
		const UChaosVehicleWheel* Wheel = Movement->Wheels[WheelIndex];
		const FVector SuspensionOffset = -Wheel->GetSuspensionAxis() * Wheel->GetSuspensionOffset();
		Visual->SetRelativeLocationAndRotation(SuspensionOffset,
			FRotator(Wheel->GetRotationAngle(), Wheel->GetSteerAngle(), 0.0f));
	}
}

URoadsideVehicleMountComponent* ARoadsideHatchback::FindVehicleMount(ERoadsideVehicleMountType MountType) const
{
	if (MountType == ERoadsideVehicleMountType::None)
	{
		return nullptr;
	}
	for (URoadsideVehicleMountComponent* Mount : BodyPanelMounts)
	{
		if (Mount && Mount->GetMountType() == MountType)
		{
			return Mount;
		}
	}
	return nullptr;
}

const ARoadsideHatchback::FVehiclePart* ARoadsideHatchback::FindVehiclePart(ERoadsideVehicleMountType PartType)
{
	for (const FVehiclePart& Part : GetVehicleParts())
	{
		if (Part.Type == PartType)
		{
			return &Part;
		}
	}
	return nullptr;
}

FText ARoadsideHatchback::GetPartDisplayName(ERoadsideVehicleMountType PartType)
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	return Part ? Part->DisplayName : FText::GetEmpty();
}

USceneComponent* ARoadsideHatchback::GetPartParent(const FVehiclePart& Part) const
{
	if (Part.WheelIndex != INDEX_NONE)
	{
		return GetMesh();
	}
	return FindVehicleMount(Part.Type);
}

bool ARoadsideHatchback::IsParkedAndUnoccupied() const
{
	return IsAvailableForEntry() && GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanRemovePart(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part || !IsParkedAndUnoccupied())
	{
		return false;
	}
	const UStaticMeshComponent* Component = this->*Part->Component;
	const USceneComponent* Parent = GetPartParent(*Part);
	return Component && Component->GetStaticMesh() && Parent
		&& Component->GetAttachParent() == Parent && Component->GetAttachSocketName() == Part->WheelBone;
}

bool ARoadsideHatchback::CanReattachPart(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part || !IsParkedAndUnoccupied())
	{
		return false;
	}
	const UStaticMeshComponent* Component = this->*Part->Component;
	const USceneComponent* Parent = GetPartParent(*Part);
	// Panels have no bone, so their socket location is the mount itself.
	return Component && Component->GetStaticMesh() && Parent
		&& !Component->GetAttachParent() && Component->IsSimulatingPhysics()
		&& (Part->WheelBone.IsNone() || Parent->DoesSocketExist(Part->WheelBone))
		&& FVector::DistSquared(Component->GetComponentLocation(), Parent->GetSocketLocation(Part->WheelBone)) <= FMath::Square(300.0f);
}

bool ARoadsideHatchback::IsPartInSight(UStaticMeshComponent* Component, const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const
{
	if (!Component || !Component->GetStaticMesh())
	{
		return false;
	}
	// Trace the part directly because the chassis collision overlaps its surface.
	FCollisionQueryParams Params(SCENE_QUERY_STAT(PanelInteraction), false, Observer);
	FHitResult PartHit;
	if (!Component->LineTraceComponent(PartHit, Start, End, Params))
	{
		return false;
	}
	OutDistance = PartHit.Distance;
	Params.AddIgnoredActor(this);
	FHitResult Obstruction;
	return !GetWorld()->LineTraceSingleByChannel(Obstruction, Start, PartHit.ImpactPoint, ECC_Visibility, Params);
}

ERoadsideVehicleMountType ARoadsideHatchback::FindTargetedPanel(const FVector& Start, const FVector& End, const AActor* Observer) const
{
	// The nearest part wins even when it is unavailable, so the player cannot
	// interact with another part behind it.
	ERoadsideVehicleMountType NearestType = ERoadsideVehicleMountType::None;
	float NearestDistance = TNumericLimits<float>::Max();
	for (const FVehiclePart& Part : GetVehicleParts())
	{
		float Distance = 0.0f;
		if (IsPartInSight(this->*Part.Component, Start, End, Observer, Distance) && Distance < NearestDistance)
		{
			NearestDistance = Distance;
			NearestType = Part.Type;
		}
	}
	return CanRemovePart(NearestType) || CanReattachPart(NearestType) ? NearestType : ERoadsideVehicleMountType::None;
}

void ARoadsideHatchback::DetachPart(UStaticMeshComponent* Component, float MassKg)
{
	const FVector Velocity = GetMesh()->GetPhysicsLinearVelocity();
	Component->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Component->SetCollisionProfileName(TEXT("PhysicsActor"));
	// Installed panels ignore most channels. Restore blocking explicitly before
	// enabling simulation so detached panels can contact the ground.
	Component->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Component->SetCollisionObjectType(ECC_PhysicsBody);
	Component->SetCollisionResponseToAllChannels(ECR_Block);
	// Avoid overlapping the chassis as the panel starts falling.
	Component->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
	// Prevent thin panels from tunnelling through the road as they fall.
	Component->SetUseCCD(true);
	Component->SetSimulatePhysics(true);
	Component->WakeAllRigidBodies();
	Component->SetMassOverrideInKg(NAME_None, MassKg, true);
	Component->SetPhysicsLinearVelocity(Velocity);
}

UChaosVehicleWheel* ARoadsideHatchback::FindChaosWheel(int32 WheelIndex) const
{
	const UChaosWheeledVehicleMovementComponent* Movement = Cast<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	return Movement && Movement->Wheels.IsValidIndex(WheelIndex) ? Movement->Wheels[WheelIndex] : nullptr;
}

void ARoadsideHatchback::SetChaosWheelInstalled(int32 WheelIndex, bool bInstalled)
{
	UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	// These setters only change the running physics copy, so the wheel object
	// still holds the configured values to restore.
	const UChaosVehicleWheel* Wheel = FindChaosWheel(WheelIndex);
	check(Wheel);
	Movement->SetWheelRadius(WheelIndex, bInstalled ? Wheel->WheelRadius : 1.0f);
	Movement->SetWheelFrictionMultiplier(WheelIndex, bInstalled ? Wheel->FrictionForceMultiplier : 0.0f);
	Movement->SetAffectedByEngine(WheelIndex, bInstalled && Wheel->bAffectedByEngine);
	Movement->SetAffectedBySteering(WheelIndex, bInstalled && Wheel->bAffectedBySteering);
	Movement->SetAffectedByBrake(WheelIndex, bInstalled && Wheel->bAffectedByBrake);
	Movement->SetAffectedByHandbrake(WheelIndex, bInstalled && Wheel->bAffectedByHandbrake);
	// A parked car sleeps and would stay level without the wheel. Wake the body
	// directly: Movement->SetSleeping(false) keeps the sleep counter, so Chaos
	// puts the car straight back to sleep.
	GetMesh()->WakeAllRigidBodies();
}

void ARoadsideHatchback::SetPartInstalledCollision(UStaticMeshComponent* Component)
{
	// Query only while installed so the chassis keeps its existing physics.
	Component->SetCollisionResponseToAllChannels(ECR_Ignore);
	Component->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Component->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
}

bool ARoadsideHatchback::RemovePart(ERoadsideVehicleMountType PartType)
{
	if (!HasAuthority() || !CanRemovePart(PartType))
	{
		return false;
	}
	const FVehiclePart& Part = *FindVehiclePart(PartType);
	if (Part.WheelIndex != INDEX_NONE)
	{
		if (!FindChaosWheel(Part.WheelIndex))
		{
			return false;
		}
		SetChaosWheelInstalled(Part.WheelIndex, false);
	}
	DetachPart(this->*Part.Component, Part.MassKg);
	return true;
}

bool ARoadsideHatchback::ReattachPart(ERoadsideVehicleMountType PartType)
{
	if (!HasAuthority() || !CanReattachPart(PartType))
	{
		return false;
	}
	const FVehiclePart& Part = *FindVehiclePart(PartType);
	const bool bIsWheel = Part.WheelIndex != INDEX_NONE;
	if (bIsWheel && !FindChaosWheel(Part.WheelIndex))
	{
		return false;
	}
	UStaticMeshComponent* Component = this->*Part.Component;
	Component->SetSimulatePhysics(false);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (!Component->AttachToComponent(GetPartParent(Part), FAttachmentTransformRules::SnapToTargetNotIncludingScale, Part.WheelBone))
	{
		Component->SetCollisionProfileName(TEXT("PhysicsActor"));
		Component->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Component->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
		Component->SetSimulatePhysics(true);
		return false;
	}
	Component->SetRelativeTransform(FTransform::Identity);
	SetPartInstalledCollision(Component);
	if (bIsWheel)
	{
		SetChaosWheelInstalled(Part.WheelIndex, true);
	}
	return true;
}

void ARoadsideHatchback::PostInitializeComponents()
{
	Super::PostInitializeComponents();
	DriverCamera->SetActive(bUseFirstPersonDrivingCamera);
	DrivingCamera->SetActive(!bUseFirstPersonDrivingCamera);
}

void ARoadsideHatchback::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);
	RemoveVehicleMapping();

	UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	APlayerController* PlayerController = Cast<APlayerController>(GetController());
	if (!EnhancedInput || !PlayerController || !PlayerController->GetLocalPlayer() ||
		!VehicleMappingContext || !ThrottleAction || !BrakeReverseAction || !SteeringAction)
	{
		return;
	}

	InputSubsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PlayerController->GetLocalPlayer());
	if (!InputSubsystem.IsValid())
	{
		return;
	}
	InputSubsystem->AddMappingContext(VehicleMappingContext, 1);
	if (VehicleInteractContext && VehicleInteractAction)
	{
		FModifyContextOptions Options;
		Options.bIgnoreAllPressedKeysUntilRelease = true;
		InputSubsystem->AddMappingContext(VehicleInteractContext, 1, Options);
		EnhancedInput->BindAction(VehicleInteractAction, ETriggerEvent::Started, this, &ARoadsideHatchback::ExitVehicle);
		if (Driver.IsValid())
		{
			VehiclePrompt = URoadsideVehiclePrompt::CreateFor(PlayerController);
			if (VehiclePrompt)
			{
				UpdateVehiclePrompt();
				GetWorldTimerManager().SetTimer(VehiclePromptTimer, this, &ARoadsideHatchback::UpdateVehiclePrompt, 0.2f, true);
			}
		}
	}

	EnhancedInput->BindAction(ThrottleAction, ETriggerEvent::Triggered, this, &ARoadsideHatchback::ThrottleInput);
	EnhancedInput->BindAction(ThrottleAction, ETriggerEvent::Completed, this, &ARoadsideHatchback::ResetThrottle);
	EnhancedInput->BindAction(ThrottleAction, ETriggerEvent::Canceled, this, &ARoadsideHatchback::ResetThrottle);
	EnhancedInput->BindAction(BrakeReverseAction, ETriggerEvent::Triggered, this, &ARoadsideHatchback::BrakeReverseInput);
	EnhancedInput->BindAction(BrakeReverseAction, ETriggerEvent::Completed, this, &ARoadsideHatchback::ResetBrakeReverse);
	EnhancedInput->BindAction(BrakeReverseAction, ETriggerEvent::Canceled, this, &ARoadsideHatchback::ResetBrakeReverse);
	EnhancedInput->BindAction(SteeringAction, ETriggerEvent::Triggered, this, &ARoadsideHatchback::SteeringInput);
	EnhancedInput->BindAction(SteeringAction, ETriggerEvent::Completed, this, &ARoadsideHatchback::ResetSteering);
	EnhancedInput->BindAction(SteeringAction, ETriggerEvent::Canceled, this, &ARoadsideHatchback::ResetSteering);
}

void ARoadsideHatchback::ThrottleInput(const FInputActionValue& Value)
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetThrottleInput(FMath::Clamp(Value.Get<float>(), 0.0f, 1.0f));
}

void ARoadsideHatchback::BrakeReverseInput(const FInputActionValue& Value)
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetBrakeInput(FMath::Clamp(Value.Get<float>(), 0.0f, 1.0f));
}

void ARoadsideHatchback::SteeringInput(const FInputActionValue& Value)
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetSteeringInput(FMath::Clamp(Value.Get<float>(), -1.0f, 1.0f));
}

void ARoadsideHatchback::ResetThrottle()
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetThrottleInput(0.0f);
}

void ARoadsideHatchback::ResetBrakeReverse()
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetBrakeInput(0.0f);
}

void ARoadsideHatchback::ResetSteering()
{
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetSteeringInput(0.0f);
}

void ARoadsideHatchback::ClearDrivingInput()
{
	ResetThrottle();
	ResetBrakeReverse();
	ResetSteering();
}

void ARoadsideHatchback::RemoveVehicleMapping()
{
	ClearVehiclePrompt();
	if (InputSubsystem.IsValid() && VehicleMappingContext)
	{
		InputSubsystem->RemoveMappingContext(VehicleMappingContext);
	}
	if (InputSubsystem.IsValid() && VehicleInteractContext)
	{
		InputSubsystem->RemoveMappingContext(VehicleInteractContext);
	}
	InputSubsystem.Reset();
}

void ARoadsideHatchback::EnterVehicle(ARoadsideCharacter* Character)
{
	if (!HasAuthority() || !IsValid(Character) || !IsAvailableForEntry())
	{
		return;
	}
	APlayerController* PlayerController = Cast<APlayerController>(Character->GetController());
	if (!PlayerController)
	{
		return;
	}
	Driver = Character;
	Character->GetCharacterMovement()->StopMovementImmediately();
	Character->SetActorEnableCollision(false);
	Character->SetActorHiddenInGame(true);
	PlayerController->Possess(this);
	if (PlayerController->GetPawn() != this)
	{
		Character->SetActorHiddenInGame(false);
		Character->SetActorEnableCollision(true);
		Driver.Reset();
	}
}

void ARoadsideHatchback::ExitVehicle()
{
	ARoadsideCharacter* Character = Driver.Get();
	APlayerController* PlayerController = Cast<APlayerController>(GetController());
	FVector ExitPosition;
	if (!HasAuthority() || !Character || !PlayerController || !FindExitPosition(ExitPosition))
	{
		return;
	}
	Character->SetActorLocationAndRotation(ExitPosition, FRotator(0, GetActorRotation().Yaw, 0));
	Character->SetActorEnableCollision(true);
	Character->SetActorHiddenInGame(false);
	Character->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	Driver.Reset();
	PlayerController->Possess(Character);
}

bool ARoadsideHatchback::FindExitPosition(FVector& OutPosition) const
{
	ARoadsideCharacter* Character = Driver.Get();
	if (!Character || !GetController() || GetVelocity().SizeSquared() > FMath::Square(140.0f))
	{
		return false;
	}

	UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(VehicleExit), false, Character);
	for (const float Side : { 1.0f, -1.0f })
	{
		const FVector SidePosition = GetActorLocation() + GetActorRightVector() * Side * 190.0f;
		FHitResult Ground;
		FCollisionQueryParams GroundParams = Params;
		GroundParams.AddIgnoredActor(this);
		if (!GetWorld()->LineTraceSingleByChannel(Ground, SidePosition + FVector(0, 0, 120),
			SidePosition - FVector(0, 0, 250), ECC_Visibility, GroundParams))
		{
			continue;
		}
		const FVector ExitPosition = Ground.ImpactPoint + FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight() + 3.0f);
		const FCollisionShape Shape = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius(), Capsule->GetScaledCapsuleHalfHeight());
		if (GetWorld()->OverlapBlockingTestByProfile(ExitPosition, FQuat::Identity, Capsule->GetCollisionProfileName(), Shape, Params))
		{
			continue;
		}
		OutPosition = ExitPosition;
		return true;
	}
	return false;
}

void ARoadsideHatchback::UpdateVehiclePrompt()
{
	FVector ExitPosition;
	if (VehiclePrompt)
	{
		VehiclePrompt->SetPrompt(FindExitPosition(ExitPosition) ? NSLOCTEXT("RoadsideVehicle", "Exit", "[E] Exit vehicle") : FText::GetEmpty());
	}
}

void ARoadsideHatchback::ClearVehiclePrompt()
{
	GetWorldTimerManager().ClearTimer(VehiclePromptTimer);
	if (VehiclePrompt)
	{
		VehiclePrompt->RemoveFromParent();
		VehiclePrompt = nullptr;
	}
}

void ARoadsideHatchback::UnPossessed()
{
	RemoveVehicleMapping();
	ClearDrivingInput();
	Super::UnPossessed();
}

void ARoadsideHatchback::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	RemoveVehicleMapping();
	Super::EndPlay(EndPlayReason);
}
