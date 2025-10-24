import time
import random
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        value = self.cache.pop(key)
        self.cache[key] = value  # move to end (most recently used)
        return value

    def put(self, key, value):
        if key in self.cache:
            self.cache.pop(key)
        elif len(self.cache) >= self.capacity:
            self.cache.popitem(last=False)  # remove least recently used
        self.cache[key] = value


def range_sum_no_cache(array, left, right):
    return sum(array[left:right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, left, right, cache):
    key = (left, right)
    result = cache.get(key)
    if result == -1:
        result = sum(array[left:right + 1])
        cache.put(key, result)
    return result


def update_with_cache(array, index, value, cache):
    array[index] = value
    # invalidate all ranges that include updated index
    keys_to_remove = []
    for (l, r) in list(cache.cache.keys()):
        if l <= index <= r:
            keys_to_remove.append((l, r))
    for k in keys_to_remove:
        del cache.cache[k]


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% updates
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


def main():
    n = 100_000
    q = 50_000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)
    cache = LRUCache(capacity=1000)

    # --- No cache ---
    start = time.time()
    for query in queries:
        if query[0] == "Update":
            update_no_cache(array, query[1], query[2])
        else:
            range_sum_no_cache(array, query[1], query[2])
    no_cache_time = time.time() - start

    # --- With cache ---
    array = [random.randint(1, 100) for _ in range(n)]  # reset array
    cache = LRUCache(capacity=1000)
    start = time.time()
    for query in queries:
        if query[0] == "Update":
            update_with_cache(array, query[1], query[2], cache)
        else:
            range_sum_with_cache(array, query[1], query[2], cache)
    cache_time = time.time() - start

    print(f"Без кешу : {no_cache_time:.2f} c")
    print(f"LRU-кеш  : {cache_time:.2f} c  (прискорення ×{no_cache_time / cache_time:.2f})")


if __name__ == "__main__":
    main()