---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
---

Corrige este bug: em shop/stock.py, reserve() levanta OutOfStock quando peço exatamente as unidades que restam, e devia deixar.
