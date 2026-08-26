import csv
import os
import requests
from bs4 import BeautifulSoup
import time

def scrape_guardian_category(category_name, base_urls, target_count=110):
    print(f"Scraping {category_name} from The Guardian...")
    articles = []
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    for base_url in base_urls:
        if len(articles) >= target_count:
            break
            
        page = 1
        while len(articles) < target_count:
            print(f"  Fetching page {page} from {base_url}...")
            url = f"{base_url}?page={page}"
            try:
                response = requests.get(url, headers=headers)
                if response.status_code != 200:
                    print(f"  Failed to fetch page {page}. Status: {response.status_code}")
                    break
                    
                soup = BeautifulSoup(response.content, 'html.parser')
                # The Guardian uses 'data-link-name="article"' for article links
                links = soup.find_all('a', {'data-link-name': 'article'})
                
                if not links:
                    print("  No more links found.")
                    break
                    
                for link in links:
                    href = link.get('href')
                    if href:
                        if href.startswith('/'):
                            href = f"https://www.theguardian.com{href}"
                            
                        if href not in [a['url'] for a in articles] and "/video/" not in href and "/audio/" not in href and "/gallery/" not in href:
                            
                            # Fetch article content
                            try:
                                art_res = requests.get(href, headers=headers)
                                if art_res.status_code == 200:
                                    art_soup = BeautifulSoup(art_res.content, 'html.parser')
                                    # The Guardian article body is usually within paragraphs
                                    paragraphs = art_soup.find_all('p')
                                    # Filter out short paragraphs and join
                                    text = " ".join([p.get_text().strip() for p in paragraphs if len(p.get_text().split()) > 5])
                                    
                                    if len(text.split()) > 50: # Only keep substantial articles
                                        articles.append({
                                            "category": category_name,
                                            "url": href,
                                            "content": text
                                        })
                                        print(f"    Scraped {len(articles)}/{target_count}: {href.split('/')[-1][:30]}...")
                                        
                                        if len(articles) >= target_count:
                                            break
                            except Exception as e:
                                print(f"    Error scraping {href}: {e}")
                                
                            time.sleep(0.1) # Faster scraping
                            
            except Exception as e:
                print(f"  Error fetching page {page}: {e}")
                break
                
            page += 1
        
    return articles

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(base_dir, 'dataset.csv')
    
    categories = {
        "Economics": [
            "https://www.theguardian.com/business/economics",
            "https://www.theguardian.com/business",
            "https://www.theguardian.com/uk/business"
        ],
        "Politics": [
            "https://www.theguardian.com/politics",
            "https://www.theguardian.com/uk-news",
            "https://www.theguardian.com/politics/foreignpolicy",
            "https://www.theguardian.com/law"
        ],
        "Entertainment": [
            "https://www.theguardian.com/tv-and-radio",
            "https://www.theguardian.com/film",
            "https://www.theguardian.com/music",
            "https://www.theguardian.com/culture"
        ]
    }
    
    all_data = []
    for cat, urls in categories.items():
        cat_data = scrape_guardian_category(cat, urls, target_count=200)
        all_data.extend(cat_data)
        
    print(f"\nTotal articles scraped: {len(all_data)}")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['category', 'content'])
        for item in all_data:
            writer.writerow([item['category'], item['content']])
            
    print(f"Dataset successfully saved to {output_file}")
