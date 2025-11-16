"""
Turing Machine Simulator - Core Implementation

This module provides the core functionality for simulating single-tape Turing Machines.
It implements the formal definition of a TM and provides methods for execution and
state tracking.

Author: Computational Theory Project
Version: 1.0.0
"""

from __future__ import annotations
from typing import List, Set, Dict, Tuple, Optional, FrozenSet
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Direction(Enum):
    """Tape head movement directions."""
    LEFT = "L"
    RIGHT = "R"
    STAY = "S"

    @classmethod
    def from_string(cls, value: str) -> Direction:
        """Parse direction from string representation."""
        value = value.upper()
        for direction in cls:
            if direction.value == value:
                return direction
        raise ValueError(f"Invalid direction: {value}")


@dataclass(frozen=True)
class Transition:
    """
    Represents a transition function in the Turing Machine.
    
    δ(state, read_symbol) = (next_state, write_symbol, direction)
    """
    from_state: str
    read_symbol: str
    to_state: str
    write_symbol: str
    direction: Direction

    def __repr__(self) -> str:
        return (f"δ({self.from_state}, {self.read_symbol}) = "
                f"({self.to_state}, {self.write_symbol}, {self.direction.value})")


@dataclass
class InstantaneousDescription:
    """
    Represents an Instantaneous Description (ID) of the Turing Machine.
    
    Format: left_tape + state + right_tape
    Example: "aabq0bb" means tape is "aabbb", head at position 3, state q0
    """
    left_tape: str
    state: str
    right_tape: str
    step: int = 0

    def __str__(self) -> str:
        """Standard ID notation: left_content + [state] + right_content"""
        return f"{self.left_tape}[{self.state}]{self.right_tape}"

    def get_current_symbol(self, blank_symbol: str) -> str:
        """Get the symbol currently under the tape head."""
        return self.right_tape[0] if self.right_tape else blank_symbol

    def get_head_position(self) -> int:
        """Get the current position of the tape head."""
        return len(self.left_tape)


class TuringMachineError(Exception):
    """Base exception for Turing Machine errors."""
    pass


class InvalidTransitionError(TuringMachineError):
    """Raised when no valid transition exists for current configuration."""
    pass


class TuringMachine:
    """
    Single-tape Turing Machine implementation.
    
    Formal definition: M = (Q, Σ, Γ, δ, q0, B, F)
    where:
        Q: finite set of states
        Σ: input alphabet
        Γ: tape alphabet (Σ ⊂ Γ)
        δ: transition function Q × Γ → Q × Γ × {L, R}
        q0: initial state
        B: blank symbol
        F: set of accept states
    """

    def __init__(
        self,
        states: Set[str],
        input_alphabet: Set[str],
        tape_alphabet: Set[str],
        transition_function: Dict[Tuple[str, str], Transition],
        initial_state: str,
        blank_symbol: str,
        accept_states: Set[str],
    ):
        """Initialize the Turing Machine with formal definition components."""
        self._validate_configuration(
            states, input_alphabet, tape_alphabet, 
            initial_state, blank_symbol, accept_states
        )
        
        self.states: FrozenSet[str] = frozenset(states)
        self.input_alphabet: FrozenSet[str] = frozenset(input_alphabet)
        self.tape_alphabet: FrozenSet[str] = frozenset(tape_alphabet)
        self.transitions: Dict[Tuple[str, str], Transition] = transition_function
        self.initial_state: str = initial_state
        self.blank_symbol: str = blank_symbol
        self.accept_states: FrozenSet[str] = frozenset(accept_states)
        
        logger.info(f"Initialized TM with {len(states)} states, "
                   f"{len(transition_function)} transitions")

    def _validate_configuration(
        self,
        states: Set[str],
        input_alphabet: Set[str],
        tape_alphabet: Set[str],
        initial_state: str,
        blank_symbol: str,
        accept_states: Set[str],
    ) -> None:
        """Validate the Turing Machine configuration."""
        if not states:
            raise TuringMachineError("States set cannot be empty")
        
        if initial_state not in states:
            raise TuringMachineError(f"Initial state '{initial_state}' not in states")
        
        if not accept_states.issubset(states):
            raise TuringMachineError("Accept states must be subset of states")
        
        if not input_alphabet.issubset(tape_alphabet):
            raise TuringMachineError("Input alphabet must be subset of tape alphabet")
        
        if blank_symbol not in tape_alphabet:
            raise TuringMachineError("Blank symbol must be in tape alphabet")
        
        if blank_symbol in input_alphabet:
            raise TuringMachineError("Blank symbol cannot be in input alphabet")

    def _get_transition(self, state: str, symbol: str) -> Optional[Transition]:
        """Look up transition for given state and symbol."""
        return self.transitions.get((state, symbol))

    def _apply_transition(
        self, 
        current_id: InstantaneousDescription,
        transition: Transition
    ) -> InstantaneousDescription:
        """
        Apply a transition to current ID and return new ID.
        
        This implements the computation step: ID_i ⊢ ID_{i+1}
        """
        left = current_id.left_tape
        right = current_id.right_tape
        
        # Write symbol
        if right:
            right = transition.write_symbol + right[1:]
        else:
            right = transition.write_symbol
        
        # Move head and update ID
        if transition.direction == Direction.RIGHT:
            if len(right) > 1:
                new_left = left + right[0]
                new_right = right[1:]
            else:
                new_left = left + right[0]
                new_right = self.blank_symbol
        elif transition.direction == Direction.LEFT:
            if left:
                new_left = left[:-1]
                new_right = left[-1] + right
            else:
                new_left = ""
                new_right = self.blank_symbol + right
        else:  # STAY
            new_left = left
            new_right = right
        
        return InstantaneousDescription(
            left_tape=new_left,
            state=transition.to_state,
            right_tape=new_right,
            step=current_id.step + 1
        )

    def run(
        self, 
        input_string: str, 
        max_steps: int = 10000
    ) -> Tuple[List[InstantaneousDescription], bool]:
        """
        Execute the Turing Machine on the given input.
        
        Args:
            input_string: Input string from Σ*
            max_steps: Maximum number of steps to prevent infinite loops
            
        Returns:
            Tuple of (list of IDs representing computation, acceptance boolean)
            
        Raises:
            TuringMachineError: If input contains invalid symbols
        """
        # Validate input
        for symbol in input_string:
            if symbol not in self.input_alphabet:
                raise TuringMachineError(
                    f"Invalid input symbol '{symbol}' not in input alphabet"
                )
        
        # Initialize tape with input
        tape_content = input_string if input_string else self.blank_symbol
        initial_id = InstantaneousDescription(
            left_tape="",
            state=self.initial_state,
            right_tape=tape_content,
            step=0
        )
        
        computation: List[InstantaneousDescription] = [initial_id]
        current_id = initial_id
        
        logger.info(f"Starting computation on input: '{input_string}'")
        logger.debug(f"Initial ID: {current_id}")
        
        # Computation loop
        for step in range(max_steps):
            current_symbol = current_id.get_current_symbol(self.blank_symbol)
            transition = self._get_transition(current_id.state, current_symbol)
            
            # No transition available - halt
            if transition is None:
                logger.debug(f"No transition for ({current_id.state}, {current_symbol})")
                break
            
            # Apply transition
            logger.debug(f"Applying: {transition}")
            current_id = self._apply_transition(current_id, transition)
            computation.append(current_id)
            logger.debug(f"New ID: {current_id}")
            
            # Check if in accept state
            if current_id.state in self.accept_states:
                logger.info(f"Reached accept state '{current_id.state}' at step {step + 1}")
                break
        else:
            logger.warning(f"Reached maximum steps ({max_steps})")
        
        # Determine acceptance
        accepted = current_id.state in self.accept_states
        logger.info(f"Computation {'ACCEPTED' if accepted else 'REJECTED'}")
        
        return computation, accepted

    def get_tape_content(self, id: InstantaneousDescription) -> str:
        """Extract the complete tape content from an ID."""
        return (id.left_tape + id.right_tape).rstrip(self.blank_symbol)

    def __repr__(self) -> str:
        return (f"TuringMachine(states={len(self.states)}, "
                f"transitions={len(self.transitions)}, "
                f"initial='{self.initial_state}')")