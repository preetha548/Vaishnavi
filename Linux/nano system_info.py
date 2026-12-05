
import platform
import os
import shutil
import socket

print("=" * 40)
print("     LINUX SYSTEM INFORMATION")
print("=" * 40)

# Operating system
print("Operating System:", platform.system())

# Linux version
print("OS Version:", platform.release())

# Hostname
print("Hostname:", socket.gethostname())

# Machine architecture
print("Architecture:", platform.machine())

# CPU information
print("CPU:", platform.processor() or "Not available")

# Current user
print("User:", os.getenv("USER", "Unknown"))

# Disk information
total, used, free = shutil.disk_usage("/")

print("Disk Total:", round(total / (1024**3), 2), "GB")
print("Disk Used:", round(used / (1024**3), 2), "GB")
print("Disk Free:", round(free / (1024**3), 2), "GB")

print("=" * 40)
print("System information completed!")
