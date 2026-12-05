"""MCP server (stdio) da TODO list - Exercicio 4.2.

Expoe duas tools que chamam a API REST do exercicio 4.1 (localhost:8000):
- criar_tarefa(titulo)  -> POST /tarefas
- listar_tarefas()      -> GET  /tarefas

Nao imprime nada no stdout: no transporte stdio, o stdout e o canal do
protocolo MCP.
"""

import logging

import httpx

# Silencia os logs informativos ("HTTP Request: ...", "Processing request ...").
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("mcp").setLevel(logging.WARNING)

try:  # SDK mcp 1.x (versao usada no tutorial)
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError:  # SDK mcp 2.x renomeou FastMCP para MCPServer
    from mcp.server.mcpserver import MCPServer as FastMCP

# 127.0.0.1 em vez de "localhost": no Windows, "localhost" pode tentar IPv6
# (::1) primeiro, e o uvicorn escuta so em IPv4 por padrao.
API = "http://127.0.0.1:8000"

mcp = FastMCP("tarefas-mcp")


@mcp.tool()
def criar_tarefa(titulo: str) -> dict:
    """Cria uma tarefa na API e devolve o objeto criado."""
    resp = httpx.post(f"{API}/tarefas", json={"titulo": titulo}, timeout=10)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def listar_tarefas() -> list:
    """Lista todas as tarefas cadastradas na API."""
    resp = httpx.get(f"{API}/tarefas", timeout=10)
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()  # transporte stdio por padrao
