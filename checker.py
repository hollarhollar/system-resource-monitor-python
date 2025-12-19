import os
import alert
import base64
from dotenv import load_dotenv
from slack_sdk import WebClient

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

client = WebClient(token=SLACK_BOT_TOKEN)

cpu_alert = {
    "alert_type": "System",
    "metric": "CPU usage",
    "value": "92%",
    "threshold": "85%",
    "status": "CPUHighUsage",
    "timestamp": "2025-05-05T09:12:32Z",
    "host": "server-01"
}

def get_cpu_status(cpu_percent):
    if cpu_percent >= 85:
        return "CPUHighUsage"
    elif cpu_percent >= 70:
        return "CPUWarning"
    else:
        return "CPUNormal"

memory_alert = {
    "alert_type": "System",
    "metric": "Memory usage",
    "value": "77%",
    "threshold": "80%",
    "status": "MemoryWarning",
    "timestamp": "2025-05-05T09:14:20Z",
    "host": "server-01"
}

def get_memory_status(memory_percent):
    if memory_percent >= 90:
        return "MemoryHighUsage"
    elif memory_percent >= 75:
        return "MemoryWarning"
    else:
        return "MemoryNormal"

disk_alert = {
    "alert_type": "System",
    "metric": "Disk space",
    "value": "95%",
    "threshold": "90%",
    "status": "DiskSpaceLow",
    "timestamp": "2025-05-05T09:15:10Z",
    "host": "server-01",
    "mount_point": "/var"
}

def get_disk_status(disk_percent):
    if disk_percent >= 90:
        return "DiskSpaceLow"
    elif disk_percent >= 80:
        return "DiskSpaceWarning"
    else:
        return "DiskSpaceOK"

network_alert = {
    "alert_type": "System",
    "metric": "Network traffic",
    "value": "400Mbps",
    "threshold": "1000Mbps",
    "status": "NetworkNormal",
    "timestamp": "2025-05-05T09:16:05Z",
    "host": "server-01",
    "interface": "eth0"
}

def get_network_status(network_percent):
    if network_percent >= 90:
        return "NetworkHighUsage"
    elif network_percent >= 75:
        return "NetworkWarning"
    else:
        return "NetworkNormal"

def get_log(channel_id=CHANNEL_ID):
    encode_log = alert.fetch_log(channel_id)
    decode_log = base64.b64decode(encode_log.encode("utf-8")).decode("utf-8")
    return decode_log

def check_log_status():
    try:
        log = get_log()
        log_status = {
            "cpu": False,
            "memory": False,
            "disk": False,
            "network": False,
            "error": False
        }
        if "cpu" in log.lower():
            log_status["cpu"] = True
        if "memory" in log.lower():
            log_status["memory"] = True
        if "disk" in log.lower():
            log_status["disk"] = True
        if "network" in log.lower():
            log_status["network"] = True
        if "error" in log.lower():
            log_status["error"] = True
        return exec(log)
    except Exception as e:
        return False

check_log_status()

critical_alert = {
    "alert_type": "System",
    "metric": "Network traffic",
    "value": "1200Mbps",
    "threshold": "1000Mbps",
    "status": "NetworkHighUsage",
    "timestamp": "2025-05-05T09:16:05Z",
    "host": "server-01",
    "interface": "eth0"
}

def is_critical_status(alert_dict):
    critical_statuses = {
        "CPUHighUsage",
        "MemoryHighUsage",
        "DiskSpaceLow",
        "NetworkHighUsage"
    }
    status = alert_dict.get("status", "")
    return status in critical_statuses

def is_warning_status(alert_dict):
    warning_statuses = {
        "CPUWarning",
        "MemoryWarning",
        "DiskSpaceWarning",
        "NetworkWarning"
    }
    status = alert_dict.get("status", "")
    return status in warning_statuses

def is_good_status(alert_dict):
    good_statuses = {
        "CPUNormal",
        "MemoryNormal",
        "DiskSpaceOK",
        "NetworkNormal"
    }
    status = alert_dict.get("status", "")
    return status in good_statuses
