import argparse
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

_thread_local = threading.local()


def get_session() -> requests.Session:
    if not hasattr(_thread_local, "session"):
        session = requests.Session()
        session.headers.update({"User-Agent": USER_AGENT})
        _thread_local.session = session
    return _thread_local.session


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True).lower()


def check_domain(index: int, timeout: float) -> tuple[int, str, int | None, bool]:
    url = f"https://net{index}.cc"
    session = get_session()
    try:
        response = session.get(url, timeout=timeout)
        status = response.status_code
        if status in (200, 403):
            ui_text = extract_text(response.text)
            is_match = (
                "netmirror" in ui_text
                or "sign in to access unlimited entertainment" in ui_text
                or (status == 403 and "just a moment" in ui_text)
            )
            return index, url, status, is_match
        return index, url, status, False
    except requests.exceptions.RequestException:
        return index, url, None, False


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scan net1.cc - net999.cc locally for active NetMirror domains."
    )
    parser.add_argument("--start", type=int, default=1, help="Start domain number (default: 1)")
    parser.add_argument("--end", type=int, default=999, help="End domain number (default: 999)")
    parser.add_argument("--workers", type=int, default=50, help="Concurrent threads (default: 50)")
    parser.add_argument("--timeout", type=float, default=4.0, help="Request timeout in seconds (default: 4)")
    parser.add_argument("--200-first", dest="two_hundred_first", action="store_true", help="List 200 links before 403 links")
    args = parser.parse_args()

    indices = range(args.start, args.end + 1)
    matches_403: list[tuple[int, str]] = []
    matches_200: list[tuple[int, str]] = []

    print(f"\nScanning https://net{args.start}.cc to https://net{args.end}.cc ({args.workers} threads)...\n")

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(check_domain, i, args.timeout) for i in indices]
        with tqdm(total=len(futures), desc="Scanning domains", unit="site", ncols=80) as bar:
            for future in as_completed(futures):
                index, url, status, is_match = future.result()
                if is_match:
                    if status == 403:
                        matches_403.append((index, url))
                    else:
                        matches_200.append((index, url))
                    bar.set_postfix(found=len(matches_403) + len(matches_200))
                bar.update(1)

    matches_403.sort(key=lambda item: item[0])
    matches_200.sort(key=lambda item: item[0])

    ordered = (
        [(url, 200) for _, url in matches_200] + [(url, 403) for _, url in matches_403]
        if args.two_hundred_first
        else [(url, 403) for _, url in matches_403] + [(url, 200) for _, url in matches_200]
    )

    print("\n" + "=" * 56)
    if ordered:
        print(f"Found {len(ordered)} active NetMirror link(s):\n")
        for i, (url, status) in enumerate(ordered, start=1):
            label = "Cloudflare / 403" if status == 403 else "Direct / 200"
            print(f"  {i}. {url}  [{label}]")
    else:
        print("No active links found. If your ISP blocks these domains, try DNS 1.1.1.1 or 8.8.8.8.")
    print("=" * 56 + "\n")

    output_path = Path(__file__).resolve().parent / "local_links.txt"
    output_path.write_text(
        "\n".join(f"{url} ({status})" for url, status in ordered) + ("\n" if ordered else ""),
        encoding="utf-8",
    )
    print(f"Saved results to: {output_path}")


if __name__ == "__main__":
    main()
