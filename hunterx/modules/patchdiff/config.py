"""
Patch Diff Analyzer - Default Constants
"""

from __future__ import annotations

DEFAULT_EXTENSIONS = [
    "py", "js", "ts", "jsx", "tsx", "php", "java",
    "go", "rb", "c", "cpp", "h", "cs", "kt", "scala",
]

RISKY_KEYWORDS = [
    "eval(",
    "exec(",
    "os.system(",
    "subprocess.",
    "pickle.loads(",
    "yaml.load(",
    "marshal.loads(",
    "innerHTML",
    "document.write(",
    "dangerouslySetInnerHTML",
    "child_process.exec(",
    "Runtime.getRuntime().exec(",
    "ObjectInputStream",
    "unserialize(",
    "md5(",
    "sha1(",
    "verify=False",
    "_create_unverified_context",
    "String.format(",
    "createStatement(",
    "Runtime.exec(",
]

SECURITY_COMMIT_KEYWORDS = [
    "cve-",
    "security",
    "vulnerab",
    "xss",
    "sqli",
    "sql injection",
    "rce",
    "remote code execution",
    "csrf",
    "ssrf",
    "xxe",
    "path traversal",
    "directory traversal",
    "command injection",
    "privilege escalation",
    "auth bypass",
    "authentication bypass",
    "sanitiz",
    "unsafe deserialization",
    "exploit",
    "cwe-",
]