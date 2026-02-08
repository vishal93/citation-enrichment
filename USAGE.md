# Usage Guide

## Step-by-Step Tutorial

### 1. Prepare Your Data

Your input CSV should have these columns:
- `Citing Paper`: Paper title
- `Author Name`: Author name
- `Year`: Publication year (optional)
- `Venue`: Conference/journal (optional)

Example:
```csv
Citing Paper,Author Name,Year,Venue
"Deep Learning for Vision",John Doe,2024,CVPR
```

### 2. Run OpenAlex Enrichment

```bash
python src/enrich_openalex.py \
  --input data/citations.csv \
  --output output/step1_openalex.csv
```

Expected output:
- ~47% coverage
- Runtime: ~5-10 minutes for 100 papers

### 3. Add CrossRef Data

```bash
python src/enrich_crossref.py \
  --input output/step1_openalex.csv \
  --output output/step2_crossref.csv
```

Expected output:
- Additional ~5% coverage
- Runtime: ~3-5 minutes

### 4. Merge with Manual Data (Optional)

If you have manually collected data:

```bash
python src/merge_detailed.py \
  --enriched output/step2_crossref.csv \
  --detailed data/manual_citations.csv \
  --output output/final.csv
```

## Advanced Usage

### Custom Configuration

Edit `config.py` to adjust:

```python
BATCH_SIZE = 10  # Save every 10 papers
OPENALEX_DELAY = 2.0  # Slower requests
FUZZY_THRESHOLD = 0.85  # Stricter matching
```

### Resume from Interruption

The scripts save progress automatically. To resume:
1. Use the last saved output file as input
2. The script will skip already enriched papers

### Batch Processing

For large datasets (>1000 papers):

```bash
# Split into batches
split -l 100 data/large_dataset.csv data/batch_

# Process each batch
for file in data/batch_*; do
  python src/enrich_openalex.py --input $file --output output/$(basename $file)
done

# Combine results
cat output/batch_* > output/combined.csv
```

## Troubleshooting

### Low Match Rate

**Problem**: Few papers found in APIs

**Solutions**:
- Check paper title formatting (remove special characters)
- Try alternative title formats
- Verify publication year

### Rate Limit Errors

**Problem**: 429 errors from APIs

**Solutions**:
- Increase delays in `config.py`
- Use API keys (Semantic Scholar)
- Process in smaller batches

### Memory Issues

**Problem**: Out of memory with large datasets

**Solutions**:
- Process in batches
- Use chunked reading: `pd.read_csv(chunksize=1000)`
- Reduce `BATCH_SIZE`

## Performance Tips

1. **Start with OpenAlex**: Best coverage and no rate limits
2. **Use CrossRef for DOI-based papers**: Good for journal articles
3. **Save Scholarly for last**: Slowest due to CAPTCHA
4. **Run overnight**: For datasets >500 papers

## Output Analysis

Check your results:

```python
import pandas as pd

df = pd.read_csv('output/final.csv')

# Coverage statistics
total = len(df)
with_aff = len(df[df['Affiliation'].notna()])
print(f"Coverage: {with_aff/total*100:.1f}%")

# Top affiliations
print(df['Affiliation'].value_counts().head(10))

# Coverage by year
print(df.groupby('Year')['Affiliation'].apply(lambda x: x.notna().sum()))
```
