#include "RoadsideVehiclePart.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "RoadsideCharacter.h"
#include "RoadsideHatchback.h"

ARoadsideVehiclePart::ARoadsideVehiclePart()
{
	// Only a loose fuel tank needs to tick, to leak.
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	PartMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PartMesh"));
	PartMesh->SetMobility(EComponentMobility::Movable);
	SetRootComponent(PartMesh);
}

void ARoadsideVehiclePart::InitializePart(ERoadsideVehicleMountType InType, UStaticMesh* InMesh, float InCondition)
{
	PartType = InType;
	PartMesh->SetStaticMesh(InMesh);
	Condition = FMath::Clamp(InCondition, 0.0f, 100.0f);
}

void ARoadsideVehiclePart::InitializeFuel(float InLitres, float InLeakCondition, float InMaximumLeakPerMinute)
{
	FuelLitres = InLitres;
	FuelLeakCondition = InLeakCondition;
	MaximumFuelLeakPerMinute = InMaximumLeakPerMinute;
}

float ARoadsideVehiclePart::CalculateFuelLeak(float Litres, float TankCondition, float LeakCondition, float MaximumLeakPerMinute)
{
	if (Litres <= 0.0f || TankCondition >= LeakCondition)
	{
		return 0.0f;
	}
	return MaximumLeakPerMinute * (1.0f - TankCondition / LeakCondition);
}

void ARoadsideVehiclePart::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (HasAuthority())
	{
		const float Leak = CalculateFuelLeak(FuelLitres, Condition, FuelLeakCondition, MaximumFuelLeakPerMinute);
		FuelLitres = FMath::Max(FuelLitres - Leak * DeltaSeconds / 60.0f, 0.0f);
	}
}

void ARoadsideVehiclePart::BeginPlay()
{
	Super::BeginPlay();
	SetActorTickEnabled(PartType == ERoadsideVehicleMountType::FuelTank);
	if (PartMesh->GetStaticMesh())
	{
		DropMesh(PartMesh, GetMassKg(), FVector::ZeroVector);
	}
}

float ARoadsideVehiclePart::GetMassKg() const
{
	return ARoadsideHatchback::GetPartMass(PartType);
}

FText ARoadsideVehiclePart::GetPartDisplayName() const
{
	return ARoadsideHatchback::FormatPartName(PartType, Condition, FuelLitres);
}

bool ARoadsideVehiclePart::CanPickUp() const
{
	return IsMeshLoose(PartMesh);
}

bool ARoadsideVehiclePart::PickUp(ARoadsideCharacter* Carrier)
{
	if (!HasAuthority() || !Carrier || !CanPickUp())
	{
		return false;
	}
	CarryMesh(PartMesh, Carrier);
	return true;
}

bool ARoadsideVehiclePart::PutDown(bool bForce)
{
	return HasAuthority() && PutDownMesh(PartMesh, GetMassKg(), bForce);
}

bool ARoadsideVehiclePart::IsInSight(const FVector& Start, const FVector& End, const AActor* Observer, float& OutDistance) const
{
	FCollisionQueryParams Params(SCENE_QUERY_STAT(LoosePartInteraction), false, Observer);
	FHitResult PartHit;
	if (!PartMesh->GetStaticMesh() || !PartMesh->LineTraceComponent(PartHit, Start, End, Params))
	{
		return false;
	}
	OutDistance = PartHit.Distance;
	Params.AddIgnoredActor(this);
	for (TActorIterator<ARoadsideHatchback> It(GetWorld()); It; ++It)
	{
		Params.AddIgnoredActor(*It);
	}
	FHitResult Obstruction;
	return !GetWorld()->LineTraceSingleByChannel(Obstruction, Start, PartHit.ImpactPoint, ECC_Visibility, Params);
}

bool ARoadsideVehiclePart::IsMeshLoose(const UStaticMeshComponent* Mesh)
{
	return Mesh && Mesh->GetStaticMesh() && !Mesh->GetAttachParent() && Mesh->IsSimulatingPhysics();
}

ARoadsideCharacter* ARoadsideVehiclePart::GetMeshCarrier(const UStaticMeshComponent* Mesh)
{
	return Mesh && Mesh->GetAttachParent() ? Cast<ARoadsideCharacter>(Mesh->GetAttachParent()->GetOwner()) : nullptr;
}

void ARoadsideVehiclePart::DropMesh(UStaticMeshComponent* Mesh, float MassKg, const FVector& Velocity)
{
	Mesh->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Mesh->SetCollisionProfileName(TEXT("PhysicsActor"));
	// Installed panels ignore most channels. Restore blocking explicitly before
	// enabling simulation so detached panels can contact the ground.
	Mesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	Mesh->SetCollisionObjectType(ECC_PhysicsBody);
	Mesh->SetCollisionResponseToAllChannels(ECR_Block);
	// Avoid overlapping the chassis as the panel starts falling.
	Mesh->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
	// Prevent thin panels from tunnelling through the road as they fall.
	Mesh->SetUseCCD(true);
	Mesh->SetSimulatePhysics(true);
	Mesh->WakeAllRigidBodies();
	Mesh->SetMassOverrideInKg(NAME_None, MassKg, true);
	Mesh->SetPhysicsLinearVelocity(Velocity);
}

FTransform ARoadsideVehiclePart::GetCarryTransform(const UStaticMeshComponent* Mesh)
{
	const FBoxSphereBounds Bounds = Mesh->GetStaticMesh()->GetBounds();
	const FVector Scale = Mesh->GetComponentScale();
	const FVector Extent = Bounds.BoxExtent * Scale.GetAbs();
	const bool bTurn = Extent.X > Extent.Y;
	const FQuat Rotation = FRotator(0.0f, bTurn ? 90.0f : 0.0f, 0.0f).Quaternion();
	// Relative to the middle of the character's capsule, which is 34 cm in radius.
	const FVector Centre(50.0f + (bTurn ? Extent.Y : Extent.X), 0.0f, 35.0f - Extent.Z);
	return FTransform(Rotation, Centre - Rotation.RotateVector(Bounds.Origin * Scale));
}

void ARoadsideVehiclePart::CarryMesh(UStaticMeshComponent* Mesh, ARoadsideCharacter* Carrier)
{
	Mesh->SetSimulatePhysics(false);
	// Without collision the part cannot push the player or the car around.
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	const FTransform CarryTransform = GetCarryTransform(Mesh);
	Mesh->AttachToComponent(Carrier->GetRootComponent(), FAttachmentTransformRules::KeepWorldTransform);
	Mesh->SetRelativeLocationAndRotation(CarryTransform.GetLocation(), CarryTransform.GetRotation());
}

bool ARoadsideVehiclePart::PutDownMesh(UStaticMeshComponent* Mesh, float MassKg, bool bForce)
{
	const ARoadsideCharacter* Carrier = GetMeshCarrier(Mesh);
	if (!Carrier)
	{
		return false;
	}
	const FTransform CarryTransform = GetCarryTransform(Mesh);
	const FBoxSphereBounds Bounds = Mesh->GetStaticMesh()->GetBounds();
	const FVector Scale = Mesh->GetComponentScale();
	const FCollisionShape Shape = FCollisionShape::MakeBox(Bounds.BoxExtent * Scale.GetAbs());
	const FCollisionQueryParams Params(SCENE_QUERY_STAT(PartPutDown), false, Carrier);
	const UWorld* World = Carrier->GetWorld();
	const FVector Middle = Carrier->GetActorLocation();
	// Try straight ahead first, then turn further away on alternating sides.
	for (const float Yaw : { 0.0f, 45.0f, -45.0f, 90.0f, -90.0f, 135.0f, -135.0f, 180.0f })
	{
		const FTransform Facing(FRotator(0.0f, Carrier->GetActorRotation().Yaw + Yaw, 0.0f), Middle);
		const FQuat Rotation = Facing.GetRotation() * CarryTransform.GetRotation();
		const FVector Location = Facing.TransformPosition(CarryTransform.GetLocation());
		const FVector Centre = Location + Rotation.RotateVector(Bounds.Origin * Scale);
		FHitResult Wall;
		if (!World->LineTraceSingleByChannel(Wall, Middle, Centre, ECC_PhysicsBody, Params)
			&& !World->OverlapBlockingTestByChannel(Centre, Rotation, ECC_PhysicsBody, Shape, Params))
		{
			Mesh->SetWorldLocationAndRotation(Location, Rotation);
			DropMesh(Mesh, MassKg, FVector::ZeroVector);
			return true;
		}
	}
	if (bForce)
	{
		DropMesh(Mesh, MassKg, FVector::ZeroVector);
	}
	return bForce;
}
