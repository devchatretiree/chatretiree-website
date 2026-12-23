"""Tells Bing and the other IndexNow search engines (https://www.indexnow.org) which pages just changed.
Free, no account. It sends only the public addresses of our own pages. Google doesn't use IndexNow.
Run by .github/workflows/indexnow.yml after a publish:  python3 tools/indexnow.py BEFORE_COMMIT
The key below is public by design: the matching .txt file on our site proves the request came from us."""
import json, pathlib, subprocess, sys, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://chatretiree.com/"
KEY = "3fbae8068ef881c72ffd067fb5c70498"

def changed_pages(before):
    files = subprocess.run(["git", "diff", "--name-only", before, "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.split()
    return [f for f in files if (f == "index.html" or f.endswith("/index.html")) and (ROOT / f).exists()]

def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read()

def wait_until_live(files, minutes=15):
    """The site publishes a few minutes after a change, so wait for the new copy before asking anyone to read it."""
    want = {f: (ROOT / f).read_bytes() for f in [*files, KEY + ".txt"]}
    end = time.time() + minutes * 60
    while True:
        for f in list(want):
            try:
                if get(SITE + f.removesuffix("index.html")) == want[f]:
                    del want[f]
            except (urllib.error.URLError, TimeoutError):
                pass
        if not want:
            return
        if time.time() > end:
            sys.exit(f"Not live after {minutes} minutes: {sorted(want)}")
        time.sleep(30)

def main(before):
    files = changed_pages(before)
    if not files:
        print("No page changed.")
        return
    wait_until_live(files)
    urls = [SITE + f.removesuffix("index.html") for f in files]
    body = json.dumps({"host": "chatretiree.com", "key": KEY, "keyLocation": f"{SITE}{KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(r.status, "sent", *urls, sep="\n")

if __name__ == "__main__":
    main(sys.argv[1])
