"""
Turing Machine Configuration Parser

This module provides functionality for parsing YAML configuration files
and constructing TuringMachine instances from them.

Author: Computational Theory Project
Version: 1.0.0
"""

from __future__ import annotations
from typing import List, Set, Dict, Tuple, Optional
from pathlib import Path
import yaml
import logging

from turing_machine import (
    TuringMachine,
    Transition,
    Direction,
    TuringMachineError
)

logger = logging.getLogger(__name__)


class ParserError(Exception):
    """Raised when parsing or validation fails."""
    pass


class TMConfigParser:
    """
    Parser for Turing Machine YAML configuration files.
    
    Handles parsing, validation, and construction of TuringMachine instances
    from YAML configuration files.
    """

    def __init__(self, blank_symbol: str = 'B'):
        """
        Initialize the parser.
        
        Args:
            blank_symbol: Default blank symbol to use if not specified in config
        """
        self.blank_symbol = blank_symbol
        logger.debug(f"Initialized parser with blank symbol: '{blank_symbol}'")

    def parse_file(self, config_path: Path) -> Tuple[TuringMachine, List[str]]:
        """
        Parse a YAML configuration file and return a TuringMachine instance.
        
        Args:
            config_path: Path to the YAML configuration file
            
        Returns:
            Tuple of (TuringMachine instance, list of input strings)
            
        Raises:
            ParserError: If parsing or validation fails
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ParserError(f"Invalid YAML format: {e}")
        except FileNotFoundError:
            raise ParserError(f"Configuration file not found: {config_path}")
        except Exception as e:
            raise ParserError(f"Error reading configuration file: {e}")

        if not isinstance(config, dict):
            raise ParserError("Configuration must be a YAML dictionary")

        # Extract MT configuration
        if 'mt' not in config:
            raise ParserError("Missing required key 'mt' in configuration")

        mt_config = config.get('mt', {})
        if not isinstance(mt_config, dict):
            raise ParserError("'mt' must be a dictionary")

        # Parse TM components
        states = self._parse_states(mt_config)
        input_alphabet = self._parse_input_alphabet(mt_config)
        tape_alphabet = self._parse_tape_alphabet(mt_config, input_alphabet)
        initial_state = self._parse_initial_state(mt_config, states)
        accept_states = self._parse_accept_states(mt_config, states)
        transitions = self._parse_transitions(
            mt_config, states, tape_alphabet
        )

        # Get blank symbol (use config if provided, otherwise default)
        blank = mt_config.get('blank_symbol', self.blank_symbol)
        if not isinstance(blank, str) or len(blank) != 1:
            raise ParserError("Blank symbol must be a single character")

        # Validate blank symbol is in tape alphabet
        if blank not in tape_alphabet:
            raise ParserError(
                f"Blank symbol '{blank}' must be in tape alphabet"
            )

        # Parse inputs
        inputs = self._parse_inputs(config)

        # Create TuringMachine instance
        try:
            tm = TuringMachine(
                states=states,
                input_alphabet=input_alphabet,
                tape_alphabet=tape_alphabet,
                transition_function=transitions,
                initial_state=initial_state,
                blank_symbol=blank,
                accept_states=accept_states
            )
        except TuringMachineError as e:
            raise ParserError(f"Invalid Turing Machine configuration: {e}")

        logger.info(f"Successfully parsed configuration from {config_path}")
        return tm, inputs

    def _parse_states(self, mt_config: dict) -> Set[str]:
        """Parse and validate states."""
        if 'states' not in mt_config:
            raise ParserError("Missing required key 'states'")

        states = mt_config['states']
        if not isinstance(states, list):
            raise ParserError("'states' must be a list")

        if not states:
            raise ParserError("States list cannot be empty")

        # Convert to set to check for duplicates
        states_set = set()
        for state in states:
            if not isinstance(state, str):
                raise ParserError("All states must be strings")
            if state in states_set:
                raise ParserError(f"Duplicate state found: '{state}'")
            states_set.add(state)

        return states_set

    def _parse_input_alphabet(self, mt_config: dict) -> Set[str]:
        """Parse and validate input alphabet."""
        if 'input_alphabet' not in mt_config:
            raise ParserError("Missing required key 'input_alphabet'")

        alphabet = mt_config['input_alphabet']
        if not isinstance(alphabet, list):
            raise ParserError("'input_alphabet' must be a list")

        if not alphabet:
            raise ParserError("Input alphabet cannot be empty")

        alphabet_set = set()
        for symbol in alphabet:
            if not isinstance(symbol, str):
                raise ParserError("All input alphabet symbols must be strings")
            if len(symbol) != 1:
                raise ParserError(
                    f"Input alphabet symbol must be single character: '{symbol}'"
                )
            if symbol in alphabet_set:
                raise ParserError(f"Duplicate symbol in input alphabet: '{symbol}'")
            alphabet_set.add(symbol)

        return alphabet_set

    def _parse_tape_alphabet(self, mt_config: dict, input_alphabet: Set[str]) -> Set[str]:
        """Parse and validate tape alphabet."""
        if 'tape_alphabet' not in mt_config:
            raise ParserError("Missing required key 'tape_alphabet'")

        alphabet = mt_config['tape_alphabet']
        if not isinstance(alphabet, list):
            raise ParserError("'tape_alphabet' must be a list")

        if not alphabet:
            raise ParserError("Tape alphabet cannot be empty")

        alphabet_set = set()
        for symbol in alphabet:
            if not isinstance(symbol, str):
                raise ParserError("All tape alphabet symbols must be strings")
            if len(symbol) != 1:
                raise ParserError(
                    f"Tape alphabet symbol must be single character: '{symbol}'"
                )
            if symbol in alphabet_set:
                raise ParserError(f"Duplicate symbol in tape alphabet: '{symbol}'")
            alphabet_set.add(symbol)

        # Validate input alphabet is subset of tape alphabet
        if not input_alphabet.issubset(alphabet_set):
            missing = input_alphabet - alphabet_set
            raise ParserError(
                f"Input alphabet symbols not in tape alphabet: {missing}"
            )

        return alphabet_set

    def _parse_initial_state(self, mt_config: dict, states: Set[str]) -> str:
        """Parse and validate initial state."""
        if 'initial_state' not in mt_config:
            raise ParserError("Missing required key 'initial_state'")

        initial = mt_config['initial_state']
        if not isinstance(initial, str):
            raise ParserError("'initial_state' must be a string")

        if initial not in states:
            raise ParserError(
                f"Initial state '{initial}' not in states set"
            )

        return initial

    def _parse_accept_states(self, mt_config: dict, states: Set[str]) -> Set[str]:
        """Parse and validate accept states."""
        if 'accept_states' not in mt_config:
            raise ParserError("Missing required key 'accept_states'")

        accept = mt_config['accept_states']
        if not isinstance(accept, list):
            raise ParserError("'accept_states' must be a list")

        accept_set = set()
        for state in accept:
            if not isinstance(state, str):
                raise ParserError("All accept states must be strings")
            if state not in states:
                raise ParserError(
                    f"Accept state '{state}' not in states set"
                )
            if state in accept_set:
                raise ParserError(f"Duplicate accept state: '{state}'")
            accept_set.add(state)

        return accept_set

    def _parse_transitions(
        self,
        mt_config: dict,
        states: Set[str],
        tape_alphabet: Set[str]
    ) -> Dict[Tuple[str, str], Transition]:
        """Parse and validate transitions, expanding multi-symbol transitions."""
        if 'transitions' not in mt_config:
            raise ParserError("Missing required key 'transitions'")

        transitions_list = mt_config['transitions']
        if not isinstance(transitions_list, list):
            raise ParserError("'transitions' must be a list")

        transitions_dict: Dict[Tuple[str, str], Transition] = {}

        for i, trans_def in enumerate(transitions_list):
            if not isinstance(trans_def, dict):
                raise ParserError(f"Transition {i} must be a dictionary")

            # Parse transition fields
            from_state = trans_def.get('state')
            if not isinstance(from_state, str):
                raise ParserError(f"Transition {i}: 'state' must be a string")
            if from_state not in states:
                raise ParserError(
                    f"Transition {i}: state '{from_state}' not in states set"
                )

            read_symbols = trans_def.get('read')
            if not isinstance(read_symbols, list):
                raise ParserError(f"Transition {i}: 'read' must be a list")
            if not read_symbols:
                raise ParserError(f"Transition {i}: 'read' list cannot be empty")

            write_symbols = trans_def.get('write')
            if not isinstance(write_symbols, list):
                raise ParserError(f"Transition {i}: 'write' must be a list")
            if not write_symbols:
                raise ParserError(f"Transition {i}: 'write' list cannot be empty")

            # Validate read/write lists have same length
            if len(read_symbols) != len(write_symbols):
                raise ParserError(
                    f"Transition {i}: 'read' and 'write' lists must have same length"
                )

            move = trans_def.get('move')
            if not isinstance(move, str):
                raise ParserError(f"Transition {i}: 'move' must be a string")
            try:
                direction = Direction.from_string(move)
            except ValueError as e:
                raise ParserError(
                    f"Transition {i}: invalid direction '{move}': {e}"
                )

            to_state = trans_def.get('next')
            if not isinstance(to_state, str):
                raise ParserError(f"Transition {i}: 'next' must be a string")
            if to_state not in states:
                raise ParserError(
                    f"Transition {i}: next state '{to_state}' not in states set"
                )

            # Validate symbols are single characters and in tape alphabet
            for symbol in read_symbols + write_symbols:
                if not isinstance(symbol, str):
                    raise ParserError(
                        f"Transition {i}: symbols must be strings"
                    )
                if len(symbol) != 1:
                    raise ParserError(
                        f"Transition {i}: symbol must be single character: '{symbol}'"
                    )
                if symbol not in tape_alphabet:
                    raise ParserError(
                        f"Transition {i}: symbol '{symbol}' not in tape alphabet"
                    )

            # Expand transitions: create one transition per read/write pair
            for read_sym, write_sym in zip(read_symbols, write_symbols):
                key = (from_state, read_sym)
                
                # Check for duplicate transitions
                if key in transitions_dict:
                    raise ParserError(
                        f"Transition {i}: duplicate transition for "
                        f"({from_state}, {read_sym})"
                    )

                transition = Transition(
                    from_state=from_state,
                    read_symbol=read_sym,
                    to_state=to_state,
                    write_symbol=write_sym,
                    direction=direction
                )
                transitions_dict[key] = transition

        return transitions_dict

    def _parse_inputs(self, config: dict) -> List[str]:
        """Parse input strings from configuration."""
        inputs = config.get('inputs', [])
        
        if not isinstance(inputs, list):
            raise ParserError("'inputs' must be a list")

        input_strings = []
        for i, inp in enumerate(inputs):
            if not isinstance(inp, str):
                raise ParserError(f"Input {i} must be a string")
            input_strings.append(inp)

        return input_strings


