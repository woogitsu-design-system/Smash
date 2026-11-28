# Godot physics starter — not a finished game

Open `project.godot` in Godot 4.6 or later (pin a tested version). Import GLB assets. Press F6 on `scenes/physics_slice.tscn` or F5. Desktop: press/drag and release. Mobile: touch/drag/release. Restart button reloads the scene. The tower and projectile are true RigidBody3D objects. The starter has one data-driven layout, placeholder deck, no final scenery, no audio, no trajectory guide, no breakage, no pause, no persistent save and no complete progression. `economy_rules.gd` is an isolated reference, not wired to gameplay. Before any claim of completion, import and parse the project, test on a physical device, correct any errors, validate the tower's physical stability and replace or refine the blockout assets. No Godot binary was present in the packaging environment, so neither import nor runtime has been tested. Read the design docs before extending this scene.

## First steps for coding model
1. Verify runtime version and run import/headless syntax checks; fix all errors.
2. Test tower stability before shots, tune camera/shot physics and collision volumes; add proper settling/goal evaluation and pause.
3. Split the cannon into articulated nodes and implement aim guide, recoil, materials and fracture.
4. Replace procedural environment with full original boardwalk scene and refine GLB models to concept quality.
5. Add real level editor, levels 2–10, economy transactions with atomic storage, menus and localization.
