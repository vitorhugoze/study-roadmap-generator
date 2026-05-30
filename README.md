# Study Roadmap Generator

Gera roadmaps de estudo visuais no estilo roadmap.sh em PDF — estruturados, profissionais e prontos para utilizar e compartilhar.

Version 2.2.0 | MIT License | Python 3.8+

---

## Como Usar

Pesquise o tópico (roadmap.sh é a fonte primária), monte um JSON estruturado e execute o gerador:

```bash
python3 scripts/generate_roadmap.py scripts/roadmap_data.json -o ~/roadmaps/docker
```

Resultado: PDF pronto para visualizar, imprimir e compartilhar.

## Estrutura de Dados

O gerador aceita um JSON simples com seções, nós, arestas e recursos:

```json
{
  "topic": "Docker",
  "description": "Do zero ao domínio de containers",
  "sections": [
    {"name": "Introdução", "color": "#2563eb"},
    {"name": "Imagens & Containers", "color": "#059669"}
  ],
  "nodes": [
    {"id": 1, "title": "O que é Docker?", "section": 0},
    {"id": 2, "title": "Instalação (Linux/Mac/Win)", "section": 0},
    {"id": 3, "title": "docker run/ps/stop/rm", "section": 1}
  ],
  "edges": [
    {"from": 1, "to": 2},
    {"from": 2, "to": 3}
  ],
  "resources": [
    {"title": "Documentação Oficial", "url": "https://docs.docker.com/"}
  ]
}
```

---

## Fluxo de Funcionamento

```
Pesquisa (roadmap.sh)
      |
      v
Estruturação (JSON)
      |
      v
Validação (Schema)
      |
      v
Geração (Algoritmo Layout)
      |
      v
Conversão (SVG → PDF)
      |
      v
Entrega (~/roadmaps/topico.pdf)
```

---

## Requisitos

Python 3.8+ com suporte a:
- JSON parsing (built-in)
- SVG generation
- PDF rendering (wkhtmltopdf ou equivalente)
