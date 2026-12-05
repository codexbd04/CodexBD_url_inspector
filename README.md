# CodexBD URL Purpose Analyzer

**CodexBD URL Purpose Analyzer** is a Python CLI tool that inspects a URL's title, metadata, headings, and page content to identify its likely category, key topics, and overall purpose before you browse.

## Features

- **Website Purpose & Category Detection:** Automatically classifies target URLs into categories such as *AI / Machine Learning & Developer Tools*, *E-Commerce / Online Store*, *News / Media / Blog*, *Video / Streaming / Entertainment*, *Education / Docs / Learning*, *Social / Community / Forum*, or *General / Informational Website*.
- **Metadata & Content Extraction:** Retrieves the final resolved URL, HTTP status code, response time, `<title>`, meta/OpenGraph description, primary `<h1>` heading, and a clean text preview snippet.
- **Top Keyword Analysis:** Filters out common stopwords and extracts the most frequent relevant keywords (`Key Topics`) from the page.
- **Termux-Friendly Cyberpunk CLI:** Clean ANSI-colored terminal interface designed for Android Termux and standard desktop terminals.

## Requirements

- Python 3.7+
- `requests`
- `beautifulsoup4`

## Installation & Usage

### Termux (Android)

```bash
pkg update -y && pkg upgrade -y
pkg install -y git python
git clone https://github.com/codexbd04/CodexBD_url_inspector.py.git
cd CodexBD_url_inspector.py
pip install -r requirements.txt
python CodexBD_url_inspector.py
