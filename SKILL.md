---
name: study-roadmap-generator
description: Gera roadmaps de estudo visuais estilo roadmap.sh em PDF para qualquer tópico. Pesquisa learning paths e produz um PDF com nós interconectados por seções.
version: 2.2.0
author: Hermes Agent + User
license: MIT
metadata:
  hermes:
    tags: [roadmap, study, learning, pdf, education]
    related_skills: []
---

# Study Roadmap Generator

Gera roadmaps de estudo visuais **no estilo roadmap.sh** para qualquer tópico. Quando o usuário pedir um roadmap (ex: "quero aprender Docker", "faz um roadmap de Kubernetes"), siga o fluxo abaixo.

## Quando Usar

- Usuário pede "roadmap", "guia de estudos", "plano de aprendizado" para um tópico
- Usuário pergunta "como aprender X" ou "por onde começar em Y"
- Usuário pede "cronograma de estudos" para uma tecnologia/conceito

## Fluxo de Trabalho

### 1. Pesquisar o Tópico

Pesquise o learning path do tópico. **Fonte primária:** navegue para `https://roadmap.sh/<topic>` com `browser_navigate` — o site mantém roadmaps comunitários curados e o snapshot do SVG já dá a estrutura de nós. Consulte `references/roadmap-sources.md` para o passo a passo completo de extração e fontes alternativas.

Busque por:

- Conceitos fundamentais (o que é, para que serve, instalação)
- Tópicos progressivos (do básico ao avançado)
- Recursos recomendados (documentação, cursos, livros, canais)

Estruture mentalmente os tópicos em **3 a 8 seções** que representem estágios de aprendizado, e dentro de cada seção de **2 a 6 tópicos**.

### 2. Estruturar os Dados

Monte um JSON seguindo este formato exato:

```json
{
  "topic": "Docker",
  "description": "Do zero ao domínio de containers — aprenda Docker em etapas conectadas",
  "sections": [
    {"name": "Introdução", "color": "#a5d8ff"},
    {"name": "Imagens & Containers", "color": "#b2f2bb"},
    {"name": "Gerenciamento", "color": "#d0bfff"},
    {"name": "Produção & Orquestração", "color": "#ffd43b"}
  ],
  "nodes": [
    {"id": 1, "title": "O que é Docker?", "section": 0},
    {"id": 2, "title": "Instalação (Linux/Mac/Win)", "section": 0},
    {"id": 3, "title": "docker run/ps/stop/rm", "section": 1},
    {"id": 4, "title": "Dockerfile: Sua Primeira Image", "section": 1}
  ],
  "edges": [
    {"from": 1, "to": 2},
    {"from": 2, "to": 3},
    {"from": 3, "to": 4}
  ],
  "resources": [
    {"title": "Documentação Oficial", "url": "https://..."},
    {"title": "Curso Grátis no YouTube", "url": "https://..."}
  ]
}
```

**Regras:**

- **Seções**: 3 a 8 seções. Nomes curtos e descritivos.
- **Nós**: 2 a 6 por seção. Títulos de no máximo ~40 caracteres.
- **Arestas**: conectam os nós sequencialmente, formando o caminho de aprendizado. Um nó pode se conectar a vários destinos (branching).
- **Resources**: pelo menos 3 links reais pesquisados.
- **Cores das seções** (use a paleta nórdica/suíça do Design abaixo, na ordem fixa: azul cobalto, verde esmeralda, violeta, âmbar, rubi, laranja, ciano, grafite).
- O JSON deve ser válido — valide mentalmente antes de prosseguir.

### 3. Salvar o JSON

Salve em:

```
~/.hermes/skills/study-roadmap-generator/scripts/roadmap_data.json
```

### 4. Gerar o PDF

Execute o script gerador:

```bash
python3 ~/.hermes/skills/study-roadmap-generator/scripts/generate_roadmap.py \
  ~/.hermes/skills/study-roadmap-generator/scripts/roadmap_data.json \
  -o ~/roadmaps/<topic>
```

Isso cria um único arquivo:

- `~/roadmaps/<topic>.pdf` — pronto para visualizar e imprimir

**Importante**: execute o comando acima diretamente, sem verificar antes se o arquivo de saída já existe. Não use `ls`, `stat` ou qualquer checagem prévia no caminho — o script sobrescreve automaticamente.

## Design do Roadmap

### Paleta Nórdica/Suíça
| Ordem | Cor | Hex |
|-------|-----|-----|
| 1ª | Azul cobalto | `#2563eb` |
| 2ª | Verde esmeralda | `#059669` |
| 3ª | Violeta | `#7c3aed` |
| 4ª | Âmbar | `#d97706` |
| 5ª | Rubi | `#dc2626` |
| 6ª | Laranja | `#ea580c` |
| 7ª | Ciano | `#0891b2` |
| 8ª | Grafite | `#4b5563` |

### Elementos Visuais
- **Barra de acento** preta fina no topo da página
- **Título** grande em negrito com descrição centralizada
- **Seções** com badge numerado (círculo com número) + nome em bold + linha pontilhada horizontal
- **Cards** brancos com sombra suave (drop-shadow), faixa lateral de 6px na cor da seção e borda sutil
- **Setas** refinadas com cantos arredondados (`stroke-linejoin: round`):
  - Mesma fileira: seta horizontal curta na cor da seção
  - Mesma seção, fileiras diferentes: escada ortogonal de 3 segmentos (↓→↓) na cor da seção, **entra no topo** do card target
  - **Seções consecutivas**: conexão direta entre **cabeçalhos** das seções — sai do fundo do header da seção origem, entra no topo do header da seção destino, na cor da seção de origem
  - Seções não-adjacentes (salto de 2+): sai do header seção origem → shaft direito → desce → entra no topo do header seção destino, cinza #94a3b8
- **Seção de recursos** ao final com divisória, título com emoji 📚, bolinhas coloridas para cada recurso, URL em cinza claro
- **Footer** discreto com data de geração

### Roteamento de Setas

> Documentação técnica detalhada do algoritmo: `skill_view(name='study-roadmap-generator', file_path='references/arrow-routing.md')`

Quatro tipos de conexão, todas ortogonais (apenas linhas retas em 90°):

| Tipo | Quando | Rota | Cor | Ponta |
|------|--------|------|-----|-------|
| `same_row` | Nós na mesma fileira horizontal | → reta horizontal direita/esquerda | Cor da seção | Cor da seção |
| `bent_section` | Nós na mesma seção, fileiras diferentes | ↓→↓ (entra no **topo** do card target) | Cor da seção | Cor da seção |
| `adjacent_section` | Nós em seções consecutivas (fs+1 == ts) | Sai do **fundo do header** da seção origem, entra no **topo do header** da seção destino — ↓→↓ direto | Cor da seção de origem | Cor da seção de origem |
| `cross_shaft` | Seções não-adjacentes (fs+1 < ts) | Sai do header → shaft → desce → **topo** do header destino | Cinza #94a3b8 | Cinza #94a3b8 |

**Princípios:**
- `bent_section`: `mid_y = (fy_bottom + ty_top) / 2` — a seta desce até o ponto médio vertical entre o fundo do nó source e o **topo** do nó target, depois desce verticalmente até o topo.
- `adjacent_section`: sai do fundo do header da seção origem (`sh_src_y = section_header_ys[fs] + SECTION_HEADER_H`), `mid_y = (sh_src_y + sh_tgt_y) / 2`, entra no **topo** do header da seção destino (`sh_tgt_y = section_header_ys[ts] - 8`).
- `adjacent_section` substituiu o antigo uso do shaft para seções consecutivas — acabou com o efeito "U" de ir até a coluna direita e voltar.
- `cross_shaft` só é usado para saltos de 2+ seções (ex: seção 0 → seção 2). Sai do header da seção origem → shaft vertical → entra no **topo** do header da seção destino.

**Parâmetros:**
- `ARROW_SHAFT_X = content_right_edge + 50`
- Espessura: `stroke-width=2.0`
- Arrowhead: triângulo 8×6 (reduzido de 12×8), fill #94a3b8
- CSS: `.arrow-smooth { stroke-linejoin: round; stroke-linecap: round; fill: none; }`

**Path `bent_section` (4 pts, 3 segmentos, entra no **topo** do card target):**\n```\nM fx_center,fy_bottom → L fx_center,mid_y → L tx_center,mid_y → L tx_center,ty_top\n```\nPerna 1: desce do centro da origem até `mid_y = (fy_bottom + ty_top) / 2`. 2: cruza horizontalmente até o centro X do target. 3: desce até o topo do target.\n\n**Path `adjacent_section` (4 pts, 3 segmentos, sai do fundo do header, entra no topo do header destino):**\n```\nM sh_src_x,sh_src_y → L sh_src_x,mid_y → L sh_tgt_x,mid_y → L sh_tgt_x,sh_tgt_y\n```\nOnde `sh_src_y = section_header_ys[fs] + SECTION_HEADER_H`, `sh_tgt_y = section_header_ys[ts] - 8`, `mid_y = (sh_src_y + sh_tgt_y) / 2`.

**Path `cross_shaft` (4 pts, 3 segmentos, sai do header → shaft → desce → topo do header destino):**\n```\nM sh_src_x,sh_src_y → L shaft_x,sh_src_y → L shaft_x,sh_tgt_y → L sh_tgt_x,sh_tgt_y\n```

Informe ao usuário:

- O caminho absoluto do PDF gerado
- Quantas seções e quantos tópicos o roadmap tem
- Um resumo breve do que cada seção cobre
- **Pergunte se quer ajustar algo**: adicionar/remover tópicos, mudar ordem, refazer com outro foco

## Estrutura do Layout

O PDF gerado segue o estilo roadmap.sh:

- **Título e descrição** no topo
- **Seções** com fundo colorido sutil e cabeçalho sólido
- **Nós** como retângulos brancos com borda na cor da seção
- **Setas** conectando os nós: setas horizontais entre nós na mesma linha, setas em L entre seções diferentes
- **Recursos recomendados** no rodapé
- Layout vertical (scroll), tamanho A4 (2480×3508px a 300 DPI)
- O canvas cresce dinamicamente conforme o número de nós

## Exemplo de Dados

O arquivo `~/.hermes/skills/study-roadmap-generator/scripts/roadmap_data.json` contém dados de exemplo que podem ser usados como template (substitua o conteúdo).

## Armadilhas Comuns

1. **Pular a pesquisa** — não invente tópicos sem conhecer o assunto. Use `browser_navigate` para `roadmap.sh/<topic>` como fonte primária (veja `references/roadmap-sources.md`). Se não conhece o tópico, consulte as fontes alternativas listadas no reference.
2. **JSON inválido** — sempre valide o JSON. Um erro de vírgula ou bracket quebra tudo.
3. **IDs duplicados de nós** — cada nó precisa de um `id` único inteiro.
4. **Arestas órfãs** — todo `from` e `to` em `edges` deve referenciar um `id` existente em `nodes`.
5. **Títulos longos demais** — títulos com mais de ~45 caracteres podem cortar no PDF.
6. **Esquecer de criar o diretório `~/roadmaps/`** — o script cria automaticamente.
7. **Nós em seção inexistente** — o índice `section` em cada nó deve ser válido (0 a N-1, onde N é o número de seções).
8. **Emojis podem não renderizar** — alguns visualizadores de PDF não suportam emoji. Prefira usar apenas texto.
9. **Apenas PDF** — o script gera PDF como saída final. O SVG intermediário é removido automaticamente. Use `--keep-svg` para debug.
10. **Caracteres especiais** — o script escapa `&`, `<`, `>`, `"`, `'` automaticamente no SVG/PDF.
11. **Overlap de recursos** — o espaçamento entre itens da seção de recursos deve ser 60px (não 34), pois cada recurso tem título + URL (duas linhas). Se estiver apertado, aumente o multiplicador de `ri * 34` e `len * 34` para `60`.

## Checklist de Verificação

- [ ] Pesquisei o tópico adequadamente
- [ ] Estruturei os dados no formato correto (sections + nodes + edges)
- [ ] Cada nó tem id único, title e section válida
- [ ] Cada aresta conecta IDs existentes
- [ ] 3 a 8 seções com cores variadas
- [ ] Resources com links reais
- [ ] JSON é válido
- [ ] Script executou sem erros e gerou .pdf
- [ ] Informei o caminho e resumo ao usuário
- [ ] Perguntei se quer ajustar o roadmap