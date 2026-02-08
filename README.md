# Citation Enrichment Pipeline

A multi-source pipeline for enriching academic citation data with author affiliations using OpenAlex, CrossRef, Semantic Scholar, and Scholarly APIs.

## Overview

This toolkit enriches citation data by:
- Extracting author affiliations from multiple academic APIs
- Using a cascading fallback strategy to maximize coverage
- Merging with existing detailed citation data
- Providing incremental progress saving and resumability

## Features

- **Multi-source enrichment**: OpenAlex (primary), CrossRef, Semantic Scholar, Scholarly (fallback)
- **Incremental processing**: Saves progress after each batch
- **Fuzzy matching**: Handles variations in paper titles and author names
- **Rate limit handling**: Built-in delays and exponential backoff
- **High coverage**: Achieved 56.9% affiliation coverage on 1,291 authors

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Enrich with OpenAlex (Primary)

```bash
python src/enrich_openalex.py --input data/citations.csv --output output/enriched.csv
```

### 2. Add CrossRef Data (Fallback)

```bash
python src/enrich_crossref.py --input output/enriched.csv --output output/enriched_crossref.csv
```

### 3. Merge with Detailed Data

```bash
python src/merge_detailed.py --enriched output/enriched_crossref.csv --detailed data/detailed_citations.csv --output output/final.csv
```

## Pipeline Architecture

```
Input Citations
    ↓
OpenAlex API (47% coverage)
    ↓
CrossRef API (+5% coverage)
    ↓
Semantic Scholar API (fallback)
    ↓
Merge with Manual Data (+10% coverage)
    ↓
Final Dataset (56.9% coverage)
```

## Data Format

### Input Format
```csv
Citing Paper,Author Name,Year,Venue
"Paper Title",John Doe,2024,Conference
```

### Output Format
```csv
Citing Paper,Author Name,Affiliation,Country,Year,Venue,Source
"Paper Title",John Doe,Stanford University,US,2024,Conference,OpenAlex
```

## Scripts

| Script | Purpose | Coverage Gain |
|--------|---------|---------------|
| `enrich_openalex.py` | Primary enrichment via OpenAlex | ~47% |
| `enrich_crossref.py` | Fallback via CrossRef | ~5% |
| `enrich_semantic.py` | Fallback via Semantic Scholar | Variable |
| `merge_detailed.py` | Merge with manual data | ~10% |

## Configuration

Edit `config.py` to customize:
- Batch sizes
- API delays
- Rate limit handling
- Output paths

## Results

On a dataset of 1,291 authors from 136 papers:
- **Initial coverage**: 0%
- **After OpenAlex**: 47.2% (609 authors)
- **After CrossRef**: 51.8% (669 authors)
- **After merge**: 56.9% (734 authors)

## API Rate Limits

| API | Free Tier Limit | Recommended Delay |
|-----|----------------|-------------------|
| OpenAlex | No limit | 1s |
| CrossRef | Polite pool | 1s |
| Semantic Scholar | 100 req/5min | 3-5s |
| Scholarly | Variable (CAPTCHA) | 5-10s |

## Troubleshooting

### Rate Limit Errors (429)
- Increase delays in config
- Use exponential backoff
- Register for API keys

### Low Coverage
- Check paper title formatting
- Verify author name matching
- Try multiple APIs in sequence

### CAPTCHA Issues (Scholarly)
- Use Selenium with manual solving
- Switch to other APIs
- Reduce request frequency

## Citation

If you use this tool, please cite:
```bibtex
@software{citation_enrichment_2024,
  title={Citation Enrichment Pipeline},
  author={Your Name},
  year={2024},
  url={https://github.com/yourusername/citation-enrichment}
}
```

## License

MIT License

## Acknowledgments

- OpenAlex API for comprehensive academic data
- CrossRef for DOI-based metadata
- Semantic Scholar for ML paper coverage
- Inspired by [CitationMap](https://github.com/ChenLiu-1996/CitationMap)
