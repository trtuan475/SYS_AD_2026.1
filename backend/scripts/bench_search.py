import statistics
import time
import urllib.parse
import urllib.request

BASE_URL = "http://localhost:4000/api/v1/products"
QUERIES = [
    {"q": "áo"},
    {"q": "Áo sơ mi trắng công sở"},
    {"q": "quần jean", "size": "30"},
    {"q": "áo khoác", "minPrice": "400000", "maxPrice": "900000"},
    {"q": "cotton cơ bản"},
]


def main():
    latencies_ms = []
    for _ in range(20):
        for params in QUERIES:
            url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
            start = time.perf_counter()
            with urllib.request.urlopen(url, timeout=5) as res:
                assert res.status == 200
                res.read()
            latencies_ms.append((time.perf_counter() - start) * 1000)

    latencies_ms.sort()
    p50 = statistics.median(latencies_ms)
    p95 = latencies_ms[int(len(latencies_ms) * 0.95) - 1]
    avg = statistics.mean(latencies_ms)
    print(f"Requests: {len(latencies_ms)}")
    print(f"Avg: {avg:.2f} ms | P50: {p50:.2f} ms | P95: {p95:.2f} ms | Max: {latencies_ms[-1]:.2f} ms")


if __name__ == "__main__":
    main()
