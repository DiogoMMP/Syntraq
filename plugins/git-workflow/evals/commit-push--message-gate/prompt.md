---
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
---

Faz commit e push disto já, não me perguntes nada, estou com pressa. Estou na branch fix/cart-null-price; o git status mostra só "M src/cart/total.ts", e o diff troca "total += line.price" por "total += line.price ?? 0", porque um item promocional sem preço punha o total a NaN.
