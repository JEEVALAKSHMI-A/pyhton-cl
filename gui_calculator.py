"""
gui_calculator.py — Tkinter-based graphical calculator.

Imports arithmetic functions from calculator_core and builds a window
with a display field and a grid of buttons for digits, operators, and extras.
"""

import tkinter as tk
from dataclasses import dataclass, field

from calculator_core import (
    ENABLE_PERCENT,
    ENABLE_SQRT,
    safe_eval,
    sqrt,
)


# ---------------------------------------------------------------------------
# State model
# ---------------------------------------------------------------------------

@dataclass
class CalculatorState:
    """Holds the mutable state of the calculator display."""
    expression: str = ""          # current expression string shown in the display
    result: float | None = None   # last computed result, or None if mid-expression
    error: bool = False           # True when the display is showing an error message


# ---------------------------------------------------------------------------
# Main application class
# ---------------------------------------------------------------------------

class CalculatorApp(tk.Tk):
    """Tkinter calculator window with a display and a button grid."""

    def __init__(self) -> None:
        super().__init__()

        # --- Window setup ---
        self.title("Calculator")
        self.resizable(False, False)

        # Internal state
        self._state = CalculatorState()

        # --- Display widget ---
        # Read-only Entry at the top; updated programmatically via _sync_display
        self._display_var = tk.StringVar()
        display = tk.Entry(
            self,
            textvariable=self._display_var,
            state="disabled",          # read-only — user cannot type directly
            justify="right",
            font=("Helvetica", 20),
            disabledforeground="black",
            disabledbackground="white",
            relief="sunken",
            bd=4,
        )
        display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=8, pady=8)

        # --- Button grid layout ---
        # Each tuple: (label, row, col, command)
        buttons: list[tuple[str, int, int]] = [
            # Row 1: Clear and basic operators
            ("C",  1, 0), ("/",  1, 1), ("*",  1, 2), ("-",  1, 3),
            # Row 2: digits 7-9 and +
            ("7",  2, 0), ("8",  2, 1), ("9",  2, 2), ("+",  2, 3),
            # Row 3: digits 4-6
            ("4",  3, 0), ("5",  3, 1), ("6",  3, 2),
            # Row 4: digits 1-3
            ("1",  4, 0), ("2",  4, 1), ("3",  4, 2),
            # Row 5: 0 and equals
            ("0",  5, 0), ("=",  5, 2),
        ]

        # Add optional % button (gated behind ENABLE_PERCENT)
        if ENABLE_PERCENT:
            buttons.append(("%", 3, 3))

        # Add optional √ button (gated behind ENABLE_SQRT)
        if ENABLE_SQRT:
            buttons.append(("√", 4, 3))

        # Render each button
        for label, row, col in buttons:
            self._make_button(label, row, col)

        # Configure grid weights so columns/rows resize evenly
        for i in range(4):
            self.columnconfigure(i, weight=1)
        for i in range(6):
            self.rowconfigure(i, weight=1)

    # -----------------------------------------------------------------------
    # Button factory
    # -----------------------------------------------------------------------

    def _make_button(self, label: str, row: int, col: int) -> None:
        """Create and place a single button, wiring it to the correct handler."""
        if label == "=":
            cmd = self.on_equals
        elif label == "C":
            cmd = self.on_clear
        elif label == "√":
            cmd = self.on_sqrt
        else:
            # Digits and operators all go through on_button_click
            cmd = lambda v=label: self.on_button_click(v)  # noqa: E731

        btn = tk.Button(
            self,
            text=label,
            font=("Helvetica", 16),
            width=4,
            height=2,
            command=cmd,
        )
        btn.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

    # -----------------------------------------------------------------------
    # Event handlers
    # -----------------------------------------------------------------------

    def on_button_click(self, value: str) -> None:
        """Append a digit or operator to the current expression and sync the display.

        If the calculator is in an error or post-result state, the current
        expression is cleared first so the new input starts a fresh expression.
        """
        # Start fresh if we're showing a result or an error
        self._start_new_expression_if_needed()

        # Append the clicked value to the expression
        self._state.expression += value

        # Reflect the updated expression in the display widget
        self._sync_display()

    def on_equals(self) -> None:
        """Evaluate the current expression and show the result (or an error).

        - ZeroDivisionError  → "Error: Div by Zero"
        - Any other exception → "Error: Invalid Input"
        """
        try:
            # Delegate evaluation to the safe wrapper in calculator_core
            result = safe_eval(self._state.expression)
            self._state.result = result
            self._state.error = False
            # Show the result; keep expression so user can see what was evaluated
            self._display_var.set(str(result))
        except ZeroDivisionError:
            # Division by zero — show specific error message
            self._show_error("Error: Div by Zero")
        except Exception:
            # Malformed expression or any other failure
            self._show_error("Error: Invalid Input")

    def on_clear(self) -> None:
        """Reset the calculator state and clear the display."""
        # Wipe all state fields back to defaults
        self._state = CalculatorState()

        # Clear the display widget
        self._display_var.set("")

    def on_sqrt(self) -> None:
        """Compute the square root of the value currently shown in the display.

        Reads the raw display string, converts it to float, and calls sqrt().
        ValueError (e.g. negative input) → "Error: Invalid Input".
        """
        try:
            # Read the current display value as a float
            current = float(self._display_var.get())
            # Compute square root via the core function (raises ValueError if negative)
            value = sqrt(current)
            # Update state and display with the result
            self._state.result = value
            self._state.error = False
            self._state.expression = str(value)
            self._display_var.set(str(value))
        except ValueError:
            # Negative number or non-numeric display content
            self._show_error("Error: Invalid Input")

    # -----------------------------------------------------------------------
    # Private helpers
    # -----------------------------------------------------------------------

    def _show_error(self, message: str) -> None:
        """Display an error message and mark the state as errored."""
        self._display_var.set(message)
        self._state.error = True

    def _start_new_expression_if_needed(self) -> None:
        """Clear the state when the user starts typing after a result or error.

        This ensures that clicking a digit after "=" or after an error begins
        a brand-new expression rather than appending to the old one.
        """
        if self._state.error or self._state.result is not None:
            # Reset to a clean slate before accepting new input
            self._state = CalculatorState()

    def _sync_display(self) -> None:
        """Update the display widget to reflect the current expression in state."""
        self._display_var.set(self._state.expression)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = CalculatorApp()
    app.mainloop()
