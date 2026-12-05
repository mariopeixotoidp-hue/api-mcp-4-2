# MCP server da TODO list — Exercício 4.2

MCP server local (transporte **stdio**) que fica na frente da API REST do
[Exercício 4.1](https://github.com/mariopeixotoidp-hue/api-tarefas-4-1) e expõe
duas *tools* para agentes de IA:

```
Agente / LLM  ──MCP──▶  servidor_mcp.py  ──HTTP──▶  API 4.1 (localhost:8000)
```

| Tool | Assinatura | Chamada à API |
|---|---|---|
| `criar_tarefa` | `criar_tarefa(titulo: str) -> dict` | `POST /tarefas` |
| `listar_tarefas` | `listar_tarefas() -> list` | `GET /tarefas` |

## Arquivos

- `servidor_mcp.py` — o MCP server. Compatível com o SDK `mcp` 1.x (`FastMCP`) e 2.x (`MCPServer`).
- `cliente_teste.py` — sobe o server via stdio, lista as tools, chama as duas e
  imprime **um único envelope JSON** no stdout.
- `requirements.txt` — `mcp` e `httpx`.

## Como rodar

1. **Terminal A** — no repositório do 4.1, suba a API (reinicie para o store ficar limpo):
   ```bash
   python -m uvicorn app.main:app --port 8000
   ```
2. **Terminal B** — neste repositório:
   ```bash
   python -m pip install -r requirements.txt
   python cliente_teste.py
   ```

Saída esperada (com a API recém-iniciada):

```json
{"tools": ["criar_tarefa", "listar_tarefas"], "criar_resultado": {"id": 1, "titulo": "tarefa via mcp", "concluida": false}, "listar_resultado": [{"id": 1, "titulo": "tarefa via mcp", "concluida": false}]}
```

## Validação

Com a API do 4.1 no ar:

```bash
autograde validar 4.2
```

## Reflexão — o que o MCP escondeu?

O MCP tornou irrelevante para o agente **como** a API é chamada — a URL, o verbo
HTTP (`POST`/`GET`), o cabeçalho `Content-Type` e o formato do corpo da
requisição: o agente só precisa saber que existe a tool `criar_tarefa(titulo)`.
