# Physics Sandbox

Rigid body physics playground. Spawn shapes, grab and swing them, throw them, pin them to the wall, or drag them to the trash.

---

## How it works

Physics runs through pymunk (Chipmunk2D). Every interaction uses real joints:

**Dragging** — a `PivotJoint` connects the mouse body to the object at the exact pixel you clicked. Angular velocity accumulates as you swing — calculated from the cross product of the grab offset and mouse movement velocity. Release to throw, momentum carries over.

**Pinning** — right-click creates a static body at that world point and locks it with a `PivotJoint` at max force. The object can still rotate around the pin.

**Throwing** — on mouse release, `body.velocity = mouse_velocity * 5`. Objects tumble and collide off walls and floor with friction 0.7, elasticity 0.3.

---

## Shapes

| Shape | Description |
|---|---|
| Plank | Long flat rectangle (200×40) — good for ramps |
| Marble | Circle — rolls and bounces |
| Box | Square block |
| L-Shape | Custom polygon vertices |
| Triangle | Three-point poly |

---

## Controls

| Input | Action |
|---|---|
| Select shape from menu | Enter spawn mode |
| Left click (canvas) | Spawn shape |
| Left drag | Grab and swing |
| Right click | Pin to wall |
| Release with momentum | Throw |
| Drag to trash (top-left) | Delete |
| `C` | Clear all pins |
| `R` | Reset room |
| `ESC` | Quit |

---

## Running it

```bash
pip install pygame pymunk
python physics_sandbox.py
```

**450 lines.**
