import tkinter as tk
import os
from tkinter import messagebox
# PIL (Pillow) is required for image handling and resizing
from PIL import Image, ImageTk

# --- GLOBAL CONFIGURATION ---
# Default background image path (UPDATE THIS TO YOUR IMAGE FILE!)
BACKGROUND_IMAGE_PATH = "contact_background.png"


class Page4(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.bg_image_ref = None  # To prevent garbage collection of the background image

        # --- 1. Full Screen Canvas for Background ---
        self.canvas = tk.Canvas(self)
        self.canvas.pack(fill="both", expand=True)

        # Bind the resize event to handle full-screen background and recenter content
        self.bind("<Configure>", self.resize_handler)

        # --- 2. Central Content Frame (Solid White for readability) ---
        # The content frame will hold all the contact details
        self.content_frame = tk.Frame(self.canvas, bg='white', bd=5, relief=tk.RIDGE)

        # Place the content frame in the center of the canvas
        self.content_frame_window = self.canvas.create_window(
            0, 0,  # Placeholder coordinates, will be updated by resize_handler
            window=self.content_frame,
            anchor="center",
            tags="content_window"
        )

        # --- 3. Content Widgets (Modern Styled) ---

        # Title
        tk.Label(self.content_frame, text="Contact Our Team",
                 font=("Arial", 28, "bold"), bg='white', fg='#0077b6').pack(pady=(30, 10), padx=30)
        tk.Label(self.content_frame, text="We are here to help you.",
                 font=("Arial", 12), bg='white', fg='gray').pack(pady=(0, 20), padx=30)

        # Contact Container Frame for better grouping and padding
        contact_container = tk.Frame(self.content_frame, bg='white')
        contact_container.pack(padx=20, pady=20, fill='x')

        # Address Section
        tk.Label(contact_container, text="📍 Address:", font=("Arial", 16, "bold"),
                 bg="white", fg='#00b4d8').pack(anchor="w", padx=10, pady=(15, 0))

        tk.Label(contact_container, text="Navale Road\nShimoga, India 577203",
                 font=("Arial", 14), bg="white", justify="left", fg='#333333').pack(anchor="w", padx=30)

        # Phone Section
        tk.Label(contact_container, text="📞 Phone:", font=("Arial", 16, "bold"),
                 bg="white", fg='#00b4d8').pack(anchor="w", padx=10, pady=(15, 0))

        tk.Label(contact_container, text="+91 7204836516",
                 font=("Arial", 14), bg="white", fg='#333333').pack(anchor="w", padx=30)

        # Email Section
        tk.Label(contact_container, text="📧 Email:", font=("Arial", 16, "bold"),
                 bg="white", fg='#00b4d8').pack(anchor="w", padx=10, pady=(15, 0))

        tk.Label(contact_container, text="preetamp532@gmail.com",
                 font=("Arial", 14), bg="white", fg='#333333').pack(anchor="w", padx=30)

        # Message/Location Footer
        tk.Label(self.content_frame, text="---", bg="white", fg="#cccccc").pack(pady=(20, 10))
        tk.Label(self.content_frame, text="Proudly associated with JNNCE College, Shimoga.",
                 font=("Arial", 12, "italic"),
                 bg="white", wraplength=400, justify="center", fg='#666666').pack(pady=(5, 30), padx=20)

    def resize_handler(self, event):
        """Handles background resizing and centering of content."""
        canvas_width = event.width
        canvas_height = event.height

        # Center the content frame
        self.canvas.coords(self.content_frame_window, canvas_width / 2, canvas_height / 2)

        # --- Image Loading and Resizing ---
        try:
            img = Image.open(BACKGROUND_IMAGE_PATH)

            # Calculate ratios
            ratio_w = canvas_width / img.width
            ratio_h = canvas_height / img.height

            # Determine which dimension limits the scale (to ensure it *fills* the screen)
            if ratio_w > ratio_h:
                new_width = canvas_width
                new_height = int(img.height * ratio_w)
            else:
                new_width = int(img.width * ratio_h)
                new_height = canvas_height

            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

            # Crop to fill the canvas area exactly
            x = (new_width - canvas_width) // 2
            y = (new_height - canvas_height) // 2
            img = img.crop((x, y, x + canvas_width, y + canvas_height))

            self.bg_image = ImageTk.PhotoImage(img)
            self.canvas.delete("background")  # Remove previous image
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_image, tags="background")
            self.canvas.tag_lower("background")  # Put image behind other elements

            # Keep a reference to prevent garbage collection
            self.bg_image_ref = self.bg_image

        except FileNotFoundError:
            # Fallback if image is not found (uses a pleasant blue gradient color)
            self.canvas.delete("background")
            # Create a simple blue rectangle as a background
            self.canvas.create_rectangle(0, 0, canvas_width, canvas_height, fill="#e6f7ff", tags="background")
            self.canvas.tag_lower("background")

        except Exception as e:
            # General error handling for image resizing/loading
            print(f"Error loading or resizing image: {e}")
            self.canvas.delete("background")
            self.canvas.create_rectangle(0, 0, canvas_width, canvas_height, fill="#e6f7ff", tags="background")
            self.canvas.tag_lower("background")


# --- Sample Main Application for Testing ---
if __name__ == '__main__':
    # Create a placeholder image file if it doesn't exist for demonstration purposes
    try:
        if not os.path.exists(BACKGROUND_IMAGE_PATH):
            temp_img = Image.new('RGB', (1200, 800), color='#0077b6')
            from PIL import ImageDraw, ImageFont

            d = ImageDraw.Draw(temp_img)
            # Placeholder text font (assuming Arial is available or a system default)
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except IOError:
                font = ImageFont.load_default()

            d.text((400, 380), "Professional Contact Background", fill=(255, 255, 255), font=font)
            temp_img.save(BACKGROUND_IMAGE_PATH)
            print(f"Created placeholder image: {BACKGROUND_IMAGE_PATH}")
    except ImportError:
        print("Pillow (PIL) is required to run this example successfully.")

    root = tk.Tk()
    root.title("Contact Us")
    # Set an initial large size
    root.geometry("800x600")

    page = Page4(root)
    page.pack(fill="both", expand=True)

    # Force initial configuration to draw background and center content
    root.update_idletasks()
    page.resize_handler(tk.Event())

    root.mainloop()