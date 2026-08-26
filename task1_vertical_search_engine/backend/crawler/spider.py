import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
from database.mongo import db

class PurePortalCrawler:
    def __init__(self):
        # Base seed URL for the specific centre
        self.base_url = "https://pureportal.coventry.ac.uk/en/organisations/centre-for-healthcare-and-community-transformation"
        self.publications_url = f"{self.base_url}/publications/?format=rss"
        self.persons_url = f"{self.base_url}/persons/?format=rss"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/rss+xml, application/xml, text/xml, */*'
        }
        self.outputs_found = 0
        self.profiles_found = 0

    def start_crawl(self):
        print(f"[{datetime.now()}] Starting crawl for {self.base_url}")
        start_time = time.time()
        
        self.crawl_profiles()
        self.crawl_publications()
        
        end_time = time.time()
        duration = end_time - start_time
        
        db.log_crawl_run(duration, self.outputs_found, self.profiles_found)
        print(f"[{datetime.now()}] Crawl completed in {duration:.2f} seconds. Found {self.outputs_found} outputs and {self.profiles_found} profiles.")

    def get_max_pages(self, url):
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return 1
            soup = BeautifulSoup(response.content, 'html.parser')
            # pureportal typically uses a nav structure for pagination
            # We'll just look for pagination links or default to iterating until 404/no results
            pagination = soup.select('nav.pages ul li a')
            if pagination:
                try:
                    # Usually the last number is the max page
                    return int(pagination[-2].text.strip())
                except:
                    pass
            return 1 # Default to 1 if we can't find pagination
        except Exception as e:
            print(f"Error getting max pages for {url}: {e}")
            return 1

    def crawl_profiles(self):
        page = 0
        while True:
            url = f"{self.persons_url}&page={page}"
            try:
                response = requests.get(url, headers=self.headers, timeout=15)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'xml')
                    items = soup.find_all('item')
                    
                    if not items:
                        break # No more results
                        
                    for item in items:
                        name = item.title.text if item.title else "Unknown"
                        profile_url = item.link.text if item.link else ""
                        
                        profile_data = {
                            "name": name,
                            "profile_url": profile_url,
                            "crawl_timestamp": datetime.now()
                        }
                        db.save_profile(profile_data)
                        self.profiles_found += 1
                        
                    page += 1
                    time.sleep(1)
                else:
                    print(f"Failed to fetch profiles RSS page {page}: HTTP {response.status_code}")
                    break
            except Exception as e:
                print(f"Error crawling profiles page {page}: {e}")
                break

    def crawl_publications(self):
        page = 0
        while True:
            url = f"{self.publications_url}&page={page}"
            try:
                response = requests.get(url, headers=self.headers, timeout=15)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'xml')
                    items = soup.find_all('item')
                    
                    if not items:
                        break # No more results
                        
                    for item in items:
                        title = item.title.text if item.title else "Unknown Title"
                        document_url = item.link.text if item.link else ""
                        pub_date = item.pubDate.text if item.pubDate else "Unknown Date"
                        
                        # Try to extract plain text from the HTML description CDATA
                        description_html = item.description.text if item.description else ""
                        desc_soup = BeautifulSoup(description_html, 'html.parser')
                        full_text_snippet = desc_soup.text.strip()
                        
                        authors = []
                        profile_urls = []
                        
                        # First, build a map of author names to their profile URLs
                        author_links = {}
                        for a_tag in desc_soup.find_all('a', class_='link person'):
                            span = a_tag.find('span')
                            if span:
                                author_links[span.text.strip()] = a_tag.get('href', '')
                        
                        # Now, extract the raw text containing all authors
                        # It is located between the h3 (title) and the span.date
                        h3 = desc_soup.find('h3')
                        date_span = desc_soup.find('span', class_='date')
                        
                        if h3 and date_span:
                            current = h3.next_sibling
                            raw_author_text = ''
                            while current and current != date_span:
                                raw_author_text += current.text if current.name else str(current)
                                current = current.next_sibling
                                
                            # Clean up and split by dot followed by comma or ampersand
                            import re
                            cleaned_text = raw_author_text.strip().rstrip(',')
                            parsed_authors = re.split(r'(?<=\.)\s*(?:,|&)\s*', cleaned_text)
                            
                            for pa in parsed_authors:
                                pa = pa.strip()
                                if pa:
                                    authors.append(pa)
                                    profile_urls.append(author_links.get(pa, None))
                        
                        if not authors:
                            # Ultimate fallback if structure is unexpected
                            author_spans = desc_soup.find_all('span', class_='person')
                            for span in author_spans:
                                authors.append(span.text.strip())
                                profile_urls.append(author_links.get(span.text.strip(), None))
                                
                        searchable_text = f"{title} {' '.join(authors)} {pub_date} {full_text_snippet}"
                        
                        output_data = {
                            "title": title,
                            "authors": authors,
                            "document_url": document_url,
                            "profile_urls": profile_urls,
                            "publication_date": pub_date,
                            "searchable_text": searchable_text,
                            "crawl_timestamp": datetime.now()
                        }
                        db.save_research_output(output_data)
                        self.outputs_found += 1
                    
                    page += 1
                    time.sleep(1)
                else:
                    print(f"Failed to fetch publications RSS page {page}: HTTP {response.status_code}")
                    break
            except Exception as e:
                print(f"Error crawling publications page {page}: {e}")
                break

if __name__ == "__main__":
    crawler = PurePortalCrawler()
    crawler.start_crawl()
