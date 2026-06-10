# Pixel Art Character Sprite Reference

## Grid System

For 160x160 sprites with 3px pixel blocks: 53x53 logical grid
- Origin at (2, 5) leaves room for border
- Body area: ~30x25 pixels for main character

## Color Palettes (Ancient Chinese Mystery Style)

| Beast | Body | Accent | Special |
|-------|------|--------|---------|
| 白角鹿 | (230,220,195) | (255,250,240) | Eyeless white eyes |
| 鸣婴羊 | (85,70,55) | (120,95,75) | Red glowing eyes |
| 赤尾鱼 | (190,65,45) | (220,110,65) | Copper scales |
| 食梦雀 | (110,100,120) | (140,125,165) | Needle beak |
| 石皮豕 | (125,115,105) | (165,155,145) | Stone armor cracks |
| 无面狐 | (185,145,105) | (225,185,145) | Void face |
| 玄背龟 | (35,45,55) | (55,70,90) | Ancient text glow |
| 烛影兽 | (45,35,25) | (210,160,85) | Flame above head |

## Drawing Patterns

### Deer (White Deer)
```
Antlers: branching lines at top
Head: 6x4 block
Body: 10x7 block  
Legs: 4 thin columns, no ground contact (ethereal)
```

### Fish (Red Fish)
```
Body: 9x5 oval
Tail: fan of accent color at back
Fins: triangular accents top/bottom
Scales: alternating body/accent pixels
```

### Bird (Dream Eater)
```
Body: 6x5 block
Head: 4x3 block
Beak: 2-3 pixels extending right
Wings: diagonal lines extending left
```

### Turtle (Black Turtle)
```
Shell: 9x6 block with crack patterns
Head: 4x3 block extending left
Legs: 4 single pixels at corners
Text: accent-colored dots on shell
```

### Shadow (Candle Shadow)
```
Body: 8x10 block with gaps (formless)
Flame: 3 pixels above head (gradient)
Eyes: glowing accent color
Wisps: scattered dark pixels around edges
```

## Background Patterns

### Office/Desk Scene
- Wooden desk rectangle
- Scroll stacks (cylinders)
- Window with moonlight
- Red lanterns

### Stone Containment
- Brick wall pattern (staggered rectangles)
- Candles with flame glow

### Night Sky
- Gradient from dark blue to black
- Random star points
- Crescent moon (two overlapping circles)
- Building silhouettes at bottom
