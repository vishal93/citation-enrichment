"""Enrich citations with author affiliations using OpenAlex API."""

import pandas as pd
import requests
import time
import argparse
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import OPENALEX_DELAY, BATCH_SIZE, OPENALEX_API


def search_paper(title):
    """Search for paper in OpenAlex."""
    params = {'search': title, 'per_page': 1}
    try:
        resp = requests.get(OPENALEX_API, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('results'):
                return data['results'][0]
    except Exception as e:
        print(f"Error: {e}")
    return None


def extract_affiliations(paper, authors_to_match):
    """Extract affiliations for specific authors."""
    enriched = {}
    paper_authors = paper.get('authorships', [])
    
    for author_name in authors_to_match:
        for authorship in paper_authors:
            author = authorship.get('author', {})
            author_display = author.get('display_name', '')
            
            # Fuzzy name matching
            if author_name.lower() in author_display.lower():
                institutions = authorship.get('institutions', [])
                if institutions:
                    inst = institutions[0]
                    affiliation = inst.get('display_name', '')
                    country = inst.get('country_code', '')
                    enriched[author_name] = {'affiliation': affiliation, 'country': country}
                    break
    
    return enriched


def enrich_citations(input_file, output_file):
    """Main enrichment function."""
    df = pd.read_csv(input_file)
    
    # Find papers without affiliations
    missing = df[df['Affiliation'].isna() | (df['Affiliation'] == '')]
    papers = missing.groupby('Citing Paper')['Author Name'].apply(list).to_dict()
    
    print(f"Papers to enrich: {len(papers)}")
    print(f"Authors without affiliations: {len(missing)}\n")
    
    updates = 0
    
    for idx, (paper_title, authors) in enumerate(papers.items(), 1):
        print(f"[{idx}/{len(papers)}] {paper_title[:70]}")
        
        paper = search_paper(paper_title)
        if paper:
            enriched = extract_affiliations(paper, authors)
            
            for author_name, data in enriched.items():
                mask = (df['Citing Paper'] == paper_title) & (df['Author Name'] == author_name)
                df.loc[mask, 'Affiliation'] = data['affiliation']
                df.loc[mask, 'Country'] = data['country']
                updates += 1
            
            print(f"  ✓ Updated {len(enriched)}/{len(authors)}")
        else:
            print(f"  ✗ Not found")
        
        # Save progress
        if idx % BATCH_SIZE == 0:
            df.to_csv(output_file, index=False)
            total = len(df)
            with_aff = len(df[df['Affiliation'].notna() & (df['Affiliation'] != '')])
            print(f"\n📊 Progress: {with_aff}/{total} ({with_aff/total*100:.1f}%) | +{updates}\n")
        
        time.sleep(OPENALEX_DELAY)
    
    # Final save
    df.to_csv(output_file, index=False)
    total = len(df)
    with_aff = len(df[df['Affiliation'].notna() & (df['Affiliation'] != '')])
    
    print(f"\n✅ Complete: {with_aff}/{total} ({with_aff/total*100:.1f}%) | +{updates} new")
    print(f"Saved to: {output_file}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Enrich citations with OpenAlex')
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--output', required=True, help='Output CSV file')
    args = parser.parse_args()
    
    enrich_citations(args.input, args.output)
