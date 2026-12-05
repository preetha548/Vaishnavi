
import time

while True:
    current_time = time.strftime("%d-%m-%Y %H:%M:%S")

    print("\rCurrent Time:", current_time, end="", flush=True)

    time.sleep(1)
