# 💸 SplitEx: agente de gastos compartidos con FastMCP

Esta práctica de **Procesamiento de Lenguaje Natural** desarrolla un **agente conversacional** para llevar los gastos compartidos de grupos de amigos, basado en un **LLM** con herramientas propias definidas con **FastMCP** y un servidor MCP público de divisas.

El usuario escribe en lenguaje natural y el modelo decide qué herramienta usar para guardar los gastos, calcular los saldos o indicar quién debe pagar a quién. El enunciado plantea la API de OpenAI; con permiso del profesor se utiliza la **API de Gemini**, a través de la librería `openai` (Chat Completions).

```text
mensaje del usuario
        ↓
modelo (Gemini) + lista de herramientas
        ↓
llamada a una herramienta
        ↓
servidor MCP propio (FastMCP) o de divisas (Frankfurter)
        ↓
JSON local, cálculo de saldos o cambio de moneda
        ↓
respuesta en lenguaje natural
```

## 🎯 Objetivos

- Construir un agente conversacional que use herramientas cuando las necesite.
- Desarrollar un servidor MCP propio con FastMCP.
- Combinar las herramientas propias con las de un servidor MCP público.
- Gestionar varios grupos, con repartos a partes iguales y desiguales.
- Calcular los saldos y los pagos con código, nunca con el modelo.
- Pedir confirmación antes de crear un grupo, añadir un gasto o borrarlo.
- Mostrar las peticiones al modelo y las llamadas a herramientas.

## 🧠 Conceptos principales

### Llamada a herramientas

El modelo no ejecuta nada. Recibe el nombre, la descripción y los parámetros de cada herramienta y, cuando necesita una, devuelve su nombre y los argumentos en formato JSON. El programa la ejecuta y le envía el resultado.

### MCP y FastMCP

**MCP** (*Model Context Protocol*) es un estándar para ofrecer herramientas a un modelo. **FastMCP** genera la descripción de cada herramienta a partir de una función de Python, sus tipos y su *docstring*.

### Saldos

El saldo de cada persona es lo que ha pagado menos lo que le corresponde:

$$
\text{saldo}(p) = \text{pagado}(p) - \sum_{g} \text{parte}_g(p)
$$

En cada gasto, la parte de cada participante es proporcional a su peso:

$$
\text{parte}_g(p) = \left\lfloor \frac{\text{cantidad}_g \cdot \text{peso}_g(p)}{\sum_{q} \text{peso}_g(q)} \right\rfloor
$$

Las cantidades se guardan en **céntimos**, como enteros. Los céntimos que sobran al dividir se reparten de uno en uno entre los primeros participantes, así los saldos siempre suman cero.

### Liquidación

En cada paso, quien más debe paga a quien más le deben. Con `n` personas salen como mucho `n − 1` pagos.

## 🏗️ Proceso realizado

### 1. Modelos y cálculo

Se definen las personas, los grupos y los gastos con `dataclass`, y las funciones `calcular_saldos` y `liquidar`.

### 2. Almacenamiento

Los datos se guardan en un archivo JSON local, por lo que se conservan entre una ejecución y otra.

### 3. Servidor MCP

| Herramienta | Qué hace |
|---|---|
| `crear_grupo` | Crea un grupo con sus participantes |
| `listar_grupos` | Muestra los grupos y sus personas |
| `listar_gastos` | Muestra los gastos de un grupo |
| `anadir_gasto` | Apunta un gasto |
| `borrar_gasto` | Borra un gasto |
| `consultar_saldos` | Calcula cuánto debe o le deben a cada persona |
| `liquidar_grupo` | Indica quién paga a quién |

### 4. MCP público de divisas

Se conecta el servidor MCP público de [Frankfurter](https://frankfurter.dev/mcp/), que no necesita clave. Cuando un gasto está en otra moneda, el modelo usa `convert` para pasarlo a euros y después `anadir_gasto` para guardarlo. El agente abre un cliente MCP para cada servidor y sabe a cuál pertenece cada herramienta.

### 5. Agente

El bucle envía la conversación al modelo, ejecuta las herramientas que pida y le devuelve los resultados, hasta que responde con texto o se alcanzan 8 vueltas. El *prompt* del sistema fija las reglas: no calcular, no inventar datos, preguntar lo que falte y confirmar los cambios.

### 6. Interfaz

Un chat por terminal que conserva el historial de la conversación y avisa si falla la API, sin cerrarse.

## 📁 Estructura del proyecto

```text
EmCiPi/
├── src/splitex/
│   ├── config.py
│   ├── core/
│   ├── storage/
│   ├── tools/
│   ├── agent/
│   └── interfaces/
├── tests/
├── docs/
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── LICENSE
└── README.md
```

| Ruta | Contenido |
|---|---|
| `config.py` | Clave, modelo y ruta de los datos |
| `core/` | Modelos y cálculo de saldos |
| `storage/` | Lectura y escritura del JSON |
| `tools/` | Servidor MCP y funciones de apoyo |
| `agent/` | Bucle de herramientas y *prompt* del sistema |
| `interfaces/` | Chat por terminal |
| `tests/` | Pruebas de los saldos y del almacenamiento |
| `docs/` | Enunciado de la práctica |

## 📈 Resultados

### Conversación de prueba

Grupo de Ana, Luis y Eva. Ana paga una cena de 30 € para los tres, y Luis una factura de 40 € entre Ana y Eva, en la que Ana paga el doble.

| Persona | Saldo |
|---|---:|
| Ana | −6,67 € |
| Luis | +30,00 € |
| Eva | −23,33 € |

Pagos propuestos: Eva paga 23,33 € a Luis y Ana paga 6,67 € a Luis.

### Gasto en otra moneda

Luis paga una cena de 40 libras para Ana y él. El agente la convierte a 47,88 € con el cambio de ese día, la guarda como «Cena (40,00 GBP)» y propone que Ana pague 23,94 € a Luis.

### Ejemplo de ejecución

```text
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

## 🔎 Conclusiones

1. **Las descripciones bastan para que el modelo elija la herramienta.** En la prueba consultó primero los grupos para obtener los ids y después añadió el gasto.
2. **Dejar los cálculos al código da resultados exactos.** El modelo solo convierte céntimos a euros y redacta la respuesta.
3. **El *prompt* controla el comportamiento.** El modelo pidió confirmación antes de cada cambio y rechazó una pregunta ajena a los gastos.
4. **Una regla en el *prompt* no es una garantía.** Que confirme depende del modelo, no del programa.

## ⚠️ Limitaciones

- La confirmación antes de guardar o borrar depende del *prompt*; el código no la obliga.
- El archivo JSON se reescribe entero en cada cambio y no admite varios usuarios a la vez.
- Los pagos propuestos no siempre son el mínimo posible.
- No se puede añadir una persona a un grupo ya creado.
- El cambio de moneda es un tipo de referencia del día en que se apunta; el banco puede cobrar algo distinto.
- El agente necesita que el servidor de divisas esté disponible para arrancar.
- El nivel gratuito de Gemini limita las peticiones, y Google puede usar lo que se envía para mejorar sus productos, por lo que conviene usar datos inventados.

Como posible mejora, se podrían obligar las confirmaciones desde el código y permitir que el agente funcione sin el servidor de divisas.

## ⚙️ Requisitos

- Python 3.14 o superior.
- FastMCP.
- openai.
- python-dotenv.
- pytest, para las pruebas.
- uv, recomendado para instalar las dependencias del proyecto.
- Una clave de la API de Gemini, que se crea en [Google AI Studio](https://aistudio.google.com/apikey).

## 🚀 Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/LargeLanguageMonos/EmCiPi
cd EmCiPi
```

### 2. Instalar las dependencias

```bash
uv sync
```

### 3. Configurar la clave

Crear un archivo `.env` en la raíz del proyecto:

```text
GEMINI_API_KEY=tu_clave
```

De forma opcional se pueden definir `MODELO` (por defecto, `gemini-3.5-flash-lite`) y `RUTA_DATOS` (por defecto, `data/splitex.json`).

### 4. Ejecutar el agente

```bash
uv run splitex
```

Se escribe `salir` para terminar.

### 5. Ejecutar las pruebas

```bash
uv run pytest
```

## 📦 Entregables

- **Código fuente:** [src/splitex](src/splitex).
- **Pruebas:** [tests](tests).
- **Informe:** README.

## 🛠️ Tecnologías utilizadas

- **Python 3.14**.
- **FastMCP** para el servidor y el cliente MCP.
- **openai** para las peticiones al modelo.
- **Gemini** como modelo de lenguaje.
- **Frankfurter MCP** para el cambio de moneda.
- **python-dotenv** para leer la clave.
- **pytest** para las pruebas.

## 👤 Autor

- **👨‍💻 Pablo Cabeza Lantigua**: [pabcablan](https://github.com/pabcablan)
- **👨‍💻 Juan Diego González Noguera**: [juand4569](https://github.com/juand4569)

## 📄 Licencia

Este proyecto se distribuye bajo la licencia indicada en [LICENSE](LICENSE).
