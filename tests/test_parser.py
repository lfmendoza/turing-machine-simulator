"""
Unit tests for TMConfigParser

Tests YAML parsing, validation, and TM construction.

Author: Computational Theory Project
Version: 1.0.0
"""

import unittest
import tempfile
import yaml
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from parser import TMConfigParser, ParserError
from turing_machine import TuringMachine


class TestTMConfigParser(unittest.TestCase):
    """Test cases for TMConfigParser."""
    
    def setUp(self):
        """Set up parser instance for tests."""
        self.parser = TMConfigParser(blank_symbol='B')
    
    def create_temp_config(self, config_dict):
        """Helper to create temporary config file."""
        temp = tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.yaml', 
            delete=False
        )
        yaml.dump(config_dict, temp)
        temp.close()
        return Path(temp.name)
    
    def test_parse_valid_config(self):
        """Test parsing a valid configuration."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a', 'b'],
                'tape_alphabet': ['a', 'b', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q0',
                        'read': ['a'],
                        'write': ['a'],
                        'move': 'R',
                        'next': 'q1'
                    }
                ]
            },
            'inputs': ['ab', 'aa']
        }
        
        config_path = self.create_temp_config(config)
        try:
            tm, inputs = self.parser.parse_file(config_path)
            
            self.assertIsInstance(tm, TuringMachine)
            self.assertEqual(len(inputs), 2)
            self.assertEqual(inputs[0], 'ab')
            self.assertIn('q0', tm.states)
            self.assertIn('q1', tm.states)
        finally:
            config_path.unlink()
    
    def test_missing_mt_key(self):
        """Test that missing 'mt' key raises error."""
        config = {'inputs': ['test']}
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('mt', str(context.exception))
        finally:
            config_path.unlink()
    
    def test_missing_required_tm_keys(self):
        """Test that missing required TM keys raise errors."""
        config = {
            'mt': {
                'states': ['q0'],
                'input_alphabet': ['a'],
                # Missing other required keys
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError):
                self.parser.parse_file(config_path)
        finally:
            config_path.unlink()
    
    def test_invalid_initial_state(self):
        """Test that invalid initial state raises error."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q99',  # Not in states
                'accept_states': ['q1'],
                'transitions': []
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('initial state', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_accept_states_not_subset(self):
        """Test that accept states must be subset of states."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1', 'q99'],  # q99 not in states
                'transitions': []
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('accept', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_blank_symbol_in_tape_alphabet(self):
        """Test that blank symbol must be in tape alphabet."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a'],  # Missing 'B'
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': []
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('blank', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_duplicate_states(self):
        """Test that duplicate states are detected."""
        config = {
            'mt': {
                'states': ['q0', 'q1', 'q0'],  # Duplicate
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': []
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('duplicate', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_transition_invalid_state(self):
        """Test that transitions with invalid states raise errors."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q99',  # Invalid
                        'read': ['a'],
                        'write': ['a'],
                        'move': 'R',
                        'next': 'q1'
                    }
                ]
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('state', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_transition_invalid_direction(self):
        """Test that invalid direction raises error."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q0',
                        'read': ['a'],
                        'write': ['a'],
                        'move': 'X',  # Invalid
                        'next': 'q1'
                    }
                ]
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('direction', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_duplicate_transition(self):
        """Test that duplicate transitions are detected."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q0',
                        'read': ['a'],
                        'write': ['a'],
                        'move': 'R',
                        'next': 'q1'
                    },
                    {
                        'state': 'q0',
                        'read': ['a'],  # Duplicate
                        'write': ['B'],
                        'move': 'L',
                        'next': 'q1'
                    }
                ]
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('duplicate', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_multi_symbol_transition(self):
        """Test transitions with multiple read/write symbols."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a', 'b'],
                'tape_alphabet': ['a', 'b', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q0',
                        'read': ['a', 'b'],  # Multiple
                        'write': ['a', 'b'],  # Multiple
                        'move': 'R',
                        'next': 'q1'
                    }
                ]
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            tm, _ = self.parser.parse_file(config_path)
            # Should create 2 transitions
            self.assertEqual(len(tm.transitions), 2)
            self.assertIn(('q0', 'a'), tm.transitions)
            self.assertIn(('q0', 'b'), tm.transitions)
        finally:
            config_path.unlink()
    
    def test_mismatched_read_write_length(self):
        """Test that read and write lists must have same length."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a', 'b'],
                'tape_alphabet': ['a', 'b', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': [
                    {
                        'state': 'q0',
                        'read': ['a', 'b'],
                        'write': ['a'],  # Mismatch
                        'move': 'R',
                        'next': 'q1'
                    }
                ]
            }
        }
        config_path = self.create_temp_config(config)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('same length', str(context.exception).lower())
        finally:
            config_path.unlink()
    
    def test_empty_inputs_list(self):
        """Test that empty inputs list is handled."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': []
            },
            'inputs': []
        }
        config_path = self.create_temp_config(config)
        
        try:
            tm, inputs = self.parser.parse_file(config_path)
            self.assertEqual(len(inputs), 0)
        finally:
            config_path.unlink()
    
    def test_missing_inputs_key(self):
        """Test that missing inputs key defaults to empty list."""
        config = {
            'mt': {
                'states': ['q0', 'q1'],
                'input_alphabet': ['a'],
                'tape_alphabet': ['a', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q1'],
                'transitions': []
            }
            # No 'inputs' key
        }
        config_path = self.create_temp_config(config)
        
        try:
            tm, inputs = self.parser.parse_file(config_path)
            self.assertEqual(len(inputs), 0)
        finally:
            config_path.unlink()


class TestParserEdgeCases(unittest.TestCase):
    """Test edge cases in parser."""
    
    def setUp(self):
        self.parser = TMConfigParser()
    
    def test_single_character_symbols(self):
        """Test that symbols must be single characters."""
        config = {
            'mt': {
                'states': ['q0'],
                'input_alphabet': ['ab'],  # Invalid: 2 chars
                'tape_alphabet': ['ab', 'B'],
                'initial_state': 'q0',
                'accept_states': ['q0'],
                'transitions': []
            }
        }
        
        temp = tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.yaml', 
            delete=False
        )
        yaml.dump(config, temp)
        temp.close()
        config_path = Path(temp.name)
        
        try:
            with self.assertRaises(ParserError) as context:
                self.parser.parse_file(config_path)
            self.assertIn('single character', str(context.exception).lower())
        finally:
            config_path.unlink()


if __name__ == '__main__':
    unittest.main()