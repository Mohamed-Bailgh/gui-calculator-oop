"""Application entry point."""
import tkinter as tk

from calculator import Calculator
from gui import CalculatorGUI


class Main:
    @staticmethod
    def run():
        root = tk.Tk()
        CalculatorGUI(root, Calculator())
        root.mainloop()


if __name__ == "__main__":
    Main.run()
