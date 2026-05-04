# main.py - CPU Scheduling Simulator
# Interactive menu-based simulator for OS scheduling algorithms

from process import Process
from schedulers import fcfs, sjf, srtf, round_robin, priority_scheduling
from display import print_process_table, print_gantt_chart, print_comparison


def get_int(prompt, min_val=None, max_val=None):
    """Get a valid integer from user with optional bounds."""
    while True:
        try:
            val = int(input(prompt))
            if min_val is not None and val < min_val:
                print(f"  Value must be at least {min_val}. Try again.")
                continue
            if max_val is not None and val > max_val:
                print(f"  Value must be at most {max_val}. Try again.")
                continue
            return val
        except ValueError:
            print("  Invalid input. Please enter a whole number.")


def input_processes():
    """Get process details from the user."""
    print("\n--- Enter Process Details ---")
    n = get_int("How many processes? ", min_val=1, max_val=20)

    processes = []
    pids_used = set()

    for i in range(n):
        print(f"\nProcess {i + 1}:")
        
        # PID input
        while True:
            pid_input = input("  Process ID (e.g. P1): ").strip()
            if not pid_input:
                print("  PID cannot be empty.")
                continue
            if pid_input in pids_used:
                print(f"  PID '{pid_input}' already used. Pick another.")
                continue
            break
        pids_used.add(pid_input)

        at = get_int("  Arrival Time: ", min_val=0)
        bt = get_int("  Burst Time: ", min_val=1)
        pri = get_int("  Priority (lower = higher priority): ", min_val=0)

        processes.append(Process(pid_input, at, bt, pri))

    return processes


def run_single_algorithm(processes, choice, quantum=None):
    """Run a single scheduling algorithm and display output."""
    algo_map = {
        1: ("First Come First Serve (FCFS)", lambda p: fcfs(p)),
        2: ("Shortest Job First (SJF)", lambda p: sjf(p)),
        3: ("Shortest Remaining Time First (SRTF)", lambda p: srtf(p)),
        4: ("Round Robin (RR)", lambda p: round_robin(p, quantum)),
        5: ("Priority Scheduling (Non-Preemptive)", lambda p: priority_scheduling(p)),
    }

    name, func = algo_map[choice]
    result_procs, gantt = func(processes)

    print_gantt_chart(gantt, name)
    avg_wt, avg_tat, avg_rt = print_process_table(result_procs, name)

    return name, (avg_wt, avg_tat, avg_rt)


def main_menu():
    """Display the main menu and get user choice."""
    print("\n" + "=" * 50)
    print("      CPU SCHEDULING SIMULATOR")
    print("=" * 50)
    print("  1. First Come First Serve (FCFS)")
    print("  2. Shortest Job First (SJF)")
    print("  3. Shortest Remaining Time First (SRTF)")
    print("  4. Round Robin (RR)")
    print("  5. Priority Scheduling")
    print("  6. Run All & Compare")
    print("  7. Enter New Processes")
    print("  0. Exit")
    print("-" * 50)

    return get_int("Select an option: ", min_val=0, max_val=7)


def main():
    print("\n" + "*" * 50)
    print("   CPU SCHEDULING SIMULATOR")
    print("   OS Project")
    print("*" * 50)

    processes = input_processes()

    # show what we got
    print("\n--- Loaded Processes ---")
    print(f"{'PID':>5} {'AT':>6} {'BT':>6} {'Priority':>10}")
    print("-" * 30)
    for p in processes:
        print(f"{p.pid:>5} {p.arrival_time:>6} {p.burst_time:>6} {p.priority:>10}")
    print()

    while True:
        choice = main_menu()

        if choice == 0:
            print("\nExiting. Goodbye!\n")
            break

        elif choice == 7:
            processes = input_processes()
            print("\n--- Loaded Processes ---")
            print(f"{'PID':>5} {'AT':>6} {'BT':>6} {'Priority':>10}")
            print("-" * 30)
            for p in processes:
                print(f"{p.pid:>5} {p.arrival_time:>6} {p.burst_time:>6} {p.priority:>10}")
            print()
            continue

        elif choice == 6:
            # run all algorithms and compare
            quantum = get_int("\nEnter Time Quantum for Round Robin: ", min_val=1)
            comparison = {}

            for algo_num in range(1, 6):
                if algo_num == 4:
                    name, metrics = run_single_algorithm(processes, algo_num, quantum)
                else:
                    name, metrics = run_single_algorithm(processes, algo_num)
                comparison[name] = metrics

            print_comparison(comparison)

        elif choice == 4:
            quantum = get_int("\nEnter Time Quantum for Round Robin: ", min_val=1)
            run_single_algorithm(processes, choice, quantum)

        else:
            run_single_algorithm(processes, choice)


if __name__ == "__main__":
    main()
