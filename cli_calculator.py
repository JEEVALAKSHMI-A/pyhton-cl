"""
cli_calculator.py — Command-line interface for the Python Calculator.
Reads operands and an operator from stdin, delegates arithmetic to
calculator_core, and prints the result to stdout.
"""

# Import arithmetic functions and feature flags from the shared core module
from calculator_core import (
    add,
    subtract,
    multiply,
    divide,
    percent,
    sqrt,
    ENABLE_PERCENT,
    ENABLE_SQRT,
)


def prompt_operand(label: str) -> float:
    """Prompt the user for a numeric operand, retrying on invalid input.

    Args:
        label: A short description shown in the prompt (e.g. "first number").

    Returns:
        The validated float value entered by the user.
    """
    # Keep asking until the user provides a valid numeric value
    while True:
        raw = input(f"Enter {label}: ")
        try:
            return float(raw)
        except ValueError:
            # Requirement 2.1 — exact error message for non-numeric input
            print("Invalid input: please enter a numeric value.")


def prompt_operator(available: list) -> str:
    """Prompt the user to choose an operator from the available list, retrying on bad input.

    Args:
        available: List of operator strings the user may choose from.

    Returns:
        The validated operator string chosen by the user.
    """
    # Build and display the operator menu
    print("Available operators: " + "  ".join(available))

    # Keep asking until the user picks a listed operator
    while True:
        op = input("Choose an operator: ").strip()
        if op in available:
            return op
        # Requirement 2.3 — exact error message for unrecognised operator
        print("Invalid operator: please choose from the listed options.")
        print("Available operators: " + "  ".join(available))


def pretty_print(result: float) -> None:
    """Print the result in the required format.

    Args:
        result: The numeric result to display.
    """
    # Requirement 2.4 — output format "Result: <value>"
    print(f"Result: {result}")


def run_cli() -> None:
    """Main CLI loop: prompt for operands and operator, compute, print, repeat.

    Handles ZeroDivisionError and ValueError from the core layer and prints
    the appropriate error messages before prompting for new input.
    """
    # Build the list of available operators, gating optional ones behind feature flags
    base_operators = ["+", "-", "*", "/"]

    # Gate % behind ENABLE_PERCENT (Requirement 3.1)
    if ENABLE_PERCENT:
        base_operators.append("%")

    # Gate √ behind ENABLE_SQRT (Requirement 3.3)
    if ENABLE_SQRT:
        base_operators.append("√")

    # Main calculation loop — runs until the user interrupts (Ctrl-C / Ctrl-D)
    while True:
        try:
            # Prompt for the first operand
            a = prompt_operand("first number")

            # Prompt for the operator
            op = prompt_operator(base_operators)

            # √ only needs one operand; skip the second-operand prompt
            if op == "√":
                b = None
            else:
                # Prompt for the second operand
                b = prompt_operand("second number")

            # Dispatch to the appropriate core function
            if op == "+":
                result = add(a, b)
            elif op == "-":
                result = subtract(a, b)
            elif op == "*":
                result = multiply(a, b)
            elif op == "/":
                # ZeroDivisionError is caught below (Requirement 2.2)
                result = divide(a, b)
            elif op == "%":
                # Requirement 3.2 — percent of b
                result = percent(a, b)
            elif op == "√":
                # Requirement 3.4 — square root of first operand only
                # ValueError for negative input is caught below (Requirement 3.5)
                result = sqrt(a)

            # Display the result (Requirement 2.4)
            pretty_print(result)

        except ZeroDivisionError:
            # Requirement 2.2 — exact error message for division by zero
            print("Error: division by zero is not allowed.")

        except ValueError:
            # Requirement 3.5 — exact error message for sqrt of negative
            print("Error: square root of a negative number is not defined.")

        except (KeyboardInterrupt, EOFError):
            # Graceful exit on Ctrl-C or Ctrl-D
            print("\nGoodbye!")
            break


# Entry point — run the CLI when this module is executed directly
if __name__ == "__main__":
    run_cli()
