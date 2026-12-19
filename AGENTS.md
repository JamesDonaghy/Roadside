# Roadside development conventions

## Direction

Read `PROJECT_STATUS.md` and `ROADMAP.md` before making changes. Roadside is a first-person driving survival sandbox. The vehicle is the player's lifeline. Develop the car before the world.

The starting car is a fictional, slightly battered but functional 1980s–90s hatchback. It has a front engine and front-wheel drive. Avoid direct resemblance to licensed vehicles. Aim for weighty, believable and forgiving handling.

## Working practices

- Inspect existing code, configuration and relevant assets before changing them. Preserve existing functionality and unrelated work.
- Implement one small feature at a time. Stay within the requested milestone and avoid premature architecture or unrelated refactoring.
- Prefer straightforward, reusable C++ systems. Use Blueprints for asset configuration, presentation and tuning where appropriate. Keep responsibilities clear and avoid duplicated logic.
- Follow Unreal naming conventions and the existing module layout. Introduce new modules or directory reorganizations only when there is a concrete need.
- Use consistent asset prefixes such as `BP_`, `IA_` and `IMC_`. Keep generated build files and caches out of source control.
- Consider free alternatives before proposing paid assets or plugins. Do not purchase them without approval.
- Test each feature in Unreal before advancing. If editor testing is unavailable, report that limitation and provide steps to test it.
- Document important decisions and update `PROJECT_STATUS.md` as functionality changes. Preserve the roadmap's scope and milestone order unless the user changes direction.
- Suggest a focused Git commit message for each implementation task. Do not commit unless asked.

## Validation and handoff

For implementation tasks, provide a short explanation of decisions and new systems, build instructions, manual testing steps and a suggested Git commit message. Use the `RoadsideEditor` target for editor builds and verify the intended map in Play in Editor. Do not claim runtime validation without running it.
