import sys
import time


def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)


def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def parse_list(arg):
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
    return "[ " + " ".join(str(x) for x in arr) + "]"


def main():
    if len(sys.argv) < 3:
        print("wrong argument passed")
        return

    option = sys.argv[1]

    if option == "-c":
        try:
            raw = " ".join(sys.argv[2:])
            arr = parse_list(raw)
        except:
            print("wrong argument passed")
            return
        sorted_arr = merge_sort(arr)
        print(format_list(sorted_arr))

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
            merge_sort(arr)
            total_lists += 1

        end = time.time()
        elapsed = end - start

        if total_lists > 0:
            avg_micro = (elapsed / total_lists) * 1_000_000
        else:
            avg_micro = 0

        print(f"Sorted {total_lists} lists in {elapsed:.3f} seconds with an average of {avg_micro:.3f} microseconds per list.")

    else:
        print("wrong argument passed")


if __name__ == "__main__":
    main()
