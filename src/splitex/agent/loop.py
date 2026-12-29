import json

from openai import OpenAI

from splitex.config import GEMINI_API_KEY, MODELO, URL_GEMINI

MAX_VUELTAS = 8

cliente = OpenAI(api_key=GEMINI_API_KEY, base_url=URL_GEMINI)


async def obtener_herramientas(clientes_mcp: list) -> tuple[list, dict]:
    herramientas = []
    duenos = {}
    for cliente_mcp in clientes_mcp:
        for t in await cliente_mcp.list_tools():
            duenos[t.name] = cliente_mcp
            herramientas.append({
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.input_schema,
                },
            })
    return herramientas, duenos


async def ejecutar(duenos: dict, llamada) -> str:
    nombre = llamada.function.name
    print(f"  [Herramienta] {nombre}")
    print(f"  [Argumentos]  {llamada.function.arguments}")

    try:
        argumentos = json.loads(llamada.function.arguments)
        resultado = await duenos[nombre].call_tool(nombre, argumentos)
        if resultado.structured_content is None:
            texto = resultado.content[0].text
        else:
            texto = json.dumps(resultado.structured_content, ensure_ascii=False)
    except Exception as error:
        texto = f"Error: {error}"

    print(f"  [Resultado]   {texto}")
    return texto


async def responder(clientes_mcp: list, mensajes: list) -> str:
    herramientas, duenos = await obtener_herramientas(clientes_mcp)

    for _ in range(MAX_VUELTAS):
        print(f"  [Modelo]      Petición con {len(mensajes)} mensajes")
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
                "content": await ejecutar(duenos, llamada),
            })

    return "No he podido completar la petición."
