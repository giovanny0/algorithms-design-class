import sys
import time


def heapify(arr, n, i):
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2

    if left < n and arr[left] > arr[largest]:
        largest = left
    if right < n and arr[right] > arr[largest]:
        largest = right

    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)


def heapsort(arr):
    n = len(arr)
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        heapify(arr, i, 0)
    return arr


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('-c', '-f'):
        print("wrong argument passed.")
        return

    flag = sys.argv[1]

    if flag == '-c':
        raw = ' '.join(sys.argv[2:]).strip('[] ')
        nums = [int(x) for x in raw.split()]
        heapsort(nums)
        print('[ ' + ' '.join(str(x) for x in nums) + ']')

    elif flag == '-f':
        filename = sys.argv[2]
        with open(filename) as f:
            lines = [line.strip() for line in f if line.strip()]

        count = len(lines)
        start = time.perf_counter()
        for line in lines:
            heapsort([int(x) for x in line.split()])
        elapsed = time.perf_counter() - start

        avg_us = (elapsed / count) * 1_000_000 if count else 0
        print(f"Sorted {count} lists in {elapsed:.3f} seconds with an average of {avg_us:.3f} microseconds per list.")


if __name__ == "__main__":
    main()
