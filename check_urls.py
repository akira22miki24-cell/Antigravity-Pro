import csv
import urllib.request
import urllib.error
import concurrent.futures

def is_valid_youtube_channel(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8', errors='ignore')
            # Check for YouTube's custom 404 page content if it returns 200
            if 'このチャンネルは存在しません' in html or 'This channel does not exist' in html or '<title>404 Not Found' in html:
                return False
            return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        # Sometimes YouTube returns 429 Too Many Requests, but since we have 50 URLs, 
        # let's assume actual errors mean invalid down or rate limited. 
        # Ideally, we only filter out 404s.
        if e.code == 429:
            return True # conservative
        return False
    except Exception as e:
        return False

input_csv = 'YouTuberリスト_1000件_管理用.csv'
output_csv = 'YouTuberリスト_接続可能_管理用.csv'

with open(input_csv, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = [r for r in reader if len(r) >= 2]

valid_rows = []
def process_row(row):
    url = row[1]
    is_valid = is_valid_youtube_channel(url)
    if is_valid:
        print(f"VALID:   {url}")
    else:
        print(f"INVALID: {url}")
    return row if is_valid else None

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(process_row, rows))

valid_rows = [r for r in results if r is not None]

with open(output_csv, 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(valid_rows)

print(f"Total: {len(rows)}, Valid: {len(valid_rows)}, Invalid: {len(rows) - len(valid_rows)}")
