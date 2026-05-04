# gui.py - Tkinter GUI for CPU Scheduling Simulator

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from process import Process
from schedulers import fcfs, sjf, srtf, round_robin, priority_scheduling


class SchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1100x750")
        self.root.configure(bg="#f0f0f0")
        self.root.minsize(900, 650)

        # process storage
        self.process_rows = []
        self.comparison_results = {}  # accumulates results across individual runs

        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), background="#f0f0f0")
        style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"), background="#f0f0f0")
        style.configure("TButton", font=("Segoe UI", 10), padding=5)
        style.configure("Run.TButton", font=("Segoe UI", 11, "bold"), padding=8)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)

    def build_ui(self):
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", pady=10)
        title_frame.pack(fill="x")
        tk.Label(title_frame, text="CPU Scheduling Simulator", font=("Segoe UI", 18, "bold"),
                 fg="white", bg="#2c3e50").pack()
        tk.Label(title_frame, text="OS Project", font=("Segoe UI", 10),
                 fg="#bdc3c7", bg="#2c3e50").pack()

        # Main content - two panes
        main_pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5, bg="#f0f0f0")
        main_pane.pack(fill="both", expand=True, padx=10, pady=10)

        # LEFT SIDE - Input
        left_frame = tk.Frame(main_pane, bg="#f0f0f0")
        main_pane.add(left_frame, width=420)

        # Process input section
        ttk.Label(left_frame, text="Process Input", style="Header.TLabel").pack(anchor="w", pady=(0, 5))

        input_container = tk.Frame(left_frame, bg="white", relief="groove", bd=1)
        input_container.pack(fill="x")

        # Column headers
        header_frame = tk.Frame(input_container, bg="#ecf0f1")
        header_frame.pack(fill="x")
        headers = ["PID", "Arrival", "Burst", "Priority"]
        widths = [8, 8, 8, 8]
        for i, (h, w) in enumerate(zip(headers, widths)):
            tk.Label(header_frame, text=h, font=("Segoe UI", 9, "bold"), bg="#ecf0f1",
                     width=w).grid(row=0, column=i, padx=2, pady=4)

        # Scrollable process rows
        self.rows_frame = tk.Frame(input_container, bg="white")
        self.rows_frame.pack(fill="x", padx=2)

        # Add/Remove buttons
        btn_frame = tk.Frame(left_frame, bg="#f0f0f0")
        btn_frame.pack(fill="x", pady=5)
        ttk.Button(btn_frame, text="+ Add Process", command=self.add_row).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="- Remove Last", command=self.remove_row).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="Clear All", command=self.clear_rows).pack(side="left", padx=2)

        # Add 3 default rows
        for i in range(3):
            self.add_row()

        # Algorithm selection
        ttk.Label(left_frame, text="Algorithm", style="Header.TLabel").pack(anchor="w", pady=(15, 5))

        algo_frame = tk.Frame(left_frame, bg="white", relief="groove", bd=1, padx=10, pady=10)
        algo_frame.pack(fill="x")

        self.algo_var = tk.StringVar(value="FCFS")
        algorithms = [
            ("First Come First Serve (FCFS)", "FCFS"),
            ("Shortest Job First (SJF)", "SJF"),
            ("Shortest Remaining Time First (SRTF)", "SRTF"),
            ("Round Robin (RR)", "RR"),
            ("Priority Scheduling", "Priority"),
        ]
        for text, val in algorithms:
            ttk.Radiobutton(algo_frame, text=text, variable=self.algo_var,
                            value=val, command=self.toggle_quantum).pack(anchor="w", pady=1)

        # Quantum input
        self.quantum_frame = tk.Frame(algo_frame, bg="white")
        self.quantum_frame.pack(fill="x", pady=(5, 0))
        tk.Label(self.quantum_frame, text="Time Quantum:", bg="white",
                 font=("Segoe UI", 10)).pack(side="left")
        self.quantum_entry = ttk.Entry(self.quantum_frame, width=6)
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(side="left", padx=5)
        self.quantum_frame.pack_forget()  # hidden by default

        # Run buttons
        run_frame = tk.Frame(left_frame, bg="#f0f0f0")
        run_frame.pack(fill="x", pady=15)
        ttk.Button(run_frame, text="Run Selected Algorithm", style="Run.TButton",
                   command=self.run_selected).pack(fill="x", pady=2)
        ttk.Button(run_frame, text="Run All & Compare", style="Run.TButton",
                   command=self.run_all).pack(fill="x", pady=2)

        # RIGHT SIDE - Output
        right_frame = tk.Frame(main_pane, bg="#f0f0f0")
        main_pane.add(right_frame)

        ttk.Label(right_frame, text="Results", style="Header.TLabel").pack(anchor="w", pady=(0, 5))

        # Notebook for tabs
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill="both", expand=True)

        # Tab 1: Process Table
        self.table_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.table_tab, text="Process Table")

        self.result_tree = ttk.Treeview(self.table_tab,
                                        columns=("PID", "AT", "BT", "ST", "CT", "TAT", "WT", "RT"),
                                        show="headings", height=12)
        for col in ("PID", "AT", "BT", "ST", "CT", "TAT", "WT", "RT"):
            self.result_tree.heading(col, text=col)
            # PID column wider to show full algorithm names in header rows
            w = 260 if col == "PID" else 65
            self.result_tree.column(col, width=w, anchor="center")
        self.result_tree.pack(fill="both", expand=True, padx=5, pady=5)

        # Averages label
        self.avg_label = tk.Label(self.table_tab, text="", font=("Segoe UI", 10),
                                  bg="white", anchor="w", justify="left")
        self.avg_label.pack(fill="x", padx=10, pady=5)

        # Tab 2: Gantt Chart (with scrollbar for multiple charts)
        self.gantt_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.gantt_tab, text="Gantt Chart")

        self.gantt_canvas = tk.Canvas(self.gantt_tab, bg="white")
        self.gantt_scrollbar = ttk.Scrollbar(self.gantt_tab, orient="vertical", command=self.gantt_canvas.yview)
        self.gantt_canvas.configure(yscrollcommand=self.gantt_scrollbar.set)
        self.gantt_scrollbar.pack(side="right", fill="y")
        self.gantt_canvas.pack(fill="both", expand=True, padx=5, pady=5)

        # enable mouse wheel scrolling on the gantt canvas
        self.gantt_canvas.bind("<MouseWheel>", lambda e: self.gantt_canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        # store last gantt data so we can redraw on resize
        self._last_gantt_data = None  # single: (gantt, name) or multi: list of (gantt, name)
        self._gantt_multi = False
        self.gantt_canvas.bind("<Configure>", self._on_gantt_resize)

        # Tab 3: Comparison
        self.compare_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.compare_tab, text="Comparison")

        self.compare_tree = ttk.Treeview(self.compare_tab,
                                         columns=("Algorithm", "Avg WT", "Avg TAT", "Avg RT"),
                                         show="headings", height=8)
        for col in ("Algorithm", "Avg WT", "Avg TAT", "Avg RT"):
            w = 200 if col == "Algorithm" else 100
            self.compare_tree.heading(col, text=col)
            self.compare_tree.column(col, width=w, anchor="center")
        self.compare_tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.best_label = tk.Label(self.compare_tab, text="", font=("Segoe UI", 10),
                                   bg="white", anchor="w", justify="left", fg="#27ae60")
        self.best_label.pack(fill="x", padx=10, pady=5)

    # --- Row management ---

    def add_row(self):
        row_frame = tk.Frame(self.rows_frame, bg="white")
        row_frame.pack(fill="x", pady=1)

        pid_entry = ttk.Entry(row_frame, width=8)
        pid_entry.insert(0, f"P{len(self.process_rows) + 1}")
        pid_entry.grid(row=0, column=0, padx=2)

        at_entry = ttk.Entry(row_frame, width=8)
        at_entry.insert(0, "0")
        at_entry.grid(row=0, column=1, padx=2)

        bt_entry = ttk.Entry(row_frame, width=8)
        bt_entry.insert(0, "1")
        bt_entry.grid(row=0, column=2, padx=2)

        pri_entry = ttk.Entry(row_frame, width=8)
        pri_entry.insert(0, "0")
        pri_entry.grid(row=0, column=3, padx=2)

        self.process_rows.append((row_frame, pid_entry, at_entry, bt_entry, pri_entry))

    def remove_row(self):
        if self.process_rows:
            row_frame, *_ = self.process_rows.pop()
            row_frame.destroy()

    def clear_rows(self):
        while self.process_rows:
            self.remove_row()

    def toggle_quantum(self):
        if self.algo_var.get() == "RR":
            self.quantum_frame.pack(fill="x", pady=(5, 0))
        else:
            self.quantum_frame.pack_forget()

    # --- Parsing and validation ---

    def parse_processes(self):
        """Parse input rows into Process objects."""
        processes = []
        pids_seen = set()

        if not self.process_rows:
            messagebox.showerror("Error", "Add at least one process.")
            return None

        for i, (_, pid_e, at_e, bt_e, pri_e) in enumerate(self.process_rows):
            pid = pid_e.get().strip()
            if not pid:
                messagebox.showerror("Error", f"Row {i+1}: PID is empty.")
                return None
            if pid in pids_seen:
                messagebox.showerror("Error", f"Row {i+1}: Duplicate PID '{pid}'.")
                return None
            pids_seen.add(pid)

            try:
                at = int(at_e.get())
                if at < 0:
                    raise ValueError("negative")
            except ValueError:
                messagebox.showerror("Error", f"Row {i+1}: Arrival Time must be a non-negative integer.")
                return None

            try:
                bt = int(bt_e.get())
                if bt < 1:
                    raise ValueError("zero or negative")
            except ValueError:
                messagebox.showerror("Error", f"Row {i+1}: Burst Time must be a positive integer.")
                return None

            try:
                pri = int(pri_e.get())
                if pri < 0:
                    raise ValueError("negative")
            except ValueError:
                messagebox.showerror("Error", f"Row {i+1}: Priority must be a non-negative integer.")
                return None

            processes.append(Process(pid, at, bt, pri))

        return processes

    # --- Running algorithms ---

    def run_algorithm(self, processes, algo_key, quantum=2):
        """Run a single algorithm and return (procs, gantt, name)."""
        algo_funcs = {
            "FCFS": ("First Come First Serve (FCFS)", lambda p: fcfs(p)),
            "SJF": ("Shortest Job First (SJF)", lambda p: sjf(p)),
            "SRTF": ("Shortest Remaining Time First (SRTF)", lambda p: srtf(p)),
            "RR": (f"Round Robin (Q={quantum})", lambda p: round_robin(p, quantum)),
            "Priority": ("Priority Scheduling (Non-Preemptive)", lambda p: priority_scheduling(p)),
        }
        name, func = algo_funcs[algo_key]
        result_procs, gantt = func(processes)
        return result_procs, gantt, name

    def get_quantum(self):
        try:
            q = int(self.quantum_entry.get())
            if q < 1:
                raise ValueError
            return q
        except ValueError:
            messagebox.showerror("Error", "Time Quantum must be a positive integer.")
            return None

    def run_selected(self):
        processes = self.parse_processes()
        if not processes:
            return

        algo = self.algo_var.get()
        quantum = 2
        if algo == "RR":
            quantum = self.get_quantum()
            if quantum is None:
                return

        # reset comparison so we don't mix results from different inputs
        self.comparison_results = {}

        procs, gantt, name = self.run_algorithm(processes, algo, quantum)
        self.display_table(procs, name)
        self.draw_gantt(gantt, name)

        # add this algorithm's metrics to the comparison tab
        n = len(procs)
        avg_wt = sum(p.waiting_time for p in procs) / n
        avg_tat = sum(p.turnaround_time for p in procs) / n
        avg_rt = sum(p.response_time for p in procs) / n
        self.comparison_results[name] = (avg_wt, avg_tat, avg_rt)
        self.display_comparison(self.comparison_results)

        self.notebook.select(0)

    def run_all(self):
        processes = self.parse_processes()
        if not processes:
            return

        # always ask for quantum via popup so it works no matter which algo is selected
        quantum = simpledialog.askinteger("Round Robin", "Enter Time Quantum for Round Robin:",
                                          initialvalue=2, minvalue=1, parent=self.root)
        if quantum is None:
            return

        # reset comparison for a fresh full run
        self.comparison_results = {}
        all_results = []  # list of (procs, gantt, name)

        for key in ["FCFS", "SJF", "SRTF", "RR", "Priority"]:
            procs, gantt, name = self.run_algorithm(processes, key, quantum)
            n = len(procs)
            avg_wt = sum(p.waiting_time for p in procs) / n
            avg_tat = sum(p.turnaround_time for p in procs) / n
            avg_rt = sum(p.response_time for p in procs) / n
            self.comparison_results[name] = (avg_wt, avg_tat, avg_rt)
            all_results.append((procs, gantt, name))

        self.display_all_tables(all_results)
        self.draw_all_gantt(all_results)
        self.display_comparison(self.comparison_results)
        self.notebook.select(2)  # show comparison tab

    # --- Display functions ---

    def display_table(self, procs, name):
        """Show process table in the treeview."""
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)

        sorted_procs = sorted(procs, key=lambda p: p.pid)
        for p in sorted_procs:
            self.result_tree.insert("", "end", values=(
                p.pid, p.arrival_time, p.burst_time, p.start_time,
                p.completion_time, p.turnaround_time, p.waiting_time, p.response_time
            ))

        n = len(sorted_procs)
        avg_tat = sum(p.turnaround_time for p in sorted_procs) / n
        avg_wt = sum(p.waiting_time for p in sorted_procs) / n
        avg_rt = sum(p.response_time for p in sorted_procs) / n

        self.avg_label.config(
            text=f"{name}\n"
                 f"Avg Turnaround Time: {avg_tat:.2f}  |  "
                 f"Avg Waiting Time: {avg_wt:.2f}  |  "
                 f"Avg Response Time: {avg_rt:.2f}"
        )

    def display_all_tables(self, all_results):
        """Show process tables for ALL algorithms in the treeview."""
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)

        avg_lines = []

        for procs, gantt, name in all_results:
            # insert algorithm header as a separator row
            self.result_tree.insert("", "end", values=(
                f"--- {name}", "", "", "", "", "", "", ""
            ), tags=("header",))

            sorted_procs = sorted(procs, key=lambda p: p.pid)
            for p in sorted_procs:
                self.result_tree.insert("", "end", values=(
                    p.pid, p.arrival_time, p.burst_time, p.start_time,
                    p.completion_time, p.turnaround_time, p.waiting_time, p.response_time
                ))

            n = len(sorted_procs)
            avg_tat = sum(p.turnaround_time for p in sorted_procs) / n
            avg_wt = sum(p.waiting_time for p in sorted_procs) / n
            avg_rt = sum(p.response_time for p in sorted_procs) / n
            avg_lines.append(f"{name}:  Avg TAT={avg_tat:.2f}  |  Avg WT={avg_wt:.2f}  |  Avg RT={avg_rt:.2f}")

        # style the header rows
        self.result_tree.tag_configure("header", background="#2c3e50", foreground="white",
                                       font=("Segoe UI", 10, "bold"))

        self.avg_label.config(text="\n".join(avg_lines))

    def draw_gantt(self, gantt, name):
        """Draw a single Gantt chart on the canvas."""
        self._last_gantt_data = (gantt, name)
        self._gantt_multi = False
        self._render_gantt_charts([(gantt, name)])

    def draw_all_gantt(self, all_results):
        """Draw Gantt charts for all algorithms stacked vertically."""
        gantt_list = [(gantt, name) for _, gantt, name in all_results]
        self._last_gantt_data = gantt_list
        self._gantt_multi = True
        self._render_gantt_charts(gantt_list)

    def _render_gantt_charts(self, gantt_list):
        """Render one or more Gantt charts on the scrollable canvas."""
        self.gantt_canvas.delete("all")

        if not gantt_list:
            return

        canvas_w = max(self.gantt_canvas.winfo_width(), 600) - 80
        colors = ["#3498db", "#2ecc71", "#e74c3c", "#f39c12", "#9b59b6",
                  "#1abc9c", "#e67e22", "#34495e", "#d35400", "#c0392b"]
        chart_height = 100  # height per chart block
        y_offset = 0

        for gantt, name in gantt_list:
            if not gantt:
                self.gantt_canvas.create_text(200, y_offset + 50, text=f"{name}: No data",
                                              font=("Segoe UI", 12))
                y_offset += chart_height
                continue

            # title
            self.gantt_canvas.create_text(10, y_offset + 15,
                                          text=f"{name} - Gantt Chart",
                                          font=("Segoe UI", 11, "bold"), anchor="w")

            total_time = gantt[-1][2]
            start_x = 40
            y_top = y_offset + 35
            bar_h = 35
            scale = canvas_w / max(total_time, 1)

            pid_colors = {}
            color_idx = 0

            for pid, start, end in gantt:
                x1 = start_x + start * scale
                x2 = start_x + end * scale

                if pid == "IDLE":
                    fill = "#bdc3c7"
                else:
                    if pid not in pid_colors:
                        pid_colors[pid] = colors[color_idx % len(colors)]
                        color_idx += 1
                    fill = pid_colors[pid]

                self.gantt_canvas.create_rectangle(x1, y_top, x2, y_top + bar_h,
                                                   fill=fill, outline="white", width=2)
                mid_x = (x1 + x2) / 2
                label = str(pid) if pid != "IDLE" else "IDLE"
                self.gantt_canvas.create_text(mid_x, y_top + bar_h / 2, text=label,
                                              font=("Segoe UI", 9, "bold"), fill="white")
                self.gantt_canvas.create_text(x1, y_top + bar_h + 12, text=str(start),
                                              font=("Segoe UI", 8), anchor="n")

            # final end time
            last_x = start_x + gantt[-1][2] * scale
            self.gantt_canvas.create_text(last_x, y_top + bar_h + 12,
                                          text=str(gantt[-1][2]),
                                          font=("Segoe UI", 8), anchor="n")

            y_offset += chart_height

        # update scroll region to fit all charts
        self.gantt_canvas.configure(scrollregion=(0, 0, canvas_w + 80, y_offset + 10))

    def _on_gantt_resize(self, event):
        """Redraw the Gantt chart(s) when the canvas is resized."""
        if self._last_gantt_data is None:
            return
        if self._gantt_multi:
            self._render_gantt_charts(self._last_gantt_data)
        else:
            gantt, name = self._last_gantt_data
            self._render_gantt_charts([(gantt, name)])

    def display_comparison(self, comparison):
        """Show comparison table."""
        for item in self.compare_tree.get_children():
            self.compare_tree.delete(item)

        for name, (avg_wt, avg_tat, avg_rt) in comparison.items():
            self.compare_tree.insert("", "end", values=(
                name, f"{avg_wt:.2f}", f"{avg_tat:.2f}", f"{avg_rt:.2f}"
            ))

        # find best
        best_wt_name = min(comparison, key=lambda k: comparison[k][0])
        best_tat_name = min(comparison, key=lambda k: comparison[k][1])
        best_rt_name = min(comparison, key=lambda k: comparison[k][2])

        self.best_label.config(
            text=f"Best Avg WT: {best_wt_name} ({comparison[best_wt_name][0]:.2f})\n"
                 f"Best Avg TAT: {best_tat_name} ({comparison[best_tat_name][1]:.2f})\n"
                 f"Best Avg RT: {best_rt_name} ({comparison[best_rt_name][2]:.2f})"
        )


def main():
    root = tk.Tk()
    app = SchedulerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
