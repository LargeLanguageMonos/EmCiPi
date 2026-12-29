import asyncio
import json

from fastmcp import Client
from openai import OpenAI

from splitex.agent.prompts import PROMPT_SISTEMA
from splitex.config import GEMINI_API_KEY, MODELO, URL_GEMINI
from splitex.tools.server import mcp

MAX_VUELTAS = 8

cliente = OpenAI(api_key=GEMINI_API_KEY, base_url=URL_GEMINI)


async def obtener_herramientas(cliente_mcp) -> list:
    herramientas = []
    for t in await cliente_mcp.list_tools():
        herramientas.append({
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.input_schema,
            },
        })
    return herramientas


async def ejecutar(cliente_mcp, llamada) -> str:
    nombre = llamada.function.name
    print(f"Herramienta: {nombre} {llamada.function.arguments}")

    try:
        argumentos = json.loads(llamada.function.arguments)
        resultado = await cliente_mcp.call_tool(nombre, argumentos)
        texto = json.dumps(resultado.structured_content, ensure_ascii=False)
    except Exception as error:
        texto = f"Error: {error}"

    print(f"Resultado: {texto}")
    return texto


async def responder(cliente_mcp, mensajes: list) -> str:
    herramientas = await obtener_herramientas(cliente_mcp)

    for _ in range(MAX_VUELTAS):
        print(f"Petición al modelo ({len(mensajes)} mensajes)")
        respuesta = cliente.chat.completions.create(
            model=MODELO,
            messages=mensajes,
            tools=herramientas,
        )

        mensaje = respuesta.choices[0].message
        mensajes.append(mensaje)

        if not mensaje.tool_calls:
            return mensaje.content

        for llamada in mensaje.tool_calls:
            mensajes.append({
                "role": "tool",
                "tool_call_id": llamada.id,
                "content": await ejecutar(cliente_mcp, llamada),
            })

    return "No he podido completar la petición."


async def main():
    mensajes = [
        {"role": "system", "content": PROMPT_SISTEMA},
        {"role": "user", "content": "¿Qué grupos hay?"},
    ]

    async with Client(mcp) as cliente_mcp:
        print(await responder(cliente_mcp, mensajes))


if __name__ == "__main__":
    asyncio.run(main())