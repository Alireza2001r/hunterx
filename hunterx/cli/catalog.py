"""
Single source of truth for module names and help examples.
"""

from __future__ import annotations

# name, description, dependency, example arguments
MODULES: list[tuple[str, str, str, str]] = [
    ("dns", "DNS records", "", "-p dns"),
    ("http", "Headers, cookies, CORS, technologies", "", "-p http"),
    ("subdomain", "Subdomain discovery", "", "-p subdomain"),
    ("crawler", "Links, robots.txt, sitemap", "", "-p crawler --depth 3"),
    ("directory", "Path discovery", "", "-p directory -x php,bak"),
    ("portscanner", "TCP port scan", "", "-p portscanner -P 1-1000"),
    ("tls", "Certificate checks", "", "-p tls"),
    ("javascript", "Endpoints and secrets in JS", "crawler", "-p javascript"),
    ("takeover", "Subdomain takeover detection", "subdomain", "-p takeover"),
    ("params", "Parameter extraction", "crawler", "-p params"),
    ("patch-diff-analyzer", "GitHub security patch analysis", "crawler",
     "-p patch-diff-analyzer --repo owner/name"),
]

NAMES = [module[0] for module in MODULES]

# section -> (what it does, command)
SCAN_EXAMPLES: dict[str, list[tuple[str, str]]] = {
    "Getting started": [
        ("Run every module", "hunterx scan example.com"),
        ("Run selected modules", "hunterx scan example.com -p dns,http,tls"),
        ("Skip slow modules", "hunterx scan example.com -e portscanner,directory"),
        ("Ignore saved results", "hunterx scan example.com --fresh"),
    ],
    "Recon workflows": [
        ("Subdomains + takeover", "hunterx scan example.com -p subdomain,takeover"),
        ("JS and parameters", "hunterx scan example.com -p crawler,javascript,params"),
        ("Deeper crawl", "hunterx scan example.com -p crawler --depth 3 --max-pages 500"),
    ],
    "Directory and ports": [
        ("Custom wordlist", "hunterx scan example.com -p directory --wordlist wordlists/common.txt"),
        ("With extensions", "hunterx scan example.com -p directory -x php,bak,old --dir-threads 20"),
        ("Selected ports", "hunterx scan example.com -p portscanner -P 22,80,443"),
        ("Port range", "hunterx scan example.com -p portscanner -P 1-1000"),
        ("All ports", "hunterx scan example.com -p portscanner -P -"),
    ],
    "Network control": [
        ("Respect program limits", "hunterx scan example.com -p crawler --rate-limit 5 --threads 5"),
        ("Send through Burp", "hunterx scan example.com -p http --proxy http://127.0.0.1:8080 -k"),
        ("Authenticated scan", 'hunterx scan example.com -p crawler -H "Cookie: session=abc"'),
        ("Program identification", 'hunterx scan example.com -H "X-Bug-Bounty: your-handle"'),
        ("Slow target", "hunterx scan example.com --timeout 20 --retries 5"),
        ("Other HTTP method", "hunterx scan example.com -p http -X OPTIONS"),
    ],
    "Patch diff": [
        ("Auto-discover repo", "hunterx scan example.com -p patch-diff-analyzer"),
        ("Specific pull request", "hunterx scan example.com -p patch-diff-analyzer --repo owner/name --pr 4821"),
        ("Specific commit", "hunterx scan example.com -p patch-diff-analyzer --repo owner/name --commit a1b2c3d"),
    ],
    "Reports": [
        ("JSON report", "hunterx scan example.com -o report.json"),
        ("Markdown report", "hunterx scan example.com -o report.md --no-banner"),
    ],
}

MAIN_EXAMPLES: dict[str, list[tuple[str, str]]] = {
    "Quick start": [
        ("Full scan", "hunterx scan example.com"),
        ("Selected modules", "hunterx scan example.com -p subdomain,takeover"),
        ("Polite scan", "hunterx scan example.com --rate-limit 5 --threads 5"),
        ("Save a report", "hunterx scan example.com -o report.md"),
        ("List modules", "hunterx modules"),
        ("All scan options", "hunterx scan -h"),
    ],
}