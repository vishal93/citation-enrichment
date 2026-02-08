"""Enrich citations with CrossRef API as fallback."""

import pandas as pd
import requests
import time
import argparse
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import CROSSREF_DELAY, BATCH_SIZE, CROSSREF_API


def search_crossref(title):
    """Search CrossRef for paper."""
    params = {'query.title': title, 'rows': 1}
    headers = {'User-Agent': 'CitationEnrichment/1.0 (mailto:your@email.com)'}
    
    try:
        resp = requests.get(CROSSREF_API, params=params, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('message', {}).get('items'):
                return data['message']['items'][0]
    except Exception as e:
        print(f"Error: {e}")
    return None


def extract_affiliations_crossref(paper, authors_to_match):
    """Extract affiliations from CrossRef data."""
    enriched = {}
    paper_authors = paper.get('author', [])
    
    for author_name in authors_to_match:
        for author in paper_authors:
            given = author.get('given', '')
            family = author.get('family', '')
            full_name = f"{given} {family}".lower()
            
            if author_name.lower() in full_name or full_name in author_name.lower():
                affiliations = author.get('affiliation', [])
                if affiliations:
                    affiliation = affiliations[0].get('name', '')
                    enriched[author_name] = affiliation
                    break
    
    return enriched


def enrich_with_crossref(input_file, output_file):
    """Enrich missing affiliations with CrossRef."""
    df = pd.read_csv(input_file)
    
    missing = df[df['Affiliation'].isna() | (df['Affiliation'] == '')]
    papers = missing.groupby('Citing Paper')['Author Name'].apply(list).to_dict()
    
    print(f"Papers needing CrossRef enrichment: {len(papers)}\n")
    
    updates = 0
    
    for idx, (paper_title, authors) in enumerate(papers.items(), 1):
        print(f"[{idx}/{len(papers)}] {paper_title[:70]}")
        
        paper = search_crossref(paper_title)
        if paper:
            enriched = extract_affiliations_crossref(paper, authors)
            
            for author_name, affiliation in enriched.items():
                mask = (df['Citing Paper'] == paper_title) & (df['Author Name'] == author_name)
                df.loc[mask, 'Affiliation'] = affiliation
                updates += 1
            
            print(f"  ✓ Updated {len(enriched)}/{len(authors)}")
        else:
            print(f"  ✗ Not found")
        
        if idx % BATCH_SIZE == 0:
            df.to_csv(output_file, index=False)
            total = len(df)
            with_aff = len(df[df['Affiliation'].notna() & (df['Affiliation'] != '')])
            print(f"\n📊 Progress: {with_aff}/{total} ({with_aff/total*100:.1f}%)\n")
        
        time.sleep(CROSSREF_DELAY)
    
    df.to_csv(output_file, index=False)
    total = len(df)
    with_aff = len(df[df['Affiliation'].notna() & (df['Affiliation'] != '')])
    print(f"\n✅ Complete: {with_aff}/{total} ({with_aff/total*100:.1f}%) | +{updates} new")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Enrich with CrossRef')
    parser.add_argument('--input', required=True, help='Input CSV')
    parser.add_argument('--output', required=True, help='Output CSV')
    args = parser.parse_args()
    
    enrich_with_crossref(args.input, args.output)
