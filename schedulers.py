# schedulers.py - All scheduling algorithm implementations
# Each function takes a list of Process objects (and quantum for RR)
# Returns: (list of completed processes, gantt chart timeline)
# Gantt timeline format: list of (pid_or_"IDLE", start_time, end_time)

from copy import deepcopy


def fcfs(processes):
    """First Come First Serve scheduling."""
    procs = deepcopy(processes)
    procs.sort(key=lambda p: (p.arrival_time, p.pid))
    
    gantt = []
    current_time = 0

    for p in procs:
        # if CPU is idle waiting for this process
        if current_time < p.arrival_time:
            gantt.append(("IDLE", current_time, p.arrival_time))
            current_time = p.arrival_time
        
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.calc_times()

        gantt.append((p.pid, p.start_time, p.completion_time))

    return procs, gantt


def sjf(processes):
    """Shortest Job First (Non-Preemptive)."""
    procs = deepcopy(processes)
    n = len(procs)
    completed = []
    gantt = []
    current_time = 0
    done = [False] * n

    while len(completed) < n:
        # find available processes (arrived and not done)
        available = []
        for i in range(n):
            if not done[i] and procs[i].arrival_time <= current_time:
                available.append(i)

        if not available:
            # find next arrival
            next_arrival = min(procs[i].arrival_time for i in range(n) if not done[i])
            gantt.append(("IDLE", current_time, next_arrival))
            current_time = next_arrival
            continue

        # pick the one with shortest burst, break ties by arrival then pid
        idx = min(available, key=lambda i: (procs[i].burst_time, procs[i].arrival_time, procs[i].pid))

        p = procs[idx]
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.calc_times()

        gantt.append((p.pid, p.start_time, p.completion_time))
        done[idx] = True
        completed.append(p)

    return completed, gantt


def srtf(processes):
    """Shortest Remaining Time First (Preemptive SJF)."""
    procs = deepcopy(processes)
    n = len(procs)
    current_time = 0
    completed_count = 0
    gantt = []
    prev_pid = None

    # figure out the time range we need to simulate
    max_possible = max(p.arrival_time for p in procs) + sum(p.burst_time for p in procs)

    while completed_count < n:
        # find processes that have arrived and still have remaining time
        available = [p for p in procs if p.arrival_time <= current_time and p.remaining_time > 0]

        if not available:
            next_arrival = min(p.arrival_time for p in procs if p.remaining_time > 0)
            # record idle period
            if prev_pid is not None or len(gantt) == 0:
                gantt.append(("IDLE", current_time, next_arrival))
            else:
                gantt[-1] = ("IDLE", gantt[-1][1], next_arrival)
            prev_pid = None
            current_time = next_arrival
            continue

        # pick process with shortest remaining time
        chosen = min(available, key=lambda p: (p.remaining_time, p.arrival_time, p.pid))

        # mark response time on first execution
        if chosen.start_time == -1:
            chosen.start_time = current_time
            chosen.response_time = current_time - chosen.arrival_time

        # execute for 1 time unit
        if chosen.pid == prev_pid and gantt:
            # extend the last gantt entry
            gantt[-1] = (chosen.pid, gantt[-1][1], current_time + 1)
        else:
            gantt.append((chosen.pid, current_time, current_time + 1))

        chosen.remaining_time -= 1
        current_time += 1
        prev_pid = chosen.pid

        if chosen.remaining_time == 0:
            chosen.completion_time = current_time
            chosen.calc_times()
            completed_count += 1

    return procs, gantt


def round_robin(processes, quantum):
    """Round Robin scheduling with given time quantum."""
    procs = deepcopy(processes)
    n = len(procs)
    
    # sort by arrival time initially
    order = sorted(range(n), key=lambda i: (procs[i].arrival_time, procs[i].pid))
    
    queue = []  # indices into procs
    gantt = []
    current_time = 0
    completed_count = 0
    visited = [False] * n
    order_ptr = 0  # pointer into the sorted order

    # add all processes arriving at time 0
    while order_ptr < n and procs[order[order_ptr]].arrival_time <= current_time:
        idx = order[order_ptr]
        if not visited[idx]:
            queue.append(idx)
            visited[idx] = True
        order_ptr += 1

    while completed_count < n:
        if not queue:
            # find the next arriving process
            next_time = min(procs[order[i]].arrival_time for i in range(order_ptr, n))
            gantt.append(("IDLE", current_time, next_time))
            current_time = next_time
            # add newly arrived
            while order_ptr < n and procs[order[order_ptr]].arrival_time <= current_time:
                idx = order[order_ptr]
                if not visited[idx]:
                    queue.append(idx)
                    visited[idx] = True
                order_ptr += 1
            continue

        idx = queue.pop(0)
        p = procs[idx]

        # record first response
        if p.start_time == -1:
            p.start_time = current_time
            p.response_time = current_time - p.arrival_time

        # execute for min(quantum, remaining_time)
        exec_time = min(quantum, p.remaining_time)
        gantt.append((p.pid, current_time, current_time + exec_time))
        current_time += exec_time
        p.remaining_time -= exec_time

        # add any new arrivals that happened during this burst
        while order_ptr < n and procs[order[order_ptr]].arrival_time <= current_time:
            new_idx = order[order_ptr]
            if not visited[new_idx]:
                queue.append(new_idx)
                visited[new_idx] = True
            order_ptr += 1

        if p.remaining_time == 0:
            p.completion_time = current_time
            p.calc_times()
            completed_count += 1
        else:
            # put back at end of queue
            queue.append(idx)

    return procs, gantt


def priority_scheduling(processes):
    """Priority Scheduling (Non-Preemptive). Lower number = higher priority."""
    procs = deepcopy(processes)
    n = len(procs)
    completed = []
    gantt = []
    current_time = 0
    done = [False] * n

    while len(completed) < n:
        available = []
        for i in range(n):
            if not done[i] and procs[i].arrival_time <= current_time:
                available.append(i)

        if not available:
            next_arrival = min(procs[i].arrival_time for i in range(n) if not done[i])
            gantt.append(("IDLE", current_time, next_arrival))
            current_time = next_arrival
            continue

        # pick highest priority (lowest number), break ties by arrival then pid
        idx = min(available, key=lambda i: (procs[i].priority, procs[i].arrival_time, procs[i].pid))

        p = procs[idx]
        p.start_time = current_time
        p.response_time = p.start_time - p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.calc_times()

        gantt.append((p.pid, p.start_time, p.completion_time))
        done[idx] = True
        completed.append(p)

    return completed, gantt
