import tkinter as tk
from PIL import Image, ImageTk

class Page1(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.bg_image_path = "background.jpg"
        self.bg_photo = None

        # Canvas for fullscreen background and text
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Bind for resizing
        self.bind("<Configure>", self.on_resize)

    def on_resize(self, event):
        """Handle window resizing: scale background and keep text centered."""
        try:
            # Load and resize background
            image = Image.open(self.bg_image_path)
            image = image.resize((event.width, event.height), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(image)
            self.canvas.delete("all")  # clear previous drawings

            # Draw background
            self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw")

            # Draw centered text
            self.canvas.create_text(
                event.width / 2,
                event.height / 2,
                text="Heart Disease Prediction",
                font=("Arial", 36, "bold"),
                fill="blue"  # white text (you can change color)
            )

        except Exception as e:
            print("Background load error:", e)


# --- Run the window for testing ---
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Heart Disease Prediction")
    root.geometry("800x500")
    Page1(root).pack(fill="both", expand=True)
    root.mainloop()
