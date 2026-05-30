# Arrow Routing Algorithm — Roteamento Ortogonal

Este documento descreve o algoritmo de roteamento de setas implementado em `scripts/generate_roadmap.py`.

## Visão Geral

Três tipos de roteamento ortogonal (apenas retas em 90°):

```
       ┌─── Seção 0 (Azul) ───┐
       │  ┌──────┐  ┌──────┐  │
       │  │ Nó 1 │─→│ Nó 2 │  │  ← same_row (horizontal)
       │  └──────┘  └──────┘  │
       │       ↓ ──→ ↓        │  ← bent_section (↓→↓, entra no topo)
       │    ┌──────────┐      │
       │    │  Nó 3    │     │
       │    └──────────┘      │
       └────────┬─────────────┘
                │ adjacent_section: fundo do header → topo do header
       ┌────────▼─────────────┐
       │  Seção 1 (Verde)     │
       │  ┌──────┐            │
       │  │ Nó 4 │            │
       │  └──────┘            │
       └──────────────────────┘
```

## Variáveis de Posicionamento

### Para setas internas (bent_section, same_row)

| Variável | Significado |
|----------|-------------|
| `fx_center`, `fy_bottom` | Centro X e fundo Y do nó source |
| `tx_center`, `ty_top` | Centro X e topo Y do nó target |
| `fx_right`, `fy_center` | Borda direita e centro Y do nó source |
| `tx_left`, `ty_center` | Borda esquerda e centro Y do nó target |
| `mid_y` | `(fy_bottom + ty_top) / 2` — ponto médio vertical |

### Para setas entre seções (adjacent_section, cross_shaft)

| Variável | Significado |
|----------|-------------|
| `sh_src_x` | Centro X do cabeçalho da seção origem |
| `sh_src_y` | Fundo do cabeçalho = `section_header_ys[fs] + SECTION_HEADER_H` |
| `sh_tgt_x` | Centro X do cabeçalho da seção destino |
| `sh_tgt_y` | Topo do cabeçalho destino = `section_header_ys[ts] - 8` (bg rect start) |
| `mid_y` | `(sh_src_y + sh_tgt_y) / 2` |

## Os Três Modos de Roteamento

### 1. `same_row` — Mesma fileira horizontal

**Quando**: nós na mesma seção e mesma fileira (`same_section` AND `abs(fy - ty) < 5`)

```
M fx_right,fy_center → L tx_left,ty_center    (source à esquerda)
M fx,fy_center       → L tx+tw,ty_center      (source à direita)
```

**Cor**: cor da seção | **Marker**: `arrowhead-{section_idx}`

```
M 1049 342 L 1085 342
```

### 2. `bent_section` — Mesma seção, fileiras diferentes

**Quando**: nós na mesma seção em fileiras diferentes

```
M fx_center,fy_bottom
→ L fx_center,mid_y
→ L tx_center,mid_y
→ L tx_center,ty_top          ← entra no TOPO do card
```

Onde `mid_y = (fy_bottom + ty_top) / 2`

**Cor**: cor da seção | **Marker**: `arrowhead-{section_idx}`

```
M 1586 378 L 1586 394.0 L 1067 394.0 L 1067 410
```
Node target em y=410, ty_top=410, mid_y=(378+410)/2=394

### 3. `adjacent_section` — Seções consecutivas

**Quando**: `fs + 1 == ts` (origem e destino em seções adjacentes)

Não conecta nós individuais — conecta **cabeçalhos de seções**:

```
M sh_src_x,sh_src_y
→ L sh_src_x,mid_y
→ L sh_tgt_x,mid_y
→ L sh_tgt_x,sh_tgt_y         ← entra no TOPO do header destino
```

Onde:
- `sh_src_y = section_header_ys[fs] + SECTION_HEADER_H` (fundo do header source)
- `sh_tgt_y = section_header_ys[ts] - 8` (topo do header destino)
- `mid_y = (sh_src_y + sh_tgt_y) / 2`

**Cor**: cor da seção de **origem** | **Marker**: `arrowhead-{fs}`

```
M 1240 292 L 1240 415.0 L 1240 415.0 L 1240 538
```
Source header bottom=292, target header top=538, mid_y=(292+538)/2=415
Ambos centrados em x=1240, então a seta é uma reta vertical.

### 4. `cross_shaft` — Seções não-adjacentes (salto de 2+)

**Quando**: `fs + 1 < ts` (2+ seções de distância)

Sai do header da seção origem → shaft direito → desce → topo do header destino:

```
M sh_src_x,sh_src_y
→ L shaft_x,sh_src_y
→ L shaft_x,sh_tgt_y
→ L sh_tgt_x,sh_tgt_y
```

Onde `shaft_x = content_right_edge + 50`

**Cor**: cinza `#94a3b8` | **Marker**: `arrowhead-shaft`

## Histórico de Correções

| # | Problema | Correção |
|---|----------|----------|
| 1 | Setas diagonais | Roteamento ortogonal com segmentos em 90° |
| 2 | Setas passavam por cabeçalhos | Shaft direito + bent_section sem shaft |
| 3 | Efeito "U" em conexões adjacentes | `adjacent_section` com 3 segmentos diretos |
| 4 | Ponta da seta sempre cinza | Marcadores coloridos por seção |
| 5 | Traço grosso e ponta grande | stroke-width=2.0, marker 8×6 |
| 6 | Setas internas entravam no centro do card | Revertido para **topo** do card (`ty_top`) |
| 7 | Setas entre seções conectavam nós individuais | Agora conectam **cabeçalhos** de seção (fundo→topo) |