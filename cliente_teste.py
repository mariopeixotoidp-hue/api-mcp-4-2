"""Cliente de teste do MCP server - Exercicio 4.2.

Sobe o servidor_mcp.py via stdio, lista as tools, chama criar_tarefa e
listar_tarefas e imprime no stdout UM unico envelope JSON (e nada mais).
"""

import asyncio
import json
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"


def _extrair(resultado):
    """Converte o resultado de call_tool em objeto Python.

    Versoes recentes do SDK trazem `structuredContent` (listas vem embrulhadas
    em {"result": [...]}). Versoes antigas so trazem `content`, e uma lista
    pode vir quebrada em varios blocos de texto, um por item.
    """
    if getattr(resultado, "isError", False):
        textos = " ".join(getattr(c, "text", "") for c in resultado.content)
        raise RuntimeError(f"a tool devolveu erro: {textos}")

    estruturado = getattr(resultado, "structuredContent", None)
    if estruturado is not None:
        if isinstance(estruturado, dict) and set(estruturado) == {"result"}:
            return estruturado["result"]
        return estruturado

    itens = [json.loads(c.text) for c in resultado.content if getattr(c, "text", None)]
    if len(itens) == 1:
        return itens[0]
    return itens


async def main(errlog) -> dict:
    # sys.executable: usa o mesmo Python (com mcp e httpx instalados) para o server.
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    # errlog: os logs do server (stderr) vao para um arquivo temporario, e nao
    # para o terminal. O autograde junta stdout e stderr; qualquer log extra
    # depois do JSON invalida o envelope.
    async with stdio_client(params, errlog=errlog) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            nomes = [t.name for t in tools.tools]

            criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
            listar = await session.call_tool("listar_tarefas", {})

            criar_resultado = _extrair(criar)
            listar_resultado = _extrair(listar)
            if isinstance(listar_resultado, dict):
                listar_resultado = [listar_resultado]

            return {
                "tools": nomes,
                "criar_resultado": criar_resultado,
                "listar_resultado": listar_resultado,
            }


if __name__ == "__main__":
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as log_servidor:
        try:
            envelope = asyncio.run(main(log_servidor))
        except BaseException:
            # So em caso de falha: mostra o log do server para facilitar o diagnostico.
            log_servidor.seek(0)
            sys.stderr.write(log_servidor.read())
            raise
    print(json.dumps(envelope, ensure_ascii=False))
