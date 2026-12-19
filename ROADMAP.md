# Roadside – Development Roadmap

## Project vision

A first-person 3D survival driving sandbox inspired by Pacific Drive, Jalopy and The Long Drive.

The game centres around a single modular vehicle that the player maintains, repairs, upgrades and customises. The car is the heart of the experience and should feel like something the player genuinely owns and cares about.

The visual direction is stylised, with inspiration from Firewatch: warm colours, soft lighting, painterly environments and relatively low-detail assets.

### Vehicle direction

The starting vehicle is a generic, fictional 1980s–90s hatchback. It is front-engine, front-wheel drive, slightly battered and worn, but functional. It must not directly resemble a real-world licensed vehicle. Handling should feel weighty and believable, but forgiving and accessible.

### Core design principles

- Simplified realism rather than punishing simulation.
- Physical, satisfying interactions.
- Driving should be enjoyable, not a chore.
- The vehicle is the player's primary lifeline and safe haven.
- Develop the car before developing the world.
- Keep gameplay systems modular and maintainable.

## Stage 1 – Drivable vehicle

**Objective** Create a vehicle that feels enjoyable to drive in a basic test environment.

### Milestones

1. Create a simple vehicle using Unreal's Chaos Vehicles system.
2. Implement acceleration, braking, steering and reversing.
3. Tune suspension and handling for forgiving, semi-realistic driving.
4. Implement first-person character movement around the vehicle.
5. Allow the player to enter and exit the vehicle.
6. Switch between walking and driving camera perspectives.
7. Add basic vehicle interaction prompts.
8. Create a simple test environment with flat terrain and a road.

### Completion criteria

- The player can walk around the vehicle.
- The player can enter and exit it reliably.
- The vehicle drives, steers, brakes and reverses.
- Handling feels weighty but approachable.
- The vehicle behaves consistently in the test environment.

## Stage 2 – Modular vehicle structure

**Objective** Make the vehicle consist of individually attachable and detachable components.

### Milestones

1. Establish a modular vehicle component architecture.
2. Create attachment points for vehicle components.
3. Separate doors, bonnet, boot and wheels into individual components.
4. Allow cosmetic components to be detached.
5. Allow components to be reattached to their correct positions.
6. Ensure detached components can exist independently in the world.
7. Ensure the vehicle remains functional when components are missing.

### Completion criteria

- Individual body panels can be removed and replaced.
- Wheels can be detached and reinstalled.
- Components attach to their intended positions.
- The vehicle correctly reflects its installed components.

## Stage 3 – Mechanical parts system

**Objective** Introduce functional vehicle components that affect performance.

### Initial components

- Engine block
- Fuel tank
- Air filter
- Radiator / cooler
- Battery

### Milestones

1. Create a reusable mechanical component system.
2. Give each component a condition value.
3. Implement damage and degradation.
4. Implement component removal and replacement.
5. Introduce gameplay effects for damaged or missing components.
6. Ensure component condition is preserved when removed.
7. Ensure installed components affect the vehicle appropriately.

### Examples

- Damaged air filter reduces engine performance.
- Damaged radiator causes overheating.
- Damaged battery affects starting.
- Damaged fuel tank causes fuel loss.
- Damaged engine reduces vehicle performance.

### Completion criteria

- Each component has its own condition.
- Damage produces noticeable gameplay consequences.
- Replacing a damaged component restores the relevant functionality.

## Stage 4 – Physical installation and interaction

**Objective** Make vehicle maintenance a physical first-person experience.

### Milestones

1. Create an interaction system for nearby objects.
2. Allow the player to pick up mechanical components.
3. Allow the player to carry one component at a time.
4. Identify valid attachment points when approaching the vehicle.
5. Display installation prompts.
6. Allow components to snap into their correct positions.
7. Allow installed components to be removed again.
8. Handle invalid installation attempts.

### Completion criteria

- The player can pick up a battery or air filter.
- The player can approach the appropriate location on the car.
- The component snaps into place when installed.
- The component's condition and identity are preserved.

Interactions should be straightforward and satisfying, without complicated tool minigames.

## Stage 5 – Cosmetic customisation

**Objective** Allow players to personalise their vehicle.

### Milestones

1. Implement interchangeable doors.
2. Implement interchangeable bonnet and body panels.
3. Implement interchangeable wheels.
4. Introduce vehicle paint and colour customisation.
5. Ensure cosmetic components can be removed and replaced.
6. Ensure cosmetic changes persist.

### Completion criteria

- Players can change the appearance of their vehicle.
- Cosmetic components can be physically removed and installed.
- Customisation does not unnecessarily interfere with vehicle physics.

## Stage 6 – Basic vehicle interactions

**Objective** Introduce the essential systems needed to operate and maintain the vehicle.

### Milestones

1. Ignition and engine starting.
2. Engine shutdown.
3. Headlights and lighting controls.
4. Fuel consumption.
5. Fuel level monitoring.
6. Refuelling using physical fuel containers.
7. Prevent the vehicle from operating when essential components are missing or unusable.

### Completion criteria

- The vehicle requires fuel.
- The engine can be started and stopped.
- Headlights function.
- The player can refuel the vehicle.
- Mechanical component condition affects operation.

## Later development – Not currently in scope

These features should be considered after the initial vehicle systems are working.

- Survival mechanics.
- Abandoned buildings and outposts.
- Scavenging and loot.
- World generation and road networks.
- Weather and environmental effects.
- Horror mechanics and threats.
- Story and lore.
- Progression and upgrades.
- Garage or workshop environments.

## Technical development rules

- Develop incrementally, one feature at a time.
- Inspect existing functionality before making changes.
- Avoid unnecessary refactoring.
- Keep C++ and Blueprint responsibilities organised.
- Prefer reusable systems over duplicated functionality.
- Do not introduce complicated architecture prematurely.
- Test every feature in Unreal before moving on.
- Use Git commits to preserve working milestones.
- Document important implementation decisions.
- Do not purchase assets or plugins without first considering free alternatives.

**The immediate priority is Stage 1: a working, enjoyable vehicle in an empty test environment.**
