
#import tensorflow as tf

import pyttsx3

import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import numpy as np

# ===============================
# Load Saved Models
# ===============================
models = {
    "Random Forest": joblib.load("RandomForest_model.pkl"),
    "Logistic Regression": joblib.load("LogisticRegression_model.pkl"),
    "SVM": joblib.load("SVM_model.pkl"),
    "KNN": joblib.load("KNN_model.pkl"),
    "Decision Tree": joblib.load("DecisionTree_model.pkl")
}
# Load the trained model


input_shape = (150, 150)


class Page2(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")


        np.set_printoptions(suppress=True)


        # img= PhotoImage(file='2.png', master=top)
        # img_label= Label(top,image=img)
        # img_label.place(x=0, y=0)

        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)

        # --- Header ---



        # --- Main Content Frame ---
        title = tk.Label(self, text="❤️ Heart Disease Prediction System ❤️",
                         font=("Helvetica", 20, "bold"), bg="#e8f0fe", fg="#0d47a1")
        title.pack(pady=10)

        # ===============================
        # Layout Frames
        # ===============================
        main_frame = tk.Frame(self, bg="#e8f0fe")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Left Frame - Buttons
        left_frame = tk.Frame(main_frame, bg="#e8f0fe")
        left_frame.pack(side="left", fill="y", padx=20, pady=20)

        # Middle Frame - Inputs
        center_frame = tk.Frame(main_frame, bg="#e8f0fe")
        center_frame.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        # Right Frame - Result Display
        right_frame = tk.Frame(main_frame, bg="#f1f8e9", bd=2, relief="ridge")
        right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # ===============================
        # Input Fields (All Comboboxes)
        # ===============================
        fields = [
            ("Age", [str(i) for i in range(20, 101)]),
            ("Sex", ["0 - Female", "1 - Male"]),
            ("Chest Pain Type (cp)", ["0", "1", "2", "3"]),
            ("Resting BP (trestbps)", [str(i) for i in range(80, 201, 5)]),
            ("Cholesterol (chol)", [str(i) for i in range(100, 401, 10)]),
            ("Fasting Blood Sugar >120 (fbs)", ["0 - No", "1 - Yes"]),
            ("Rest ECG (restecg)", ["0", "1", "2"]),
            ("Max Heart Rate (thalach)", [str(i) for i in range(70, 211, 5)]),
            ("Exercise Induced Angina (exang)", ["0 - No", "1 - Yes"]),
            ("Oldpeak (ST depression)", [str(round(i * 0.1, 1)) for i in range(0, 50)]),
            ("Slope", ["0", "1", "2"]),
            ("CA (number of major vessels)", ["0", "1", "2", "3"]),
            ("Thal", ["0", "1", "2", "3"])
        ]

        entries = {}

        input_title = tk.Label(center_frame, text="🔹 Enter Patient Parameters",
                               font=("Helvetica", 15, "bold"), bg="#e8f0fe", fg="#1a237e")
        input_title.grid(row=0, column=0, columnspan=2, pady=10)

        for i, (label_text, options) in enumerate(fields, start=1):
            lbl = tk.Label(center_frame, text=label_text, font=("Helvetica", 11), bg="#e8f0fe")
            lbl.grid(row=i, column=0, padx=10, pady=6, sticky="e")

            combo = ttk.Combobox(center_frame, values=options, width=20, state="readonly")
            combo.grid(row=i, column=1, padx=10, pady=5)
            entries[label_text] = combo

        # ===============================
        # Prediction Function
        # ===============================
        def predict(model_name):
            try:
                input_data = []
                for label, options in fields:
                    val = entries[label].get()
                    if val == "":
                        messagebox.showerror("Input Error", f"Please enter/select {label}")
                        return
                    val = val.split("-")[0].strip()
                    input_data.append(float(val))

                input_array = np.array(input_data).reshape(1, -1)
                model = models[model_name]
                pred = model.predict(input_array)[0]
                prob = model.predict_proba(input_array)[0][1] * 100

                result_text = "✅ Heart Disease Detected" if pred == 1 else "🩺 No Heart Disease"
                color = "#e53935" if pred == 1 else "#43a047"

                result_label.config(text=f"{model_name} Prediction:\n{result_text}",
                                    fg=color, font=("Helvetica", 14, "bold"))
                prob_label.config(text=f"Confidence: {prob:.2f}%", fg="#0d47a1", font=("Helvetica", 12, "bold"))

            except Exception as e:
                messagebox.showerror("Error", str(e))

        # ===============================
        # Buttons (Left Side)
        # ===============================
        btn_title = tk.Label(left_frame, text="🧠 Choose Algorithm",
                             font=("Helvetica", 15, "bold"), bg="#e8f0fe", fg="#1a237e")
        btn_title.pack(pady=10)

        for name in models.keys():
            btn = tk.Button(left_frame, text=name, width=20, height=2,
                            bg="#1e88e5", fg="white", font=("Helvetica", 11, "bold"),
                            command=lambda n=name: predict(n))
            btn.pack(pady=10, anchor="w")

        # ===============================
        # Result Panel (Right Side)
        # ===============================
        result_title = tk.Label(right_frame, text="📊 Prediction Result",
                                font=("Helvetica", 16, "bold"), bg="#f1f8e9", fg="#1b5e20")
        result_title.pack(pady=20)

        result_label = tk.Label(right_frame, text="No Prediction Yet",
                                font=("Helvetica", 13), bg="#f1f8e9", fg="#424242")
        result_label.pack(pady=15)

        prob_label = tk.Label(right_frame, text="", bg="#f1f8e9", font=("Helvetica", 12))
        prob_label.pack(pady=10)

