"""Thí nghiệm tùy chọn. Chạy llama-server cục bộ trước, rồi chạy file này.

llama-server -m Qwen3-0.6B-Q4_K_M.gguf -c 2048 -np 1 --cache-reuse 0 --cache-ram 0 --port 8797
python ex04_prompt_caching/benchmark_llama.py > llama_prefix.csv
"""

import csv
import json
import sys
from time import perf_counter
from urllib.request import Request, urlopen

SERVER = "http://127.0.0.1:8797"
ORDERS = ["A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8"]
STABLE = (
    "Bạn là trợ lý chăm sóc khách hàng. Chỉ trả lời theo chính sách sau.\n"
    + "".join(f"Khu vực {i} giao hàng trong {i % 4 + 1} ngày làm việc. "
              "Đơn đã gửi cần xác nhận trước khi đổi địa chỉ.\n" for i in range(1, 13))
    + "Công cụ có sẵn gồm lookup_order và refund.\n"
)


def post(path, payload):
    req = Request(SERVER + path, data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"})
    return urlopen(req, timeout=60)


def measure(prompt):
    payload = {"prompt": prompt, "id_slot": 0, "cache_prompt": True, "stream": True,
               "temperature": 0, "n_predict": 4}
    start = perf_counter()
    ttft = None
    with post("/completion", payload) as stream:
        for line in stream:
            if not line.startswith(b"data:"):
                continue
            event = json.loads(line[5:])
            if ttft is None and event.get("content"):
                ttft = (perf_counter() - start) * 1000
            if event.get("stop") and ttft is not None:
                timings = event["timings"]
                return timings["cache_n"], timings["prompt_n"], round(ttft, 2)
    raise RuntimeError("Không nhận đủ dữ liệu từ llama-server")


def main():
    with post("/tokenize", {"content": STABLE, "add_special": False}) as response:
        stable_tokens = len(json.load(response)["tokens"])
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["layout", "order", "stable_tokens", "cache_n", "prompt_n", "hit", "ttft_ms"])
    for layout in ("stable_first", "order_first"):
        measure("Warm up. Return the number one.")  # Không để lại prefix của lượt trước.
        for order in ORDERS:
            variable = f"Mã đơn {order}\n"
            prefix = STABLE + variable if layout == "stable_first" else variable + STABLE
            cached, evaluated, ttft = measure(prefix + "Đơn của tôi đang ở đâu?")
            out.writerow([layout, order, stable_tokens, cached, evaluated, int(cached >= stable_tokens), ttft])


if __name__ == "__main__":
    main()
