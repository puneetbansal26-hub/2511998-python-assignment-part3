import requests
from datetime import datetime

# --- TASK 1: File Operations ---
print("\n--- File Read & Write ---")

notes = [
    "Topic 1: Variables store data. Python is dynamically typed.",
    "Topic 2: Lists are ordered and mutable.",
    "Topic 3: Dictionaries store key-value pairs.",
    "Topic 4: Loops automate repetitive tasks.",
    "Topic 5: Exception handling prevents crashes."
]

# Write initial notes
with open("python_notes.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(notes) + "\n")

print("File written successfully.")

# Append extra lines
with open("python_notes.txt", "a", encoding="utf-8") as f:
    f.write("Topic 6: Functions help reuse code and keep things organised.\n")
    f.write("Topic 7: File handling lets Python read and write data to disk.\n")

print("Lines appended.")

# Read and display numbered
with open("python_notes.txt", "r", encoding="utf-8") as f:
    all_lines = [line.strip() for line in f.readlines()]

for i, line in enumerate(all_lines, 1):
    print(f"{i}. {line}")

print(f"\nTotal lines: {len(all_lines)}")

# Keyword search
query = input("\nSearch keyword: ").strip().lower()
matches = [l for l in all_lines if query in l.lower()]

if not matches:
    print(f"No matches for '{query}'")
else:
    print(f"\nMatches for '{query}':")
    for m in matches:
        print(f"  -> {m}")


# --- TASK 2: API Integration ---
print("\n--- API Integration ---")

BASE_URL = "https://dummyjson.com/products"

# Step 1: Fetch 20 products
print("\n-- 20 Products --")
products = []
try:
    r = requests.get(f"{BASE_URL}?limit=20", timeout=5)
    r.raise_for_status()
    products = r.json()["products"]
except requests.exceptions.ConnectionError:
    print("Connection failed. Check your internet.")
except requests.exceptions.Timeout:
    print("Request timed out. Try again later.")
except Exception as e:
    print(f"API Error: {e}")

if products:
    print(f"{'ID':<4} | {'Title':<30} | {'Category':<14} | {'Price':>8} | Rating")
    print("-" * 70)
    for p in products:
        print(f"{p['id']:<4} | {p['title'][:29]:<30} | {p['category'][:13]:<14} | ${p['price']:>7} | {p['rating']}")

# Step 2: Filter rating >= 4.5, sort by price desc
high_rated = [p for p in products if p['rating'] >= 4.5]
high_rated.sort(key=lambda x: x['price'], reverse=True)

print("\n-- Filtered & Sorted (Rating >= 4.5) --")
for p in high_rated:
    print(f"{p['title'][:31]:<32} | ${p['price']:>7} | {p['rating']}")

# Step 3: Laptops category
print("\n-- Laptops Category --")
laptops = []
try:
    r = requests.get(f"{BASE_URL}/category/laptops", timeout=5)
    r.raise_for_status()
    laptops = r.json()["products"]
except requests.exceptions.ConnectionError:
    print("Connection failed. Check your internet.")
except requests.exceptions.Timeout:
    print("Request timed out. Try again later.")
except Exception as e:
    print(f"API Error: {e}")

for lap in laptops:
    print(f"  {lap['title']} — ${lap['price']}")

# Step 4: POST demo
print("\n-- POSTing New Product --")
post_payload = {"title": "Custom Item", "price": 999, "category": "electronics"}
try:
    res = requests.post(f"{BASE_URL}/add", json=post_payload, timeout=5)
    res.raise_for_status()
    print("Server Response:", res.json())
except requests.exceptions.ConnectionError:
    print("Connection failed. Check your internet.")
except requests.exceptions.Timeout:
    print("Request timed out. Try again later.")
except Exception as e:
    print("POST failed:", e)


# --- TASK 3: Error Handling ---
print("\n--- Exception Handling ---")

# Part A — keep them separate so each error gets its own message
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"

print(f"10/2  = {safe_divide(10, 2)}")
print(f"10/0  = {safe_divide(10, 0)}")
print(f"ten/2 = {safe_divide('ten', 2)}")

# Part B — safe reader with finally
def read_file_safe(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"File '{path}' not found.")
        return None
    finally:
        print("File op finished.")

print("\nReading python_notes.txt:")
content = read_file_safe("python_notes.txt")
if content:
    print(f"  ({len(content)} chars read)")

print("\nReading ghost_file.txt:")
read_file_safe("ghost_file.txt")  # should hit the FileNotFoundError path

# Part C — handled inside each API call above already
print("\nPart C: exception handling is baked into each API call in Task 2.")

# Part D — ID lookup, need direct response object to check status code
print("\n-- Product ID Lookup --")
while True:
    val = input("\nEnter ID (1-100) or 'quit': ").strip().lower()
    if val == 'quit':
        break

    # isdigit() is good enough here — handles letters and negatives
    if not val.isdigit() or not (1 <= int(val) <= 100):
        print("Invalid ID. Enter a number between 1 and 100.")
        continue

    try:
        r = requests.get(f"{BASE_URL}/{val}", timeout=5)
    except requests.exceptions.ConnectionError:
        print("Connection failed.")
        continue
    except requests.exceptions.Timeout:
        print("Request timed out.")
        continue
    except Exception as e:
        print(f"Error: {e}")
        continue

    # need to check status code on the actual response — fetch_data() helper
    # would swallow this, so doing it inline
    if r.status_code == 404:
        print("Product not found.")
    elif r.status_code == 200:
        p_info = r.json()
        print(f"  Title: {p_info.get('title')} | Price: ${p_info.get('price')}")
    else:
        print(f"Unexpected response: {r.status_code}")


# --- TASK 4: Error Logger ---
print("\n--- Error Logger ---")

def log_error(src, err_type, msg):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{now}] ERROR in {src}: {err_type} — {msg}\n"
    with open("error_log.txt", "a", encoding="utf-8") as f:
        f.write(entry)
    print(f"  Logged: {entry.strip()}")

# Trigger 1 — fake URL forces a real ConnectionError
print("-- Triggering ConnectionError --")
try:
    requests.get("https://fake-url-123.com", timeout=2)
except requests.exceptions.ConnectionError as e:
    log_error("fetch_products", "ConnectionError", str(e)[:60])
except requests.exceptions.Timeout:
    log_error("fetch_products", "Timeout", "Request timed out")
except Exception as e:
    log_error("fetch_products", "UnexpectedError", str(e)[:60])

# Trigger 2 — ID 999 doesn't exist, gives a 404
# 404 is NOT a Python exception so we check status_code manually
print("\n-- Triggering HTTP 404 (product ID 999) --")
try:
    r = requests.get(f"{BASE_URL}/999", timeout=5)
    if r.status_code != 200:
        log_error("lookup_product", "HTTPError", f"{r.status_code} Not Found for product ID 999")
except requests.exceptions.ConnectionError as e:
    log_error("lookup_product", "ConnectionError", str(e)[:60])
except Exception as e:
    log_error("lookup_product", "UnexpectedError", str(e)[:60])

# Print log at end
print("\n-- Error Log Content --")
print(read_file_safe("error_log.txt"))