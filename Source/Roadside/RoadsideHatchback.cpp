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
	BonnetPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BonnetPanel"));
	BonnetPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::Bonnet));
	SetPanelInstalledCollision(BonnetPanel);
	FrontLeftDoorPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FrontLeftDoorPanel"));
	FrontLeftDoorPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::FrontLeftDoor));
	SetPanelInstalledCollision(FrontLeftDoorPanel);
	FrontRightDoorPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FrontRightDoorPanel"));
	FrontRightDoorPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::FrontRightDoor));
	SetPanelInstalledCollision(FrontRightDoorPanel);
	RearLeftDoorPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RearLeftDoorPanel"));
	RearLeftDoorPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::RearLeftDoor));
	SetPanelInstalledCollision(RearLeftDoorPanel);
	RearRightDoorPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RearRightDoorPanel"));
	RearRightDoorPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::RearRightDoor));
	SetPanelInstalledCollision(RearRightDoorPanel);
	RearHatchPanel = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RearHatchPanel"));
	RearHatchPanel->SetupAttachment(FindVehicleMount(ERoadsideVehicleMountType::RearHatch));
	SetPanelInstalledCollision(RearHatchPanel);
	FrontLeftWheelVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FrontLeftWheelVisual"));
	FrontLeftWheelVisual->SetupAttachment(GetMesh(), TEXT("wheel_fl"));
	// Chaos suspension and wheel traces remain responsible for driving physics.
	SetPanelInstalledCollision(FrontLeftWheelVisual);
	FrontRightWheelVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FrontRightWheelVisual"));
	FrontRightWheelVisual->SetupAttachment(GetMesh(), TEXT("wheel_fr"));
	SetPanelInstalledCollision(FrontRightWheelVisual);
	RearLeftWheelVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RearLeftWheelVisual"));
	RearLeftWheelVisual->SetupAttachment(GetMesh(), TEXT("wheel_rl"));
	SetPanelInstalledCollision(RearLeftWheelVisual);
	RearRightWheelVisual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RearRightWheelVisual"));
	RearRightWheelVisual->SetupAttachment(GetMesh(), TEXT("wheel_rr"));
	SetPanelInstalledCollision(RearRightWheelVisual);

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
	for (int32 WheelIndex = 0; WheelIndex < 4; ++WheelIndex)
	{
		UStaticMeshComponent* Visual = GetWheelVisual(WheelIndex);
		if (!Visual || Visual->GetAttachParent() != GetMesh()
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

bool ARoadsideHatchback::CanRemoveBonnet() const
{
	return IsAvailableForEntry() && BonnetPanel && BonnetPanel->GetStaticMesh()
		&& BonnetPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::Bonnet)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanReattachBonnet() const
{
	return CanReattachPanel(BonnetPanel, ERoadsideVehicleMountType::Bonnet);
}

bool ARoadsideHatchback::CanReattachFrontLeftDoor() const
{
	return CanReattachPanel(FrontLeftDoorPanel, ERoadsideVehicleMountType::FrontLeftDoor);
}

bool ARoadsideHatchback::CanReattachFrontRightDoor() const
{
	return CanReattachPanel(FrontRightDoorPanel, ERoadsideVehicleMountType::FrontRightDoor);
}

bool ARoadsideHatchback::CanReattachRearLeftDoor() const
{
	return CanReattachPanel(RearLeftDoorPanel, ERoadsideVehicleMountType::RearLeftDoor);
}

bool ARoadsideHatchback::CanReattachRearRightDoor() const
{
	return CanReattachPanel(RearRightDoorPanel, ERoadsideVehicleMountType::RearRightDoor);
}

bool ARoadsideHatchback::CanReattachRearHatch() const
{
	return CanReattachPanel(RearHatchPanel, ERoadsideVehicleMountType::RearHatch);
}

bool ARoadsideHatchback::CanRemoveFrontLeftWheel() const
{
	return CanRemoveWheel(0);
}

bool ARoadsideHatchback::CanReattachFrontLeftWheel() const
{
	return CanReattachWheel(0);
}

bool ARoadsideHatchback::CanRemoveFrontRightWheel() const { return CanRemoveWheel(1); }
bool ARoadsideHatchback::CanReattachFrontRightWheel() const { return CanReattachWheel(1); }
bool ARoadsideHatchback::CanRemoveRearLeftWheel() const { return CanRemoveWheel(2); }
bool ARoadsideHatchback::CanReattachRearLeftWheel() const { return CanReattachWheel(2); }
bool ARoadsideHatchback::CanRemoveRearRightWheel() const { return CanRemoveWheel(3); }
bool ARoadsideHatchback::CanReattachRearRightWheel() const { return CanReattachWheel(3); }

UStaticMeshComponent* ARoadsideHatchback::GetWheelVisual(int32 WheelIndex) const
{
	UStaticMeshComponent* const Visuals[] = { FrontLeftWheelVisual, FrontRightWheelVisual, RearLeftWheelVisual, RearRightWheelVisual };
	return Visuals[WheelIndex >= 0 && WheelIndex < UE_ARRAY_COUNT(Visuals) ? WheelIndex : 0];
}

FName ARoadsideHatchback::GetWheelBoneName(int32 WheelIndex) const
{
	static const FName BoneNames[] = { TEXT("wheel_fl"), TEXT("wheel_fr"), TEXT("wheel_rl"), TEXT("wheel_rr") };
	return BoneNames[WheelIndex >= 0 && WheelIndex < UE_ARRAY_COUNT(BoneNames) ? WheelIndex : 0];
}

bool ARoadsideHatchback::CanRemoveWheel(int32 WheelIndex) const
{
	const UStaticMeshComponent* Visual = GetWheelVisual(WheelIndex);
	return IsAvailableForEntry() && Visual && Visual->GetStaticMesh()
		&& Visual->GetAttachParent() == GetMesh() && Visual->GetAttachSocketName() == GetWheelBoneName(WheelIndex)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanReattachWheel(int32 WheelIndex) const
{
	const UStaticMeshComponent* Visual = GetWheelVisual(WheelIndex);
	const FName BoneName = GetWheelBoneName(WheelIndex);
	return IsAvailableForEntry() && Visual && Visual->GetStaticMesh()
		&& !Visual->GetAttachParent() && Visual->IsSimulatingPhysics()
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f)
		&& GetMesh()->DoesSocketExist(BoneName)
		&& FVector::DistSquared(Visual->GetComponentLocation(), GetMesh()->GetSocketLocation(BoneName)) <= FMath::Square(300.0f);
}

bool ARoadsideHatchback::CanReattachPanel(UStaticMeshComponent* Panel, ERoadsideVehicleMountType Type) const
{
	const URoadsideVehicleMountComponent* Mount = FindVehicleMount(Type);
	return IsAvailableForEntry() && Mount && Panel && Panel->GetStaticMesh()
		&& !Panel->GetAttachParent() && Panel->IsSimulatingPhysics()
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f)
		&& FVector::DistSquared(Panel->GetComponentLocation(), Mount->GetComponentLocation()) <= FMath::Square(300.0f);
}

bool ARoadsideHatchback::CanRemoveFrontLeftDoor() const
{
	return IsAvailableForEntry() && FrontLeftDoorPanel && FrontLeftDoorPanel->GetStaticMesh()
		&& FrontLeftDoorPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::FrontLeftDoor)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanRemoveFrontRightDoor() const
{
	return IsAvailableForEntry() && FrontRightDoorPanel && FrontRightDoorPanel->GetStaticMesh()
		&& FrontRightDoorPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::FrontRightDoor)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanRemoveRearLeftDoor() const
{
	return IsAvailableForEntry() && RearLeftDoorPanel && RearLeftDoorPanel->GetStaticMesh()
		&& RearLeftDoorPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::RearLeftDoor)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanRemoveRearRightDoor() const
{
	return IsAvailableForEntry() && RearRightDoorPanel && RearRightDoorPanel->GetStaticMesh()
		&& RearRightDoorPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::RearRightDoor)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::CanRemoveRearHatch() const
{
	return IsAvailableForEntry() && RearHatchPanel && RearHatchPanel->GetStaticMesh()
		&& RearHatchPanel->GetAttachParent() == FindVehicleMount(ERoadsideVehicleMountType::RearHatch)
		&& GetMesh()->GetPhysicsLinearVelocity().SizeSquared() < FMath::Square(50.0f);
}

bool ARoadsideHatchback::IsPanelInSight(UStaticMeshComponent* Panel, const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const
{
	if (!Panel || !Panel->GetStaticMesh())
	{
		return false;
	}
	// Trace the panel directly because the chassis collision overlaps its surface.
	FCollisionQueryParams Params(SCENE_QUERY_STAT(PanelInteraction), false, Observer);
	FHitResult PanelHit;
	if (!Panel->LineTraceComponent(PanelHit, Start, End, Params))
	{
		return false;
	}
	OutDistance = PanelHit.Distance;
	Params.AddIgnoredActor(this);
	FHitResult Obstruction;
	return !GetWorld()->LineTraceSingleByChannel(Obstruction, Start, PanelHit.ImpactPoint, ECC_Visibility, Params);
}

ERoadsideVehicleMountType ARoadsideHatchback::FindTargetedPanel(const FVector& Start, const FVector& End, const AActor* Observer) const
{
	struct FPartCandidate
	{
		ERoadsideVehicleMountType Type;
		UStaticMeshComponent* Part;
		bool bCanInteract;
	};
	const FPartCandidate Candidates[] = {
		{ ERoadsideVehicleMountType::Bonnet, BonnetPanel, CanRemoveBonnet() || CanReattachBonnet() },
		{ ERoadsideVehicleMountType::FrontLeftDoor, FrontLeftDoorPanel, CanRemoveFrontLeftDoor() || CanReattachFrontLeftDoor() },
		{ ERoadsideVehicleMountType::FrontRightDoor, FrontRightDoorPanel, CanRemoveFrontRightDoor() || CanReattachFrontRightDoor() },
		{ ERoadsideVehicleMountType::RearLeftDoor, RearLeftDoorPanel, CanRemoveRearLeftDoor() || CanReattachRearLeftDoor() },
		{ ERoadsideVehicleMountType::RearRightDoor, RearRightDoorPanel, CanRemoveRearRightDoor() || CanReattachRearRightDoor() },
		{ ERoadsideVehicleMountType::RearHatch, RearHatchPanel, CanRemoveRearHatch() || CanReattachRearHatch() },
		{ ERoadsideVehicleMountType::FrontLeftWheel, GetWheelVisual(0), CanRemoveWheel(0) || CanReattachWheel(0) },
		{ ERoadsideVehicleMountType::FrontRightWheel, GetWheelVisual(1), CanRemoveWheel(1) || CanReattachWheel(1) },
		{ ERoadsideVehicleMountType::RearLeftWheel, GetWheelVisual(2), CanRemoveWheel(2) || CanReattachWheel(2) },
		{ ERoadsideVehicleMountType::RearRightWheel, GetWheelVisual(3), CanRemoveWheel(3) || CanReattachWheel(3) }
	};

	// The nearest part wins even when it is unavailable, so the player cannot
	// interact with another part behind it.
	ERoadsideVehicleMountType NearestType = ERoadsideVehicleMountType::None;
	float NearestDistance = TNumericLimits<float>::Max();
	for (const FPartCandidate& Candidate : Candidates)
	{
		float Distance = 0.0f;
		if (IsPanelInSight(Candidate.Part, Start, End, Observer, Distance) && Distance < NearestDistance)
		{
			NearestDistance = Distance;
			NearestType = Candidate.bCanInteract ? Candidate.Type : ERoadsideVehicleMountType::None;
		}
	}
	return NearestType;
}

void ARoadsideHatchback::DetachPanel(UStaticMeshComponent* Panel, float MassKg)
{
	const FVector Velocity = GetMesh()->GetPhysicsLinearVelocity();
	Panel->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Panel->SetCollisionProfileName(TEXT("PhysicsActor"));
	// Installed panels ignore most channels. Restore blocking explicitly before
	// enabling simulation so detached panels can contact the ground.
	Panel->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Panel->SetCollisionObjectType(ECC_PhysicsBody);
	Panel->SetCollisionResponseToAllChannels(ECR_Block);
	// Avoid overlapping the chassis as the panel starts falling.
	Panel->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
	// Prevent thin panels from tunnelling through the road as they fall.
	Panel->SetUseCCD(true);
	Panel->SetSimulatePhysics(true);
	Panel->WakeAllRigidBodies();
	Panel->SetMassOverrideInKg(NAME_None, MassKg, true);
	Panel->SetPhysicsLinearVelocity(Velocity);
}

bool ARoadsideHatchback::RemoveBonnet()
{
	if (!HasAuthority() || !CanRemoveBonnet())
	{
		return false;
	}
	DetachPanel(BonnetPanel, 18.0f);
	return true;
}

bool ARoadsideHatchback::RemoveFrontLeftDoor()
{
	if (!HasAuthority() || !CanRemoveFrontLeftDoor())
	{
		return false;
	}
	DetachPanel(FrontLeftDoorPanel, 30.0f);
	return true;
}

bool ARoadsideHatchback::RemoveFrontRightDoor()
{
	if (!HasAuthority() || !CanRemoveFrontRightDoor())
	{
		return false;
	}
	DetachPanel(FrontRightDoorPanel, 30.0f);
	return true;
}

bool ARoadsideHatchback::RemoveRearLeftDoor()
{
	if (!HasAuthority() || !CanRemoveRearLeftDoor())
	{
		return false;
	}
	DetachPanel(RearLeftDoorPanel, 30.0f);
	return true;
}

bool ARoadsideHatchback::RemoveRearRightDoor()
{
	if (!HasAuthority() || !CanRemoveRearRightDoor())
	{
		return false;
	}
	DetachPanel(RearRightDoorPanel, 30.0f);
	return true;
}

bool ARoadsideHatchback::RemoveRearHatch()
{
	if (!HasAuthority() || !CanRemoveRearHatch())
	{
		return false;
	}
	DetachPanel(RearHatchPanel, 40.0f);
	return true;
}

bool ARoadsideHatchback::RemoveFrontLeftWheel()
{
	return RemoveWheel(0);
}

bool ARoadsideHatchback::ReattachFrontLeftWheel()
{
	return ReattachWheel(0);
}

bool ARoadsideHatchback::RemoveFrontRightWheel() { return RemoveWheel(1); }
bool ARoadsideHatchback::ReattachFrontRightWheel() { return ReattachWheel(1); }
bool ARoadsideHatchback::RemoveRearLeftWheel() { return RemoveWheel(2); }
bool ARoadsideHatchback::ReattachRearLeftWheel() { return ReattachWheel(2); }
bool ARoadsideHatchback::RemoveRearRightWheel() { return RemoveWheel(3); }
bool ARoadsideHatchback::ReattachRearRightWheel() { return ReattachWheel(3); }

bool ARoadsideHatchback::RemoveWheel(int32 WheelIndex)
{
	UChaosWheeledVehicleMovementComponent* Movement = Cast<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	if (!HasAuthority() || !CanRemoveWheel(WheelIndex) || !Movement
		|| !Movement->Wheels.IsValidIndex(WheelIndex) || !Movement->Wheels[WheelIndex])
	{
		return false;
	}
	Movement->SetWheelRadius(WheelIndex, 1.0f);
	Movement->SetWheelFrictionMultiplier(WheelIndex, 0.0f);
	Movement->SetAffectedByEngine(WheelIndex, false);
	Movement->SetAffectedBySteering(WheelIndex, false);
	Movement->SetAffectedByBrake(WheelIndex, false);
	Movement->SetAffectedByHandbrake(WheelIndex, false);
	DetachPanel(GetWheelVisual(WheelIndex), 18.0f);
	return true;
}

bool ARoadsideHatchback::ReattachWheel(int32 WheelIndex)
{
	UChaosWheeledVehicleMovementComponent* Movement = Cast<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	UStaticMeshComponent* Visual = GetWheelVisual(WheelIndex);
	if (!HasAuthority() || !CanReattachWheel(WheelIndex) || !Movement
		|| !Movement->Wheels.IsValidIndex(WheelIndex) || !Movement->Wheels[WheelIndex])
	{
		return false;
	}
	UChaosVehicleWheel* Wheel = Movement->Wheels[WheelIndex];
	Visual->SetSimulatePhysics(false);
	Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (!Visual->AttachToComponent(GetMesh(), FAttachmentTransformRules::SnapToTargetNotIncludingScale, GetWheelBoneName(WheelIndex)))
	{
		Visual->SetCollisionProfileName(TEXT("PhysicsActor"));
		Visual->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Visual->SetSimulatePhysics(true);
		return false;
	}
	Visual->SetRelativeTransform(FTransform::Identity);
	SetPanelInstalledCollision(Visual);
	Movement->SetWheelRadius(WheelIndex, Wheel->WheelRadius);
	Movement->SetWheelFrictionMultiplier(WheelIndex, Wheel->FrictionForceMultiplier);
	Movement->SetAffectedByEngine(WheelIndex, Wheel->bAffectedByEngine);
	Movement->SetAffectedBySteering(WheelIndex, Wheel->bAffectedBySteering);
	Movement->SetAffectedByBrake(WheelIndex, Wheel->bAffectedByBrake);
	Movement->SetAffectedByHandbrake(WheelIndex, Wheel->bAffectedByHandbrake);
	return true;
}

void ARoadsideHatchback::SetPanelInstalledCollision(UStaticMeshComponent* Panel)
{
	// Query only while installed so the chassis keeps its existing physics.
	Panel->SetCollisionResponseToAllChannels(ECR_Ignore);
	Panel->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Panel->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
}

bool ARoadsideHatchback::ReattachBonnet()
{
	return HasAuthority() && CanReattachBonnet() && ReattachPanel(BonnetPanel, ERoadsideVehicleMountType::Bonnet);
}

bool ARoadsideHatchback::ReattachFrontLeftDoor()
{
	return HasAuthority() && CanReattachFrontLeftDoor() && ReattachPanel(FrontLeftDoorPanel, ERoadsideVehicleMountType::FrontLeftDoor);
}

bool ARoadsideHatchback::ReattachFrontRightDoor()
{
	return HasAuthority() && CanReattachFrontRightDoor() && ReattachPanel(FrontRightDoorPanel, ERoadsideVehicleMountType::FrontRightDoor);
}

bool ARoadsideHatchback::ReattachRearLeftDoor()
{
	return HasAuthority() && CanReattachRearLeftDoor() && ReattachPanel(RearLeftDoorPanel, ERoadsideVehicleMountType::RearLeftDoor);
}

bool ARoadsideHatchback::ReattachRearRightDoor()
{
	return HasAuthority() && CanReattachRearRightDoor() && ReattachPanel(RearRightDoorPanel, ERoadsideVehicleMountType::RearRightDoor);
}

bool ARoadsideHatchback::ReattachRearHatch()
{
	return HasAuthority() && CanReattachRearHatch() && ReattachPanel(RearHatchPanel, ERoadsideVehicleMountType::RearHatch);
}

bool ARoadsideHatchback::ReattachPanel(UStaticMeshComponent* Panel, ERoadsideVehicleMountType Type)
{
	URoadsideVehicleMountComponent* Mount = FindVehicleMount(Type);
	if (!Panel || !Mount)
	{
		return false;
	}
	Panel->SetSimulatePhysics(false);
	Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (!Panel->AttachToComponent(Mount, FAttachmentTransformRules::SnapToTargetNotIncludingScale))
	{
		Panel->SetCollisionProfileName(TEXT("PhysicsActor"));
		Panel->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
		Panel->SetSimulatePhysics(true);
		return false;
	}
	Panel->SetRelativeTransform(FTransform::Identity);
	SetPanelInstalledCollision(Panel);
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
