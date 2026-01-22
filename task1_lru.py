import random
import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int = 1000):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def keys_list(self):
        # щоб безпечно ітеруватись по ключах під час інвалідації
        return list(self.cache.keys())

    def remove(self, key):
        if key in self.cache:
            del self.cache[key]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% Range
            if random.random() < p_hot:  # 95% hot ranges
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# 1) Без кешу
def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    array[index] = value


# 2) З кешем (LRU capacity=1000)
def range_sum_with_cache(array, left, right, cache: LRUCache):
    key = (left, right)
    cached = cache.get(key)
    if cached != -1:  # cache-hit
        return cached

    # cache-miss
    total = sum(array[left:right + 1])
    cache.put(key, total)
    return total


def update_with_cache(array, index, value, cache: LRUCache):
    array[index] = value

    # інвалідуємо всі діапазони, що містять index: left <= index <= right
    for (l, r) in cache.keys_list():
        if l <= index <= r:
            cache.remove((l, r))


def run_benchmark():
    n = 100_000
    q = 50_000

    # Фіксуємо seed, щоб було відтворювано
    random.seed(42)

    base_array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # --- Прогін без кешу ---
    arr1 = base_array[:]  # окремий масив
    t0 = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            _, l, r = query
            _ = range_sum_no_cache(arr1, l, r)
        else:
            _, idx, val = query
            update_no_cache(arr1, idx, val)
    t1 = time.perf_counter()
    no_cache_time = t1 - t0

    # --- Прогін з кешем ---
    arr2 = base_array[:]  # такий самий стартовий стан
    cache = LRUCache(capacity=1000)
    t2 = time.perf_counter()
    for query in queries:
        if query[0] == "Range":
            _, l, r = query
            _ = range_sum_with_cache(arr2, l, r, cache)
        else:
            _, idx, val = query
            update_with_cache(arr2, idx, val, cache)
    t3 = time.perf_counter()
    cache_time = t3 - t2

    speedup = no_cache_time / cache_time if cache_time > 0 else float("inf")

    print(f"Без кешу : {no_cache_time:6.2f} c")
    print(f"LRU-кеш  : {cache_time:6.2f} c  (прискорення ×{speedup:.1f})")


if __name__ == "__main__":
    run_benchmark()
