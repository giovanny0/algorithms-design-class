import sys
import time

# -------------------------
# Quicksort Implementation
# -------------------------
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    mid  = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + mid + quicksort(right)

# -------------------------
# Parse list from -c option
# -------------------------
def parse_list(arg):
    # Extract integers without regex (basic imports only)
    nums = []
    current = ""
    for ch in arg:
        if ch.isdigit() or (ch == "-" and current == ""):
            current += ch
        else:
            if current not in ("", "-"):
                nums.append(int(current))
            current = ""
    if current not in ("", "-"):
        nums.append(int(current))
    if not nums:
        raise ValueError("no integers found")
    return nums

def format_list(arr):
    # Match the assignment's space-separated bracket style
    return "[ " + " ".join(str(x) for x in arr) + "]"

# -------------------------
# Main Program
# -------------------------
def main():
    if len(sys.argv) < 3:
        print("wrong argument passed")
        return

    option = sys.argv[1]

    # -------------------------
    # -c option
    # -------------------------
    if option == "-c":
        try:
            # Join all remaining args in case the list was split by the shell
            raw = " ".join(sys.argv[2:])
            arr = parse_list(raw)
        except:
            print("wrong argument passed")
            return
        sorted_arr = quicksort(arr)
        print(format_list(sorted_arr))

    # -------------------------
    # -f option
    # -------------------------
    elif option == "-f":
        filename = sys.argv[2]

        try:
            with open(filename, "r") as f:
                lines = f.readlines()
        except:
            print("wrong argument passed")
            return

        total_lists = 0
        start = time.time()

        for line in lines:
            if line.strip() == "":
                continue
            parts = line.strip().split()
            arr = [int(x) for x in parts]
            quicksort(arr)
            total_lists += 1

        end = time.time()
        elapsed = end - start

        if total_lists > 0:
            avg_micro = (elapsed / total_lists) * 1_000_000
        else:
            avg_micro = 0

        print(f"Sorted {total_lists} lists in {elapsed:.3f} seconds with an average of {avg_micro:.3f} microseconds per list.")

    # -------------------------
    # Invalid option
    # -------------------------
    else:
        print("wrong argument passed")


if __name__ == "__main__":
    main()
