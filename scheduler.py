# scheduler.py
import pandas as pd
import joblib
import time
import matplotlib.pyplot as plt

# Load trained ML model
model = joblib.load("priority_predictor.pkl")

# Step 1: Input process details
processes = pd.DataFrame({
    "pid": [1, 2, 3, 4, 5],
    "burst_time": [10, 25, 15, 30, 12],
    "arrival_time": [0, 3, 5, 6, 2],
    "io_time": [3, 8, 1, 5, 2],
    "waiting_time": [5, 10, 7, 12, 3],
    "deadline": [50, 90, 40, 100, 60]
})

# Step 2: Predict priorities using ML model
X = processes[["burst_time", "arrival_time", "io_time", "waiting_time", "deadline"]]
processes["predicted_priority"] = model.predict(X).round(2)

# Step 3: Sort by predicted priority (higher = more important)
processes = processes.sort_values(by="predicted_priority", ascending=False).reset_index(drop=True)

print("\n=== SMART PROCESS PRIORITIZER OUTPUT ===\n")
print(processes)

# Step 4: Simulate CPU Scheduling (Priority-based)
print("\n=== SIMULATION START ===\n")
current_time = 0
gantt_chart = []
waiting_times = []
turnaround_times = []

for _, row in processes.iterrows():
    pid = row["pid"]
    burst = row["burst_time"]

    print(f"Time {current_time}: Process {pid} started (Priority={row['predicted_priority']})")
    gantt_chart.append((pid, current_time, current_time + burst))
    current_time += burst
    turnaround_times.append(current_time - row["arrival_time"])
    waiting_times.append(current_time - row["arrival_time"] - row["burst_time"])
    time.sleep(0.2)

print("\n=== SIMULATION COMPLETE ===\n")

# Step 5: Performance Analysis
avg_waiting = sum(waiting_times) / len(waiting_times)
avg_turnaround = sum(turnaround_times) / len(turnaround_times)

print(f"Average Waiting Time: {avg_waiting:.2f}")
print(f"Average Turnaround Time: {avg_turnaround:.2f}")

# Step 6: Gantt Chart Visualization
plt.figure(figsize=(8, 3))
for pid, start, end in gantt_chart:
    plt.barh("CPU", end - start, left=start, label=f"P{pid}")
plt.xlabel("Time")
plt.ylabel("CPU Timeline")
plt.title("Gantt Chart - Smart Scheduler")
plt.legend()
plt.show()
