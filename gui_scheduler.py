import tkinter as tk
from tkinter import messagebox
import pandas as pd
import joblib
import matplotlib.pyplot as plt

# Load trained AI model
model = joblib.load("priority_predictor.pkl")

processes = []

def add_process():
    try:
        arrival = float(entry_arrival.get())
        burst = float(entry_burst.get())
        processes.append({'Arrival Time': arrival, 'Burst Time': burst})
        listbox.insert(tk.END, f"Process {len(processes)} → Arrival: {arrival}, Burst: {burst}")
        entry_arrival.delete(0, tk.END)
        entry_burst.delete(0, tk.END)
    except ValueError:
        messagebox.showerror("❌ Error", "Please enter valid numbers for Arrival and Burst Time.")

def schedule_processes():
    if not processes:
        messagebox.showwarning("⚠️ Warning", "No processes added yet!")
        return

    df = pd.DataFrame(processes)
   # Prepare input columns to match training feature names
    df_model = pd.DataFrame({
    'arrival_time': df['Arrival Time'],
    'burst_time': df['Burst Time'],
    'deadline': [0] * len(df),        # placeholder since not used in GUI
    'io_time': [0] * len(df),
    'waiting_time': [0] * len(df)
    })

    df['Predicted Priority'] = model.predict(df_model)

    df = df.sort_values(by='Predicted Priority', ascending=False).reset_index(drop=True)

    start, finish = [], []
    current_time = 0
    for _, row in df.iterrows():
        start.append(current_time)
        current_time += row['Burst Time']
        finish.append(current_time)

    df['Start'] = start
    df['Finish'] = finish
    df['Waiting Time'] = df['Start'] - df['Arrival Time']
    df['Turnaround Time'] = df['Finish'] - df['Arrival Time']

    avg_wait = df['Waiting Time'].mean()
    avg_turn = df['Turnaround Time'].mean()

    text_result.delete(1.0, tk.END)
    text_result.insert(tk.END, "🧠 Smart Scheduling Result\n\n")
    for i, row in df.iterrows():
        text_result.insert(
            tk.END,
            f"P{i+1} → Start: {row['Start']}, Finish: {row['Finish']}, "
            f"Priority: {row['Predicted Priority']:.2f}, "
            f"WT: {row['Waiting Time']:.2f}, TAT: {row['Turnaround Time']:.2f}\n"
        )
    text_result.insert(tk.END, f"\n➡️ Avg Waiting Time: {avg_wait:.2f}")
    text_result.insert(tk.END, f"\n➡️ Avg Turnaround Time: {avg_turn:.2f}")

    # Gantt Chart
    plt.figure(figsize=(7, 2.5))
    for i, row in df.iterrows():
        plt.barh(y=0, width=row['Burst Time'], left=row['Start'],
                 edgecolor='black', color="#3b82f6")
        plt.text(row['Start'] + row['Burst Time']/2, 0, f"P{i+1}",
                 ha='center', va='center', color='white', fontsize=9, fontweight='bold')
    plt.title("Gantt Chart - AI Smart Scheduler", fontsize=11)
    plt.xlabel("Time")
    plt.yticks([])
    plt.tight_layout()
    plt.show()


# ---------- GUI DESIGN ----------
root = tk.Tk()
root.title("🤖 AI Smart Process Prioritizer")
root.geometry("750x600")
root.config(bg="#ffffff")

# Title Label
title = tk.Label(
    root,
    text="AI Smart Process Prioritizer",
    font=("Helvetica Neue", 20, "bold"),
    fg="#1e3a8a",
    bg="#ffffff"
)
title.pack(pady=15)

# Input Frame
frame_input = tk.Frame(root, bg="#ffffff")
frame_input.pack(pady=5)

tk.Label(frame_input, text="Arrival Time:", font=("Arial", 12, "bold"), bg="#ffffff", fg="#1e293b").grid(row=0, column=0, padx=10, pady=5)
entry_arrival = tk.Entry(frame_input, font=("Arial", 12), width=10, bg="#f1f5f9", fg="#111827", bd=0, relief="flat")
entry_arrival.grid(row=0, column=1, padx=5)

tk.Label(frame_input, text="Burst Time:", font=("Arial", 12, "bold"), bg="#ffffff", fg="#1e293b").grid(row=1, column=0, padx=10, pady=5)
entry_burst = tk.Entry(frame_input, font=("Arial", 12), width=10, bg="#f1f5f9", fg="#111827", bd=0, relief="flat")
entry_burst.grid(row=1, column=1, padx=5)

# Add Button
btn_add = tk.Button(
    frame_input, text="➕ Add Process", command=add_process,
    bg="#2563eb", fg="white", font=("Arial", 11, "bold"),
    activebackground="#1d4ed8", activeforeground="white",
    relief="flat", width=15, height=1, cursor="hand2"
)
btn_add.grid(row=2, column=0, columnspan=2, pady=10)

# Process Listbox
tk.Label(root, text="📋 Process List", font=("Arial", 13, "bold"), bg="#ffffff", fg="#1e293b").pack(pady=5)
listbox = tk.Listbox(root, width=60, height=7, font=("Consolas", 11), bg="#f8fafc", fg="#111827", bd=0, highlightthickness=1, highlightbackground="#d1d5db")
listbox.pack(pady=5)

# Run Button
btn_run = tk.Button(
    root, text="🚀 Run Smart Scheduler", command=schedule_processes,
    bg="#16a34a", fg="white", font=("Arial", 12, "bold"),
    activebackground="#15803d", activeforeground="white",
    relief="flat", width=25, height=1, cursor="hand2"
)
btn_run.pack(pady=15)

# Results
tk.Label(root, text="📈 Results", font=("Arial", 13, "bold"), bg="#ffffff", fg="#1e293b").pack(pady=5)
text_result = tk.Text(root, width=80, height=10, font=("Consolas", 10), bg="#f8fafc", fg="#111827", bd=0, highlightthickness=1, highlightbackground="#d1d5db", wrap="word")
text_result.pack(pady=5)

root.mainloop()
