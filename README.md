# CPU Scheduling Simulator

A Python-based CPU Scheduling Simulator that demonstrates how different scheduling algorithms manage process execution in an operating system.

## How to Run

Make sure you have Python 3 installed, then:

**GUI version (recommended):**
```
python gui.py
```

**Terminal version:**
```
python main.py
```

No external libraries needed - runs on pure Python.

## Features

- **5 Scheduling Algorithms**: FCFS, SJF, SRTF, Round Robin, Priority
- **User Input**: Enter your own processes with PID, arrival time, burst time, and priority
- **Process Table**: Displays Start Time, Completion Time, Turnaround Time, Waiting Time, and Response Time for every process
- **Gantt Chart**: Visual execution timeline with color-coded processes (GUI) or ASCII format (terminal)
- **Algorithm Comparison**: Side-by-side averages across algorithms - builds up as you run individual algorithms or all at once
- **Input Validation**: Checks for valid numbers, unique PIDs, and proper ranges

## GUI Overview

The GUI is split into two panels:

- **Left panel**: Add/remove processes, select an algorithm, and run
- **Right panel**: Three tabs showing Process Table, Gantt Chart, and Comparison

You can either:
- Run algorithms one at a time with **"Run Selected Algorithm"** (results accumulate in the Comparison tab)
- Run all five at once with **"Run All & Compare"**

## Algorithms

| Algorithm | Type | Description |
|-----------|------|-------------|
| FCFS | Non-Preemptive | Processes run in order of arrival |
| SJF | Non-Preemptive | Shortest burst time goes first |
| SRTF | Preemptive | Running process can be interrupted if a shorter one arrives |
| Round Robin | Preemptive | Each process gets a fixed time quantum, then rotates |
| Priority | Non-Preemptive | Lowest priority number runs first |

## Project Structure

```
OS_PROJ/
├── gui.py           # Tkinter GUI (recommended)
├── main.py          # Terminal-based menu system
├── process.py       # Process class definition
├── schedulers.py    # Scheduling algorithm implementations
├── display.py       # Terminal output formatting (tables, charts)
└── README.md        # This file
```

## Sample Usage

1. Run `python gui.py`
2. Add processes using the input table (PID, Arrival Time, Burst Time, Priority)
3. Select a scheduling algorithm
4. Click **Run Selected Algorithm** to see results, or **Run All & Compare** for a full comparison
5. Check the Process Table, Gantt Chart, and Comparison tabs for results
