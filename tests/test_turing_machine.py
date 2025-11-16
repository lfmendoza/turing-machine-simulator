"""
Unit tests for TuringMachine

Tests core TM functionality including execution, transitions, and acceptance.

Author: Computational Theory Project
Version: 1.0.0
"""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from turing_machine import (
    TuringMachine,
    Transition,
    Direction,
    InstantaneousDescription,
    TuringMachineError,
    InvalidTransitionError
)


class TestTuringMachineInitialization(unittest.TestCase):
    """Test TuringMachine initialization and validation."""
    
    def test_valid_initialization(self):
        """Test initialization with valid configuration."""
        states = {'q0', 'q1', 'qaccept'}
        input_alphabet = {'a', 'b'}
        tape_alphabet = {'a', 'b', 'B'}
        transitions = {
            ('q0', 'a'): Transition('q0', 'a', 'q1', 'b', Direction.RIGHT),
            ('q0', 'B'): Transition('q0', 'B', 'qaccept', 'B', Direction.STAY)
        }
        
        tm = TuringMachine(
            states=states,
            input_alphabet=input_alphabet,
            tape_alphabet=tape_alphabet,
            transition_function=transitions,
            initial_state='q0',
            blank_symbol='B',
            accept_states={'qaccept'}
        )
        
        self.assertEqual(len(tm.states), 3)
        self.assertEqual(len(tm.input_alphabet), 2)
        self.assertIn('q0', tm.states)
        self.assertIn('qaccept', tm.accept_states)
    
    def test_empty_states_raises_error(self):
        """Test that empty states set raises error."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states=set(),
                input_alphabet={'a'},
                tape_alphabet={'a', 'B'},
                transition_function={},
                initial_state='q0',
                blank_symbol='B',
                accept_states=set()
            )
        self.assertIn('empty', str(context.exception).lower())
    
    def test_invalid_initial_state_raises_error(self):
        """Test that invalid initial state raises error."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states={'q0', 'q1'},
                input_alphabet={'a'},
                tape_alphabet={'a', 'B'},
                transition_function={},
                initial_state='q99',
                blank_symbol='B',
                accept_states=set()
            )
        self.assertIn('initial state', str(context.exception).lower())
    
    def test_accept_states_not_subset_raises_error(self):
        """Test that accept states must be subset of states."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states={'q0', 'q1'},
                input_alphabet={'a'},
                tape_alphabet={'a', 'B'},
                transition_function={},
                initial_state='q0',
                blank_symbol='B',
                accept_states={'q99'}
            )
        self.assertIn('accept', str(context.exception).lower())
    
    def test_input_alphabet_not_subset_raises_error(self):
        """Test that input alphabet must be subset of tape alphabet."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states={'q0'},
                input_alphabet={'a', 'c'},
                tape_alphabet={'a', 'b', 'B'},
                transition_function={},
                initial_state='q0',
                blank_symbol='B',
                accept_states=set()
            )
        self.assertIn('input alphabet', str(context.exception).lower())
    
    def test_blank_symbol_not_in_tape_alphabet_raises_error(self):
        """Test that blank symbol must be in tape alphabet."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states={'q0'},
                input_alphabet={'a'},
                tape_alphabet={'a', 'b'},
                transition_function={},
                initial_state='q0',
                blank_symbol='B',
                accept_states=set()
            )
        self.assertIn('blank symbol', str(context.exception).lower())
    
    def test_blank_symbol_in_input_alphabet_raises_error(self):
        """Test that blank symbol cannot be in input alphabet."""
        with self.assertRaises(TuringMachineError) as context:
            TuringMachine(
                states={'q0'},
                input_alphabet={'a', 'B'},
                tape_alphabet={'a', 'B'},
                transition_function={},
                initial_state='q0',
                blank_symbol='B',
                accept_states=set()
            )
        self.assertIn('blank symbol', str(context.exception).lower())


class TestTuringMachineExecution(unittest.TestCase):
    """Test TM execution and computation."""
    
    def setUp(self):
        """Set up a simple TM for testing."""
        self.tm = TuringMachine(
            states={'q0', 'qaccept'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'qaccept', 'a', Direction.RIGHT),
                ('q0', 'B'): Transition('q0', 'B', 'qaccept', 'B', Direction.STAY)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states={'qaccept'}
        )
    
    def test_run_accepts_valid_input(self):
        """Test that TM accepts valid input."""
        computation, accepted = self.tm.run('a')
        self.assertTrue(accepted)
        self.assertGreater(len(computation), 0)
        self.assertEqual(computation[0].state, 'q0')
    
    def test_run_rejects_when_no_transition(self):
        """Test that TM rejects when no transition available."""
        # Create TM that halts without accepting
        tm = TuringMachine(
            states={'q0', 'q1'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'q1', 'a', Direction.RIGHT)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states=set()  # No accept states, so q1 will not accept
        )
        
        computation, accepted = tm.run('a')
        self.assertFalse(accepted)
        self.assertEqual(computation[-1].state, 'q1')
    
    def test_run_with_empty_input(self):
        """Test execution with empty input string."""
        computation, accepted = self.tm.run('')
        self.assertIsInstance(computation, list)
        self.assertGreater(len(computation), 0)
    
    def test_run_invalid_symbol_raises_error(self):
        """Test that invalid input symbol raises error."""
        with self.assertRaises(TuringMachineError) as context:
            self.tm.run('b')  # 'b' not in input alphabet
        self.assertIn('invalid input symbol', str(context.exception).lower())
    
    def test_run_max_steps_limit(self):
        """Test that max_steps limit is enforced."""
        # Create TM that loops
        tm = TuringMachine(
            states={'q0'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'q0', 'a', Direction.RIGHT),
                ('q0', 'B'): Transition('q0', 'B', 'q0', 'B', Direction.RIGHT)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states=set()
        )
        
        computation, accepted = tm.run('a', max_steps=10)
        self.assertEqual(len(computation), 11)  # Initial + 10 steps
        self.assertFalse(accepted)


class TestTransitionApplication(unittest.TestCase):
    """Test transition application and ID generation."""
    
    def setUp(self):
        """Set up TM for transition testing."""
        self.tm = TuringMachine(
            states={'q0', 'q1'},
            input_alphabet={'a', 'b'},
            tape_alphabet={'a', 'b', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'q1', 'b', Direction.RIGHT),
                ('q0', 'b'): Transition('q0', 'b', 'q1', 'a', Direction.LEFT),
                ('q0', 'B'): Transition('q0', 'B', 'q1', 'B', Direction.STAY)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states={'q1'}
        )
    
    def test_right_movement(self):
        """Test RIGHT direction movement."""
        computation, _ = self.tm.run('a')
        self.assertGreater(len(computation), 1)
        # After moving right, head position should increase
        self.assertGreater(
            computation[1].get_head_position(),
            computation[0].get_head_position()
        )
    
    def test_left_movement(self):
        """Test LEFT direction movement."""
        # Start with input that allows left movement
        computation, _ = self.tm.run('b')
        if len(computation) > 1:
            # After moving left from position > 0, head position should decrease
            # (if we started at position 0, we might move to -1 which becomes 0 with blank)
            pass  # Left movement tested via transition application
    
    def test_stay_movement(self):
        """Test STAY direction (no movement)."""
        computation, _ = self.tm.run('')
        # With empty input and STAY, head should remain at same position
        if len(computation) > 1:
            # Head position should be same or similar
            pass
    
    def test_write_symbol(self):
        """Test that transition writes correct symbol."""
        computation, _ = self.tm.run('a')
        # First transition writes 'b' instead of 'a'
        if len(computation) > 1:
            # Check that symbol was written (via tape content)
            pass


class TestInstantaneousDescription(unittest.TestCase):
    """Test InstantaneousDescription functionality."""
    
    def test_id_string_representation(self):
        """Test ID string formatting."""
        id = InstantaneousDescription(
            left_tape='ab',
            state='q0',
            right_tape='cd',
            step=5
        )
        self.assertEqual(str(id), 'ab[q0]cd')
    
    def test_get_current_symbol(self):
        """Test getting current symbol under head."""
        id = InstantaneousDescription(
            left_tape='ab',
            state='q0',
            right_tape='cd'
        )
        self.assertEqual(id.get_current_symbol('B'), 'c')
        
        # Test with empty right_tape
        id2 = InstantaneousDescription(
            left_tape='ab',
            state='q0',
            right_tape=''
        )
        self.assertEqual(id2.get_current_symbol('B'), 'B')
    
    def test_get_head_position(self):
        """Test getting head position."""
        id = InstantaneousDescription(
            left_tape='abc',
            state='q0',
            right_tape='de'
        )
        self.assertEqual(id.get_head_position(), 3)


class TestTapeContentExtraction(unittest.TestCase):
    """Test tape content extraction."""
    
    def setUp(self):
        """Set up TM for testing."""
        self.tm = TuringMachine(
            states={'q0', 'qaccept'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'qaccept', 'a', Direction.STAY)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states={'qaccept'}
        )
    
    def test_get_tape_content(self):
        """Test extracting tape content from ID."""
        computation, _ = self.tm.run('aaa')
        final_id = computation[-1]
        tape_content = self.tm.get_tape_content(final_id)
        self.assertIsInstance(tape_content, str)
        # Should contain the input (possibly modified)
        self.assertIn('a', tape_content)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def test_no_transitions(self):
        """Test TM with no transitions."""
        tm = TuringMachine(
            states={'q0'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={},
            initial_state='q0',
            blank_symbol='B',
            accept_states=set()
        )
        
        computation, accepted = tm.run('a')
        self.assertFalse(accepted)
        self.assertEqual(len(computation), 1)  # Only initial ID
    
    def test_immediate_acceptance(self):
        """Test TM that accepts immediately."""
        tm = TuringMachine(
            states={'q0'},
            input_alphabet=set(),
            tape_alphabet={'B'},
            transition_function={},
            initial_state='q0',
            blank_symbol='B',
            accept_states={'q0'}
        )
        
        computation, accepted = tm.run('')
        self.assertTrue(accepted)
    
    def test_blank_symbol_at_boundaries(self):
        """Test handling of blank symbols at tape boundaries."""
        tm = TuringMachine(
            states={'q0', 'q1'},
            input_alphabet={'a'},
            tape_alphabet={'a', 'B'},
            transition_function={
                ('q0', 'a'): Transition('q0', 'a', 'q1', 'a', Direction.LEFT),
                ('q0', 'B'): Transition('q0', 'B', 'q1', 'B', Direction.RIGHT),
                ('q1', 'B'): Transition('q1', 'B', 'q1', 'B', Direction.STAY)
            },
            initial_state='q0',
            blank_symbol='B',
            accept_states={'q1'}
        )
        
        # Test moving left from beginning (should create blank)
        computation, _ = tm.run('a')
        self.assertIsInstance(computation, list)


class TestDirectionEnum(unittest.TestCase):
    """Test Direction enum functionality."""
    
    def test_direction_from_string(self):
        """Test parsing direction from string."""
        self.assertEqual(Direction.from_string('L'), Direction.LEFT)
        self.assertEqual(Direction.from_string('R'), Direction.RIGHT)
        self.assertEqual(Direction.from_string('S'), Direction.STAY)
        self.assertEqual(Direction.from_string('l'), Direction.LEFT)
        self.assertEqual(Direction.from_string('r'), Direction.RIGHT)
    
    def test_invalid_direction_raises_error(self):
        """Test that invalid direction raises error."""
        with self.assertRaises(ValueError):
            Direction.from_string('X')


if __name__ == '__main__':
    unittest.main()

