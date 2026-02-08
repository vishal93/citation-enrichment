"""Configuration for citation enrichment pipeline."""

# API Settings
OPENALEX_DELAY = 1.0  # seconds between requests
CROSSREF_DELAY = 1.0
SEMANTIC_DELAY = 3.0
SCHOLARLY_DELAY = 5.0

# Batch Settings
BATCH_SIZE = 5  # Save progress every N papers
MAX_RETRIES = 3
RETRY_BACKOFF = 2  # Exponential backoff multiplier

# Matching Settings
FUZZY_THRESHOLD = 0.8  # Title matching threshold (0-1)
AUTHOR_MATCH_THRESHOLD = 0.7

# Output Settings
SAVE_INTERMEDIATE = True
VERBOSE = True

# API Endpoints
OPENALEX_API = "https://api.openalex.org/works"
CROSSREF_API = "https://api.crossref.org/works"
SEMANTIC_API = "https://api.semanticscholar.org/graph/v1/paper/search"
