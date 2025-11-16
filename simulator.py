"""
Turing Machine Simulation Engine

This module provides the simulation engine that orchestrates TM execution,
formats output, and manages computation traces.

Author: Computational Theory Project
Version: 1.0.0
"""

from __future__ import annotations
from typing import List, Tuple, Optional, TextIO
import logging

from turing_machine import (
    TuringMachine,
    InstantaneousDescription,
    TuringMachineError
)

logger = logging.getLogger(__name__)


class SimulationResult:
    """Represents the result of a single computation."""
    
    def __init__(
        self,
        input_string: str,
        computation: List[InstantaneousDescription],
        accepted: bool,
        final_tape: str
    ):
        self.input_string = input_string
        self.computation = computation
        self.accepted = accepted
        self.final_tape = final_tape
        self.steps = len(computation) - 1  # Exclude initial step


class Simulator:
    """
    Simulation engine for Turing Machines.
    
    Handles execution, formatting, and display of computation traces.
    """
    
    def __init__(self, tm: TuringMachine, max_steps: int = 10000):
        """
        Initialize the simulator.
        
        Args:
            tm: TuringMachine instance to simulate
            max_steps: Maximum number of steps per computation
        """
        self.tm = tm
        self.max_steps = max_steps
        logger.debug(f"Initialized simulator with max_steps={max_steps}")

    def simulate(self, input_string: str) -> SimulationResult:
        """
        Simulate the Turing Machine on a given input.
        
        Args:
            input_string: Input string to process
            
        Returns:
            SimulationResult containing computation trace and acceptance status
        """
        try:
            computation, accepted = self.tm.run(input_string, self.max_steps)
            final_tape = self.tm.get_tape_content(computation[-1])
            
            return SimulationResult(
                input_string=input_string,
                computation=computation,
                accepted=accepted,
                final_tape=final_tape
            )
        except TuringMachineError as e:
            logger.error(f"Simulation error for input '{input_string}': {e}")
            raise

    def format_id(self, id: InstantaneousDescription, step_width: int = 5) -> str:
        """
        Format an Instantaneous Description for display.
        
        Format: Step    N: [state]tape_content
        
        Args:
            id: InstantaneousDescription to format
            step_width: Width for step number padding
            
        Returns:
            Formatted string representation
        """
        step_str = str(id.step).rjust(step_width)
        return f"Step {step_str}: {id}"

    def format_computation(
        self,
        result: SimulationResult,
        verbose: bool = True
    ) -> List[str]:
        """
        Format a complete computation trace.
        
        Args:
            result: SimulationResult to format
            verbose: If True, show all steps; if False, show summary only
            
        Returns:
            List of formatted strings representing the computation
        """
        lines = []
        
        # Header
        lines.append(f"\n{'='*70}")
        lines.append(f"Input: '{result.input_string}'")
        lines.append(f"{'='*70}")
        
        if verbose:
            # Show all steps
            max_step = max(id.step for id in result.computation)
            step_width = len(str(max_step))
            
            for id in result.computation:
                lines.append(self.format_id(id, step_width))
        else:
            # Show only initial and final
            initial = result.computation[0]
            final = result.computation[-1]
            step_width = len(str(final.step))
            
            lines.append(self.format_id(initial, step_width))
            if len(result.computation) > 1:
                lines.append("...")
                lines.append(self.format_id(final, step_width))
        
        # Summary
        lines.append("-" * 70)
        lines.append(f"Steps: {result.steps}")
        lines.append(f"Final Tape: '{result.final_tape}'")
        lines.append(f"Result: {'ACCEPTED' if result.accepted else 'REJECTED'}")
        lines.append("=" * 70)
        
        return lines

    def format_tm_info(self) -> List[str]:
        """
        Format Turing Machine configuration information.
        
        Returns:
            List of formatted strings describing the TM
        """
        lines = []
        lines.append("\n" + "=" * 70)
        lines.append("Turing Machine Configuration")
        lines.append("=" * 70)
        lines.append(f"States: {len(self.tm.states)}")
        lines.append(f"  {', '.join(sorted(self.tm.states))}")
        lines.append(f"\nInput Alphabet: {', '.join(sorted(self.tm.input_alphabet))}")
        lines.append(f"Tape Alphabet: {', '.join(sorted(self.tm.tape_alphabet))}")
        lines.append(f"Blank Symbol: '{self.tm.blank_symbol}'")
        lines.append(f"Initial State: '{self.tm.initial_state}'")
        lines.append(f"Accept States: {', '.join(sorted(self.tm.accept_states))}")
        lines.append(f"Transitions: {len(self.tm.transitions)}")
        lines.append("=" * 70)
        return lines

    def simulate_all(
        self,
        inputs: List[str],
        verbose: bool = True,
        output_file: Optional[TextIO] = None
    ) -> List[SimulationResult]:
        """
        Simulate the TM on multiple input strings.
        
        Args:
            inputs: List of input strings to process
            verbose: If True, show detailed traces
            output_file: Optional file handle to write output to
            
        Returns:
            List of SimulationResult objects
        """
        results = []
        
        # Write TM info if verbose
        if verbose:
            info_lines = self.format_tm_info()
            for line in info_lines:
                if output_file:
                    output_file.write(line + "\n")
                else:
                    print(line)
        
        # Process each input
        for i, input_string in enumerate(inputs):
            try:
                result = self.simulate(input_string)
                results.append(result)
                
                # Format and display
                lines = self.format_computation(result, verbose)
                for line in lines:
                    if output_file:
                        output_file.write(line + "\n")
                    else:
                        print(line)
                        
            except TuringMachineError as e:
                logger.error(f"Error processing input '{input_string}': {e}")
                error_msg = (
                    f"\n{'='*70}\n"
                    f"Input: '{input_string}'\n"
                    f"Error: {e}\n"
                    f"{'='*70}\n"
                )
                if output_file:
                    output_file.write(error_msg)
                else:
                    print(error_msg)
        
        # Summary
        if len(inputs) > 1:
            summary_lines = self._format_summary(results)
            for line in summary_lines:
                if output_file:
                    output_file.write(line + "\n")
                else:
                    print(line)
        
        return results

    def _format_summary(self, results: List[SimulationResult]) -> List[str]:
        """Format a summary of multiple computation results."""
        lines = []
        lines.append("\n" + "=" * 70)
        lines.append("Summary")
        lines.append("=" * 70)
        
        total_accepted = sum(1 for r in results if r.accepted)
        total_rejected = len(results) - total_accepted
        total_steps = sum(r.steps for r in results)
        
        lines.append(f"Total Inputs: {len(results)}")
        lines.append(f"Accepted: {total_accepted}")
        lines.append(f"Rejected: {total_rejected}")
        lines.append(f"Total Steps: {total_steps}")
        lines.append("=" * 70)
        
        return lines


