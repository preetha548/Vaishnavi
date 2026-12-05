
import psutil

print("=" * 60)
print("           LINUX PROCESS MONITOR")
print("=" * 60)

print(f"{'PID':<10} {'PROCESS NAME':<25} {'STATUS':<15}")

print("-" * 60)

for process in psutil.process_iter(
    ["pid", "name", "status"]
):

    try:

        info = process.info

        print(
            f"{info['pid']:<10} "
            f"{str(info['name']):<25} "
            f"{info['status']:<15}"
        )

    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue

print("=" * 60)
