# main_nyquist.py
import tkinter as tk
from gui_nyquist import NyquistGUI

def main():
    root = tk.Tk()
    app = NyquistGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
