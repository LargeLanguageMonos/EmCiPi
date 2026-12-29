# SplitEx

Agente conversacional para llevar los gastos compartidos de un grupo de amigos. Le escribes en lenguaje natural y él usa herramientas propias para guardar los gastos, calcular los saldos y decir quién debe pagar a quién.

Práctica de Procesamiento del Lenguaje Natural sobre agentes LLM y FastMCP.

El enunciado pide la API de OpenAI. Usamos la API de Gemini, con permiso del profesor, a través de la librería `openai` (Chat Completions).

## Qué hace

- Crea varios grupos de gastos.
- Apunta gastos repartidos a partes iguales o desiguales.
- Calcula el saldo de cada persona.
- Propone los pagos para saldar el grupo.
- Pide confirmación antes de crear un grupo, añadir un gasto o borrarlo.

Los cálculos los hace el código, nunca el modelo.

## Requisitos

- [uv](https://docs.astral.sh/uv/)
- Python 3.14 (uv lo instala si falta)
- Una clave de la API de Gemini, que se crea en [Google AI Studio](https://aistudio.google.com/apikey)

## Instalación

```bash
git clone https://github.com/LargeLanguageMonos/EmCiPi.git
cd EmCiPi
uv sync
```

Crea un archivo `.env` en la raíz del proyecto:

```
GEMINI_API_KEY=tu_clave
```

Opcionalmente puedes añadir:

- `MODELO`: modelo de Gemini. Por defecto, `gemini-3.5-flash-lite`.
- `RUTA_DATOS`: archivo JSON donde se guardan los datos. Por defecto, `data/splitex.json`.

En el nivel gratuito, Google puede usar lo que envías para mejorar sus productos, así que conviene usar datos inventados.

## Uso

```bash
uv run splitex
```

Escribe `salir` para terminar. Los datos se conservan entre una ejecución y otra.

Mientras conversas se muestran las peticiones al modelo y las llamadas a herramientas:

```
Tú: ¿cómo van los saldos?

  [Modelo]      Petición con 22 mensajes
  [Herramienta] consultar_saldos
  [Argumentos]  {"grupo_id":"007814e0"}
  [Resultado]   {"Ana": -667, "Luis": 3000, "Eva": -2333}
  [Modelo]      Petición con 24 mensajes

SplitEx: Estos son los saldos actuales del grupo Viaje:

Ana: -6,67 €
Luis: 30,00 €
Eva: -23,33 €
```

## Herramientas

El servidor MCP está hecho con FastMCP y ofrece estas herramientas:

| Herramienta | Qué hace |
|---|---|
| `crear_grupo` | Crea un grupo con sus participantes |
| `listar_grupos` | Muestra los grupos y sus personas |
| `listar_gastos` | Muestra los gastos de un grupo |
| `anadir_gasto` | Apunta un gasto |
| `borrar_gasto` | Borra un gasto |
| `consultar_saldos` | Calcula cuánto debe o le deben a cada persona |
| `liquidar_grupo` | Indica quién paga a quién |

Las cantidades se guardan en céntimos, como números enteros, para evitar errores de redondeo.

## Cómo funciona

1. La interfaz envía tu mensaje al modelo junto con la lista de herramientas.
2. Si el modelo pide una herramienta, el agente la ejecuta mediante el cliente MCP.
3. El resultado vuelve al modelo.
4. Se repite hasta que el modelo responde con texto, con un máximo de 8 vueltas.

## Estructura

```
src/splitex/
    config.py          Clave, modelo y ruta de los datos
    core/              Modelos y cálculo de saldos
    storage/           Lectura y escritura del JSON
    tools/             Servidor MCP y funciones de apoyo
    agent/             Bucle de herramientas y prompt del sistema
    interfaces/        Chat por terminal
tests/                 Pruebas de los saldos y del almacenamiento
```

## Pruebas

```bash
uv run pytest
```

## Limitaciones

- La confirmación antes de guardar o borrar depende del prompt; el código no la obliga.
- El archivo JSON se reescribe entero en cada cambio y no admite varios usuarios a la vez.
- Los pagos propuestos son como mucho uno menos que el número de personas, pero no siempre son el mínimo posible.
