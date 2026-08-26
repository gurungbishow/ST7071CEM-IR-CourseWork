from database.mongo import db
from datetime import datetime

def seed_synthetic_data():
    print("Seeding synthetic data for demonstration (due to PurePortal 403 WAF blocks)...")
    
    # Mock Profiles
    profiles = [
        {"name": "Dr. Alice Smith", "profile_url": "https://pureportal.coventry.ac.uk/en/persons/alice-smith", "crawl_timestamp": datetime.now()},
        {"name": "Prof. Bob Jones", "profile_url": "https://pureportal.coventry.ac.uk/en/persons/bob-jones", "crawl_timestamp": datetime.now()},
        {"name": "Dr. Carol White", "profile_url": "https://pureportal.coventry.ac.uk/en/persons/carol-white", "crawl_timestamp": datetime.now()}
    ]
    for p in profiles:
        db.save_profile(p)
        
    # Mock Research Outputs
    outputs = [
        {
            "title": "Machine Learning for Healthcare Transformation",
            "authors": ["Dr. Alice Smith", "Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/ml-healthcare",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/alice-smith", "https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "10 Oct 2023",
            "searchable_text": "Machine Learning for Healthcare Transformation Dr. Alice Smith Prof. Bob Jones 10 Oct 2023",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Community Health Interventions using Artificial Intelligence",
            "authors": ["Dr. Carol White"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/ai-community-health",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/carol-white"],
            "publication_date": "15 Jan 2024",
            "searchable_text": "Community Health Interventions using Artificial Intelligence Dr. Carol White 15 Jan 2024",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Deep Learning Models in Medical Diagnosis",
            "authors": ["Dr. Alice Smith"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/deep-learning-diagnosis",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/alice-smith"],
            "publication_date": "20 Nov 2022",
            "searchable_text": "Deep Learning Models in Medical Diagnosis Dr. Alice Smith 20 Nov 2022",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Information Retrieval Systems for Clinical Data",
            "authors": ["Prof. Bob Jones", "Dr. Carol White"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/ir-clinical-data",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/bob-jones", "https://pureportal.coventry.ac.uk/en/persons/carol-white"],
            "publication_date": "05 Mar 2023",
            "searchable_text": "Information Retrieval Systems for Clinical Data Prof. Bob Jones Dr. Carol White 05 Mar 2023",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "A Review of Neural Networks in Cardiology",
            "authors": ["Dr. Alice Smith", "Dr. Carol White"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/nn-cardiology",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/alice-smith", "https://pureportal.coventry.ac.uk/en/persons/carol-white"],
            "publication_date": "12 Aug 2023",
            "searchable_text": "A Review of Neural Networks in Cardiology Dr. Alice Smith Dr. Carol White 12 Aug 2023",
            "crawl_timestamp": datetime.now()
        },
        # Add 7 more to easily test pagination (total 12)
        {
            "title": "Evaluating Machine Learning Bias in Patient Care",
            "authors": ["Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/ml-bias",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "01 Feb 2024",
            "searchable_text": "Evaluating Machine Learning Bias in Patient Care Prof. Bob Jones 01 Feb 2024",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Data Privacy in Healthcare Databases",
            "authors": ["Dr. Alice Smith"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/data-privacy",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/alice-smith"],
            "publication_date": "18 Dec 2023",
            "searchable_text": "Data Privacy in Healthcare Databases Dr. Alice Smith 18 Dec 2023",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Advanced NLP for Electronic Health Records",
            "authors": ["Dr. Carol White", "Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/nlp-ehr",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/carol-white", "https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "22 May 2023",
            "searchable_text": "Advanced NLP for Electronic Health Records Dr. Carol White Prof. Bob Jones 22 May 2023",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Public Health Surveillance using Web Search Data",
            "authors": ["Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/health-surveillance",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "30 Sep 2022",
            "searchable_text": "Public Health Surveillance using Web Search Data Prof. Bob Jones 30 Sep 2022",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Ethics of Artificial Intelligence in Medicine",
            "authors": ["Dr. Alice Smith", "Dr. Carol White", "Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/ethics-ai-medicine",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/alice-smith", "https://pureportal.coventry.ac.uk/en/persons/carol-white", "https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "14 Apr 2024",
            "searchable_text": "Ethics of Artificial Intelligence in Medicine Dr. Alice Smith Dr. Carol White Prof. Bob Jones 14 Apr 2024",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Vector Space Models for Medical Literature",
            "authors": ["Dr. Carol White"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/vsm-medical",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/carol-white"],
            "publication_date": "09 Jul 2023",
            "searchable_text": "Vector Space Models for Medical Literature Dr. Carol White 09 Jul 2023",
            "crawl_timestamp": datetime.now()
        },
        {
            "title": "Clustering Techniques for Medical Text",
            "authors": ["Prof. Bob Jones"],
            "document_url": "https://pureportal.coventry.ac.uk/en/publications/clustering-medical",
            "profile_urls": ["https://pureportal.coventry.ac.uk/en/persons/bob-jones"],
            "publication_date": "27 Jan 2023",
            "searchable_text": "Clustering Techniques for Medical Text Prof. Bob Jones 27 Jan 2023",
            "crawl_timestamp": datetime.now()
        }
    ]
    for o in outputs:
        db.save_research_output(o)

    db.log_crawl_run(1.5, len(outputs), len(profiles))
    print(f"Successfully seeded {len(outputs)} research outputs and {len(profiles)} profiles.")

if __name__ == "__main__":
    seed_synthetic_data()
