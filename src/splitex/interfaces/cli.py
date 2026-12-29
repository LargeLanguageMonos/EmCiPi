import asyncio

from fastmcp import Client
from openai import OpenAIError

from splitex.agent.loop import responder
from splitex.agent.prompts import PROMPT_SISTEMA
from splitex.config import URL_DIVISAS
from splitex.tools.server import mcp


async def chat():
    print("Hola, soy SplitEx. Escribe 'salir' para terminar.")

    mensajes = [{"role": "system", "content": PROMPT_SISTEMA}]

    async with Client(mcp) as propio, Client(URL_DIVISAS) as divisas:
        while True:
            texto = input("\nTú: ").strip()

            if texto.lower() == "salir":
                print("\nSplitEx: ¡Hasta luego!")
                break

            if texto == "":
                print("\nSplitEx: Escribe un mensaje, por favor.")
                continue

            mensajes.append({"role": "user", "content": texto})

            print()
            try:
                respuesta = await responder([propio, divisas], mensajes)
            except OpenAIError as error:
                print(f"\nSplitEx: No he podido hablar con el modelo.\n{error}")
                print("\nAntes de repetir un cambio, pregúntame qué hay guardado.")
                continue

            print(f"\nSplitEx: {respuesta}")


def main():
    asyncio.run(chat())


if __name__ == "__main__":
    main()
