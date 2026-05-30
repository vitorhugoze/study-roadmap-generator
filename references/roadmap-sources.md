# Roadmap Sources

Fontes confiáveis para estruturar learning paths de qualquer tecnologia.

## roadmap.sh (Fonte Primária)

O site **roadmap.sh** mantém roadmaps comunitários curados para dezenas de tecnologias. Como o PDF gerado já é estilizado no formato roadmap.sh, esta é a fonte ideal para obter a estrutura de seções e tópicos.

**Como usar:**
1. Navegue para `https://roadmap.sh/<topic>` (ex: `https://roadmap.sh/golang`, `https://roadmap.sh/docker`, `https://roadmap.sh/python`)
2. Use `browser_snapshot(full=true)` para obter a lista completa de nós do SVG
3. Extraia os tópicos do snapshot — aparecem como `StaticText` no SVG root
4. Agrupe por lógica em seções (2 a 6 tópicos por seção, 3 a 8 seções no total)

**URLs comuns:**
- `https://roadmap.sh/golang`
- `https://roadmap.sh/docker`
- `https://roadmap.sh/kubernetes`
- `https://roadmap.sh/python`
- `https://roadmap.sh/javascript`
- `https://roadmap.sh/react`
- `https://roadmap.sh/nodejs`
- `https://roadmap.sh/devops`
- `https://roadmap.sh/backend`
- `https://roadmap.sh/frontend`
- `https://roadmap.sh/rust`
- `https://roadmap.sh/typescript`
- `https://roadmap.sh/postgresql-dba`
- `https://roadmap.sh/ai-data-scientist`

**Limitações:**
- roadmap.sh cobre principalmente tecnologias populares — tópicos de nicho podem não ter roadmap
- O snapshot pode conter cookies/privacy popup — aceite ou rejeite antes de capturar full content
- Alguns roadmaps são muito grandes (30+ nós) — filtre para 2-6 tópicos por seção no JSON final

## Fontes Alternativas

Quando roadmap.sh não cobre o tópico:

| Fonte | URL | Formato |
|-------|-----|---------|
| GitHub Awesome Lists | `https://github.com/sindresorhus/awesome` | listas curadas por tópico |
| Coursera / Udemy syllabi | Pesquisa Google "curso <topic> syllabus" | estrutura de módulos |
| Documentação oficial | `go.dev/doc/`, `docs.docker.com/` | getting started guides |
| YouTube playlists | Pesquisa "learn <topic> tutorial roadmap" | video series structure |

## Extração de Conteúdo

Para roadmap.sh, após navegar:
1. `browser_click` no botão "Accept All" (@e18) se popup de cookies aparecer
2. `browser_snapshot(full=true)` — o SVG root contém todos os nós como `StaticText`
3. O snapshot mostra a hierarquia visual: seções principais seguidas de tópicos filhos
4. Anote manualmente a ordem e agrupamento para o JSON

Para outras fontes, use `browser_navigate` + `browser_snapshot` ou ferramentas de pesquisa disponíveis para colher a estrutura.