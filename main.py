"""
Turing Machine Simulator - Command Line Interface

Main entry point for the Turing Machine Simulator.
Provides CLI interface for loading configurations and running simulations.

Author: Computational Theory Project
Version: 1.0.0
"""

import argparse
import sys
import logging
from pathlib import Path
from typing import Optional

from parser import TMConfigParser, ParserError
from simulator import Simulator
from turing_machine import TuringMachineError

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False):
    """Configure logging level based on verbosity."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    else:
        logging.getLogger().setLevel(logging.WARNING)


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Turing Machine Simulator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s config/recognizer_anbn.yaml
  %(prog)s config/transformer_reverse.yaml --verbose
  %(prog)s config/recognizer_palindrome.yaml --info
  %(prog)s config/recognizer_anbn.yaml --output results.txt
        """
    )
    
    parser.add_argument(
        'config_file',
        type=str,
        help='Path to YAML configuration file'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show detailed step-by-step computation traces'
    )
    
    parser.add_argument(
        '-i', '--info',
        action='store_true',
        help='Show Turing Machine configuration information'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        metavar='FILE',
        help='Save output to file instead of printing to console'
    )
    
    parser.add_argument(
        '--max-steps',
        type=int,
        default=10000,
        metavar='N',
        help='Maximum number of computation steps (default: 10000)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    
    # Validate config file
    config_path = Path(args.config_file)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {config_path}", file=sys.stderr)
        sys.exit(1)
    
    if not config_path.is_file():
        print(f"Error: Path is not a file: {config_path}", file=sys.stderr)
        sys.exit(1)
    
    # Parse configuration
    try:
        tm_parser = TMConfigParser()
        tm, inputs = tm_parser.parse_file(config_path)
    except ParserError as e:
        print(f"Error parsing configuration: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        logger.exception("Unexpected error during parsing")
        sys.exit(1)
    
    # Show info if requested
    if args.info:
        simulator = Simulator(tm, max_steps=args.max_steps)
        info_lines = simulator.format_tm_info()
        
        output_file = None
        if args.output:
            try:
                output_file = open(args.output, 'w', encoding='utf-8')
            except IOError as e:
                print(f"Error opening output file: {e}", file=sys.stderr)
                sys.exit(1)
        
        try:
            for line in info_lines:
                if output_file:
                    output_file.write(line + "\n")
                else:
                    print(line)
        finally:
            if output_file:
                output_file.close()
        
        # Exit after showing info
        return
    
    # Check if there are inputs to process
    if not inputs:
        print("Warning: No input strings specified in configuration file.", file=sys.stderr)
        print("Use --info to view TM configuration.", file=sys.stderr)
        return
    
    # Process simulations
    simulator = Simulator(tm, max_steps=args.max_steps)
    
    output_file = None
    if args.output:
        try:
            output_file = open(args.output, 'w', encoding='utf-8')
        except IOError as e:
            print(f"Error opening output file: {e}", file=sys.stderr)
            sys.exit(1)
    
    try:
        results = simulator.simulate_all(
            inputs=inputs,
            verbose=args.verbose,
            output_file=output_file
        )
        
        # Exit with appropriate code
        all_accepted = all(r.accepted for r in results)
        if not all_accepted:
            sys.exit(1)  # Some inputs rejected
            
    except TuringMachineError as e:
        error_msg = f"Simulation error: {e}"
        if output_file:
            output_file.write(error_msg + "\n")
        else:
            print(error_msg, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        error_msg = f"Unexpected error: {e}"
        if output_file:
            output_file.write(error_msg + "\n")
        else:
            print(error_msg, file=sys.stderr)
        logger.exception("Unexpected error during simulation")
        sys.exit(1)
    finally:
        if output_file:
            output_file.close()


if __name__ == '__main__':
    main()


