# Simulador de Máquina de Turing

Una implementación en Python de un simulador de Máquina de Turing de una sola cinta con soporte para configuración YAML, diseñado para fines educativos y de investigación en teoría computacional.

## Características

- **Definición Formal de MT**: Implementa la definición formal completa M = (Q, Σ, Γ, δ, q0, B, F)
- **Configuración YAML**: Archivos de configuración fáciles de escribir para definir Máquinas de Turing
- **Trazas de Computación Completas**: Visualización paso a paso de Descripciones Instantáneas (ID)
- **Múltiples Ejemplos**: Incluye ejemplos de reconocedores y transformadores
- **Pruebas Exhaustivas**: Suite completa de pruebas con cobertura de casos límite
- **Arquitectura Profesional**: Diseño limpio en capas con separación de responsabilidades

## Instalación

### Requisitos

- Python 3.8 o superior
- PyYAML 6.0+ (única dependencia externa)

### Configuración

1. Clonar el repositorio:
```bash
git clone https://github.com/lfmendoza/turing-machine-simulator.git
cd turing-machine-simulator
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

O instalar PyYAML directamente:
```bash
pip install pyyaml
```

## Inicio Rápido

### Uso Básico

Ejecutar una configuración de Máquina de Turing:

```bash
python main.py config/recognizer_anbn.yaml
```

### Opciones de Línea de Comandos

```bash
python main.py [OPCIONES] archivo_config
```

**Opciones:**
- `-v, --verbose`: Mostrar trazas detalladas paso a paso de la computación
- `-i, --info`: Mostrar información de configuración de la Máquina de Turing
- `-o, --output ARCHIVO`: Guardar salida en archivo en lugar de imprimir en consola
- `--max-steps N`: Establecer máximo de pasos de computación (por defecto: 10000)
- `-h, --help`: Mostrar mensaje de ayuda

### Ejemplos

**Ejecutar con salida detallada:**
```bash
python main.py config/recognizer_anbn.yaml --verbose
```

**Mostrar configuración de MT:**
```bash
python main.py config/recognizer_palindrome.yaml --info
```

**Guardar resultados en archivo:**
```bash
python main.py config/transformer_reverse.yaml --output resultados.txt
```

## Archivos de Configuración

### Reconocedor: L = {a^n b^n | n ≥ 1}

Reconoce cadenas con igual número de 'a's seguidas de 'b's.

```bash
python main.py config/recognizer_anbn.yaml
```

**Ejemplos de salida:**
- `"aaabbb"` → ACEPTADA
- `"aabb"` → ACEPTADA  
- `"aaabb"` → RECHAZADA
- `"aabbb"` → RECHAZADA

### Reconocedor: Palíndromos

Reconoce palíndromos sobre {a, b}.

```bash
python main.py config/recognizer_palindrome.yaml
```

**Ejemplos de salida:**
- `"abba"` → ACEPTADA
- `"aabaa"` → ACEPTADA
- `"abab"` → RECHAZADA
- `"aabb"` → RECHAZADA

### Transformador: Inversión de Cadenas

Invierte cadenas de entrada (w → w^R).

```bash
python main.py config/transformer_reverse.yaml
```

**Ejemplos de salida:**
- `"abcde"` → Cinta final: `"edcba"`
- `"hello"` → Cinta final: `"olleh"`
- `"12345"` → Cinta final: `"54321"`

## Formato de Configuración YAML

### Estructura

```yaml
mt:
  states: [q0, q1, qaccept]
  input_alphabet: [a, b]
  tape_alphabet: [a, b, B, X, Y]
  initial_state: q0
  accept_states: [qaccept]
  transitions:
    - state: q0
      read: [a, b]
      write: [a, b]
      move: R
      next: q1

inputs:
  - "aabb"
  - "ab"
  - "aaabbb"
```

### Formato de Transición

Cada transición puede especificar múltiples pares de símbolos de lectura/escritura:

```yaml
- state: q0
  read: [a, b]      # Lista de símbolos a leer
  write: [a, b]      # Símbolos correspondientes a escribir (debe coincidir la longitud)
  move: R           # Dirección: L (izquierda), R (derecha), o S (permanecer)
  next: q1          # Estado siguiente
```

Esto se expande a dos transiciones:
- δ(q0, a) = (q1, a, R)
- δ(q0, b) = (q1, b, R)

## Estructura del Proyecto

```
turing-machine-simulator/
├── turing_machine.py      # Implementación principal de MT
├── parser.py              # Analizador de configuración YAML
├── simulator.py           # Motor de simulación
├── main.py                # Interfaz de línea de comandos
├── requirements.txt       # Dependencias
├── setup.py              # Configuración del paquete
├── Makefile              # Automatización de construcción
├── README.md             # Este archivo
├── LICENSE               # Licencia MIT
│
├── config/               # Configuraciones de MT
│   ├── recognizer_anbn.yaml
│   ├── recognizer_palindrome.yaml
│   └── transformer_reverse.yaml
│
├── tests/                # Suite de pruebas
│   ├── test_turing_machine.py
│   └── test_parser.py
│
└── docs/                 # Documentación
    └── ARCHITECTURE.md
```

## Arquitectura

El proyecto sigue una arquitectura de cuatro capas:

1. **Capa CLI** (`main.py`): Interfaz de línea de comandos e interacción con el usuario
2. **Capa de Simulación** (`simulator.py`): Orquestación de computación y formato de salida
3. **Capa de Lógica Principal** (`turing_machine.py`): Definición formal de MT y ejecución
4. **Capa de Configuración** (`parser.py`): Análisis y validación de YAML

Ver `docs/ARCHITECTURE.md` para documentación detallada de arquitectura.

## Pruebas

Ejecutar la suite de pruebas:

```bash
# Ejecutar todas las pruebas
python -m pytest tests/

# Ejecutar archivo de prueba específico
python -m pytest tests/test_turing_machine.py

# Ejecutar con salida detallada
python -m pytest tests/ -v

# Ejecutar con cobertura
python -m pytest tests/ --cov=. --cov-report=html
```

## Formato de Salida

### Formato de Descripción Instantánea

Cada paso se muestra como:
```
Step    0: [q0]aabb
Step    1: X[q1]abb
Step    2: Xa[q1]bb
```

Formato: `cinta_izquierda[estado]cinta_derecha`

### Ejemplo de Salida

```
======================================================================
Input: 'aaabbb'
======================================================================
Step    0: [q0]aaabbb
Step    1: X[q1]aabbb
Step    2: Xa[q1]abbb
...
Step   15: XXYYY[q3]B
Step   16: XXYYYB[qaccept]B
----------------------------------------------------------------------
Steps: 16
Final Tape: 'XXYYYB'
Result: ACCEPTED
======================================================================
```

## Desarrollo

### Ejecutar Pruebas

```bash
make test
```

### Calidad del Código

El proyecto sigue las guías de estilo PEP 8 e incluye:
- Pistas de tipo en todo el código
- Docstrings exhaustivos
- Manejo de errores
- Soporte de logging

## Limitaciones

- Solo una sola cinta (sin soporte multi-cinta)
- Solo determinista (sin soporte para MTN)
- El límite de pasos máximos previene la detección verdadera de bucles infinitos
- El almacenamiento completo de trazas puede ser intensivo en memoria para computaciones largas

Estas son decisiones de diseño alineadas con el alcance del proyecto.

## Licencia

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo LICENSE para más detalles.

## Autor

Proyecto de Teoría Computacional

## Versión

1.0.0

## Contribuciones

Este es un proyecto académico. Para preguntas o problemas, por favor consulte la documentación o revise los archivos de prueba para ejemplos de uso.
