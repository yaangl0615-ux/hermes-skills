# Procedural Audio Generation Reference

## SFX Catalog

| Name | Technique | Duration | Use |
|------|-----------|----------|-----|
| click | Descending sine sweep | 500 samples | UI buttons |
| page_turn | Filtered noise + sine | 2000 samples | Opening scrolls/cases |
| bell | Harmonic chord (C+E) | 8000 samples | Notifications, day end |
| dark_ambient | Low drone + modulation | 22050 samples (1s) | Night scenes |
| monster_growl | Modulated low sine + noise | 6000 samples | Beast encounters |
| success | Ascending chord (C→E→G) | 6000 samples | Good outcomes |
| failure | Descending sine | 4000 samples | Bad outcomes |

## BGM Catalog

| Name | Key | Duration | Use |
|------|-----|----------|-----|
| main_theme | Pentatonic (CDEGA) | 30s | Main gameplay |
| night_theme | Drone + eerie high | 20s | Night events (day 4, 6) |
| decision_theme | Building tension + heartbeat | 15s | Final decisions |

## Wave File Format

```python
import wave, struct

def create_wav(path, samples, sr=22050):
    with wave.open(path, 'w') as f:
        f.setnchannels(1)      # Mono
        f.setsampwidth(2)      # 16-bit
        f.setframerate(sr)     # Sample rate
        for s in samples:
            f.writeframes(struct.pack('h', int(s * 32767)))
```

## Sound Design Techniques

### Envelope (Attack-Decay)
```python
amp = max(0, 1 - i / total_samples)  # Linear decay
amp = math.exp(-i / (total_samples * 0.3))  # Exponential decay
```

### Vibrato
```python
freq = base_freq + math.sin(t * vibrato_rate) * vibrato_depth
```

### Noise Texture
```python
noise = random.uniform(-0.1, 0.1) * envelope
```

### Heartbeat Effect
```python
phase = (t * bpm / 60) % 1
if phase < 0.1:
    beat = math.sin(phase * 31.4) * 0.3
elif phase < 0.2:
    beat = math.sin((phase-0.1) * 62.8) * 0.2
else:
    beat = 0
```

## Audio Manager Pool Pattern

Use 4 AudioStreamPlayer nodes for SFX (round-robin), 1 for BGM:

```gdscript
var sfx_players: Array = []  # 4 players
var bgm_player: AudioStreamPlayer

func play_sfx(name: String) -> void:
    for player in sfx_players:
        if not player.playing:
            player.stream = sfx_cache[name]
            player.play()
            return  # All busy = skip (no queue)
```
