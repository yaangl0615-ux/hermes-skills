# 山海异闻录 Project Structure Reference

## Complete File List (as built, v2)

```
game/
├── project.godot              # Config + 9 autoloads + Chinese font
├── icon.svg                   # SVG icon
├── README.md                  # How to run
├── data/
│   ├── beasts.json            # 8 beasts with full settings
│   ├── cases.json             # 12 cases across 6 days
│   ├── events.json            # 8 delayed events
│   └── endings.json           # 3 endings with conditions
├── scenes/
│   ├── ui/
│   │   ├── MainMenu.tscn      # New/Continue/Bestiary/Settings/Quit
│   │   ├── Bestiary.tscn      # 4-column beast grid
│   │   ├── Settings.tscn      # Audio sliders + fullscreen toggle
│   │   └── Credits.tscn       # Scrolling credits
│   └── game/
│       ├── GamePlay.tscn      # Day title, narrative, case buttons, resource bar
│       ├── CaseView.tscn      # Clues, opinions, choice buttons with effect preview
│       ├── EventView.tscn     # Delayed event popup
│       ├── EndingView.tscn    # Ending text, stats, restart/credits/menu
│       └── DayTransition.tscn # Fade overlay for day changes
├── scripts/
│   ├── core/
│   │   ├── GameManager.gd       # State machine, scene flow
│   │   ├── ResourceManager.gd   # 4 resources with signals + clamping
│   │   ├── DayManager.gd        # Day 1-6 progression
│   │   ├── CaseManager.gd       # JSON loading, choice handling, flags
│   │   ├── EventManager.gd      # Delayed event trigger logic
│   │   ├── EndingManager.gd     # 3-ending priority evaluation
│   │   ├── SaveManager.gd       # JSON save/load to user://
│   │   ├── UIManager.gd         # Beast bestiary unlock tracking
│   │   └── AudioManager.gd      # BGM/SFX player pool
│   ├── game/
│   │   ├── GamePlay.gd          # Main game loop orchestration + day transition
│   │   ├── CaseView.gd          # Case detail display + choice emission
│   │   ├── EventView.gd         # Event popup close handler
│   │   ├── EndingView.gd        # Ending display + restart/credits/menu
│   │   └── DayTransition.gd     # Tweened fade overlay for day changes
│   └── ui/
│       ├── MainMenu.gd          # Menu button handlers
│       ├── Bestiary.gd          # Beast card grid population
│       ├── Settings.gd          # Audio volume + fullscreen + ConfigFile persistence
│       └── Credits.gd           # Back button only
└── assets/
    ├── fonts/
    │   └── STHeiti.ttc          # Chinese font (copied from system)
    └── images/
        ├── beasts/              # 8x 160x160 pixel art PNGs
        ├── backgrounds/         # 4x 480x270 placeholder PNGs
        ├── endings/             # 3x 480x270 ending illustrations
        └── ui/                  # 6x 32x32 UI icons (heart, star, flame, scroll, menu, back)
```

## Autoload Order (9 singletons)

1. GameManager — global state, scene flow
2. ResourceManager — 4 resources with signals
3. DayManager — day 1-6 progression
4. CaseManager — JSON data loading, choice handling, flags
5. EventManager — delayed event triggers
6. EndingManager — 3-ending priority evaluation
7. SaveManager — persistence to user://savegame.json
8. UIManager — bestiary unlock tracking
9. AudioManager — BGM/SFX with pooled players

## Resource System

| Resource | Start | Meaning | Danger zones |
|----------|-------|---------|--------------|
| 民心 public_trust | 50 | People's trust | ≤15 bad |
| 天命 mandate | 50 | Royal approval | ≤15 bad |
| 灾厄 calamity | 20 | Disaster level | ≥70 = bad ending |
| 符令 seal | 5 | Action points | ≤0 = can't act |

## Ending Logic (priority order)

1. **烛影入司** (bad): calamity ≥ 70 OR critical_errors ≥ 3
2. **王廷嘉奖** (ambiguous): mandate ≥ 65, calamity < 70, sent_beast_to_court
3. **九州暂安** (good): public_trust ≥ 60, calamity ≤ 45, no beast sent to court

## Critical Error Flags

sent_white_deer, allowed_worship_lamb, reported_red_fish_omen/complied_official, released_faceless_fox, observed_dream_eater

## Day Flow

```
GamePlay._show_intro() → 3s delay → DayManager.start_day()
  → DayTransition.show_day(day) → tween fade in/out
  → get_cases_for_day(day) → show case buttons
  → player picks case → CaseView popup
  → player makes choice → CaseManager.make_choice()
  → ResourceManager.apply_effects()
  → DayManager.complete_case()
  → when all cases done → DayManager._end_day()
  → EventManager.check_events(day) → EventView popup if triggered
  → if day < 6: day++, start_day()
  → if day == 6: EndingManager.determine_ending() → EndingView
```

## Settings Persistence

Uses ConfigFile at user://settings.cfg:
```ini
[audio]
bgm_volume=0.8
sfx_volume=1.0

[display]
fullscreen=false
```
