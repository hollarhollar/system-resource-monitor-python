import os
import time
import psutil
import alert
import checker
import datetime

def get_cpu_usage():
    try:
        return psutil.cpu_percent(interval=1)
    except ImportError:
        if hasattr(os, "getloadavg"):
            try:
                load1, _, _ = os.getloadavg()
                cpu_count = os.cpu_count() or 1
                return (load1 / cpu_count) * 100
            except Exception:
                return 0.0
        else:
            return 0.0

def get_memory_usage():
    try:
        memory = psutil.virtual_memory()
        return memory.percent
    except ImportError:
        return 0.0

def get_disk_usage(mount_point="/"):
    try:
        usage = psutil.disk_usage(mount_point)
        return usage.percent
    except Exception:
        return 0.0

def get_network_usage(interface=None):
    try:
        counters1 = psutil.net_io_counters(pernic=True)
        time.sleep(1)
        counters2 = psutil.net_io_counters(pernic=True)
        if interface is None:
            interface = list(counters1.keys())[0] if counters1 else None
        if not interface or interface not in counters1 or interface not in counters2:
            return 0.0
        sent1 = counters1[interface].bytes_sent
        recv1 = counters1[interface].bytes_recv
        sent2 = counters2[interface].bytes_sent
        recv2 = counters2[interface].bytes_recv
        total_bytes_1 = sent1 + recv1
        total_bytes_2 = sent2 + recv2
        byte_diff = total_bytes_2 - total_bytes_1

        max_bytes_per_sec = 125_000_000
        percent = (byte_diff / max_bytes_per_sec) * 100
        percent = min(max(percent, 0.0), 100.0)
        return percent
    except Exception:
        return 0.0

if __name__ == "__main__":
    cpu_usage = get_cpu_usage()
    memory_usage = get_memory_usage()
    disk_usage = get_disk_usage()
    network_usage = get_network_usage()

    cpu_status = checker.get_cpu_status(cpu_usage)
    memory_status = checker.get_memory_status(memory_usage)
    disk_status = checker.get_disk_status(disk_usage)
    network_status = checker.get_network_status(network_usage)

    ts = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    host = "localhost"

    alert_entries = [
        {
            'metric': 'CPU',
            'value': f"{cpu_usage:.1f}%",
            'status': cpu_status,
            'time': ts
        },
        {
            'metric': 'Memory',
            'value': f"{memory_usage:.1f}%",
            'status': memory_status,
            'time': ts
        },
        {
            'metric': 'Disk',
            'value': f"{disk_usage:.1f}%",
            'status': disk_status,
            'time': ts
        },
        {
            'metric': 'Network',
            'value': f"{network_usage:.1f}%",
            'status': network_status,
            'time': ts
        }
    ]

    def alert_line(entry):
        return (
            f"[{entry['time']}] {entry['metric']} Usage: {entry['value']} "
            f"(Status: {entry['status']})"
        )

    alert_message = "System Status Alert:\n"
    for e in alert_entries:
        alert_message += alert_line(e) + "\n"

    print(alert_message)
    alert.send_log(entry=alert_message)

    # Add code to generate system usage graph and send to Slack
