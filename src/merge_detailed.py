"""Merge API-enriched data with detailed manual citation data."""

import pandas as pd
import argparse
from difflib import SequenceMatcher


def fuzzy_match(str1, str2, threshold=0.8):
    """Fuzzy string matching."""
    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio() >= threshold


def merge_with_detailed(enriched_file, detailed_file, output_file):
    """Merge enriched data with detailed manual data."""
    df_enriched = pd.read_csv(enriched_file)
    df_detailed = pd.read_csv(detailed_file)
    
    print(f"Enriched data: {len(df_enriched)} rows")
    print(f"Detailed data: {len(df_detailed)} rows\n")
    
    updates = 0
    
    # For each row in enriched without affiliation
    missing = df_enriched[df_enriched['Affiliation'].isna() | (df_enriched['Affiliation'] == '')]
    
    for idx, row in missing.iterrows():
        paper_title = row['Citing Paper']
        author_name = row['Author Name']
        
        # Find matching paper in detailed data
        for _, detailed_row in df_detailed.iterrows():
            if fuzzy_match(paper_title, detailed_row['Citing Paper']):
                # Check if author matches
                if fuzzy_match(author_name, detailed_row['Author Name'], threshold=0.7):
                    if pd.notna(detailed_row.get('Affiliation')):
                        df_enriched.at[idx, 'Affiliation'] = detailed_row['Affiliation']
                        if pd.notna(detailed_row.get('Country')):
                            df_enriched.at[idx, 'Country'] = detailed_row['Country']
                        updates += 1
                        break
    
    df_enriched.to_csv(output_file, index=False)
    
    total = len(df_enriched)
    with_aff = len(df_enriched[df_enriched['Affiliation'].notna() & (df_enriched['Affiliation'] != '')])
    
    print(f"✅ Merged: {with_aff}/{total} ({with_aff/total*100:.1f}%) | +{updates} from detailed data")
    print(f"Saved to: {output_file}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Merge with detailed data')
    parser.add_argument('--enriched', required=True, help='Enriched CSV file')
    parser.add_argument('--detailed', required=True, help='Detailed CSV file')
    parser.add_argument('--output', required=True, help='Output CSV file')
    args = parser.parse_args()
    
    merge_with_detailed(args.enriched, args.detailed, args.output)
