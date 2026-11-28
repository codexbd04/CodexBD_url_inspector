#!/usr/bin/env python3
# ==============================================================================
# Tool Name   : CodexBD URL Purpose Analyzer
# Brand       : codexbd
# Developer   : Khokon Talukdar
# Platform    : Termux (Android)
# ==============================================================================

import os
import re
import sys
import time
from collections import Counter
from urllib.parse import urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("\033[1;31m[!] Missing libraries! Run: pip install requests beautifulsoup4\033[0m")
    sys.exit(1)

# ANSI Colors (Cyberpunk / Neon Theme)
CYAN = "\033[1;36m"
GREEN = "\033[1;32m"
YELLOW = "\033[1;33m"
RED = "\033[1;31m"
MAGENTA = "\033[1;35m"
WHITE = "\033[1;37m"
RESET = "\033[0m"

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "have", "more",
    "will", "are", "was", "were", "been", "has", "had", "but", "not", "you",
    "all", "can", "out", "use", "get", "how", "why", "what", "when", "where",
    "who", "our", "their", "about", "into", "just", "than", "then", "them",
    "some", "any", "only", "new", "one", "two", "also", "here", "there",
    "home", "login", "sign", "menu", "search", "page", "site", "website",
    "cookies", "privacy", "terms", "policy", "reserved", "rights", "free",
    "click", "read", "view", "post", "posts", "share", "follow", "contact"
}

CATEGORY_KEYWORDS = {
    "AI / Machine Learning & Developer Tools": [
        "ai", "artificial intelligence", "api", "code", "github", "developer",
        "python", "script", "model", "prompt", "terminal", "cloud", "bot"
    ],
    "E-Commerce / Online Store": [
        "shop", "store", "buy", "cart", "price", "product", "order", "checkout",
        "shipping", "discount", "sale", "deal"
    ],
    "News / Media / Blog": [
        "news", "article", "blog", "breaking", "latest", "report", "journal",
        "story", "update", "press", "editorial"
    ],
    "Video / Streaming / Entertainment": [
        "video", "watch", "stream", "movie", "anime", "episode", "music",
        "play", "channel", "series", "game", "gaming"
    ],
    "Education / Docs / Learning": [
        "course", "learn", "tutorial", "guide", "documentation", "docs",
        "university", "lesson", "study", "academy"
    ],
    "Social / Community / Forum": [
        "community", "forum", "chat", "profile", "members", "group", "discuss",
        "post", "feed"
    ]
}


def clear_screen():
    os.system("clear")


def print_banner():
    clear_screen()
    print(f"{CYAN}===================================================================={RESET}")
    print(f"{GREEN}   ██████╗ ██████╗ ██████╗ ███████╗██╗  ██╗██████╗ ██████╗       {RESET}")
    print(f"{GREEN}  ██╔════╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝██╔══██╗██╔══██╗      {RESET}")
    print(f"{CYAN}  ██║     ██║   ██║██║  ██║█████╗   ╚███╔╝ ██████╔╝██║  ██║      {RESET}")
    print(f"{CYAN}  ██║     ██║   ██║██║  ██║██╔══╝   ██╔██╗ ██╔══██╗██║  ██║      {RESET}")
    print(f"{GREEN}  ╚██████╗╚██████╔╝██████╔╝███████╗██╔╝╚██╗██████╔╝██████╔╝      {RESET}")
    print(f"{GREEN}   ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝╚═════╝ ╚═════╝       {RESET}")
    print(f"{MAGENTA}              [ codexbd - URL PURPOSE & INTEL TOOL ]              {RESET}")
    print(f"{CYAN}--------------------------------------------------------------------{RESET}")
    print(f"{WHITE}  Brand     : {CYAN}codexbd{RESET}")
    print(f"{WHITE}  Developer : {GREEN}Khokon Talukdar{RESET}")
    print(f"{WHITE}  Usage     : {YELLOW}Paste any URL & press ENTER to analyze purpose{RESET}")
    print(f"{CYAN}===================================================================={RESET}\n")


def normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        return ""
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url
    return url


def detect_category(combined_text: str) -> str:
    text_lower = combined_text.lower()
    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in text_lower:
                    score += 3
            else:
                score += len(re.findall(r"\b" + re.escape(kw) + r"\b", text_lower))
        if score > 0:
            scores[category] = score

    if not scores:
        return "General / Informational Website"
    return max(scores, key=scores.get)


def extract_top_keywords(text: str, limit: int = 6):
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    filtered = [w for w in words if w not in STOPWORDS]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(limit)]


def analyze_url(url: str):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0.0.0 Mobile Safari/537.36"
        )
    }

    print(f"\n{YELLOW}[*] Connecting to: {WHITE}{url}{RESET}")
    start_time = time.time()

    try:
        response = requests.get(url, headers=headers, timeout=12, allow_redirects=True)
        elapsed = round(time.time() - start_time, 2)
    except requests.exceptions.RequestException as e:
        print(f"{RED}[!] Failed to fetch URL: {e}{RESET}")
        return

    final_url = response.url
    status_code = response.status_code
    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else "No Title Found"

    meta_desc = ""
    meta_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    if not meta_tag:
        meta_tag = soup.find("meta", attrs={"property": re.compile("^og:description$", re.I)})
    if meta_tag and meta_tag.get("content"):
        meta_desc = meta_tag["content"].strip()

    h1_tags = [h.get_text(" ", strip=True) for h in soup.find_all("h1") if h.get_text(strip=True)]
    main_heading = h1_tags[0] if h1_tags else "N/A"

    body_text = soup.get_text(" ", strip=True)
    clean_text = re.sub(r"\s+", " ", body_text)
    snippet = clean_text[:260] + ("..." if len(clean_text) > 260 else "")

    combined_for_cat = f"{title} {meta_desc} {main_heading} {clean_text[:1500]}"
    category = detect_category(combined_for_cat)
    keywords = extract_top_keywords(combined_for_cat)
    parsed = urlparse(final_url)

    print(f"{GREEN}[+] Response Received in {elapsed}s (HTTP {status_code}){RESET}")
    print(f"{CYAN}--------------------------------------------------------------------{RESET}")
    print(f"{WHITE}Domain        : {CYAN}{parsed.netloc}{RESET}")
    print(f"{WHITE}Final URL     : {WHITE}{final_url}{RESET}")
    print(f"{WHITE}Page Title    : {GREEN}{title}{RESET}")
    print(f"{WHITE}Likely Purpose: {MAGENTA}{category}{RESET}")
    print(f"{WHITE}Main Heading  : {YELLOW}{main_heading}{RESET}")

    if meta_desc:
        print(f"{WHITE}Meta Summary  : {WHITE}{meta_desc}{RESET}")

    print(f"{WHITE}Key Topics    : {CYAN}{', '.join(keywords) if keywords else 'N/A'}{RESET}")
    print(f"{CYAN}--------------------------------------------------------------------{RESET}")
    print(f"{GREEN}[What This Website Appears To Do]{RESET}")

    if meta_desc:
        print(f"  This site ({parsed.netloc}) focuses on {category.lower()}. Its official")
        print(f"  summary states: \"{meta_desc}\"")
    else:
        print(f"  This site ({parsed.netloc}) appears to belong to the category:")
        print(f"  [{category}] with headline \"{main_heading}\".")

    print(f"\n{YELLOW}[Preview Excerpt]{RESET}")
    print(f"  {snippet}")
    print(f"{CYAN}===================================================================={RESET}\n")


def main():
    while True:
        print_banner()
        raw_input_url = input(f"{GREEN}Paste URL (or type 'exit' to quit) > {RESET}").strip()

        if raw_input_url.lower() in ("exit", "quit", "q"):
            print(f"\n{CYAN}Exiting codexbd URL Inspector — Developed by Khokon Talukdar.{RESET}\n")
            break

        url = normalize_url(raw_input_url)
        if not url:
            print(f"{RED}[!] Please enter a valid URL.{RESET}")
            time.sleep(1.2)
            continue

        analyze_url(url)
        input(f"{YELLOW}Press ENTER to inspect another URL...{RESET}")


if __name__ == "__main__":
    main()
