
import tensorflow as tf

import pyttsx3
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
import joblib
import numpy as np

# ===============================
# Load Saved Models
# ===============================
try:
    models = {
        "Random Forest": joblib.load("RandomForest_model.pkl"),
        "Logistic Regression": joblib.load("LogisticRegression_model.pkl"),
        "SVM": joblib.load("SVM_model.pkl"),
        "KNN": joblib.load("KNN_model.pkl"),
        "Decision Tree": joblib.load("DecisionTree_model.pkl")
    }
except FileNotFoundError:
    messagebox.showerror("Model Error", "One or more model files (.pkl) not found. Please run training.py first.")
    exit()
# Load the trained model


input_shape = (150, 150)


class Page2(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="white")


        np.set_printoptions(suppress=True)


        # img= PhotoImage(file='2.png', master=top)
        # img_label= Label(top,image=img)
        # img_label.place(x=0, y=0)

        input_widgets = {}
        feature_defs = {
            # Numeric features now include 'None' as a placeholder for the 'options' parameter
            'age': ('Age', 'years (e.g., 60)', 'numeric', None),
            'sex': ('Sex (1=M, 0=F)', '1 or 0', 'categorical', {0: 'Female (0)', 1: 'Male (1)'}),
            'cp': ('Chest Pain Type', '0-3', 'categorical',
                   {0: 'Typical Angina (0)', 1: 'Atypical Angina (1)', 2: 'Non-Anginal Pain (2)',
                    3: 'Asymptomatic (3)'}),
            'trestbps': ('Resting Blood Pressure', 'mm Hg (e.g., 140)', 'numeric', None),
            'chol': ('Serum Cholestoral', 'mg/dl (e.g., 289)', 'numeric', None),
            'fbs': ('Fasting Blood Sugar > 120', '1=True, 0=False', 'categorical', {0: 'False (0)', 1: 'True (1)'}),
            'restecg': ('Resting Electrocardiographic Results', '0-2', 'categorical',
                        {0: 'Normal (0)', 1: 'ST-T wave abnormality (1)', 2: 'Probable/definite LVH (2)'}),
            'thalach': ('Maximum Heart Rate Achieved', '(e.g., 160)', 'numeric', None),
            'exang': ('Exercise Induced Angina', '1=Yes, 0=No', 'categorical', {0: 'No (0)', 1: 'Yes (1)'}),
            'oldpeak': ('ST Depression induced by exercise', '(e.g., 1.5)', 'numeric', None),
            'slope': ('Slope of the peak exercise ST segment', '0-2', 'categorical',
                      {0: 'Upsloping (0)', 1: 'Flat (1)', 2: 'Downsloping (2)'}),
            'ca': ('Number of major vessels colored by flourosopy', '0-4', 'categorical',
                   {0: '0', 1: '1', 2: '2', 3: '3', 4: '4 (Unknown)'}),
            'thal': (
            'Thalassemia', '1-3', 'categorical', {1: 'Fixed Defect (1)', 2: 'Normal (2)', 3: 'Reversible Defect (3)'})
        }
        feature_names = list(feature_defs.keys())

        # ===============================
        # Layout Frames
        # ===============================
        main_frame = tk.Frame(self, bg="#f0f4f8")
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Input Frame (Left/Center)
        input_frame = tk.Frame(main_frame, bg="#ffffff", bd=2, relief=tk.RIDGE)
        input_frame.pack(side="left", fill="both", padx=10, pady=10, expand=True)

        # Right Frame (Buttons & Results)
        right_frame = tk.Frame(main_frame, bg="#f0f4f8")
        right_frame.pack(side="right", fill="y", padx=10, pady=10)

        # Model Button Frame
        btn_frame = tk.Frame(right_frame, bg="#ffffff", bd=2, relief=tk.RIDGE)
        btn_frame.pack(pady=10, padx=10, fill='x')

        # Result Panel Frame
        result_frame = tk.Frame(right_frame, bg="#ffffff", bd=2, relief=tk.RIDGE)
        result_frame.pack(pady=10, padx=10, fill='both', expand=True)

        # ===============================
        # Input Fields Generation
        # ===============================
        input_title = tk.Label(input_frame, text="📝 Patient Health Metrics (Input All 13 Features)",
                               font=("Inter", 16, "bold"), bg="#ffffff", fg="#0d47a1")
        input_title.grid(row=0, column=0, columnspan=2, pady=5, padx=10, sticky="w")

        for i, (key, (label_text, hint, type, options)) in enumerate(feature_defs.items()):
            row = i // 2 + 1
            col = i % 2

            frame = tk.Frame(input_frame, bg="#ffffff")
            frame.grid(row=row, column=col, padx=20, pady=10, sticky="w")

            # Label for the feature
            label = tk.Label(frame, text=f"{label_text}:", font=("Inter", 11, "bold"), bg="#ffffff", fg="#333333")
            label.pack(anchor="w")

            if type == 'numeric':
                # Numeric Entry
                var = tk.StringVar(self)
                entry = tk.Entry(frame, textvariable=var, width=25, bd=1, relief=tk.SOLID, font=("Inter", 11))
                entry.pack(anchor="w", ipady=2)
                input_widgets[key] = var

            elif type == 'categorical':
                # Dropdown for Categorical
                # No need for var = tk.IntVar(root) since we are mapping the string back to the integer key later

                # Prepare combobox values (e.g., 'Male (1)') and map back to integer key
                options_map = {options[k]: k for k in sorted(options.keys())}
                options_list = list(options_map.keys())

                combobox = ttk.Combobox(frame, values=options_list, state="readonly", width=23, font=("Inter", 11))
                combobox.set(options_list[0])  # Display the first option text
                combobox.pack(anchor="w", ipady=1)

                # Store the combobox widget and the mapping for retrieval
                input_widgets[key] = (combobox, options_map)

            # Hint label
            hint_label = tk.Label(frame, text=f"Hint: {hint}", font=("Inter", 9), bg="#ffffff", fg="#888888")
            hint_label.pack(anchor="w")

        # ===============================
        # Prediction Logic
        # ===============================

        def get_input_data():
            """Retrieves and validates all input data."""
            data = {}

            for key in feature_names:
                widget_info = input_widgets[key]
                feature_name, hint, type, options = feature_defs[key]

                if type == 'numeric':
                    try:
                        # widget_info is the StringVar instance
                        # Use float for oldpeak, int for others
                        value = float(widget_info.get()) if key == 'oldpeak' else int(widget_info.get())
                        data[key] = value
                    except ValueError:
                        messagebox.showerror("Input Error",
                                             f"Invalid input for {feature_name}. Please enter a valid number (e.g., {hint}).")
                        return None

                elif type == 'categorical':
                    # widget_info is the tuple (combobox, options_map)
                    combobox, options_map = widget_info
                    # Get the displayed string value (e.g., 'Male (1)')
                    selected_string = combobox.get()
                    # Map the string back to the original integer key (e.g., 1)
                    data[key] = options_map.get(selected_string)

            # Convert dictionary to a DataFrame in the correct feature order for the Pipeline
            return pd.DataFrame([data], columns=feature_names)

        def predict(model_name):
            """Performs prediction using the selected model."""
            df_input = get_input_data()
            if df_input is None:
                return

            try:
                model = models[model_name]

                # The model is a Pipeline, so we pass the raw DataFrame
                prediction = model.predict(df_input)[0]

                # Get probability (for classification tasks)
                if hasattr(model, 'predict_proba'):
                    # For binary classification (0 or 1), get the probability of the positive class (1)
                    probabilities = model.predict_proba(df_input)[0]
                    prob = probabilities[1] * 100
                elif hasattr(model, 'decision_function'):
                    # SVM uses decision_function for confidence if probability=False
                    # Since we set probability=True in training, predict_proba should exist.
                    # This is a fallback/safety measure
                    confidence = model.decision_function(df_input)[0]
                    # Simple transformation for display (not a true probability)
                    prob = 100 * (1 / (1 + np.exp(-confidence)))
                else:
                    prob = 0.0  # No confidence available

                # Display Result
                if prediction == 1:
                    result_text = "Heart Disease Detected (Target: 1)"
                    color = "#b71c1c"  # Dark Red
                else:
                    result_text = "No Heart Disease Detected (Target: 0)"
                    color = "#1b5e20"  # Dark Green

                result_label.config(text=f"{model_name} Prediction:\n{result_text}",
                                    fg=color, font=("Inter", 16, "bold"))
                prob_label.config(text=f"Confidence: {prob:.2f}%", fg="#0d47a1", font=("Inter", 14, "bold"))

            except Exception as e:
                # Catch errors related to prediction (e.g., input type mismatch)
                messagebox.showerror("Prediction Error", f"An error occurred during prediction: {str(e)}")

        # ===============================
        # Buttons (Right Side - Top)
        # ===============================
        btn_title = tk.Label(btn_frame, text="🧠 Choose Algorithm",
                             font=("Inter", 14, "bold"), bg="#ffffff", fg="#1a237e")
        btn_title.pack(pady=10, padx=10)

        # Wrap buttons in a frame for a better layout
        button_grid_frame = tk.Frame(btn_frame, bg="#ffffff")
        button_grid_frame.pack(pady=5, padx=10)

        # Display buttons in two columns
        model_names = list(models.keys())
        for i, name in enumerate(model_names):
            row = i // 2
            col = i % 2
            btn = tk.Button(button_grid_frame, text=name, width=18, height=2,
                            bg="#1e88e5", fg="white", font=("Inter", 10, "bold"),
                            command=lambda n=name: predict(n),
                            relief=tk.RAISED, bd=2)
            btn.grid(row=row, column=col, padx=5, pady=5)

        # ===============================
        # Result Panel (Right Side - Bottom)
        # ===============================
        result_title = tk.Label(result_frame, text="📊 Prediction Result",
                                font=("Inter", 16, "bold"), bg="#ffffff", fg="#1b5e20")
        result_title.pack(pady=20)

        result_label = tk.Label(result_frame, text="Select an algorithm and press the button.",
                                font=("Inter", 14), bg="#ffffff", fg="#333333", height=2)
        result_label.pack(pady=10)

        prob_label = tk.Label(result_frame, text="Confidence: N/A",
                              font=("Inter", 14, "bold"), bg="#ffffff", fg="#0d47a1")
        prob_label.pack(pady=5)

