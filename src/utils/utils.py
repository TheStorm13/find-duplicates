import multiprocessing as mp

import psutil


def get_optimized_thread_count():
    """
    Determines the optimal number of threads for multithreading based on CPU availability.

    If the CPU usage is high (above 75%), the number of threads is reduced to half the CPU count.
    Otherwise, it returns the CPU count plus 4 for better performance.

    Returns:
        int: The optimized number of threads.
    """
    cpu_count = mp.cpu_count()
    # Reduce thread count if CPU usage is high.
    if psutil.cpu_percent(interval=0.1) > 75:
        return max(1, cpu_count // 2)
    return cpu_count + 4
