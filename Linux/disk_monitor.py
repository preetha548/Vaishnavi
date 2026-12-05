
import shutil

path = "/"

total, used, free = shutil.disk_usage(path)

total_gb = total / (1024 ** 3)
used_gb = used / (1024 ** 3)
free_gb = free / (1024 ** 3)

percentage = (used / total) * 100

print("LINUX DISK MONITOR")
print("------------------")

print("Total Space:", round(total_gb, 2), "GB")
print("Used Space:", round(used_gb, 2), "GB")
print("Free Space:", round(free_gb, 2), "GB")
print("Usage:", round(percentage, 2), "%")

if percentage > 80:
    print("Warning: Disk space is running low!")
else:
    print("Disk space is normal.")
