# Turing Machine Simulator - Architecture Documentation

## Overview

The Turing Machine Simulator is built using a clean, layered architecture that separates concerns and follows SOLID principles. This document describes the architecture, design decisions, and implementation details.

## Four-Layer Architecture

### 1. CLI Layer (`main.py`)

**Responsibility**: User interface and command-line interaction

**Key Components:**
- Argument parsing using `argparse`
- File I/O handling
- Error message formatting
- Output redirection

**Design Decisions:**
- Uses standard library `argparse` for robust CLI handling
- Separates I/O concerns from business logic
- Provides clear error messages to users
- Supports both console and file output

**Dependencies:**
- Depends on: `parser.py`, `simulator.py`
- No dependencies from: `turing_machine.py` (indirect through simulator)

### 2. Simulation Layer (`simulator.py`)

**Responsibility**: Orchestrating computations and formatting output

**Key Components:**
- `Simulator` class: Manages TM execution
- `SimulationResult` class: Encapsulates computation results
- ID formatting methods
- Output generation (verbose/summary modes)

**Design Decisions:**
- Separates formatting from execution logic
- Provides abstraction over raw TM execution
- Supports multiple output formats
- Handles multiple input strings efficiently

**Key Methods:**
- `simulate()`: Execute TM on single input
- `simulate_all()`: Process multiple inputs
- `format_computation()`: Format ID traces
- `format_tm_info()`: Display TM configuration

**Dependencies:**
- Depends on: `turing_machine.py`
- Used by: `main.py`

### 3. Core Logic Layer (`turing_machine.py`)

**Responsibility**: Turing Machine formal definition and execution

**Key Components:**
- `TuringMachine` class: Core TM implementation
- `Transition` dataclass: Immutable transition representation
- `InstantaneousDescription` dataclass: ID representation
- `Direction` enum: Movement directions

**Design Decisions:**
- **Frozen Dataclasses**: `Transition` is immutable for safety
- **Dictionary Lookups**: O(1) transition lookup using `(state, symbol)` tuples
- **Frozen Sets**: Immutable state collections prevent accidental modification
- **Type Safety**: Extensive type hints for correctness
- **Formal Definition**: Strictly follows M = (Q, Σ, Γ, δ, q0, B, F)

**Key Methods:**
- `run()`: Execute computation on input string
- `_apply_transition()`: Apply single transition step
- `_get_transition()`: Look up transition function
- `get_tape_content()`: Extract tape content from ID

**Data Structures:**
```python
# Efficient transition lookup
transitions: Dict[Tuple[str, str], Transition]

# Immutable state sets
states: FrozenSet[str]
input_alphabet: FrozenSet[str]
tape_alphabet: FrozenSet[str]
accept_states: FrozenSet[str]
```

**Dependencies:**
- No dependencies on other project modules
- Used by: `simulator.py`, `parser.py`

### 4. Configuration Layer (`parser.py`)

**Responsibility**: YAML parsing and TM construction

**Key Components:**
- `TMConfigParser` class: Main parser
- `ParserError` exception: Parser-specific errors
- Validation methods for each TM component

**Design Decisions:**
- **Comprehensive Validation**: Validates all TM components before construction
- **Transition Expansion**: Handles multi-symbol transitions elegantly
- **Error Messages**: Detailed error messages for debugging
- **Single Responsibility**: Each validation method handles one concern

**Key Methods:**
- `parse_file()`: Main parsing entry point
- `_parse_states()`: Parse and validate states
- `_parse_transitions()`: Parse and expand transitions
- `_validate_*()`: Various validation methods

**Transition Expansion:**
```yaml
# Input
read: [a, b]
write: [a, b]

# Expands to
δ(q0, a) = (q1, a, R)
δ(q0, b) = (q1, b, R)
```

**Dependencies:**
- Depends on: `turing_machine.py`
- Used by: `main.py`

## Data Flow

### Configuration to Execution

```
YAML File
    ↓
parser.py (TMConfigParser)
    ↓
TuringMachine instance
    ↓
simulator.py (Simulator)
    ↓
turing_machine.py (TuringMachine.run())
    ↓
List[InstantaneousDescription]
    ↓
simulator.py (formatting)
    ↓
Formatted Output
```

### Execution Flow

1. **Parse Configuration**: `TMConfigParser.parse_file()` reads YAML and creates `TuringMachine`
2. **Initialize Simulator**: `Simulator` wraps `TuringMachine` instance
3. **Execute**: `Simulator.simulate()` calls `TuringMachine.run()`
4. **Format**: `Simulator.format_computation()` formats results
5. **Display**: `main.py` outputs formatted results

## Design Principles

### SOLID Principles

**Single Responsibility Principle (SRP)**
- Each class has one clear responsibility
- `TuringMachine`: TM execution only
- `TMConfigParser`: Parsing only
- `Simulator`: Formatting and orchestration only

**Open/Closed Principle (OCP)**
- Classes are open for extension (inheritance)
- Closed for modification
- Example: `Direction` enum can be extended without modifying `Transition`

**Liskov Substitution Principle (LSP)**
- Subclasses can substitute base classes
- Exception hierarchy follows LSP

**Interface Segregation Principle (ISP)**
- Interfaces are focused and minimal
- No client depends on unused methods

**Dependency Inversion Principle (DIP)**
- High-level modules depend on abstractions
- `Simulator` depends on `TuringMachine` abstraction, not implementation details

### Separation of Concerns

- **Parsing** separated from **Execution**
- **Formatting** separated from **Computation**
- **CLI** separated from **Business Logic**

### Immutability

- `Transition` is frozen (immutable)
- State sets are frozen sets
- Prevents accidental modification
- Enables safe sharing

### Type Safety

- Extensive type hints throughout
- `from __future__ import annotations` for forward references
- Helps catch errors at development time

## Key Design Decisions

### 1. Dictionary-Based Transition Lookup

**Decision**: Use `Dict[Tuple[str, str], Transition]` for transitions

**Rationale**:
- O(1) lookup time
- Natural mapping: (state, symbol) → transition
- Easy to check for missing transitions

**Alternative Considered**: List of transitions with linear search
- Rejected: O(n) lookup time

### 2. Frozen Dataclasses

**Decision**: Use `@dataclass(frozen=True)` for `Transition`

**Rationale**:
- Immutability prevents bugs
- Can be used as dictionary keys
- Thread-safe

**Alternative Considered**: Regular dataclass
- Rejected: Mutable transitions could cause issues

### 3. Instantaneous Description Representation

**Decision**: Store tape as `left_tape` and `right_tape` strings

**Rationale**:
- Efficient string operations
- Natural representation of head position
- Easy to format for display

**Alternative Considered**: List with head index
- Rejected: More complex, less efficient for string operations

### 4. Comprehensive Validation

**Decision**: Validate all components before TM construction

**Rationale**:
- Fail fast with clear error messages
- Prevents runtime errors
- Better user experience

**Alternative Considered**: Lazy validation
- Rejected: Harder to debug, less clear errors

### 5. Transition Expansion

**Decision**: Expand multi-symbol transitions in parser

**Rationale**:
- Simplifies TM execution logic
- More intuitive YAML syntax
- Single responsibility: parser handles expansion

**Alternative Considered**: Handle in TM execution
- Rejected: Mixes parsing and execution concerns

## Error Handling Strategy

### Exception Hierarchy

```
TuringMachineError (base)
├── InvalidTransitionError
└── (used by parser for TM errors)

ParserError (separate)
└── (parsing-specific errors)
```

### Error Handling Levels

1. **Parser Level**: Validation errors → `ParserError`
2. **TM Level**: Execution errors → `TuringMachineError`
3. **CLI Level**: User-friendly error messages

## Performance Considerations

### Time Complexity

- **Transition Lookup**: O(1) via dictionary
- **Computation**: O(steps) where steps ≤ max_steps
- **Parsing**: O(n) where n is config file size

### Space Complexity

- **Computation Trace**: O(steps × tape_length)
- **TM State**: O(states + transitions)
- **Parser**: O(config_size)

### Optimizations

- Frozen sets reduce memory overhead
- Dictionary lookups are optimized
- String operations are efficient for typical tape sizes

## Testing Strategy

### Unit Tests

- **test_turing_machine.py**: Core TM functionality
- **test_parser.py**: Parser and validation

### Test Coverage

- Initialization and validation
- Execution and acceptance
- Edge cases (empty input, max steps, etc.)
- Error conditions

## Future Enhancements

Potential extensions (not in current scope):

1. **Multi-tape Support**: Extend to multi-tape TMs
2. **Non-deterministic TMs**: Support NTM simulation
3. **Visualization**: Graphical tape and state visualization
4. **Optimization**: More efficient tape representation for long computations
5. **Interactive Mode**: Step-through debugging

## Conclusion

The architecture provides:
- **Clarity**: Clear separation of concerns
- **Maintainability**: Easy to modify and extend
- **Testability**: Each layer can be tested independently
- **Correctness**: Strong typing and validation
- **Performance**: Efficient data structures and algorithms

This design supports the project's educational goals while maintaining professional software engineering standards.


