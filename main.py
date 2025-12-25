import os
import sys
import json
import csv
import requests
from urllib.parse import urlparse, parse_qs
from typing import Optional, Tuple
from dotenv import load_dotenv

# ------------------------------
# - strip() là hàm dùng để cắt (loại bỏ) các ký tự khoảng trắng ở đầu và cuối chuỗi
# ------------------------------

# ------------------------------
# - Tuple trong Python là một kiểu dữ liệu dạng danh sách cố định, chứa nhiều giá trị theo thứ tự, không thể sửa đổi (immutable) sau khi tạo, dùng rất nhiều để trả về nhiều giá trị từ 1 hàm
# vd 1: t = (1, "hello", True)
# vs 2: t = 1, "hello", True
# ------------------------------

load_dotenv()

def parse_figma_url(figma_url: str) -> Tuple[str, Optional[str]]:
    """
    Supports:
    - https://www.figma.com/file/{FILE_KEY}/...?...&node-id=12-345
    - https://www.figma.com/design/{FILE_KEY}/...?...&node-id=12-345

    * Examples:

    + Input: https://www.figma.com/design/x9EpRrJELJ0GshAabNFprO/abc?node-id=20514-81709 
    
    + Output:
        - file_key = "x9EpRrJELJ0GshAabNFprO"
        - node_id = "20514:81709"
    """
    if figma_url is None:
        raise ValueError("figma_url is None")
    if not isinstance(figma_url, str):
        raise TypeError(f"figma_url must be a string, got {type(figma_url).__name__}")
    
    figma_url = figma_url.strip()
    if not figma_url:
        raise ValueError("figma_url is empty")

    # urlparse: tách URL thành nhiều phần (domain, path, query, …)
    url = urlparse(figma_url)

    # Validate hostname
    if url.hostname not in ("www.figma.com", "figma.com"):
        raise ValueError(f"Not a figma.com URL: {url.hostname}")

    # Dòng này là một dạng list comprehension (cú pháp gọn)
    # Tách url.path theo dấu / thành list, rồi lọc bỏ phần rỗng
    parts = [p for p in url.path.split("/") if p]

    # Nếu ít hơn 2 phần tử → không đủ để lấy file_key
    if len(parts) < 2:
        raise ValueError("Cannot parse FILE_KEY from URL path.")

    # parts[0] thường là "file" hoặc "design"
    # parts[1] là đoạn kế tiếp thường chính là FILE_KEY
    file_key = parts[1]

    # parse_qs() biến query string thành dict
    # VD: u.query = "node-id=20514-81709&abc=1" → qs = {"node-id": ["20514-81709"], "abc": ["1"]} -> (chú ý: value là list vì có thể 1 key xuất hiện nhiều lần)
    qs = parse_qs(url.query)

    # nếu trong query có key node-id → lấy list của nó, ví dụ ["20514-81709"], nếu không có → trả về [None]
    node_id_raw = qs.get("node-id", [None])[0]

    # Đây là ternary expression (viết if-else trong 1 dòng). 
    # Nếu node_id_raw không rỗng → thay - thành :, ngược lại là None
    node_id = node_id_raw.replace("-", ":") if node_id_raw else None

    # DEBUG
    print("file_key:", file_key)
    print("node_id:", node_id)

    # Python tự đóng gói thành tuple: (file_key, node_id)
    return file_key, node_id

# Đi qua cây node (JSON) của Figma, tìm tất cả node dạng TEXT, rồi lấy nội dung text.
# Nó duyệt đệ quy (recursion), tức là: node có children → gọi lại chính nó cho từng child
def collect_text(node: dict, path=None):
    # - node là dict (một node trong JSON)
    # - path=None: tham số path mặc định là None nếu không truyền vào. path dùng để xây đường dẫn layer: Page / Frame / Button / Text

    # Nếu path chưa có → gán path thành list rỗng
    if path is None:
        path = []

    # Tạo list để chứa các text node tìm được
    results = []

    # node.get("name"): Lấy tên layer. Nếu không có name dùng id. Nếu không có id dùng unknown
    # Toán tử or trả về giá trị truthy đầu tiên
    name = node.get("name") or node.get("id") or "unknown"

    # path là list, [name] cũng là list. Đây là đường dẫn đi sâu hơn 1 cấp
    next_path = path + [name]

    # Kiểm tra node type là "TEXT" và characters tồn tại phải là string
    if node.get("type") == "TEXT" and isinstance(node.get("characters"), str):
        # Nếu node là TEXT → append vào results một dict gồm:
        # - id
        # - path: join bằng " / " (ví dụ "Page / Frame / Title")
        # - text: nội dung characters
        results.append({
            "id": node.get("id"),
            "path": " / ".join(next_path),
            "text": node.get("characters"),
        })

    # node.get("children", []) or []: Nếu không có children thì trả []. or [] để đảm bảo nếu children là None thì cũng thành []
    for child in node.get("children", []) or []:
        # Duyệt qua từng children, gọi collect_text(child, next_path) để lấy text của subtree. results.extend(...) nối danh sách vào results (khác với append)
        results.extend(collect_text(child, next_path))

    return results

def export_json(path: str, data):
    # open(path, "w") mở file ở chế độ write
    # encoding="utf-8" để ghi tiếng Nhật/Vietnamese không bị lỗi
    # with đảm bảo file tự đóng sau khi ghi xong
    with open(path, "w", encoding="utf-8") as f:
        # json.dump() viết JSON ra file f
        # ensure_ascii=False: để giữ unicode (không bị \uXXXX)
        # indent=2: format đẹp
        json.dump(data, f, ensure_ascii=False, indent=2)

def export_csv(path: str, rows):
    # rows là list các dict có key: id, path, text
    # open(path, "w") mở file ở chế độ write
    # encoding="utf-8" để ghi tiếng Nhật/Vietnamese không bị lỗi
    # with đảm bảo file tự đóng sau khi ghi xong
    # newline="" giúp tránh lỗi CSV bị dòng trống trên Windows.
    with open(path, "w", encoding="utf-8", newline="") as f:
        # DictWriter cho phép bạn ghi từng dòng bằng dict
        # fieldnames là thứ tự column
        writer = csv.DictWriter(f, fieldnames=["id", "path", "text"])
        #  writer.writeheader(): ghi dòng header: id,path,text
        writer.writeheader()
        for r in rows:
            # loop từng row dict
            # viết 1 dòng CSV
            writer.writerow(r)

# Trim text (xóa whitespace đầu cuối)
# Bỏ text rỗng
# Unique theo nội dung text
# Giữ lại row đầu tiên của mỗi text
def unique_clean_text(rows):
    """
    Remove empty text, trim, and dedupe by text content.
    Keep the first occurrence path/id for each unique text.
    """
    # seen là dict dùng để đánh dấu text này đã xuất hiện chưa ?
    seen = {}
    # loop từng row dict
    for r in rows:
        # Lấy text nếu None dùng "" và xóa whitespace đầu cuối
        text = (r.get("text") or "").strip()
        # Nếu text rỗng thì bỏ qua (continue = nhảy sang vòng lặp tiếp theo)
        if not text:
            continue
        # Nếu text chưa có trong seen thì chạy xuống dưới, ngược lại nếu text đã có thì bỏ qua đảm bảo unique
        if text not in seen:
            # copy toàn bộ key-value của r, ghi đè field "text" bằng phiên bản đã strip
            seen[text] = {**r, "text": text}

    # Trả về list các row (unique)
    # seen.values() trả về list value trong dict
    return list(seen.values())

# Để lấy JSON của 1 node cụ thể (frame/page/component) → nhẹ hơn gọi toàn file.
def fetch_node_document(file_key: str, node_id: str, token: str):
    url = f"https://api.figma.com/v1/files/{file_key}/nodes"

    # Figma API yêu cầu token ở header X-Figma-Token
    headers = {"X-Figma-Token": token}
    
    # Gửi request GET
    requestData = requests.get(url, headers=headers, params={"ids": node_id})
    
    # Nếu status code là 4xx/5xx thì ném Exception, Nếu 200 thì OK
    requestData.raise_for_status()

    # parse JSON response thành dict Python 
    data = requestData.json()

    # {
    #   "nodes": {
    #     "20514:81709": {
    #       "document": {...},
    #       "components": {...}
    #     }
    #   }
    # }

    # Lấy data["nodes"][node_id]["document"]
    doc = data.get("nodes", {}).get(node_id, {}).get("document")

    if not doc:
        raise RuntimeError("Node not found or no access to this node.")
    
    return doc

def fetch_file_document(file_key: str, token: str):
    url = f"https://api.figma.com/v1/files/{file_key}"

    headers = {"X-Figma-Token": token}

    requestData = requests.get(url, headers=headers)

    requestData.raise_for_status()

    data = requestData.json()

    doc = data.get("document")

    if not doc:
        raise RuntimeError("File document not found or no access.")
    
    return doc

# ++++++++++ FLOW HOẠT ĐỘNG ++++++++++ #
# - Đọc token
# - Đọc URL từ command line
# - Parse file_key + node_id
# - Fetch data từ API
# - Collect text
# - Export file

# sys.argv là list các tham số khi chạy python:
#   sys.argv[0] = "main.py"
#   sys.argv[1] = URL bạn truyền vào

# +++++ Example câu lệnh thực thi: python main.py "FIGMA_URL" +++++ 
def main():
    token = os.getenv("FIGMA_TOKEN")
    if not token:
        print("❌ Missing FIGMA_TOKEN. Put it in .env or environment variable.", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) < 2:
        print("Usage: python main.py <FIGMA_URL>", file=sys.stderr)
        sys.exit(1)

    figma_url = sys.argv[1]

    # unpack kết quả vào 2 biến
    file_key, node_id = parse_figma_url(figma_url)

    print("✅ Parsed:")
    print("   FILE_KEY:", file_key)
    print("   NODE_ID :", node_id or "(none - will export entire file)")

    # Prefer node export if node-id exists (faster + lighter)
    if node_id:
        root = fetch_node_document(file_key, node_id, token)
    else:
        root = fetch_file_document(file_key, token)

    # texts là list dict (raw text nodes)
    texts = collect_text(root)

    # loại rỗng + trim + unique
    unique_texts = unique_clean_text(texts)

    # Ghi file ra cùng folder chạy script
    export_json("figma_texts_raw.json", texts)
    export_json("figma_texts_unique.json", unique_texts)
    # export_csv("figma_texts_unique.csv", unique_texts)

    print(f"\n✅ Done!")
    print(f"   Total text nodes  : {len(texts)}")
    print(f"   Unique clean texts: {len(unique_texts)}")
    print("\nSaved files:")
    print(" - figma_texts_raw.json")
    print(" - figma_texts_unique.json")
    print(" - figma_texts_unique.csv")

# Nếu chúng ta chạy python main.py ... thì __name__ == "__main__" → main() chạy. Nếu bạn import file này từ file khác import main thì __name__ sẽ là "main" → không tự chạy main()
# Tức là: Chỉ chạy main khi file này được chạy trực tiếp.
if __name__ == "__main__":
    main()
