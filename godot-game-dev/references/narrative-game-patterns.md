# Narrative Game Patterns (山海异闻录 reference)

## Data-Driven Case/Event System

Structure: cases reference beasts, choices produce flags, events check flags on specific days.

### JSON Schema: Case

```json
{
  "id": "case_day01_white_deer",
  "day": 1,
  "title": "白鹿入城",
  "beast_id": "white_deer",
  "description": "...",
  "clues": ["线索1", "线索2", "线索3", "线索4"],
  "local_opinion": "地方官：...",
  "shaman_opinion": "巫祝：...",
  "choices": [
    {
      "id": "send_to_court",
      "text": "献给王廷",
      "effects": {"public_trust": -5, "mandate": 10, "calamity": 5, "seal": 0},
      "flags": ["sent_white_deer", "sent_any_beast_to_court"],
      "immediate_result": "王廷使者大喜...",
      "delayed_event_id": "event_white_deer_palace"
    }
  ],
  "beast_unlocked": true
}
```

### JSON Schema: Delayed Event

```json
{
  "id": "event_white_deer_palace",
  "trigger_day": 5,
  "required_flags": ["sent_white_deer"],
  "title": "王城来信",
  "text": "王城来使称...",
  "effects": {"mandate": -5, "calamity": 10}
}
```

### JSON Schema: Ending (priority-ordered check)

```json
{
  "id": "ending_candle_consumed",
  "title": "烛影入司",
  "conditions": {
    "calamity_min": 70,
    "or_critical_errors_min": 3
  },
  "text": "第六夜...",
  "is_good": false
}
```

## Day Progression Flow

```
DayManager.start_day()
  → show_cases_for_today()
    → player reads case → makes choice
    → CaseManager.make_choice() applies effects + sets flags
    → DayManager.complete_case()
    → if all cases done → DayManager._end_day()
      → EventManager.check_events(day) — triggers delayed events
      → advance to next day or signal all_days_completed
```

## Resource Warning Colors

```gdscript
func _update_resource_color(label: Label, value: int, inverted: bool = false) -> void:
    if inverted:  # calamity — higher is worse
        if value >= 70: label.modulate = Color(1, 0.3, 0.3)
        elif value >= 50: label.modulate = Color(1, 0.7, 0.3)
        else: label.modulate = Color(1, 1, 1)
    else:  # trust/mandate/seal — lower is worse
        if value <= 20: label.modulate = Color(1, 0.3, 0.3)
        elif value <= 35: label.modulate = Color(1, 0.7, 0.3)
        else: label.modulate = Color(1, 1, 1)
```

## Critical Error Tracking

Count wrong decisions for bad ending threshold:

```gdscript
func get_critical_error_count() -> int:
    var count = 0
    if has_flag("sent_white_deer"): count += 1       # wrong: deer is fake omen
    if has_flag("allowed_worship_lamb"): count += 1   # wrong: lamb brings plague
    # ... etc
    return count
```

## Choice Preview in UI

Show resource deltas next to choice buttons:

```gdscript
var parts: Array = []
if effects.get("public_trust", 0) != 0:
    var val = effects["public_trust"]
    parts.append("民心%s%d" % ["+" if val > 0 else "", val])
preview.text = " | ".join(parts)
```

## Ending Priority Check Order

1. Bad ending (calamity >= 70 or errors >= 3) — checked first
2. Royal ending (mandate >= 65 + calamity < 70 + sent beast)
3. Peace ending (public_trust >= 60 + calamity <= 45 + no beasts sent)
4. Default to bad ending if none match
