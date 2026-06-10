---
name: godot-game-dev
description: Generate complete Godot 4 game projects — project structure, GDScript systems, scene files (.tscn), JSON data architecture, and placeholder assets. For building playable prototypes from design documents.
triggers:
  - User asks to build/prototype a game using Godot
  - User has game design docs and wants working code
  - References Godot, GDScript, .tscn, game engine, indie game
  - Task involves creating a game project structure
---

# Godot 4 Game Development

Generate complete, runnable Godot 4 projects from design documents. Focus on data-driven architecture with JSON content files and GDScript autoload singletons.

## Project Structure Convention

```
game/
├── project.godot              # Engine config + autoload declarations
├── data/                      # JSON content files (beasts, items, levels, etc.)
├── scenes/
│   ├── ui/                    # Menu, HUD, settings scenes
│   └── game/                  # Core gameplay scenes
├── scripts/
│   ├── core/                  # Autoload singletons (managers)
│   ├── game/                  # Scene-specific scripts
│   └── ui/                    # UI scripts
├── assets/
│   ├── images/
│   │   └── <category>/        # Organized by type
│   ├── audio/
│   │   ├── bgm/
│   │   └── sfx/
│   └── fonts/
├── themes/                    # Godot theme resources
├── icon.svg                   # Project icon
└── README.md                  # How to run
```

## project.godot Essentials

```ini
[application]
config/name="Game Name"
run/main_scene="res://scenes/ui/MainMenu.tscn"
config/features=PackedStringArray("4.3", "GL Compatibility")

[autoload]
ManagerName="*res://scripts/core/ManagerName.gd"
# The * prefix means autoload singleton

[display]
window/size/viewport_width=1920
window/size/viewport_height=1080
window/stretch/mode="viewport"
window/stretch/aspect="keep"

[rendering]
renderer/rendering_method="gl_compatibility"
textures/canvas_textures/default_texture_filter=0  # Pixel art: 0 (nearest)
```

## GDScript Autoload Pattern

Every manager is an autoload singleton accessed by name:

```gdscript
## scripts/core/GameManager.gd
extends Node

enum GameState { MENU, PLAYING, PAUSED }
var current_state: GameState = GameState.MENU

signal state_changed(new_state: GameState)

func change_state(new_state: GameState) -> void:
    current_state = new_state
    state_changed.emit(new_state)
```

Register in project.godot `[autoload]` section. Access anywhere as `GameManager.current_state`.

## Signal-Driven Architecture

Use signals for decoupled communication between systems:

```gdscript
# Emitter
signal resource_changed(name: String, old_val: int, new_val: int)
resource_changed.emit("health", 100, 80)

# Receiver (connect in _ready)
ResourceManager.resource_changed.connect(_on_resource_changed)
func _on_resource_changed(name: String, _old: int, new: int) -> void:
    $Label.text = "%s: %d" % [name, new]
```

## JSON Data Loading Pattern

```gdscript
var all_items: Array = []

func _ready() -> void:
    all_items = _load_json("res://data/items.json")

func _load_json(path: String) -> Array:
    var file = FileAccess.open(path, FileAccess.READ)
    if file == null:
        push_error("Failed to load: " + path)
        return []
    var json = JSON.new()
    var err = json.parse(file.get_as_text())
    if err != OK:
        push_error("JSON parse error in: " + path)
        return []
    return json.data
```

## .tscn Scene File Format

Godot scenes are text files. Key rules:

1. Must declare `[gd_scene]` header with load_steps count
2. External resources (scripts) use `[ext_resource]` with type + path + id
3. Nodes reference scripts via `script = ExtResource("id")`
4. Node hierarchy uses `parent="NodePath"` (empty string for root)
5. Layout modes: 0=basic, 1=anchors, 2=container children, 3=full_rect
6. Anchors presets: 15=full_rect, 8=center, 10=top_wide, 3=bottom_right

```tscn
[gd_scene load_steps=2 format=3 uid="uid://uniqueid"]

[ext_resource type="Script" path="res://scripts/game/MyScene.gd" id="1"]

[node name="Root" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
script = ExtResource("1")

[node name="Child" type="Label" parent="."]
layout_mode = 2
text = "Hello"
```

## UI Theming via Code

Use `theme_override_*` for per-node styling without theme files:

```gdscript
# Font size
label.add_theme_font_size_override("font_size", 24)

# Color
label.add_theme_color_override("font_color", Color(0.9, 0.85, 0.7))

# Or in .tscn:
# theme_override_font_sizes/font_size = 24
# theme_override_colors/font_color = Color(0.9, 0.85, 0.7, 1)
```

## Placeholder Asset Generation

When no art exists yet, generate placeholder images with Python PIL.

### Simple Shapes (quick placeholder)

```python
from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (160, 160), (20, 16, 12))
draw = ImageDraw.Draw(img)
draw.ellipse([30, 30, 130, 130], fill=(180, 60, 40))  # Body
draw.text((80, 140), "Name", fill=(200, 190, 170), anchor="mm")
img.save("path/to/asset.png")
```

### Detailed Pixel Art Characters

For more polished placeholders, draw pixel-by-pixel with a consistent palette:

```python
def px(draw, x, y, color, scale=3):
    """Draw a single 'pixel' at grid coordinates"""
    draw.rectangle([x*scale, y*scale, (x+1)*scale-1, (y+1)*scale-1], fill=color)

def draw_character(draw, ox, oy, colors):
    """Draw a 160x160 character sprite on ~53x53 grid (scale=3)"""
    body = colors["body"]
    accent = colors["accent"]
    
    # Head (6x4 pixels)
    for x in range(6):
        for y in range(4):
            px(draw, ox+11+x, oy+5+y, body)
    
    # Body (10x7 pixels)
    for x in range(10):
        for y in range(7):
            px(draw, ox+9+x, oy+10+y, body)
    
    # Eyes
    px(draw, ox+13, oy+7, accent)
    px(draw, ox+16, oy+7, accent)
    
    # Legs
    for i in range(4):
        px(draw, ox+10+i*3, oy+18, body)
```

### Atmospheric Backgrounds

```python
def create_gradient_bg(filename, color1, color2, draw_func=None):
    img = Image.new("RGB", (480, 270), color1)
    draw = ImageDraw.Draw(img)
    for y in range(270):
        r = int(color1[0] + (color2[0]-color1[0]) * y/270)
        g = int(color1[1] + (color2[1]-color1[1]) * y/270)
        b = int(color1[2] + (color2[2]-color1[2]) * y/270)
        draw.line([(0,y), (480,y)], fill=(r,g,b))
    if draw_func:
        draw_func(draw)  # Add scene-specific elements
    img.save(filename)
```

### Chinese Text in PIL

```python
# macOS system fonts
font = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 14)
# or PingFang.ttc
draw.text((80, 140), "中文名", fill=(200, 190, 170), font=font, anchor="mm")
```

## Save/Load Pattern

```gdscript
const SAVE_PATH = "user://savegame.json"

func save_game() -> void:
    var data = {"version": 1, "state": get_state_dict()}
    var file = FileAccess.open(SAVE_PATH, FileAccess.WRITE)
    file.store_string(JSON.stringify(data, "\t"))
    file.close()

func load_game() -> void:
    var file = FileAccess.open(SAVE_PATH, FileAccess.READ)
    var json = JSON.new()
    json.parse(file.get_as_text())
    restore_state(json.data)
```

## Procedural Audio Generation (Python wave module)

When no audio assets exist, generate placeholder SFX and BGM with Python's `wave` module:

### Sound Effects

```python
import wave, struct, math, random

def create_wav(filename, samples, sample_rate=22050):
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        for s in samples:
            f.writeframes(struct.pack('h', int(s * 32767)))

def generate_click():
    """UI click - short descending tone"""
    samples = []
    for i in range(500):
        t = i / 22050
        freq = 800 - i * 1.5
        amp = max(0, 1 - i / 500)
        samples.append(amp * math.sin(2 * math.pi * freq * t) * 0.3)
    return samples

def generate_page_turn():
    """Page turn - filtered noise burst"""
    samples = []
    for i in range(2000):
        t = i / 22050
        noise = random.uniform(-0.1, 0.1)
        freq = 200 + math.sin(t * 10) * 100
        amp = max(0, 1 - i / 2000)
        samples.append(amp * (noise + math.sin(2 * math.pi * freq * t) * 0.15))
    return samples
```

### Background Music (Pentatonic)

```python
def generate_main_theme():
    """Chinese pentatonic theme - 30s loop"""
    samples = []
    notes = [261, 293, 329, 392, 440, 523, 587, 659]  # C D E G A octaves
    melody = [0, 2, 4, 5, 4, 2, 0, -1, 0, 4, 5, 7, 5, 4, 2, 0]  # -1 = rest
    
    for i in range(22050 * 30):
        t = i / 22050
        # Drone
        drone = math.sin(2 * math.pi * 130 * t) * 0.15
        # Melody
        note_idx = int(t * 2) % len(melody)
        if melody[note_idx] >= 0:
            freq = notes[melody[note_idx]]
            melody_sound = 0.2 * math.sin(2 * math.pi * freq * t)
        else:
            melody_sound = 0
        samples.append((drone + melody_sound) * 0.6)
    return samples
```

### Audio Manager Pattern

```gdscript
# Preload in _ready()
var sfx_cache: Dictionary = {}
var bgm_cache: Dictionary = {}

func _preload_audio() -> void:
    var sfx_files = {"click": "res://assets/audio/sfx/click.wav"}
    for key in sfx_files:
        if ResourceLoader.exists(sfx_files[key]):
            sfx_cache[key] = load(sfx_files[key])

func play_sfx(name: String) -> void:
    if sfx_cache.has(name):
        for player in sfx_players:
            if not player.playing:
                player.stream = sfx_cache[name]
                player.volume_db = linear_to_db(sfx_volume)
                player.play()
                return
```

## Steam Export Configuration

### export_presets.cfg Structure

```ini
[preset.0]
name="macOS"
platform="macOS"
runnable=true
export_filter="all_resources"
export_path=""

[preset.0.options]
custom_template/debug=""
custom_template/release=""
application/bundle_identifier="com.company.gamename"
application/icon=""
codesign/enable=true

[preset.1]
name="Windows"
platform="Windows Desktop"

[preset.1.options]
binary_format/embed_pck=true
texture_format/s3tc_bptc=true
texture_format/etc2_astc=false

[preset.2]
name="Linux"
platform="Linux"
```

### Build Script Pattern

```bash
#!/bin/bash
GODOT="/Applications/Godot.app/Contents/MacOS/GodOT"
PROJECT_DIR="./game"
BUILD_DIR="./build"

mkdir -p "$BUILD_DIR"/{mac,win,linux}

"$GODOT" --headless --export-release "macOS" "$BUILD_DIR/mac/Game.app" --path "$PROJECT_DIR"
"$GODOT" --headless --export-release "Windows" "$BUILD_DIR/win/Game.exe" --path "$PROJECT_DIR"
"$GODOT" --headless --export-release "Linux" "$BUILD_DIR/linux/Game.x86_64" --path "$PROJECT_DIR"
```

Note: Export templates must be installed via Godot Editor > Export first.

## References

- `references/narrative-game-patterns.md` — Data-driven case/event/ending systems, day progression, resource warnings
- `references/shanhai-project-structure.md` — Complete file list and architecture of the 山海异闻录 project
- `references/audio-generation.md` — SFX/BGM generation with Python wave module
- `references/pixel-art-characters.md` — Character sprite drawing patterns and color palettes

## Pitfalls

1. **ext_resource id must match**: If script uses `ExtResource("1")`, the `[ext_resource]` must have `id="1"`. Mismatches cause parse errors.

2. **load_steps must be exact**: Count all `[ext_resource]` + `[sub_resource]` entries. Wrong count = load failure.

3. **Null vs None in JSON**: When writing Python to generate JSON data, use `None` not `null`. Python's `json.dumps()` converts `None` → `null` automatically.

4. **Pixel art filter**: Set `textures/canvas_textures/default_texture_filter=0` in project.godot for crisp pixels. Default is 1 (bilinear) which blurs.

5. **Autoload load order**: Autoloads initialize in declaration order. If ManagerB depends on ManagerA, declare A first.

6. **Scene change pattern**: Use `get_tree().change_scene_to_file(path)` or `UIManager.change_scene(path)` — not `get_tree().reload_current_scene()` for navigation.

7. **Font paths on macOS**: System fonts at `/System/Library/Fonts/`. PingFang.ttc for Chinese, SFNS*.ttf for English.

8. **No brew on restricted macOS**: If Homebrew unavailable, download Godot directly from GitHub releases:
   ```bash
   curl -L "https://github.com/godotengine/godot/releases/download/4.3-stable/Godot_v4.3-stable_macos.universal.zip" -o /tmp/godot.zip
   cd /tmp && unzip -o godot.zip
   cp -r /tmp/Godot.app /Applications/
   ```
   Then import: `/Applications/Godot.app/Contents/MacOS/Godot --headless --path "/path/to/game"`

9. **Chinese fonts in Godot**: Copy system Chinese font to project:
   ```bash
   cp "/System/Library/Fonts/STHeiti Medium.ttc" "game/assets/fonts/STHeiti.ttc"
   ```
   Then set in project.godot:
   ```ini
   [gui]
   theme/default_font="res://assets/fonts/STHeiti.ttc"
   theme/default_font_size=18
   ```

10. **Pixel art with Chinese text using PIL**: Use system font path:
    ```python
    font = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 14)
    # or PingFang.ttc
    draw.text((80, 140), "中文名", fill=(200, 190, 170), font=font, anchor="mm")
    ```

11. **DayTransition pattern**: For narrative games, use a CanvasLayer overlay with tweened fade for day transitions. CanvasLayer renders above game UI (layer=100). Pattern:
    ```gdscript
    var tween = create_tween()
    tween.tween_property($Overlay, "color:a", 0.8, 0.5)
    tween.parallel().tween_property($Text, "modulate:a", 1.0, 0.5)
    tween.tween_interval(1.5)
    tween.tween_property($Overlay, "color:a", 0.0, 0.5)
    await tween.finished
    ```

12. **Chinese quotes break GDScript parser**: The characters `"` and `"` (U+201C, U+201D) cause `Parse Error: Expected end of statement after expression`. Always use `「」` (corner brackets) or ASCII `\"` escapes for Chinese dialogue in GDScript strings:
    ```gdscript
    # WRONG — parse error
    text = "他说："你好。""
    # CORRECT
    text = "他说：「你好。」"
    text = "他说：\"你好。\""
    ```
    This applies to any curly/smart quotes, not just Chinese. Check all string literals in `.gd` files before import.

13. **Settings persistence**: Use ConfigFile for user settings (audio volume, fullscreen):
    ```gdscript
    var config = ConfigFile.new()
    config.set_value("audio", "bgm_volume", 0.8)
    config.save("user://settings.cfg")
    ```

## Typical Game System Layering

```
GameManager (autoload)     — Global state, scene transitions
├── ResourceManager        — Stats/resources with signals
├── DayManager / LevelManager — Progression state
├── ContentManager         — Loads JSON data, provides queries
├── EventManager           — Delayed/conditional event triggers
├── SaveManager            — Persistence
├── AudioManager           — BGM/SFX with pooling
└── UIManager              — UI state, scene transitions
```

Each manager:
- Is an autoload singleton
- Exposes signals for UI to react to
- Has `reset()`, `to_dict()`, `from_dict()` for save/load
- Does NOT directly manipulate UI nodes
