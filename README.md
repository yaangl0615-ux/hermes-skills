# Hermes Agent Skills

Personal skill collection for [Hermes Agent](https://github.com/NousResearch/hermes-agent) — an open-source AI agent framework by Nous Research.

## Skills

### 🧪 materials-informatics
End-to-end materials research workflow for alloy design:
- Literature monitoring & structured data extraction
- Hypergraph construction for variable interaction analysis
- High-order synergy attribution
- Pareto front optimization for strength-conductivity trade-off
- VASP/DFT parameter templates
- Academic paper generation

### 📰 daily-ai-briefing
Automated daily AI news briefing with dual delivery (CLI + messaging):
- HN API as primary source (Firebase + Algolia)
- RSS feed fallback (TechCrunch AI, Ars Technica, MIT Tech Review)
- News categorization by topic (policy, models, research, market, safety)
- Cron-based scheduled delivery

### 🎮 godot-game-dev
Godot 4 game project generation from design documents:
- Data-driven architecture with JSON content files
- GDScript autoload singleton patterns
- Signal-driven communication
- Placeholder asset generation (pixel art, audio, backgrounds)
- Steam export configuration

## Installation

```bash
# Add this repo as a skill source
hermes skills tap add https://github.com/yaangl0615-ux/hermes-skills

# List available skills
hermes skills list

# Load a skill in session
/skill materials-informatics
```

Or install individual skills directly:

```bash
hermes skills install https://raw.githubusercontent.com/yaangl0615-ux/hermes-skills/main/materials-informatics/SKILL.md
```

## License

MIT
