import time
import threading
import urllib.request
import os
import pickle
import hashlib
from collections import OrderedDict


class URLCacheEngine:
    def __init__(self, ttl=300, max_size=100):
        self.ttl = ttl
        self.max_size = max_size
        self.cache = OrderedDict()
        self.lock = threading.Lock()
        self.hits = 0
        self.misses = 0

    def _is_expired(self, timestamp):
        return (time.time() - timestamp) > self.ttl

    def _generate_key(self, url):
        return hashlib.md5(url.encode()).hexdigest()

    def get(self, url):
        key = self._generate_key(url)

        with self.lock:
            if key in self.cache:
                content, timestamp = self.cache[key]
                if not self._is_expired(timestamp):
                    self.cache.move_to_end(key)
                    self.hits += 1
                    return content
                else:
                    del self.cache[key]

        # Fetch using urllib (built-in)
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                content = response.read().decode("utf-8")
        except Exception as e:
            print("Request failed:", e)
            return None

        with self.lock:
            if len(self.cache) >= self.max_size:
                self.cache.popitem(last=False)

            self.cache[key] = (content, time.time())
            self.misses += 1

        return content

    def stats(self):
        return {
            "Cache Size": len(self.cache),
            "Hits": self.hits,
            "Misses": self.misses
        }


# Test
if __name__ == "__main__":
    cache = URLCacheEngine(ttl=60, max_size=5)

    url = "http://example.com"

    print("First fetch:")
    print(len(cache.get(url)))

    print("Second fetch (cached):")
    print(len(cache.get(url)))

    print("Stats:", cache.stats())