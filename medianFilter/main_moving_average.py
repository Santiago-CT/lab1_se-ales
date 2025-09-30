# main_moving_average.py
import tkinter as tk
from gui_moving_average import MovingAverageGUI

def main():
    root = tk.Tk()
    app = MovingAverageGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
