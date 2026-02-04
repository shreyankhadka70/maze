from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

app = Ursina()

# --- SETTINGS ---
game_started = False
timer_running = False
time_left = 300
maze_size = 15

timer_text = Text(text='Time: 05:00', position=(0.6, 0.45), scale=2, enabled=False)

# 1. MENU SYSTEM
menu = Entity(parent=camera.ui, model='quad', scale=(0.6, 0.6), color=color.black66)
Text(parent=menu, text='MAZE ADVENTURE', y=0.35, origin=(0,0), scale=3, color=color.gold)
Text(parent=menu, text='Select Difficulty to Start', y=0.2, origin=(0,0), scale=1.5)

def start_game(size):
    global maze_size, game_started
    maze_size = size
    menu.enabled = False
    timer_text.enabled = True
    build_maze_map()
    game_started = True
    mouse.locked = True 
    mouse.visible = False

Button(parent=menu, text='Easy', color=color.green, scale=(0.5, 0.1), y=0.05, on_click=lambda: start_game(11))
Button(parent=menu, text='Medium', color=color.orange, scale=(0.5, 0.1), y=-0.1, on_click=lambda: start_game(17))
Button(parent=menu, text='Hard', color=color.red, scale=(0.5, 0.1), y=-0.25, on_click=lambda: start_game(25))

# 2. MAZE BUILDER
maze_parent = Entity()
goal = Entity(model='sphere', color=color.gold, scale=1.5, collider='box')

def build_maze_map():
    for child in maze_parent.children:
        destroy(child)
    
    m = [[1 for _ in range(maze_size)] for _ in range(maze_size)]
    def walk(x, z):
        m[z][x] = 0
        dirs = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(dirs)
        for dx, dz in dirs:
            nx, nz = x + dx, z + dz
            if 0 <= nx < maze_size and 0 <= nz < maze_size and m[nz][nx] == 1:
                m[z + dz//2][x + dx//2] = 0
                walk(nx, nz)
    walk(1, 1)
    
    m[1][0] = 0 # Doorway
    m[1][1] = 0

    for z in range(maze_size):
        for x in range(maze_size):
            if m[z][x] == 1:
                Entity(parent=maze_parent, model='cube', texture='brick', 
                       scale=(1.5, 6, 1.5), position=(x, 2.5, z), collider='box')

    # --- BEAUTIFUL ENTRANCE TUNNEL ---
    # Left Wall
    Entity(model='cube', texture='brick', scale=(6, 6, 0.5), position=(-3, 2.5, 2.5), collider='box')
    # Right Wall
    Entity(model='cube', texture='brick', scale=(6, 6, 0.5), position=(-3, 2.5, -0.5), collider='box')
    # Glowing Torches at the Door
    Entity(model='cube', color=color.yellow, scale=(0.2, 0.5, 0.2), position=(-1, 3, 2.2))
    Entity(model='cube', color=color.yellow, scale=(0.2, 0.5, 0.2), position=(-1, 3, -0.2))
    
    goal.position = (maze_size-2, 0.5, maze_size-2)
    player.position = (-7, 2, 1)

# 3. WORLD
ground = Entity(model='cube', scale=(100, 2, 100), color=color.rgb(30,30,30), collider='box', y=-1)
bridge = Entity(model='cube', scale=(10, 1, 3), color=color.gray, position=(-4, -0.5, 1), collider='box')

player = FirstPersonController(position=(-7, 2, 1), collider='sphere')
camera.clip_plane_near = 0.05 

mouse.locked = False
mouse.visible = True

def update():
    global time_left, timer_running
    if not game_started: return

    if not timer_running and (held_keys['w'] or held_keys['a'] or held_keys['s'] or held_keys['d']):
        timer_running = True

    if timer_running and time_left > 0:
        time_left -= time.dt
        mins, secs = divmod(int(time_left), 60)
        timer_text.text = f'Time: {mins:02d}:{secs:02d}'

    if distance(player.position, goal.position) < 2:
        timer_text.text = "VICTORY!"
        player.speed = 0
        mouse.locked = False
        mouse.visible = True

Sky(color=color.black) # Space/Night look
DirectionalLight(y=3, x=2, z=2, color=color.white)

app.run()