import tkinter as tk
import os
import webbrowser
from tkinter import messagebox, filedialog
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from PIL import Image, ImageTk

# --- GLOBAL CONFIGURATION (Keep these outside the class for simplicity) ---
SENDER_EMAIL = "myprojectemails4u@gmail.com"
SENDER_PASSWORD = "cyaoslrmrystypcm"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
# Default background image path (UPDATE THIS TO YOUR IMAGE FILE!)
BACKGROUND_IMAGE_PATH = "medical_background.png"


class Page3(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.bg_image_ref = None  # To prevent garbage collection of the background image
        self.attachment_path = None  # Path for the attached email image

        # --- 1. Full Screen Canvas for Background ---
        self.canvas = tk.Canvas(self)
        self.canvas.pack(fill="both", expand=True)

        # Bind the resize event to handle full-screen background and recenter content
        self.bind("<Configure>", self.resize_handler)

        # --- 2. Central Content Frame (Solid White for readability) ---
        self.content_frame = tk.Frame(self.canvas, bg='white', bd=2, relief=tk.RIDGE)
        # REMOVED: self.content_frame.attributes('-alpha', 0.95) # This caused the error

        # Place the content frame in the center of the canvas
        self.content_frame_window = self.canvas.create_window(
            0, 0,  # Placeholder coordinates, will be updated by resize_handler
            window=self.content_frame,
            anchor="center",
            tags="content_window"
        )

        # Title
        tk.Label(self.content_frame, text="Secure Health Communication",
                 font=("Arial", 20, "bold"), bg='white', fg='#0077b6').pack(pady=(20, 10), padx=30)
        tk.Label(self.content_frame, text="Email Attachments and Messages",
                 font=("Arial", 10), bg='white', fg='gray').pack(pady=(0, 15), padx=30)

        # Recipient Email
        tk.Label(self.content_frame, text="Recipient Email:", font=("Arial", 14, "bold"), bg='white',
                 fg='#0077b6').pack(pady=(10, 5), padx=20)
        self.recipient_entry = tk.Entry(self.content_frame, width=40, font=("Arial", 12), bd=1, relief=tk.SOLID)
        self.recipient_entry.pack(pady=5, padx=20)

        # Subject
        tk.Label(self.content_frame, text="Subject:", font=("Arial", 14, "bold"), bg='white', fg='#0077b6').pack(
            pady=(10, 5), padx=20)
        self.subject_entry = tk.Entry(self.content_frame, width=40, font=("Arial", 12), bd=1, relief=tk.SOLID)
        self.subject_entry.pack(pady=5, padx=20)

        # Message Body
        tk.Label(self.content_frame, text="Message:", font=("Arial", 14, "bold"), bg='white', fg='#0077b6').pack(
            pady=(10, 5), padx=20)
        self.message_text = tk.Text(self.content_frame, width=40, height=8, font=("Arial", 12), bd=1, relief=tk.SOLID)
        self.message_text.pack(pady=5, padx=20)

        # Select Image Button
        select_image_button = tk.Button(self.content_frame, text="🖼️ Attach Medical File", command=self.select_image,
                                        bg='#f0f8ff', fg='#0077b6', font=("Arial", 12, "bold"), relief=tk.FLAT)
        select_image_button.pack(pady=(15, 10))

        # Send Email Button (Primary Action)
        send_button = tk.Button(self.content_frame, text="✉️ Send Secure Email", command=self.send_email,
                                bg='#00b4d8', fg='white', font=("Arial", 14, "bold"), relief=tk.RAISED, bd=3)
        send_button.pack(pady=(10, 20))

        # --- 3. Doctor Appointment Button (Added at the bottom of the canvas) ---
        self.appointment_button = tk.Button(self.canvas, text="Appointment Booking 👩‍⚕️",
                                            command=self.doctor_appointment_action,
                                            bg='#90e0ef', fg='#0077b6', font=("Arial", 14, "bold"), relief=tk.GROOVE,
                                            bd=2)
        # Place the appointment button on the canvas
        self.appointment_button_window = self.canvas.create_window(
            0, 0,  # Placeholder coordinates, updated by resize_handler
            window=self.appointment_button,
            anchor="center",
            tags="appointment_button_window"
        )

    def resize_handler(self, event):
        """Handles background resizing and centering of content."""
        canvas_width = event.width
        canvas_height = event.height

        # Center the content frame
        self.canvas.coords(self.content_frame_window, canvas_width / 2, canvas_height / 2)

        # Place the appointment button near the bottom center
        self.canvas.coords(self.appointment_button_window, canvas_width / 2, canvas_height - 50)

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
            # Fallback if image is not found (uses a light blue medical color)
            self.canvas.delete("background")
            self.canvas.create_rectangle(0, 0, canvas_width, canvas_height, fill="#e6f7ff", tags="background")
            self.canvas.tag_lower("background")

        except Exception as e:
            # General error handling for image resizing/loading
            print(f"Error loading or resizing image: {e}")
            self.canvas.delete("background")
            self.canvas.create_rectangle(0, 0, canvas_width, canvas_height, fill="#e6f7ff", tags="background")
            self.canvas.tag_lower("background")

    def doctor_appointment_action(self):
        """Action for the new Doctor Appointment button."""
        messagebox.showinfo("Appointment Portal", "Redirecting to Doctor Appointment booking platform...")
        webbrowser.open_new_tab("http://localhost:8888/DoctorAppointment/")

    def select_image(self):
        # Open file dialog to select an image for attachment
        self.attachment_path = filedialog.askopenfilename(
            title="Select an Image to Attach",
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")]
        )
        if self.attachment_path:
            messagebox.showinfo("File Selected", f"Selected: {os.path.basename(self.attachment_path)}")
        else:
            messagebox.showwarning("No File", "No file selected!")

    def send_email(self):
        recipient = self.recipient_entry.get()
        subject = self.subject_entry.get()
        message_body = self.message_text.get("1.0", tk.END)

        if not recipient or not subject or not message_body.strip():
            messagebox.showwarning("Input Error", "All fields are required!")
            return

        try:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = recipient
            msg['Subject'] = subject
            msg.attach(MIMEText(message_body, 'plain'))

            # Attach the selected image using self.attachment_path
            if self.attachment_path:
                with open(self.attachment_path, "rb") as attachment:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={os.path.basename(self.attachment_path)}"
                )
                msg.attach(part)

            # Send the email
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.sendmail(SENDER_EMAIL, recipient, msg.as_string())

            messagebox.showinfo("Success", "Email sent successfully!")
        except Exception as e:
            # Note: This error often occurs if the app cannot connect to the SMTP server.
            messagebox.showerror("Error", f"Failed to send email. Check SMTP credentials or network: {e}")


# --- Sample Main Application for Testing ---
if __name__ == '__main__':
    # Create a placeholder image file if it doesn't exist for demonstration purposes
    try:
        if not os.path.exists(BACKGROUND_IMAGE_PATH):
            temp_img = Image.new('RGB', (1200, 800), color='#0077b6')
            from PIL import ImageDraw

            d = ImageDraw.Draw(temp_img)
            d.text((400, 380), "Medical Placeholder Background", fill=(255, 255, 255), font_size=32)
            temp_img.save(BACKGROUND_IMAGE_PATH)
            print(f"Created placeholder image: {BACKGROUND_IMAGE_PATH}")
    except ImportError:
        print("Pillow (PIL) is required to run this example successfully.")

    root = tk.Tk()
    root.title("Medical Email Application")
    # Set an initial large size
    root.geometry("800x600")

    page = Page3(root)
    page.pack(fill="both", expand=True)

    # Force initial configuration to draw background and center content
    root.update_idletasks()
    page.resize_handler(tk.Event())

    root.mainloop()