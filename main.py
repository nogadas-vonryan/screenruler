import tkinter as tk

from overlay import Overlay


def main():
    root = tk.Tk()
    root.title("Screen Ruler")

    app = Overlay(root)

    root.mainloop()


if __name__ == "__main__":
    main()
