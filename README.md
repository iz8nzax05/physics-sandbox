# Physics Sandbox

Rigid body physics playground. Spawn shapes (planks, marbles, boxes, triangles, an L-shape),
then grab and swing them, throw them, pin them to the wall, or drag them to the trash.

Runs on pymunk (Chipmunk2D), and every interaction is a real joint instead of a faked effect.
Dragging hooks a `PivotJoint` onto the object at the exact pixel you clicked, and angular
velocity builds up as you swing it around based on how your mouse moves relative to that grab
point; let go and it flies off with real momentum. Right-click pins an object in place with a
max-force `PivotJoint`, so it's locked in position but can still spin freely around the pin.
Objects tumble and bounce off the walls and floor with a bit of friction and elasticity, so
nothing feels perfectly rigid or perfectly bouncy.

```bash
pip install pygame pymunk
python physics_sandbox.py
```

- Left click on canvas: spawn the selected shape
- Left drag: grab and swing an object
- Right click: pin to the wall
- Release with momentum: throw
- Drag to the trash (top-left): delete
- `C`: clear all pins
- `R`: reset the room
- `Esc`: quit
