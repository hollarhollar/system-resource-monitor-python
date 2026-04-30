import os
import time
import datetime
import psutil
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

import alert
import checker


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
        byte_diff = (sent2 + recv2) - (sent1 + recv1)
        max_bytes_per_sec = 125_000_000
        percent = (byte_diff / max_bytes_per_sec) * 100
        return min(max(percent, 0.0), 100.0)
    except Exception:
        return 0.0


def status_color(status):
    """Map a status string to a bar colour."""
    if any(s in status for s in ["High", "Low"]):
        return "#e74c3c"   # red — critical
    elif "Warning" in status:
        return "#f1c40f"   # yellow — warning
    else:
        return "#2ecc71"   # green — normal


def generate_chart(metrics, values, statuses, output_file="system_status.png"):
    """Generate a colour-coded bar chart and save it as a PNG."""
    colors = [status_color(s) for s in statuses]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(metrics, values, color=colors, edgecolor="white", width=0.5)

    # Percentage label above each bar
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{val:.1f}%",
            ha="center", va="bottom", fontsize=11, fontweight="bold"
        )

    ax.set_ylim(0, 110)
    ax.set_ylabel("Usage (%)", fontsize=11)
    ax.set_title("Current System Resource Usage", fontsize=13, fontweight="bold", pad=14)
    ax.yaxis.grid(True, linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

    legend_handles = [
        mpatches.Patch(color="#2ecc71", label="Normal"),
        mpatches.Patch(color="#f1c40f", label="Warning"),
        mpatches.Patch(color="#e74c3c", label="High / Critical"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=9)

    plt.tight_layout()
    plt.savefig(output_file, dpi=120)
    plt.close()
    print(f"Chart saved → {output_file}")
    return output_file


if __name__ == "__main__":
    # ── 1. Collect metrics ────────────────────────────────────────────
    cpu_usage     = get_cpu_usage()
    memory_usage  = get_memory_usage()
    disk_usage    = get_disk_usage()
    network_usage = get_network_usage()

    # ── 2. Evaluate status ────────────────────────────────────────────
    cpu_status     = checker.get_cpu_status(cpu_usage)
    memory_status  = checker.get_memory_status(memory_usage)
    disk_status    = checker.get_disk_status(disk_usage)
    network_status = checker.get_network_status(network_usage)

    ts = (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )

    alert_entries = [
        {"metric": "CPU",     "value": f"{cpu_usage:.1f}%",     "status": cpu_status,     "time": ts},
        {"metric": "Memory",  "value": f"{memory_usage:.1f}%",  "status": memory_status,  "time": ts},
        {"metric": "Disk",    "value": f"{disk_usage:.1f}%",    "status": disk_status,    "time": ts},
        {"metric": "Network", "value": f"{network_usage:.1f}%", "status": network_status, "time": ts},
    ]

    # ── 3. Build and send text alert ──────────────────────────────────
    alert_message = "System Status Alert:\n"
    for e in alert_entries:
        alert_message += (
            f"[{e['time']}] {e['metric']} Usage: {e['value']} "
            f"(Status: {e['status']})\n"
        )

    print(alert_message)
    alert.send_log(entry=alert_message)

    # ── 4. Generate chart and send to Slack ───────────────────────────
    chart_file = generate_chart(
        metrics=["CPU", "Memory", "Disk", "Network"],
        values=[cpu_usage, memory_usage, disk_usage, network_usage],
        statuses=[cpu_status, memory_status, disk_status, network_status],
        output_file="system_status.png"
    )

    alert.send_image(
        file=chart_file,
        title="System Resource Usage",
        initial_comment="Here is the latest system resource usage graph."
    )
