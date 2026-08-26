"""
robots_checker.py
-----------------
Standalone demonstration of robots.txt compliance and rule parsing.
This file is independent and not linked to any other part of the application.

Key Features:
1. Fetches and parses robots.txt using Python's urllib.robotparser and requests.
2. Supports custom User-Agents with header configuration.
3. Checks whether a target URL is allowed or disallowed before crawling.
4. Identifies crawl delays for polite crawling.
"""

import urllib.robotparser
import urllib.parse
import requests


class RobotsChecker:
    def __init__(self, base_url: str, user_agent: str = "*"):
        """
        Initialize the robots.txt checker for a target website.

        :param base_url: The root/base URL (e.g., 'https://pureportal.coventry.ac.uk')
        :param user_agent: The User-Agent string to evaluate rules against.
        """
        self.base_url = base_url.rstrip('/')
        self.user_agent = user_agent
        self.robots_url = f"{self.base_url}/robots.txt"
        self.rp = urllib.robotparser.RobotFileParser()
        self.is_fetched = False

    def fetch_and_parse(self) -> bool:
        """
        Fetches the robots.txt file (with custom User-Agent headers to handle protected servers)
        and parses the rules.

        :return: True if successfully fetched and parsed, False otherwise.
        """
        print(f"[*] Fetching robots.txt from: {self.robots_url}")
        headers = {
            'User-Agent': self.user_agent if self.user_agent != "*" else 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
        
        try:
            response = requests.get(self.robots_url, headers=headers, timeout=10)
            if response.status_code == 200:
                lines = response.text.splitlines()
                self.rp.parse(lines)
                self.is_fetched = True
                print(f"[OK] Successfully parsed robots.txt ({len(lines)} lines)")
                return True
            else:
                print(f"[WARN] robots.txt returned HTTP status {response.status_code}. Defaulting to urllib fallback...")
                self.rp.set_url(self.robots_url)
                self.rp.read()
                self.is_fetched = True
                return True
        except Exception as e:
            print(f"[ERROR] Could not fetch or parse robots.txt: {e}")
            self.is_fetched = False
            return False

    def is_allowed(self, target_url: str) -> bool:
        """
        Checks whether the crawler is permitted to visit a given URL under robots.txt rules.

        :param target_url: The absolute or relative URL to check.
        :return: True if crawling is permitted, False if disallowed.
        """
        if not self.is_fetched:
            self.fetch_and_parse()

        # Ensure the URL is absolute
        if not target_url.startswith("http"):
            target_url = urllib.parse.urljoin(self.base_url, target_url)

        return self.rp.can_fetch(self.user_agent, target_url)

    def get_crawl_delay(self) -> float:
        """
        Retrieves the crawl delay (in seconds) specified in robots.txt for the User-Agent.

        :return: Delay in seconds (defaults to 1.0s if unspecified).
        """
        if not self.is_fetched:
            self.fetch_and_parse()

        delay = self.rp.crawl_delay(self.user_agent)
        return float(delay) if delay is not None else 1.0


# ==========================================================
# Standalone Execution / Test Demonstration
# ==========================================================
if __name__ == "__main__":
    TARGET_BASE = "https://pureportal.coventry.ac.uk"
    USER_AGENT = "Mozilla/5.0 (compatible; MyIRCourseworkBot/1.0)"

    print("=" * 65)
    print("STANDALONE DEMONSTRATION: robots.txt Compliance & Parsing")
    print("=" * 65)

    # 1. Initialize Checker
    checker = RobotsChecker(base_url=TARGET_BASE, user_agent=USER_AGENT)

    # 2. Fetch and Parse rules
    checker.fetch_and_parse()

    # 3. Check Crawl Delay
    delay = checker.get_crawl_delay()
    print(f"[*] Suggested Crawl Delay: {delay} second(s)")

    # 4. Test URLs against robots.txt rules
    test_urls = [
        "https://pureportal.coventry.ac.uk/en/organisations/centre-for-healthcare-and-community-transformation",
        "https://pureportal.coventry.ac.uk/en/organisations/centre-for-healthcare-and-community-transformation/publications/",
        "https://pureportal.coventry.ac.uk/en/organisations/centre-for-healthcare-and-community-transformation/persons/",
        "https://pureportal.coventry.ac.uk/admin/",
        "https://pureportal.coventry.ac.uk/login/",
        "https://pureportal.coventry.ac.uk/ws/"
    ]

    print("\n" + "-" * 65)
    print("Crawl Permission Verification:")
    print("-" * 65)

    for url in test_urls:
        allowed = checker.is_allowed(url)
        status = "[ALLOWED]" if allowed else "[DISALLOWED]"
        print(f"URL   : {url}")
        print(f"Status: {status}\n")

    print("=" * 65)
