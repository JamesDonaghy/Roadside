# Car design plan

A plan for replacing the stand-in hatchback with the car the game is about. The user has approved the decisions and all seven steps. Each later step needs approval before it starts.

## Goal

A car the player recognises, looks after and feels safe in. It should look worn but cared for, and its removable parts should look like real parts rather than boxes.

Most of the game is seen from inside the car or from arm's length around it. The interior, the engine bay and the door edges therefore matter more than how the car looks from far away. The stand-in has no interior at all.

## Decisions

All four are approved. They keep the most existing work.

| Question | Decision | Why |
|---|---|---|
| How many doors? | Keep four doors and a rear hatch | All four doors already work as separate parts. A three-door car would need code changes and gives the player fewer parts. |
| What size? | Keep today's size and wheel positions | You have already approved how the stand-in handles, and that should mostly carry over. |
| How detailed? | Grounded and weathered, with solid, slightly simplified shapes | The user prefers the feel of Pacific Drive's vehicle to the earlier Firewatch direction. |
| Who makes the model? | Claude builds a rough version with Blender scripts, then you choose how to finish it | See [How the model gets made](#how-the-model-gets-made). |

## Look

A fictional late-1980s four-door hatchback that has been kept running by hand. The visual language takes inspiration from Pacific Drive, adapted to a smaller car. This applies to the car. The roadmap's direction for the world has not changed.

**What we borrow, as general ideas**

- **Believable and heavy:** real proportions, thick panels, visible gaps and fixings. Slightly simplified, not cartoonish.
- **Worn by use:** faded paint, grime low on the body, rust where water sits, and scuffs where hands and roads touch it.
- **Repaired, not restored:** a door from another car, a bolted metal patch, parts that do not match but clearly work.
- **Practical:** chunky black bumpers and wheel arches, steel wheels and simple lamps. Everything looks as if it could be unbolted.
- **A safe place in a hostile world:** muted colours outside, with warm light from the lamps and, later, the dashboard.

**Our car**

- **Shape:** short and upright, with a flat bonnet, a steep rear hatch and wheels close to the corners. Clearly a small hatchback, never an estate or station wagon.
- **Front:** two rectangular lamps in one dark panel, a plain slatted grille and a thick bumper. No badge.
- **Colour:** muted, faded teal, with one cream door and one bare metal patch.
- **Inside:** dark plastic dashboard, simple round dials, thin steering wheel and worn cloth seats.

**What we avoid**

- Copying Pacific Drive's car: no station wagon body, wood-effect panels, or its particular colours, equipment, symbols or layout.
- Looking like one real model. Before a shape is approved, compare its front, side and rear with common hatchbacks of the period. Change anything that points to a single car, especially the grille and lamps, the rear pillar and the tail lamps.

## Size

Measured from the current assets. The origin is on the ground, in the middle of the car, with X forward, Y right and Z up.

| Measurement | Now | New car | Rough shape |
|---|---|---|---|
| Length, bumper to bumper | 421 cm | About the same | 426 cm |
| Body width | 150 cm | 150 to 160 cm | 160 cm, 189 cm across the mirrors |
| Height | 166 cm | 145 to 166 cm | 145 cm |
| Front to rear wheel centres | 260 cm | Keep | 260 cm |
| Left to right wheel centres | 154 cm | Keep | 154 cm |
| Wheel size | 58 cm across, 17 cm wide | Keep | Same |
| Driver's eye position | X -5, Y -35, Z 140 | Set once the seat exists | Too high for the lower roof: about Z 118 to start with |

The driver sits on the left.

## Parts

Every part that can come off today stays, as its own model:

- **Outside:** bonnet, four doors, rear hatch, four wheels.
- **Under the bonnet:** battery, air filter, radiator, engine.
- **In the boot:** fuel tank. A real one sits under the car, but keeping it in the boot means it stays easy to reach.

New pieces that stay fixed to the car at first: seats, dashboard, steering wheel, lamps, bumpers, grille and mirrors.

Taking a part off must show something believable behind it: a door opening into the cabin, a boot, an engine bay with room for each part, and a hub behind each wheel. Doors need an inner side too, because the player carries them.

## What carries over

A test confirmed that part positions, the driver's view, headlights and fuel cap can be moved in a Blueprint without code changes.

| Carries over as it is | Set again in the new Blueprint | Needs a small code change |
|---|---|---|
| Removing, carrying, fitting and swapping parts | Part models and positions | Places where removed mechanical parts are set down, if the size changes |
| Engine starting, stalling, battery, fuel, heat and wear | Driver's view and headlight positions | Where the player stands after getting out (190 cm to the side), if the width changes |
| Crash damage | Fuel cap position | Dials and a turning steering wheel |
| Refuelling and dashboard readings | Collision shape | Glowing headlamps and tail lights |
| Controls and prompts | Centre of mass and suspension, if they need it | |

The new model must also follow these rules, or the car will not work:

- Wheel bones named `wheel_fl`, `wheel_fr`, `wheel_rl` and `wheel_rr`, under one upright chassis bone.
- The origin stays in the middle of the car, because crash damage uses it to tell front from back.
- Each removable part has its own simple collision, so it can lie on the ground.

The stand-in uses one box for the whole body's collision. The new car should use a few simple shapes that follow the bonnet, cabin and boot.

## How the model gets made

| Option | Good | Bad |
|---|---|---|
| Claude, using Blender scripts | Free, original, quick to change, fits the code from the start | Good for clean, simple shapes. Weaker at curves, fine detail and painted wear. |
| You, in Blender | Full control over the look | Takes your time and modelling practice |
| A free or bought model | Most detail soonest | Needs a licence that allows it, must not copy a real car, and usually has to be cut into parts and given an interior |

**Recommendation:** Claude builds the rough version, so size, view and parts can be tested in the game first. Then decide who adds the detail, using something you have already driven.

The tools are already here. Blender is installed, and the Blender Python module used for the stand-in is still in `Intermediate/VehicleTools`. That folder is not in Git and can be cleared, in which case the module needs installing again. Models should be saved as normal `.blend` files in `ArtSource/Vehicle`, so you can open and change them yourself.

## Steps

The stand-in stays working until you agree to remove it. The new car gets its own folder and Blueprint, so each step can be tested beside it.

1. **Rough shape.** Simple outside shape with the right size, wheels and lamps, shown in pictures from every side. *Done when you like the shape.* Done and approved. Pictures and the model are in `ArtSource/Vehicle/RoughShape/`, made by `Tools/Vehicle/create_car_rough_shape.py`.
2. **Drivable rough car.** Separate panels and wheels, collision and the new Blueprint. The driver's view, exit points, lamps and part positions move to suit the lower body. *Done when it drives like the stand-in and every part comes off and goes back.* Done. It is `BP_RoadsideCar` in `Content/Vehicle/Car`.
3. **Interior.** Cabin, seats, dashboard and steering wheel, with the driver's view set. *Done when driving from the seat feels right.* Done.
4. **Engine bay and boot.** New models for the five mechanical parts, with room for each. *Done when every part can be seen, reached and swapped.* Done.
5. **Working details.** Dials replace the on-screen readings, the steering wheel turns, and headlamps and tail lights glow. This is several small tasks. Done. Brake lights, reversing lights and indicators are not included.
6. **Switch over.** The test map and spare parts use the new car. The stand-in is removed only after you agree. Done. The stand-in is still in the project and parked beside the new car.
7. **Finish.** Final shapes, materials, faded paint, rust and the odd-coloured door. Paint gets a colour setting, ready for Stage 5. Built, waiting for the user's test. The colour is **Colour** in `MI_Car_Paint`.

Stage 5 follows, starting with doors that swap between cars.

## Not part of this plan

- A roof rack. The user likes it as a later update, as a part that can be attached and removed. The rough shape has a sketch of one.

Opening doors on hinges, breaking glass, bending panels, sounds, storage, a second type of car, and choosing paint colours in the game.

## Risks

- **It drives differently.** Keep the wheel positions, weight and centre of mass, and compare both cars on the test road.
- **The pillars or dashboard block the view.** Test the view in step 3, before adding detail.
- **It takes too long to look good.** The rough car is fully playable after step 4, so the final look can wait without blocking other work.
- **It looks like a real car.** Compare it at step 1 and again before step 7 is finished.
