# process.py - Process class for the CPU Scheduling Simulator

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.priority = priority

        # these get filled after simulation
        self.start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1

        # for preemptive algorithms
        self.remaining_time = burst_time

    def reset(self):
        """Reset computed fields so we can reuse the same process in multiple algorithms."""
        self.start_time = -1
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1
        self.remaining_time = self.burst_time

    def calc_times(self):
        """Calculate turnaround and waiting time from completion time."""
        self.turnaround_time = self.completion_time - self.arrival_time
        self.waiting_time = self.turnaround_time - self.burst_time

    def __repr__(self):
        return f"Process({self.pid}, AT={self.arrival_time}, BT={self.burst_time}, Pri={self.priority})"
