# display.py - Output formatting for tables, Gantt charts, and comparisons


def print_process_table(procs, algo_name):
    """Print the complete process table for a given algorithm."""
    # sort by PID for clean output
    sorted_procs = sorted(procs, key=lambda p: p.pid)

    print(f"\n{'=' * 70}")
    print(f"  {algo_name} - Process Table")
    print(f"{'=' * 70}")
    
    header = f"{'PID':>5} {'AT':>6} {'BT':>6} {'ST':>6} {'CT':>6} {'TAT':>6} {'WT':>6} {'RT':>6}"
    print(header)
    print("-" * len(header))

    for p in sorted_procs:
        print(f"{p.pid:>5} {p.arrival_time:>6} {p.burst_time:>6} {p.start_time:>6} "
              f"{p.completion_time:>6} {p.turnaround_time:>6} {p.waiting_time:>6} {p.response_time:>6}")

    # averages
    n = len(sorted_procs)
    avg_tat = sum(p.turnaround_time for p in sorted_procs) / n
    avg_wt = sum(p.waiting_time for p in sorted_procs) / n
    avg_rt = sum(p.response_time for p in sorted_procs) / n

    print("-" * len(header))
    print(f"{'AVG':>5} {'':>6} {'':>6} {'':>6} {'':>6} {avg_tat:>6.2f} {avg_wt:>6.2f} {avg_rt:>6.2f}")
    print()

    return avg_wt, avg_tat, avg_rt


def print_gantt_chart(gantt, algo_name):
    """Print an ASCII Gantt chart."""
    print(f"  {algo_name} - Gantt Chart")
    print()

    if not gantt:
        print("  (empty)\n")
        return

    # top border
    top_line = "  "
    mid_line = "  "
    bot_line = "  "

    for entry in gantt:
        pid, start, end = entry
        label = str(pid) if pid != "IDLE" else "IDLE"
        width = max(len(label) + 2, 6)  # minimum width of 6

        top_line += "+" + "-" * width
        mid_line += "|" + label.center(width)
        bot_line += str(start).ljust(width + 1)

    # close the chart
    top_line += "+"
    mid_line += "|"
    # add final time
    last_end = gantt[-1][2]
    bot_line += str(last_end)

    print(top_line)
    print(mid_line)
    print(top_line)
    print(bot_line)
    print()


def print_comparison(results):
    """Print a comparison table across all algorithms."""
    print("\n" + "=" * 75)
    print("  ALGORITHM COMPARISON")
    print("=" * 75)

    header = f"{'Algorithm':<40} {'Avg WT':>10} {'Avg TAT':>10} {'Avg RT':>10}"
    print(header)
    print("-" * len(header))

    for algo_name, (avg_wt, avg_tat, avg_rt) in results.items():
        print(f"{algo_name:<40} {avg_wt:>10.2f} {avg_tat:>10.2f} {avg_rt:>10.2f}")

    print("-" * len(header))

    # highlight the best ones
    best_wt = min(results.values(), key=lambda x: x[0])
    best_tat = min(results.values(), key=lambda x: x[1])
    best_rt = min(results.values(), key=lambda x: x[2])

    best_wt_name = [k for k, v in results.items() if v[0] == best_wt[0]][0]
    best_tat_name = [k for k, v in results.items() if v[1] == best_tat[1]][0]
    best_rt_name = [k for k, v in results.items() if v[2] == best_rt[2]][0]

    print(f"\n  >> Best Avg Waiting Time:    {best_wt_name} ({best_wt[0]:.2f})")
    print(f"  >> Best Avg Turnaround Time: {best_tat_name} ({best_tat[1]:.2f})")
    print(f"  >> Best Avg Response Time:   {best_rt_name} ({best_rt[2]:.2f})")
    print()
