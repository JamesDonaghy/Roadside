#include "RoadsideHatchback.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "ChaosVehicleWheel.h"
#include "RoadsideVehicleWheels.h"
#include "Camera/CameraComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RoadsideCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "RoadsideVehiclePart.h"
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
	/** Part that must be removed before this one can be reached. */
	ERoadsideVehicleMountType CoveredBy = ERoadsideVehicleMountType::None;
	/** Places the removed part beside the car instead of dropping it inside the body. */
	bool bSetDownBesideCar = false;
	/** Condition from 0 to 100, for parts that have one. */
	float ARoadsideHatchback::* Condition = nullptr;
	/** Becomes an ARoadsideVehiclePart when removed, so it can be fitted to any hatchback. */
	bool bInterchangeable = false;
};

TConstArrayView<ARoadsideHatchback::FVehiclePart> ARoadsideHatchback::GetVehicleParts()
{
	using EType = ERoadsideVehicleMountType;
	static const FVehiclePart Parts[] = {
		{ EType::Bonnet, &ARoadsideHatchback::BonnetPanel, TEXT("BonnetPanel"), NSLOCTEXT("RoadsideVehicle", "BonnetName", "bonnet"), 18.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::FrontLeftDoor, &ARoadsideHatchback::FrontLeftDoorPanel, TEXT("FrontLeftDoorPanel"), NSLOCTEXT("RoadsideVehicle", "FrontLeftDoorName", "front left door"), 30.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::FrontRightDoor, &ARoadsideHatchback::FrontRightDoorPanel, TEXT("FrontRightDoorPanel"), NSLOCTEXT("RoadsideVehicle", "FrontRightDoorName", "front right door"), 30.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::RearLeftDoor, &ARoadsideHatchback::RearLeftDoorPanel, TEXT("RearLeftDoorPanel"), NSLOCTEXT("RoadsideVehicle", "RearLeftDoorName", "rear left door"), 30.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::RearRightDoor, &ARoadsideHatchback::RearRightDoorPanel, TEXT("RearRightDoorPanel"), NSLOCTEXT("RoadsideVehicle", "RearRightDoorName", "rear right door"), 30.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::RearHatch, &ARoadsideHatchback::RearHatchPanel, TEXT("RearHatchPanel"), NSLOCTEXT("RoadsideVehicle", "RearHatchName", "rear hatch"), 40.0f, INDEX_NONE, NAME_None, EType::None, true },
		{ EType::FrontLeftWheel, &ARoadsideHatchback::FrontLeftWheelVisual, TEXT("FrontLeftWheelVisual"), NSLOCTEXT("RoadsideVehicle", "FrontLeftWheelName", "front left wheel"), 18.0f, 0, TEXT("wheel_fl") },
		{ EType::FrontRightWheel, &ARoadsideHatchback::FrontRightWheelVisual, TEXT("FrontRightWheelVisual"), NSLOCTEXT("RoadsideVehicle", "FrontRightWheelName", "front right wheel"), 18.0f, 1, TEXT("wheel_fr") },
		{ EType::RearLeftWheel, &ARoadsideHatchback::RearLeftWheelVisual, TEXT("RearLeftWheelVisual"), NSLOCTEXT("RoadsideVehicle", "RearLeftWheelName", "rear left wheel"), 18.0f, 2, TEXT("wheel_rl") },
		{ EType::RearRightWheel, &ARoadsideHatchback::RearRightWheelVisual, TEXT("RearRightWheelVisual"), NSLOCTEXT("RoadsideVehicle", "RearRightWheelName", "rear right wheel"), 18.0f, 3, TEXT("wheel_rr") },
		{ EType::Battery, &ARoadsideHatchback::BatteryPart, TEXT("BatteryPart"), NSLOCTEXT("RoadsideVehicle", "BatteryName", "battery"), 15.0f, INDEX_NONE, NAME_None, EType::Bonnet, true, &ARoadsideHatchback::BatteryCondition, true },
		{ EType::AirFilter, &ARoadsideHatchback::AirFilterPart, TEXT("AirFilterPart"), NSLOCTEXT("RoadsideVehicle", "AirFilterName", "air filter"), 3.0f, INDEX_NONE, NAME_None, EType::Bonnet, true, &ARoadsideHatchback::AirFilterCondition, true },
		{ EType::Radiator, &ARoadsideHatchback::RadiatorPart, TEXT("RadiatorPart"), NSLOCTEXT("RoadsideVehicle", "RadiatorName", "radiator"), 8.0f, INDEX_NONE, NAME_None, EType::Bonnet, true, &ARoadsideHatchback::RadiatorCondition, true },
		{ EType::FuelTank, &ARoadsideHatchback::FuelTankPart, TEXT("FuelTankPart"), NSLOCTEXT("RoadsideVehicle", "FuelTankName", "fuel tank"), 12.0f, INDEX_NONE, NAME_None, EType::RearHatch, true, &ARoadsideHatchback::FuelTankCondition, true },
		{ EType::Engine, &ARoadsideHatchback::EnginePart, TEXT("EnginePart"), NSLOCTEXT("RoadsideVehicle", "EngineName", "engine"), 90.0f, INDEX_NONE, NAME_None, EType::Bonnet, true, &ARoadsideHatchback::EngineCondition, true }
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
	};
	AddPanelMount(TEXT("FrontLeftDoorMount"), ERoadsideVehicleMountType::FrontLeftDoor, FVector(23, -75, 110));
	AddPanelMount(TEXT("FrontRightDoorMount"), ERoadsideVehicleMountType::FrontRightDoor, FVector(23, 75, 110));
	AddPanelMount(TEXT("RearLeftDoorMount"), ERoadsideVehicleMountType::RearLeftDoor, FVector(-90, -75, 110));
	AddPanelMount(TEXT("RearRightDoorMount"), ERoadsideVehicleMountType::RearRightDoor, FVector(-90, 75, 110));
	AddPanelMount(TEXT("BonnetMount"), ERoadsideVehicleMountType::Bonnet, FVector(145, 0, 101));
	AddPanelMount(TEXT("RearHatchMount"), ERoadsideVehicleMountType::RearHatch, FVector(-173, 0, 119));
	// Part centres, resting on the flat surface under the bonnet.
	AddPanelMount(TEXT("BatteryMount"), ERoadsideVehicleMountType::Battery, FVector(150, -40, 83.5));
	AddPanelMount(TEXT("AirFilterMount"), ERoadsideVehicleMountType::AirFilter, FVector(150, 30, 80));
	AddPanelMount(TEXT("RadiatorMount"), ERoadsideVehicleMountType::Radiator, FVector(188, 0, 83));
	AddPanelMount(TEXT("EngineMount"), ERoadsideVehicleMountType::Engine, FVector(145, -7.5, 84));
	// The boot floor is level with the surface under the bonnet.
	AddPanelMount(TEXT("FuelTankMount"), ERoadsideVehicleMountType::FuelTank, FVector(-165, 0, 85));
	// Chaos suspension and wheel traces remain responsible for driving physics.
	for (const FVehiclePart& Part : GetVehicleParts())
	{
		UStaticMeshComponent* Component = CreateDefaultSubobject<UStaticMeshComponent>(Part.ComponentName);
		Component->SetupAttachment(GetPartParent(Part), Part.WheelBone);
		SetPartInstalledCollision(Component);
		this->*Part.Component = Component;
	}

	FuelFiller = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("FuelFiller"));
	FuelFiller->SetupAttachment(GetMesh());
	FuelFiller->SetRelativeLocation(FVector(-175.0f, 76.0f, 100.0f));
	FuelFiller->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	auto AddHeadlight = [this](FName Name, float Side)
	{
		USpotLightComponent* Light = CreateDefaultSubobject<USpotLightComponent>(Name);
		Light->SetupAttachment(GetMesh());
		// Just in front of the lamp, dipped onto the road.
		Light->SetRelativeLocationAndRotation(FVector(212.0f, 45.0f * Side, 84.5f), FRotator(-3.0f, 2.0f * Side, 0.0f));
		Light->SetIntensityUnits(ELightUnits::Candelas);
		Light->SetIntensity(1500.0f);
		Light->SetLightColor(FLinearColor(1.0f, 0.85f, 0.62f));
		Light->SetAttenuationRadius(6000.0f);
		Light->SetInnerConeAngle(5.0f);
		Light->SetOuterConeAngle(32.0f);
		Light->SetVisibility(false);
		return Light;
	};
	LeftHeadlight = AddHeadlight(TEXT("LeftHeadlight"), -1.0f);
	RightHeadlight = AddHeadlight(TEXT("RightHeadlight"), 1.0f);

	auto AddDashboardPart = [this](FName Name)
	{
		UStaticMeshComponent* Component = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Component->SetupAttachment(GetMesh());
		Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		return Component;
	};
	SteeringWheel = AddDashboardPart(TEXT("SteeringWheel"));
	SpeedNeedle = AddDashboardPart(TEXT("SpeedNeedle"));
	TemperatureNeedle = AddDashboardPart(TEXT("TemperatureNeedle"));
	FuelNeedle = AddDashboardPart(TEXT("FuelNeedle"));
	BatteryNeedle = AddDashboardPart(TEXT("BatteryNeedle"));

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
	if (bEngineRunning && !CanEngineRun())
	{
		// Stay off until restarted, even if the missing part or fuel returns.
		StopEngine();
	}
	CrankEngine(DeltaSeconds);
	DrainBattery(DeltaSeconds);
	UpdateHeadlights(DeltaSeconds);
	WearAirFilter(DeltaSeconds);
	UpdateEngineTemperature(DeltaSeconds);
	UpdateFuel(DeltaSeconds);
	WearEngine(DeltaSeconds);
	UpdateEnginePower();
	UpdateDials(DeltaSeconds);
	UpdateSteeringWheel();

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
	// Search the components rather than a saved list, which would miss mounts
	// added after a Blueprint or map was last saved.
	TInlineComponentArray<URoadsideVehicleMountComponent*> Mounts(this);
	for (URoadsideVehicleMountComponent* Mount : Mounts)
	{
		if (Mount->GetMountType() == MountType)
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

FText ARoadsideHatchback::GetPartDisplayName(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part)
	{
		return FText::GetEmpty();
	}
	float Condition = 0.0f;
	if (!GetPartCondition(PartType, Condition))
	{
		return Part->DisplayName;
	}
	return FormatPartName(PartType, Condition, FuelLitres);
}

FText ARoadsideHatchback::FormatPartName(ERoadsideVehicleMountType PartType, float Condition, float Fuel)
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part)
	{
		return FText::GetEmpty();
	}
	// Round up so that only a completely dead part shows 0%.
	const FText ConditionText = FText::AsNumber(FMath::CeilToInt(Condition));
	if (PartType == ERoadsideVehicleMountType::FuelTank)
	{
		return FText::Format(NSLOCTEXT("RoadsideVehicle", "FuelTankWithFuel", "{0} ({1}%, {2} L)"),
			Part->DisplayName, ConditionText, FText::AsNumber(FMath::CeilToInt(Fuel)));
	}
	return FText::Format(NSLOCTEXT("RoadsideVehicle", "PartWithCondition", "{0} ({1}%)"), Part->DisplayName, ConditionText);
}

float ARoadsideHatchback::GetPartMass(ERoadsideVehicleMountType PartType)
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	return Part ? Part->MassKg : 1.0f;
}

bool ARoadsideHatchback::HasPartCondition(const FVehiclePart& Part) const
{
	// A removed interchangeable part takes its condition with it.
	return Part.Condition && (!Part.bInterchangeable || IsPartFitted(Part.Type));
}

bool ARoadsideHatchback::GetPartCondition(ERoadsideVehicleMountType PartType, float& OutCondition) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part || !HasPartCondition(*Part))
	{
		OutCondition = 0.0f;
		return false;
	}
	OutCondition = this->*Part->Condition;
	return true;
}

bool ARoadsideHatchback::SetPartCondition(ERoadsideVehicleMountType PartType, float NewCondition)
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!HasAuthority() || !Part || !HasPartCondition(*Part))
	{
		return false;
	}
	this->*Part->Condition = FMath::Clamp(NewCondition, 0.0f, 100.0f);
	return true;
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

bool ARoadsideHatchback::IsPartUncovered(const FVehiclePart& Part) const
{
	return !IsPartFitted(Part.CoveredBy);
}

bool ARoadsideHatchback::CanRemovePart(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part || !IsParkedAndUnoccupied() || !IsPartUncovered(*Part))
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
	if (!Part || !IsParkedAndUnoccupied() || !IsPartUncovered(*Part))
	{
		return false;
	}
	const UStaticMeshComponent* Component = this->*Part->Component;
	const USceneComponent* Parent = GetPartParent(*Part);
	// Panels have no bone, so their socket location is the mount itself.
	return Component && Component->GetStaticMesh() && Parent
		&& !IsPartFitted(PartType)
		&& (Part->WheelBone.IsNone() || Parent->DoesSocketExist(Part->WheelBone))
		&& FVector::DistSquared(Component->GetComponentLocation(), Parent->GetSocketLocation(Part->WheelBone)) <= FMath::Square(300.0f);
}

bool ARoadsideHatchback::CanFitPart(const ARoadsideVehiclePart* LoosePart) const
{
	const FVehiclePart* Part = LoosePart ? FindVehiclePart(LoosePart->GetPartType()) : nullptr;
	return Part && Part->bInterchangeable && LoosePart->GetPartMesh()->GetStaticMesh()
		&& IsParkedAndUnoccupied() && IsPartUncovered(*Part) && !IsPartFitted(Part->Type) && GetPartParent(*Part)
		&& FVector::DistSquared(LoosePart->GetActorLocation(), GetPartPlaceLocation(Part->Type)) <= FMath::Square(300.0f);
}

bool ARoadsideHatchback::CanPickUpPart(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	return Part && ARoadsideVehiclePart::IsMeshLoose(this->*Part->Component);
}

bool ARoadsideHatchback::IsPartCarriedBy(ERoadsideVehicleMountType PartType, const ARoadsideCharacter* Character) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	return Part && Character && ARoadsideVehiclePart::GetMeshCarrier(this->*Part->Component) == Character;
}

FVector ARoadsideHatchback::GetPartPlaceLocation(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	const USceneComponent* Parent = Part ? GetPartParent(*Part) : nullptr;
	return Parent ? Parent->GetSocketLocation(Part->WheelBone) : GetActorLocation();
}

FText ARoadsideHatchback::GetBlockingPartName(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	if (!Part)
	{
		return FText::GetEmpty();
	}
	if (!IsPartUncovered(*Part))
	{
		return GetPartDisplayName(Part->CoveredBy);
	}
	return IsPartFitted(PartType) ? GetPartDisplayName(PartType) : FText::GetEmpty();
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

ERoadsideVehicleMountType ARoadsideHatchback::FindTargetedPanel(const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const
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
	OutDistance = NearestDistance;
	return CanRemovePart(NearestType) || CanPickUpPart(NearestType) ? NearestType : ERoadsideVehicleMountType::None;
}

bool ARoadsideHatchback::FindSetDownLocation(const UStaticMeshComponent* Component, FVector& OutLocation, FRotator& OutRotation) const
{
	// Chassis-space spots, in order of preference, mirrored for parts removed
	// from the back. The player usually stands there, so some may be occupied.
	TArray<FVector2D, TInlineAllocator<16>> Spots;
	const FVector Place = GetMesh()->GetComponentTransform().InverseTransformPosition(Component->GetComponentLocation());
	const bool bAtBack = Place.X < 0.0f;
	if (FMath::Abs(Place.Y) > 50.0f)
	{
		// Doors go on the ground on their own side of the car.
		const float Side = FMath::Sign(Place.Y);
		const float Along = FMath::Abs(Place.X);
		Spots.Append({ FVector2D(Along, 115.0f * Side), FVector2D(Along + 110.0f, 125.0f * Side), FVector2D(Along - 110.0f, 125.0f * Side),
			FVector2D(Along, 215.0f * Side) });
	}
	Spots.Append({
		FVector2D(235, 0), FVector2D(235, -60), FVector2D(235, 60), FVector2D(150, -120), FVector2D(150, 120),
		FVector2D(290, 0), FVector2D(150, -165), FVector2D(150, 165)
	});
	const FVector Extent = Component->GetStaticMesh()->GetBounds().BoxExtent * Component->GetComponentScale().GetAbs();
	const FCollisionShape Shape = FCollisionShape::MakeBox(Extent);
	const FCollisionQueryParams Params(SCENE_QUERY_STAT(PartSetDown), false);
	const FRotator Rotation(0.0f, GetMesh()->GetComponentRotation().Yaw, 0.0f);
	for (const FVector2D& Spot : Spots)
	{
		// Lower the part from bonnet height until it touches something other
		// than the player or another loose part.
		const FVector Start = GetMesh()->GetComponentTransform().TransformPosition(FVector(bAtBack ? -Spot.X : Spot.X, Spot.Y, 90.0f));
		const FVector End = Start - FVector(0.0f, 0.0f, 200.0f);
		FHitResult Hit;
		if (GetWorld()->SweepSingleByChannel(Hit, Start, End, Rotation.Quaternion(), ECC_PhysicsBody, Shape, Params)
			&& !Hit.bStartPenetrating && Hit.GetActor() != this && !Cast<APawn>(Hit.GetActor())
			&& !Cast<ARoadsideVehiclePart>(Hit.GetActor()))
		{
			OutLocation = Hit.Location;
			OutRotation = Rotation;
			return true;
		}
	}
	return false;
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
	// A parked car sleeps and would not react to the wheel changing. Chaos only
	// resets its sleep counter when it sees a sleeping body wake, so sleep first
	// in case the car is awake but about to sleep, then wake the body directly.
	// Movement->SetSleeping(false) would skip that reset.
	Movement->SetSleeping(true);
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
	UStaticMeshComponent* Component = this->*Part.Component;
	FVector Location = Component->GetComponentLocation();
	FRotator Rotation = Component->GetComponentRotation();
	if (Part.bSetDownBesideCar)
	{
		FindSetDownLocation(Component, Location, Rotation);
	}
	const FVector Velocity = GetMesh()->GetPhysicsLinearVelocity();
	if (!Part.bInterchangeable)
	{
		Component->SetWorldLocationAndRotation(Location, Rotation);
		ARoadsideVehiclePart::DropMesh(Component, Part.MassKg, Velocity);
		return true;
	}
	// Hand the mesh and condition to a separate actor, leaving this place empty.
	const FTransform SpawnTransform(Rotation, Location, Component->GetComponentScale());
	ARoadsideVehiclePart* LoosePart = GetWorld()->SpawnActorDeferred<ARoadsideVehiclePart>(
		ARoadsideVehiclePart::StaticClass(), SpawnTransform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!LoosePart)
	{
		return false;
	}
	LoosePart->InitializePart(PartType, Component->GetStaticMesh(), this->*Part.Condition);
	if (PartType == ERoadsideVehicleMountType::FuelTank)
	{
		LoosePart->InitializeFuel(FuelLitres, FuelLeakCondition, MaximumFuelLeakPerMinute);
		FuelLitres = 0.0f;
	}
	LoosePart->FinishSpawning(SpawnTransform);
	ARoadsideVehiclePart::DropMesh(LoosePart->GetPartMesh(), Part.MassKg, Velocity);
	Component->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetStaticMesh(nullptr);
	return true;
}

bool ARoadsideHatchback::PickUpPart(ERoadsideVehicleMountType PartType, ARoadsideCharacter* Carrier)
{
	if (!HasAuthority() || !Carrier || !CanPickUpPart(PartType))
	{
		return false;
	}
	ARoadsideVehiclePart::CarryMesh(this->*FindVehiclePart(PartType)->Component, Carrier);
	return true;
}

bool ARoadsideHatchback::PutDownPart(ERoadsideVehicleMountType PartType, bool bForce)
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	return HasAuthority() && Part && ARoadsideVehiclePart::PutDownMesh(this->*Part->Component, Part->MassKg, bForce);
}

bool ARoadsideHatchback::FitPart(ARoadsideVehiclePart* LoosePart)
{
	if (!HasAuthority() || !CanFitPart(LoosePart))
	{
		return false;
	}
	const FVehiclePart& Part = *FindVehiclePart(LoosePart->GetPartType());
	UStaticMeshComponent* Component = this->*Part.Component;
	if (!Component->AttachToComponent(GetPartParent(Part), FAttachmentTransformRules::SnapToTargetNotIncludingScale))
	{
		return false;
	}
	Component->SetRelativeTransform(FTransform::Identity);
	Component->SetStaticMesh(LoosePart->GetPartMesh()->GetStaticMesh());
	SetPartInstalledCollision(Component);
	this->*Part.Condition = LoosePart->GetCondition();
	if (Part.Type == ERoadsideVehicleMountType::FuelTank)
	{
		FuelLitres = LoosePart->GetFuelLitres();
	}
	LoosePart->Destroy();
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
	// Report impacts to NotifyHit for crash damage.
	GetMesh()->SetNotifyRigidBodyCollision(true);
	CreateGlowMaterials();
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
			// With dials the prompt goes in the corner, so that it does not cover them.
			if (!HasDials())
			{
				Dashboard = URoadsideVehiclePrompt::CreateFor(PlayerController);
			}
			if (URoadsideVehiclePrompt* CornerText = HasDials() ? VehiclePrompt : Dashboard)
			{
				CornerText->SetPlacement(FVector2D(0.03f, 0.95f), FVector2D(0.0f, 1.0f));
			}
			if (VehiclePrompt)
			{
				UpdateVehiclePrompt();
				GetWorldTimerManager().SetTimer(VehiclePromptTimer, this, &ARoadsideHatchback::UpdateVehiclePrompt, 0.2f, true);
			}
		}
	}

	if (IgnitionAction)
	{
		EnhancedInput->BindAction(IgnitionAction, ETriggerEvent::Started, this, &ARoadsideHatchback::PressIgnition);
		EnhancedInput->BindAction(IgnitionAction, ETriggerEvent::Completed, this, &ARoadsideHatchback::ReleaseIgnition);
		EnhancedInput->BindAction(IgnitionAction, ETriggerEvent::Canceled, this, &ARoadsideHatchback::ReleaseIgnition);
	}
	if (HeadlightsAction)
	{
		EnhancedInput->BindAction(HeadlightsAction, ETriggerEvent::Started, this, &ARoadsideHatchback::ToggleHeadlights);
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

bool ARoadsideHatchback::IsPartFitted(ERoadsideVehicleMountType PartType) const
{
	const FVehiclePart* Part = FindVehiclePart(PartType);
	const UStaticMeshComponent* Component = Part ? (this->*Part->Component).Get() : nullptr;
	// A carried part is attached to its carrier instead.
	return Component && Component->GetAttachParent() && Component->GetAttachParent()->GetOwner() == this;
}

bool ARoadsideHatchback::HasBatteryPower() const
{
	return IsPartFitted(ERoadsideVehicleMountType::Battery) && BatteryCondition > 0.0f;
}

bool ARoadsideHatchback::HasFuel() const
{
	return IsPartFitted(ERoadsideVehicleMountType::FuelTank) && FuelLitres > 0.0f;
}

bool ARoadsideHatchback::IsFuelTankFull() const
{
	return IsPartFitted(ERoadsideVehicleMountType::FuelTank) && FuelLitres >= FuelTankCapacity;
}

bool ARoadsideHatchback::CanRefuel() const
{
	return IsParkedAndUnoccupied() && IsPartFitted(ERoadsideVehicleMountType::FuelTank) && !IsFuelTankFull();
}

float ARoadsideHatchback::AddFuel(float Litres)
{
	if (!HasAuthority() || !CanRefuel())
	{
		return 0.0f;
	}
	const float Added = FMath::Clamp(Litres, 0.0f, FuelTankCapacity - FuelLitres);
	FuelLitres += Added;
	return Added;
}

FVector ARoadsideHatchback::GetFuelFillerLocation() const
{
	return FuelFiller->GetComponentLocation();
}

bool ARoadsideHatchback::CanEngineRun() const
{
	return IsPartFitted(ERoadsideVehicleMountType::Engine) && HasBatteryPower() && HasFuel();
}

bool ARoadsideHatchback::StartEngine()
{
	if (!HasAuthority() || !GetController() || !CanEngineRun())
	{
		return false;
	}
	bCranking = false;
	bEngineRunning = true;
	return true;
}

void ARoadsideHatchback::StopEngine()
{
	bCranking = false;
	bEngineRunning = false;
}

void ARoadsideHatchback::PressIgnition()
{
	if (IsEngineRunning())
	{
		StopEngine();
	}
	else if (HasAuthority() && CanEngineRun())
	{
		bCranking = true;
		CrankingProgress = 0.0f;
	}
	UpdateVehiclePrompt();
}

void ARoadsideHatchback::ReleaseIgnition()
{
	bCranking = false;
	UpdateVehiclePrompt();
}

void ARoadsideHatchback::CrankEngine(float DeltaSeconds)
{
	if (!bCranking)
	{
		return;
	}
	// How fast an almost flat battery or a worn-out engine cranks, compared with a new one.
	constexpr float FlatBatterySpeed = 0.25f;
	constexpr float WornEngineSpeed = 0.4f;
	const float Speed = FMath::Lerp(FlatBatterySpeed, 1.0f, BatteryCondition / 100.0f) * FMath::Lerp(WornEngineSpeed, 1.0f, EngineCondition / 100.0f);
	CrankingProgress += Speed * DeltaSeconds / FMath::Max(EngineStartTime, UE_KINDA_SMALL_NUMBER);
	SetPartCondition(ERoadsideVehicleMountType::Battery, BatteryCondition - CrankingBatteryDrainPerSecond * DeltaSeconds);
	if (!CanEngineRun())
	{
		// Usually the battery going flat during the attempt.
		bCranking = false;
	}
	else if (CrankingProgress >= 1.0f)
	{
		StartEngine();
	}
	if (!bCranking)
	{
		UpdateVehiclePrompt();
	}
}

void ARoadsideHatchback::ToggleHeadlights()
{
	bHeadlightsOn = !bHeadlightsOn;
	UpdateVehiclePrompt();
}

void ARoadsideHatchback::UpdateHeadlights(float DeltaSeconds)
{
	if (HasAuthority() && AreHeadlightsLit())
	{
		SetPartCondition(ERoadsideVehicleMountType::Battery, BatteryCondition - HeadlightBatteryDrainPerMinute * DeltaSeconds / 60.0f);
	}
	// Checked again because the battery may have just died. This does nothing when unchanged.
	const bool bLit = AreHeadlightsLit();
	LeftHeadlight->SetVisibility(bLit);
	RightHeadlight->SetVisibility(bLit);
	if (bGlowing != bLit)
	{
		bGlowing = bLit;
		for (UMaterialInstanceDynamic* Material : GlowMaterials)
		{
			Material->SetScalarParameterValue(TEXT("Glow"), bLit ? 1.0f : 0.0f);
		}
	}
}

void ARoadsideHatchback::CreateGlowMaterials()
{
	// Material slot names on the body and the needles. The materials set their own colour and brightness.
	const FName SlotNames[] = { TEXT("Headlamp"), TEXT("TailLamp"), TEXT("DialMark"), TEXT("DialWarning"), TEXT("DialNeedle") };
	UMeshComponent* const Components[] = { GetMesh(), SpeedNeedle, TemperatureNeedle, FuelNeedle, BatteryNeedle };
	for (UMeshComponent* Component : Components)
	{
		for (const FName SlotName : SlotNames)
		{
			const int32 Index = Component->GetMaterialIndex(SlotName);
			UMaterialInstanceDynamic* Material = Index != INDEX_NONE ? Component->CreateDynamicMaterialInstance(Index) : nullptr;
			if (Material)
			{
				GlowMaterials.Add(Material);
			}
		}
	}
}

bool ARoadsideHatchback::HasDials() const
{
	return SpeedNeedle->GetStaticMesh() != nullptr;
}

void ARoadsideHatchback::UpdateSteeringWheel()
{
	UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	if (!SteeringWheel->GetStaticMesh() || !Movement->PhysicsVehicleOutput())
	{
		return;
	}
	// A removed wheel does not steer, so follow whichever front wheel is turned most.
	float SteerAngle = 0.0f;
	for (int32 Index = 0; Index < FMath::Min(2, Movement->Wheels.Num()); ++Index)
	{
		const float Angle = Movement->Wheels[Index] ? Movement->Wheels[Index]->GetSteerAngle() : 0.0f;
		SteerAngle = FMath::Abs(Angle) > FMath::Abs(SteerAngle) ? Angle : SteerAngle;
	}
	// Roll turns it around its own middle and keeps the tilt set in the Blueprint.
	FRotator Rotation = SteeringWheel->GetRelativeRotation();
	Rotation.Roll = SteerAngle * SteeringWheelRatio;
	SteeringWheel->SetRelativeRotation(Rotation);
}

void ARoadsideHatchback::UpdateDials(float DeltaSeconds)
{
	if (!HasDials())
	{
		return;
	}
	// Moves a needle smoothly to its reading. Both ends match the marks drawn on the dial.
	auto MoveNeedle = [DeltaSeconds](UStaticMeshComponent* Needle, float Value, float Lowest, float Highest)
	{
		constexpr float Sweep = 270.0f;
		constexpr float NeedleSpeed = 6.0f;
		const float Target = Sweep * FMath::GetMappedRangeValueClamped(FVector2f(Lowest, Highest), FVector2f(0.0f, 1.0f), Value);
		FRotator Rotation = Needle->GetRelativeRotation();
		// Rounding can turn a needle at rest into almost a full circle.
		const float Current = FRotator::ClampAxis(Rotation.Roll);
		Rotation.Roll = FMath::FInterpTo(Current > (Sweep + 360.0f) / 2.0f ? 0.0f : Current, Target, DeltaSeconds, NeedleSpeed);
		Needle->SetRelativeRotation(Rotation);
	};
	const float SpeedKmh = FMath::Abs(CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->GetForwardSpeed()) * 0.036f;
	const bool bPower = HasBatteryPower();
	// The speed needle is driven by a cable. The others fall to the start of the dial without power.
	MoveNeedle(SpeedNeedle, SpeedKmh, 0.0f, 160.0f);
	MoveNeedle(TemperatureNeedle, bPower && IsPartFitted(ERoadsideVehicleMountType::Engine) ? EngineTemperature : 0.0f, 20.0f, 140.0f);
	MoveNeedle(FuelNeedle, bPower && IsFuelTankFitted() ? FuelLitres : 0.0f, 0.0f, FuelTankCapacity);
	MoveNeedle(BatteryNeedle, bPower ? BatteryCondition : 0.0f, 0.0f, 100.0f);
}

float ARoadsideHatchback::GetFuelLeakPerMinute() const
{
	// A removed tank leaks on its own.
	return IsPartFitted(ERoadsideVehicleMountType::FuelTank)
		? ARoadsideVehiclePart::CalculateFuelLeak(FuelLitres, FuelTankCondition, FuelLeakCondition, MaximumFuelLeakPerMinute) : 0.0f;
}

void ARoadsideHatchback::UpdateFuel(float DeltaSeconds)
{
	if (HasAuthority())
	{
		// A damaged tank leaks whether or not the car is in use.
		const float Used = IsEngineRunning() ? FuelUsePerMinute * GetEngineLoad() : 0.0f;
		FuelLitres = FMath::Max(FuelLitres - (Used + GetFuelLeakPerMinute()) * DeltaSeconds / 60.0f, 0.0f);
	}
}

float ARoadsideHatchback::GetEngineLoad() const
{
	constexpr float IdleLoad = 0.2f;
	// The brake input also drives the car in reverse.
	UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
	const float Throttle = FMath::Max(Movement->GetThrottleInput(), Movement->GetForwardSpeed() < -10.0f ? Movement->GetBrakeInput() : 0.0f);
	return FMath::Lerp(IdleLoad, 1.0f, Throttle * GetEnginePowerScale());
}

void ARoadsideHatchback::DrainBattery(float DeltaSeconds)
{
	if (HasAuthority() && IsEngineRunning())
	{
		SetPartCondition(ERoadsideVehicleMountType::Battery, BatteryCondition - BatteryDrainPerMinute * DeltaSeconds / 60.0f);
	}
}

void ARoadsideHatchback::WearAirFilter(float DeltaSeconds)
{
	// Only driving under power draws in dust, so ignore a car standing still or creeping.
	const bool bMoving = GetMesh()->GetPhysicsLinearVelocity().SizeSquared() > FMath::Square(140.0f);
	if (HasAuthority() && IsEngineRunning() && bMoving && IsPartFitted(ERoadsideVehicleMountType::AirFilter))
	{
		SetPartCondition(ERoadsideVehicleMountType::AirFilter, AirFilterCondition - AirFilterWearPerMinute * DeltaSeconds / 60.0f);
	}
}

float ARoadsideHatchback::GetEnginePowerScale() const
{
	const float Condition = IsPartFitted(ERoadsideVehicleMountType::AirFilter) ? AirFilterCondition : 0.0f;
	const float FilterScale = FMath::Lerp(MinimumAirFilterPower, 1.0f, Condition / 100.0f);
	const float EngineScale = FMath::Lerp(WornEnginePower, 1.0f, EngineCondition / 100.0f);
	// Below about 13% the car cannot pull away on flat ground. Several faults at
	// once should make it crawl, not strand it.
	constexpr float LowestDrivablePower = 0.18f;
	return FMath::Max(FilterScale * EngineScale * (bEngineOverheated ? OverheatedEnginePower : 1.0f), LowestDrivablePower);
}

void ARoadsideHatchback::WearEngine(float DeltaSeconds)
{
	if (HasAuthority() && IsEngineRunning() && bEngineOverheated)
	{
		SetPartCondition(ERoadsideVehicleMountType::Engine, EngineCondition - OverheatedEngineWearPerMinute * DeltaSeconds / 60.0f);
	}
}

void ARoadsideHatchback::UpdateEngineTemperature(float DeltaSeconds)
{
	if (!HasAuthority())
	{
		return;
	}
	constexpr float OutsideTemperature = 20.0f;
	constexpr float NormalTemperature = 90.0f;
	// Extra heat at full throttle with no cooling at all.
	constexpr float UncooledExtraHeat = 70.0f;
	constexpr float OverheatTemperature = 120.0f;
	constexpr float RecoverTemperature = 110.0f;
	// An engine that is off cools more slowly than a running one changes temperature.
	constexpr float EngineOffTimeScale = 5.0f;

	float TargetTemperature = OutsideTemperature;
	float ChangeTime = EngineHeatingTime * EngineOffTimeScale;
	if (IsEngineRunning())
	{
		const float Cooling = IsPartFitted(ERoadsideVehicleMountType::Radiator) ? RadiatorCondition / 100.0f : 0.0f;
		TargetTemperature = NormalTemperature + UncooledExtraHeat * (1.0f - Cooling) * GetEngineLoad();
		ChangeTime = EngineHeatingTime;
	}
	EngineTemperature = FMath::Lerp(TargetTemperature, EngineTemperature, FMath::Exp(-DeltaSeconds / FMath::Max(ChangeTime, 1.0f)));
	// Separate limits stop the engine flicking in and out of overheating.
	bEngineOverheated = EngineTemperature >= (bEngineOverheated ? RecoverTemperature : OverheatTemperature);
}

void ARoadsideHatchback::NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved,
	FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit)
{
	Super::NotifyHit(MyComp, Other, OtherComp, bSelfMoved, HitLocation, HitNormal, NormalImpulse, Hit);
	// Bumping into a person does not damage the car.
	if (!HasAuthority() || MyComp != GetMesh() || Cast<ACharacter>(Other))
	{
		return;
	}
	// Speed change along the car's length. Ignoring the rest keeps landings and
	// side impacts from damaging parts at the front and back.
	const float ImpactSpeed = FMath::Abs(FVector::DotProduct(NormalImpulse, GetMesh()->GetForwardVector())) / GetMesh()->GetMass() * 0.036f;
	const float Damage = (ImpactSpeed - CrashDamageMinimumSpeed) * CrashDamagePerKmh;
	// The impulse can point either way depending on which body Chaos lists first,
	// so use the hit position to tell front from back.
	const bool bFrontHit = GetMesh()->GetComponentTransform().InverseTransformPosition(HitLocation).X > 0.0f;
	const ERoadsideVehicleMountType PartType = bFrontHit ? ERoadsideVehicleMountType::Radiator : ERoadsideVehicleMountType::FuelTank;
	float Condition = 0.0f;
	if (Damage > 0.0f && IsPartFitted(PartType) && GetPartCondition(PartType, Condition))
	{
		SetPartCondition(PartType, Condition - Damage);
	}
}

void ARoadsideHatchback::UpdateEnginePower()
{
	const float PowerScale = GetEnginePowerScale();
	if (GetController() && !FMath::IsNearlyEqual(PowerScale, AppliedEnginePowerScale, 0.001f))
	{
		// This changes only the running physics copy, so EngineSetup keeps the full value.
		UChaosWheeledVehicleMovementComponent* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement());
		Movement->SetMaxEngineTorque(Movement->EngineSetup.MaxTorque * PowerScale);
		AppliedEnginePowerScale = PowerScale;
	}
}

void ARoadsideHatchback::UpdateReverseAsBrake()
{
	// Chaos turns the brake input into reverse throttle at a standstill. Without
	// a running engine it must only brake.
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->bReverseAsBrake = IsEngineRunning();
}

void ARoadsideHatchback::ThrottleInput(const FInputActionValue& Value)
{
	UpdateReverseAsBrake();
	// This runs every frame while held, so stopping the engine cuts the throttle at once.
	const float Throttle = IsEngineRunning() ? FMath::Clamp(Value.Get<float>(), 0.0f, 1.0f) : 0.0f;
	CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->SetThrottleInput(Throttle);
}

void ARoadsideHatchback::BrakeReverseInput(const FInputActionValue& Value)
{
	UpdateReverseAsBrake();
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

FText ARoadsideHatchback::GetDashboardText() const
{
	constexpr float LowFuel = 5.0f;
	constexpr float HotTemperature = 105.0f;
	constexpr float LowBattery = 15.0f;
	const FText NoReading = INVTEXT("--");
	const FText Low = NSLOCTEXT("RoadsideVehicle", "ReadingLow", " (low)");
	const FText Hot = NSLOCTEXT("RoadsideVehicle", "ReadingHot", " (hot)");
	const float SpeedKmh = FMath::Abs(CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovement())->GetForwardSpeed()) * 0.036f;
	FText Fuel = NoReading;
	FText Temperature = NoReading;
	FText Battery = NoReading;
	if (HasBatteryPower())
	{
		// Round fuel and battery up, as elsewhere, so that only an empty one shows 0.
		if (IsFuelTankFitted())
		{
			Fuel = FText::Format(NSLOCTEXT("RoadsideVehicle", "FuelReading", "{0} / {1} L{2}"), FText::AsNumber(FMath::CeilToInt(FuelLitres)),
				FText::AsNumber(FMath::RoundToInt(FuelTankCapacity)), FuelLitres < LowFuel ? Low : FText::GetEmpty());
		}
		if (IsPartFitted(ERoadsideVehicleMountType::Engine))
		{
			Temperature = FText::Format(NSLOCTEXT("RoadsideVehicle", "TemperatureReading", "{0} C{1}"),
				FText::AsNumber(FMath::RoundToInt(EngineTemperature)), EngineTemperature >= HotTemperature ? Hot : FText::GetEmpty());
		}
		Battery = FText::Format(NSLOCTEXT("RoadsideVehicle", "BatteryReading", "{0}%{1}"),
			FText::AsNumber(FMath::CeilToInt(BatteryCondition)), BatteryCondition < LowBattery ? Low : FText::GetEmpty());
	}
	return FText::Format(NSLOCTEXT("RoadsideVehicle", "Dashboard", "{0} km/h\nFuel: {1}\nEngine: {2}\nBattery: {3}"),
		FText::AsNumber(FMath::RoundToInt(SpeedKmh)), Fuel, Temperature, Battery);
}

void ARoadsideHatchback::UpdateVehiclePrompt()
{
	if (Dashboard)
	{
		Dashboard->SetPrompt(GetDashboardText());
	}
	if (!VehiclePrompt)
	{
		return;
	}
	TArray<FText> Lines;
	if (!HasBatteryPower())
	{
		Lines.Add(IsPartFitted(ERoadsideVehicleMountType::Battery) ? NSLOCTEXT("RoadsideVehicle", "BatteryDead", "Battery dead") : NSLOCTEXT("RoadsideVehicle", "NoBattery", "No battery"));
	}
	if (!HasFuel())
	{
		Lines.Add(IsPartFitted(ERoadsideVehicleMountType::FuelTank) ? NSLOCTEXT("RoadsideVehicle", "OutOfFuel", "Out of fuel") : NSLOCTEXT("RoadsideVehicle", "NoFuelTank", "No fuel tank"));
	}
	else if (GetFuelLeakPerMinute() > 0.0f)
	{
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "FuelLeaking", "Fuel leaking"));
	}
	if (!IsPartFitted(ERoadsideVehicleMountType::Engine))
	{
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "NoEngine", "No engine"));
	}
	else if (bEngineOverheated)
	{
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "EngineOverheating", "Engine overheating"));
	}
	FVector ExitPosition;
	const bool bCanExit = FindExitPosition(ExitPosition);
	if (bCranking)
	{
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "StartingEngine", "Starting..."));
	}
	else if (!IsEngineRunning() && CanEngineRun())
	{
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "StartEngine", "[Hold R] Start engine"));
	}
	else if (IsEngineRunning() && bCanExit)
	{
		// Keep the view clear while driving.
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "StopEngine", "[R] Stop engine"));
	}
	if (bCanExit)
	{
		// Shows the switch even without power, so it is clear what will happen once power returns.
		Lines.Add(bHeadlightsOn ? NSLOCTEXT("RoadsideVehicle", "HeadlightsOff", "[L] Turn headlights off") : NSLOCTEXT("RoadsideVehicle", "HeadlightsOn", "[L] Turn headlights on"));
		Lines.Add(NSLOCTEXT("RoadsideVehicle", "Exit", "[E] Exit vehicle"));
	}
	VehiclePrompt->SetPrompt(FText::Join(FText::FromString(TEXT("\n")), Lines));
}

void ARoadsideHatchback::ClearVehiclePrompt()
{
	GetWorldTimerManager().ClearTimer(VehiclePromptTimer);
	if (VehiclePrompt)
	{
		VehiclePrompt->RemoveFromParent();
		VehiclePrompt = nullptr;
	}
	if (Dashboard)
	{
		Dashboard->RemoveFromParent();
		Dashboard = nullptr;
	}
}

void ARoadsideHatchback::UnPossessed()
{
	// Getting out switches the engine off.
	StopEngine();
	RemoveVehicleMapping();
	ClearDrivingInput();
	Super::UnPossessed();
}

void ARoadsideHatchback::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	RemoveVehicleMapping();
	Super::EndPlay(EndPlayReason);
}
