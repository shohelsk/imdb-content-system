# API Usage Examples

This document provides practical examples of using the IMDb Content System API.

## Table of Contents
1. [Basic Usage](#basic-usage)
2. [Upload Examples](#upload-examples)
3. [Query Examples](#query-examples)
4. [Advanced Filtering](#advanced-filtering)
5. [Error Handling](#error-handling)

## Basic Usage

### Health Check

Check if the API is running:

```bash
curl http://localhost:5000/api/health
```

Response:
```json
{
  "status": "healthy",
  "service": "IMDb Content System"
}
```

## Upload Examples

### Upload CSV File

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@sample_data.csv"
```

Success Response:
```json
{
  "success": true,
  "message": "CSV processed successfully",
  "records_inserted": 10,
  "chunks_processed": 1
}
```

### Upload Large File

For large files, the system processes them in chunks:

```bash
curl -X POST http://localhost:5000/api/upload \
-F "file=@large_movies_dataset.csv" \
  --max-time 600
```

Response:
```json
{
  "success": true,
  "message": "CSV processed successfully",
  "records_inserted": 45000,
  "chunks_processed": 5
}
```

## Query Examples

### Get All Movies (Default Pagination)

```bash
curl "http://localhost:5000/api/movies"
```

Response:
```json
{
  "success": true,
  "data": [
    {
      "title": "Toy Story",
      "original_language": "en",
      "release_date": "1995-10-30",
      "vote_average": 7.7,
      ...
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 45000,
    "total_pages": 2250
  }
}
```

### Custom Pagination

Get page 5 with 50 items per page:

```bash
curl "http://localhost:5000/api/movies?page=5&page_size=50"
```

### Filter by Year

Get movies from 2020:

```bash
curl "http://localhost:5000/api/movies?year=2020"
```

### Filter by Language

Get English movies:

```bash
curl "http://localhost:5000/api/movies?language=en"
```

Get French movies:

```bash
curl "http://localhost:5000/api/movies?language=fr"
```

### Sort by Release Date

Newest first (descending):

```bash
curl "http://localhost:5000/api/movies?sort_by=release_date&sort_order=desc"
```

Oldest first (ascending):

```bash
curl "http://localhost:5000/api/movies?sort_by=release_date&sort_order=asc"
```

### Sort by Ratings

Highest rated first:

```bash
curl "http://localhost:5000/api/movies?sort_by=ratings&sort_order=desc"
```

Lowest rated first:

```bash
curl "http://localhost:5000/api/movies?sort_by=ratings&sort_order=asc"
```

## Advanced Filtering

### Combine Multiple Filters

English movies from 2020, sorted by ratings:

```bash
curl "http://localhost:5000/api/movies?year=2020&language=en&sort_by=ratings&sort_order=desc"
```

### Paginated Filtered Results

Get page 2 of English movies from 2020:

```bash
curl "http://localhost:5000/api/movies?year=2020&language=en&page=2&page_size=25"
```

### Top Rated Movies

Get top 10 rated movies:

```bash
curl "http://localhost:5000/api/movies?sort_by=ratings&sort_order=desc&page_size=10"
```

### Recent Releases

Get 20 most recent releases:

```bash
curl "http://localhost:5000/api/movies?sort_by=release_date&sort_order=desc&page_size=20"
```

### Language-Specific Recent Movies

Recent Spanish movies:

```bash
curl "http://localhost:5000/api/movies?language=es&sort_by=release_date&sort_order=desc"
```

## Statistics

### Get Database Statistics

```bash
curl "http://localhost:5000/api/stats"
```

Response:
```json
{
  "success": true,
  "data": {
    "total_movies": 45000,
    "unique_languages": 50,
    "languages": ["en", "fr", "es", "de", "ja", ...],
    "oldest_release": "1920-01-01",
    "newest_release": "2024-12-31"
  }
}
```

## Error Handling

### Invalid File Type

```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@document.pdf"
```

Error Response:
```json
{
  "success": false,
  "error": "Invalid file type. Only CSV files are allowed"
}
```

### Invalid Page Number

```bash
curl "http://localhost:5000/api/movies?page=-1"
```

Error Response:
```json
{
  "success": false,
  "error": "Page number must be >= 1"
}
```

### Invalid Sort Field

```bash
curl "http://localhost:5000/api/movies?sort_by=invalid_field"
```

Error Response:
```json
{
  "success": false,
  "error": "Invalid sort_by. Must be one of: release_date, ratings"
}
```

### Invalid Year

```bash
curl "http://localhost:5000/api/movies?year=3000"
```

Error Response:
```json
{
  "success": false,
  "error": "Year must be between 1800 and 2100"
}
```

## Python Examples

### Using Requests Library

```python
import requests

# Upload CSV
with open('movies.csv', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:5000/api/upload', files=files)
    print(response.json())

# Get movies
params = {
    'page': 1,
    'page_size': 20,
    'year': 2020,
    'language': 'en',
    'sort_by': 'ratings',
    'sort_order': 'desc'
}
response = requests.get('http://localhost:5000/api/movies', params=params)
data = response.json()

for movie in data['data']:
    print(f"{movie['title']} - Rating: {movie['vote_average']}")
```

## JavaScript Examples

### Using Fetch API

```javascript
// Upload CSV
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:5000/api/upload', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// Get movies
const params = new URLSearchParams({
  page: 1,
  page_size: 20,
  year: 2020,
  language: 'en',
  sort_by: 'ratings',
  sort_order: 'desc'
});

fetch(`http://localhost:5000/api/movies?${params}`)
.then(response => response.json())
.then(data => {
  data.data.forEach(movie => {
    console.log(`${movie.title} - Rating: ${movie.vote_average}`);
  });
});
```

## Common Use Cases

### 1. Find Top Rated English Movies from 2020

```bash
curl "http://localhost:5000/api/movies?year=2020&language=en&sort_by=ratings&sort_order=desc&page_size=10"
```

### 2. Browse Recent Releases

```bash
curl "http://localhost:5000/api/movies?sort_by=release_date&sort_order=desc&page=1&page_size=50"
```

### 3. Explore Movies by Language

```bash
# Japanese movies
curl "http://localhost:5000/api/movies?language=ja&sort_by=ratings&sort_order=desc"

# French movies
curl "http://localhost:5000/api/movies?language=fr&sort_by=ratings&sort_order=desc"
```

### 4. Year-by-Year Analysis

```bash
# Movies from 1995
curl "http://localhost:5000/api/movies?year=1995&sort_by=ratings&sort_order=desc"

# Movies from 2000
curl "http://localhost:5000/api/movies?year=2000&sort_by=ratings&sort_order=desc"
```

### 5. Pagination Through Large Results

```bash
# Page 1
curl "http://localhost:5000/api/movies?language=en&page=1&page_size=100"

# Page 2
curl "http://localhost:5000/api/movies?language=en&page=2&page_size=100"

# Page 3
curl "http://localhost:5000/api/movies?language=en&page=3&page_size=100"
```

## Performance Tips

1. **Use appropriate page sizes**: Smaller page sizes (20-50) for better performance
2. **Combine filters**: More specific queries return faster
3. **Use indexes**: The system automatically uses indexes for year, language, and ratings
4. **Avoid very large page numbers**: Use filters to narrow results instead

## Rate Limiting (Production)

In production, implement rate limiting:

```bash
# Example with rate limit headers
curl -i "http://localhost:5000/api/movies"

# Response headers:
# X-RateLimit-Limit: 100
# X-RateLimit-Remaining: 99
# X-RateLimit-Reset: 1640000000
```

## Troubleshooting

### Connection Refused

```bash
curl: (7) Failed to connect to localhost port 5000: Connection refused
```

**Solution**: Ensure the server is running with `python run.py`

### Timeout on Large Uploads

```bash
curl: (28) Operation timed out
```

**Solution**: Increase timeout for large files:
```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@large_file.csv" \
  --max-time 600
```

### Empty Results

```json
{
  "success": true,
  "data": [],
  "pagination": {
    "total_items": 0
  }
}
```

**Solution**: Check if data has been uploaded and filters are correct