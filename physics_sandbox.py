"""
Physics Room - Grab and spin shapes with realistic physics
"""

import pygame
import pymunk
import math

WIDTH, HEIGHT = 1200, 800
FPS = 60

class PhysicsObject:
    """Simple physics object with grabbing"""
    
    def __init__(self, space, x, y, shape_type, size, mass, color):
        self.space = space
        self.shape_type = shape_type
        self.color = color
        
        # Create body
        if shape_type == "circle":
            moment = pymunk.moment_for_circle(mass, 0, size[0]/2)
        elif shape_type == "box":
            moment = pymunk.moment_for_box(mass, size)
        else:
            # For complex shapes, use vertices
            vertices = self.get_vertices(shape_type, size)
            moment = pymunk.moment_for_poly(mass, vertices)
        
        self.body = pymunk.Body(mass, moment)
        self.body.position = x, y
        
        # Create shape
        if shape_type == "circle":
            self.shape = pymunk.Circle(self.body, size[0]/2)
        elif shape_type == "box":
            w, h = size
            vertices = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
            self.shape = pymunk.Poly(self.body, vertices)
        else:
            vertices = self.get_vertices(shape_type, size)
            self.shape = pymunk.Poly(self.body, vertices)
        
        self.shape.friction = 0.7
        self.shape.elasticity = 0.3
        
        # Add to space
        space.add(self.body, self.shape)
    
    def get_vertices(self, shape_type, size):
        """Get vertices for complex shapes"""
        w, h = size
        if shape_type == "L_shape":
            return [
                (-w/2, -h/2), (0, -h/2), (0, 0), 
                (w/2, 0), (w/2, h/2), (-w/2, h/2)
            ]
        elif shape_type == "triangle":
            return [(0, -h/2), (w/2, h/2), (-w/2, h/2)]
        else:
            return [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    
    def get_position(self):
        """Get position as tuple"""
        return (int(self.body.position.x), int(self.body.position.y))
    
    def draw(self, screen):
        """Draw the object"""
        if isinstance(self.shape, pymunk.Circle):
            pos = self.get_position()
            radius = int(self.shape.radius)
            
            # Draw circle
            pygame.draw.circle(screen, self.color, pos, radius)
            pygame.draw.circle(screen, (255, 255, 255), pos, radius, 2)
        else:
            # Draw polygon
            vertices = [self.body.local_to_world(v) for v in self.shape.get_vertices()]
            vertices = [(int(v.x), int(v.y)) for v in vertices]
            pygame.draw.polygon(screen, self.color, vertices)
            pygame.draw.polygon(screen, (255, 255, 255), vertices, 2)


class PhysicsRoom:
    """Simple physics room with grabbing"""
    
    def __init__(self):
        # Physics space
        self.space = pymunk.Space()
        self.space.gravity = (0, 600)
        self.space.damping = 0.95  # Light air resistance - feels snappier
        
        # Create floor and walls
        self.create_boundaries()
        
        # Create objects
        self.objects = []
        self.create_objects()
        
        # Dragging state with pivot joint
        self.dragging_object = None
        self.drag_offset = (0, 0)
        self.mouse_body = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
        self.space.add(self.mouse_body)
        self.drag_joint = None
        
        # Mouse tracking for swing physics
        self.last_mouse_pos = None
        self.mouse_velocity = pymunk.Vec2d(0, 0)
        
        # Pinned objects (right-click to pin!)
        self.pinned_objects = []  # List of (object, pin_point, joint)
        
        # Spawn menu
        self.spawn_mode = None  # What to spawn: "plank", "marble", "box", "L_shape", "triangle"
        self.spawn_buttons = self.create_spawn_menu()
        
        # Trash can (top left corner) - tall rectangle
        self.trash_can = pygame.Rect(20, 20, 60, 100)
    
    def create_boundaries(self):
        """Create floor and walls"""
        # Floor
        floor = pymunk.Body(body_type=pymunk.Body.STATIC)
        floor_shape = pymunk.Segment(floor, (0, HEIGHT - 50), (WIDTH, HEIGHT - 50), 5)
        floor_shape.friction = 0.8
        self.space.add(floor, floor_shape)
        
        # Walls
        left_wall = pymunk.Segment(floor, (50, 0), (50, HEIGHT - 50), 5)
        right_wall = pymunk.Segment(floor, (WIDTH - 50, 0), (WIDTH - 50, HEIGHT - 50), 5)
        left_wall.friction = 0.5
        right_wall.friction = 0.5
        self.space.add(left_wall, right_wall)
    
    def create_spawn_menu(self):
        """Create spawn menu buttons"""
        buttons = []
        menu_x = WIDTH - 150
        start_y = 100
        button_height = 60
        
        # Button definitions: (name, spawn_type, color)
        button_defs = [
            ("Plank", "plank", (255, 180, 100)),
            ("Marble", "marble", (100, 200, 255)),
            ("Box", "box", (200, 150, 100)),
            ("L-Shape", "L_shape", (150, 200, 100)),
            ("Triangle", "triangle", (255, 150, 150))
        ]
        
        for i, (name, spawn_type, color) in enumerate(button_defs):
            rect = pygame.Rect(menu_x, start_y + i * button_height, 130, 50)
            buttons.append({"rect": rect, "name": name, "type": spawn_type, "color": color})
        
        return buttons
    
    def create_objects(self):
        """Create physics objects"""
        # Start with empty room - use spawn menu to add objects!
        pass
    
    def get_object_at_position(self, pos):
        """Find object at exact position using pymunk shape detection"""
        point = pymunk.Vec2d(pos[0], pos[1])
        # Query for shapes at this exact point
        shape_info = self.space.point_query_nearest(point, 0, pymunk.ShapeFilter())
        
        if shape_info:
            # Find which object this shape belongs to
            for obj in self.objects:
                if obj.shape == shape_info.shape:
                    return obj
        return None
    
    def handle_mouse_down(self, pos, button=1):
        """Start dragging object with pivot joint (left) or pin it (right)"""
        
        # Check if clicking on menu buttons
        if button == 1:  # Left click
            for btn in self.spawn_buttons:
                if btn["rect"].collidepoint(pos):
                    if self.spawn_mode == btn["type"]:
                        self.spawn_mode = None  # Deselect
                    else:
                        self.spawn_mode = btn["type"]
                    print(f"🎨 Spawn mode: {self.spawn_mode}")
                    return
            
            # If in spawn mode, spawn object instead of grabbing
            if self.spawn_mode:
                self.spawn_object(pos)
                return
        
        obj = self.get_object_at_position(pos)
        if obj:
            if button == 3:  # Right-click = PIN!
                # Check if already pinned at this spot
                pin_point = pymunk.Vec2d(pos[0], pos[1])
                pin_local = obj.body.world_to_local(pin_point)
                
                # Create static body at pin point
                pin_body = pymunk.Body(body_type=pymunk.Body.STATIC)
                pin_body.position = pin_point
                self.space.add(pin_body)
                
                # Create pivot joint to lock it
                pin_joint = pymunk.PivotJoint(pin_body, obj.body, (0, 0), pin_local)
                pin_joint.max_force = 999999999  # Unbreakable pin
                self.space.add(pin_joint)
                
                # Store pin info
                self.pinned_objects.append((obj, pin_point, pin_joint, pin_body))
                print(f"📌 Pinned object at {pin_point}")
                
            else:  # Left-click = DRAG
                self.dragging_object = obj
                
                # Store exact grab point in world and local coordinates
                self.grab_point_world = pymunk.Vec2d(pos[0], pos[1])
                self.grab_point_local = obj.body.world_to_local(self.grab_point_world)
                
                # Initialize mouse tracking
                self.last_mouse_pos = self.grab_point_world
                self.mouse_velocity = pymunk.Vec2d(0, 0)
                
                # Create pivot joint at exact grab point
                self.mouse_body.position = self.grab_point_world
                self.drag_joint = pymunk.PivotJoint(
                    self.mouse_body, 
                    obj.body, 
                    (0, 0),  # Anchor on mouse body (at mouse position)
                    self.grab_point_local  # Anchor on object (where you clicked)
                )
                self.drag_joint.max_force = 10000000  # SUPER strong - instant response
                self.drag_joint.error_bias = 0.99  # Almost instant correction
                self.space.add(self.drag_joint)
                
                # Allow more rotation for swinging
                obj.body.angular_velocity_limit = float('inf')
    
    def spawn_object(self, pos):
        """Spawn an object at mouse position"""
        import random
        
        if self.spawn_mode == "plank":
            obj = PhysicsObject(self.space, pos[0], pos[1], "box", (200, 40), 1.5, 
                              (255, 180 + random.randint(-20, 20), 100))
        elif self.spawn_mode == "marble":
            obj = PhysicsObject(self.space, pos[0], pos[1], "circle", (30, 30), 0.5,
                              (random.randint(80, 255), random.randint(80, 255), random.randint(80, 255)))
        elif self.spawn_mode == "box":
            obj = PhysicsObject(self.space, pos[0], pos[1], "box", (80, 80), 1.0,
                              (random.randint(100, 200), random.randint(100, 200), random.randint(100, 200)))
        elif self.spawn_mode == "L_shape":
            obj = PhysicsObject(self.space, pos[0], pos[1], "L_shape", (100, 100), 1.5,
                              (150, 200, random.randint(80, 120)))
        elif self.spawn_mode == "triangle":
            obj = PhysicsObject(self.space, pos[0], pos[1], "triangle", (70, 70), 1.0,
                              (255, random.randint(100, 200), 150))
        else:
            return
        
        self.objects.append(obj)
        print(f"✨ Spawned {self.spawn_mode}")
    
    def handle_mouse_up(self):
        """Stop dragging and remove joint - keep momentum!"""
        if self.drag_joint:
            self.space.remove(self.drag_joint)
            self.drag_joint = None
        
        if self.dragging_object:
            # Check if over trash can - delete object!
            mouse_pos = pygame.mouse.get_pos()
            if self.trash_can.collidepoint(mouse_pos):
                # Remove from physics space
                self.space.remove(self.dragging_object.body, self.dragging_object.shape)
                # Remove from objects list
                self.objects.remove(self.dragging_object)
                print("🗑️ Deleted object!")
            else:
                # Give it the mouse velocity as it's released for throwing effect
                self.dragging_object.body.velocity = self.mouse_velocity * 5  # Amplify for throw
        
        self.dragging_object = None
        self.last_mouse_pos = None
        self.mouse_velocity = pymunk.Vec2d(0, 0)
    
    def handle_mouse_motion(self, pos):
        """Update mouse body position and add swing physics"""
        if self.dragging_object and self.drag_joint:
            mouse_vec = pymunk.Vec2d(pos[0], pos[1])
            
            # Calculate mouse velocity for swinging
            if self.last_mouse_pos:
                self.mouse_velocity = mouse_vec - self.last_mouse_pos
            
            # Update mouse body
            self.mouse_body.position = mouse_vec
            
            # Calculate where object center should be
            grab_offset_world = self.dragging_object.body.local_to_world(self.grab_point_local) - self.dragging_object.body.position
            new_center = mouse_vec - grab_offset_world
            
            # Set position for locked grab point
            self.dragging_object.body.position = new_center
            
            # DON'T reset velocity - let angular momentum persist!
            # Only ADD to the spin, don't dampen it while moving
            
            # Apply swing physics based on mouse movement
            # Calculate angular velocity from mouse swing
            center_to_grab = self.dragging_object.body.local_to_world(self.grab_point_local) - self.dragging_object.body.position
            
            # Only apply spin if grabbed far enough from center (prevents light-speed bug!)
            if center_to_grab.length > 30:  # Need at least 30 pixels from center
                # Cross product gives us rotational component
                angular_contribution = center_to_grab.cross(self.mouse_velocity) / (center_to_grab.length ** 2)
                # INSTANT response - much higher multiplier
                self.dragging_object.body.angular_velocity += angular_contribution * 10.0
                
                # No damping while actively moving mouse
                if self.mouse_velocity.length < 0.5:  # Only dampen when nearly still
                    self.dragging_object.body.angular_velocity *= 0.98
            else:
                # Grabbed near center - no spin, just move it
                self.dragging_object.body.angular_velocity *= 0.9  # Dampen existing spin
            
            self.last_mouse_pos = mouse_vec
    
    def update(self, dt):
        """Update physics"""
        self.space.step(dt)
    
    def draw(self, screen):
        """Draw everything"""
        # Background
        screen.fill((40, 40, 45))
        
        # Floor
        pygame.draw.rect(screen, (50, 50, 55), (0, HEIGHT - 50, WIDTH, 50))
        pygame.draw.line(screen, (60, 60, 65), (0, HEIGHT - 50), (WIDTH, HEIGHT - 50), 3)
        
        # Walls
        pygame.draw.line(screen, (60, 60, 65), (50, 0), (50, HEIGHT - 50), 3)
        pygame.draw.line(screen, (60, 60, 65), (WIDTH - 50, 0), (WIDTH - 50, HEIGHT - 50), 3)
        
        # Objects
        for obj in self.objects:
            obj.draw(screen)
        
        # Draw trash can (top left) - tall rectangle
        pygame.draw.rect(screen, (60, 60, 70), self.trash_can)
        pygame.draw.rect(screen, (255, 80, 80), self.trash_can, 3)
        # Draw trash can lid (slightly wider)
        lid_rect = pygame.Rect(self.trash_can.x - 3, self.trash_can.y, self.trash_can.width + 6, 8)
        pygame.draw.rect(screen, (80, 80, 90), lid_rect)
        
        # Draw pin points (red dots!)
        for obj, pin_point, pin_joint, pin_body in self.pinned_objects:
            pin_pos = (int(pin_point.x), int(pin_point.y))
            pygame.draw.circle(screen, (255, 50, 50), pin_pos, 8)  # Red dot
            pygame.draw.circle(screen, (255, 255, 255), pin_pos, 8, 2)  # White outline
        
        # Draw spawn menu
        font = pygame.font.Font(None, 28)
        title_font = pygame.font.Font(None, 32)
        
        # Menu background
        menu_bg = pygame.Rect(WIDTH - 170, 30, 160, 380)
        pygame.draw.rect(screen, (25, 25, 30), menu_bg)
        pygame.draw.rect(screen, (80, 80, 85), menu_bg, 2)
        
        # Menu title
        title = title_font.render("SPAWN", True, (255, 255, 255))
        screen.blit(title, (WIDTH - 140, 50))
        
        for btn in self.spawn_buttons:
            # Highlight selected button
            if self.spawn_mode == btn["type"]:
                pygame.draw.rect(screen, btn["color"], btn["rect"])
                pygame.draw.rect(screen, (255, 255, 255), btn["rect"], 3)
            else:
                pygame.draw.rect(screen, (30, 30, 35), btn["rect"])
                pygame.draw.rect(screen, btn["color"], btn["rect"], 2)
            
            # Draw button text
            text = font.render(btn["name"], True, (255, 255, 255))
            text_rect = text.get_rect(center=btn["rect"].center)
            screen.blit(text, text_rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Physics Room")
    clock = pygame.time.Clock()
    
    room = PhysicsRoom()
    font = pygame.font.Font(None, 28)
    
    running = True
    while running:
        dt = 1/FPS
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    room = PhysicsRoom()
                elif event.key == pygame.K_c:
                    # Clear all pins
                    for obj, pin_point, pin_joint, pin_body in room.pinned_objects:
                        room.space.remove(pin_joint, pin_body)
                    room.pinned_objects.clear()
                    print("🧹 Cleared all pins!")
            elif event.type == pygame.MOUSEBUTTONDOWN:
                room.handle_mouse_down(event.pos, event.button)
            elif event.type == pygame.MOUSEBUTTONUP:
                room.handle_mouse_up()
            elif event.type == pygame.MOUSEMOTION:
                room.handle_mouse_motion(event.pos)
        
        room.update(dt)
        room.draw(screen)
        
        # Instructions (below trash can)
        small_font = pygame.font.Font(None, 22)
        texts = [
            "Drag to delete zone ↑",
            "Spawn with menu →",
            "R=reset | C=clear pins"
        ]
        for i, text in enumerate(texts):
            surf = small_font.render(text, True, (200, 200, 200))
            screen.blit(surf, (10, 120 + i * 25))
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()


if __name__ == "__main__":
    main()
