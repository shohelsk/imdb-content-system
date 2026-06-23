# IMDb Content Upload and Review System

A Flask-based REST API system for uploading and managing movie/TV show data via CSV files, with support for large files (up to 1GB), pagination, filtering, and sorting.

## Features

- **CSV Upload**: Upload large CSV files (up to 1GB) with chunked processing
- **Data Retrieval**: Paginated API with filtering and sorting capabilities
- **Filtering**: Filter by release year and language
- **Sorting**: Sort by release date or ratings (ascending/descending)
- **MongoDB**: Efficient data storage with proper indexing
- **RESTful API**: Clean, well-documented API endpoints
- **Error Handling**: Comprehensive error handling and validation
- **Testing**: Unit tests for core functionality

## Tech Stack

- **Backend**: Python 3.8+ with Flask
- **Database**: MongoDB
- **Data Processing**: Pandas for CSV handling
- **Testing**: Pytest

## Project Structure

```
imdb-content-system/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── movie.py          # MongoDB model
│   ├── routes/
│   │   ├── __init__.py
│   │   └── content_routes.py # API endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   └── upload_service.py # Upload logic
│   └── utils/
│       ├── __init__.py
│       ├── csv_processor.py  # CSV processing
│       └── validators.py     # Input validation
├── config/
│   ├── __init__.py
│   └── settings.py           # Configuration
├── tests/
│   ├── __init__.py
│   └── test_api.py           # API tests
├── .env.example              # Environment variables template
├── .gitignore
├── requirements.txt
├── run.py                    # Application entry point
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- MongoDB 4.4 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   cd imdb-content-system
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MongoDB**
   
   Install MongoDB if not already installed:
   - macOS: `brew install mongodb-community`
   - Ubuntu: `sudo apt-get install mongodb`
   - Windows: Download from [MongoDB website](https://www.mongodb.com/try/download/community)
   
   Start MongoDB:
   ```bash
   # macOS/Linux
   mongod --dbpath /path/to/data/directory
   
   # Or use brew services on macOS
   brew services start mongodb-community
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` file if needed:
   ```
   MONGODB_URI=mongodb://localhost:27017/
   DATABASE_NAME=imdb_content
   FLASK_ENV=development
   FLASK_DEBUG=True
   UPLOAD_FOLDER=uploads
   MAX_CONTENT_LENGTH=1073741824
   CHUNK_SIZE=10000
   ```

6. **Create uploads directory**
   ```bash
   mkdir uploads
   ```

### Running the Application

1. **Start the Flask server**
   ```bash
   python run.py
   ```
   
   The API will be available at `http://localhost:5000`

2. **Verify the server is running**
   ```bash
   curl http://localhost:5000/api/health
   ```

## API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Health Check
```
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "IMDb Content System"
}
```

#### 2. Upload CSV
```
POST /api/upload
```

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing CSV file

**Example using curl:**
```bash
curl -X POST http://localhost:5000/api/upload \
  -F "file=@/path/to/movies.csv"
```

**Response:**
```json
{
  "success": true,
  "message": "CSV processed successfully",
  "records_inserted": 45000,
  "chunks_processed": 5
}
```

#### 3. Get Movies
```
GET /api/movies
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 20, max: 100)
- `year` (optional): Filter by release year (e.g., 2020)
- `language` (optional): Filter by language code (e.g., en)
- `sort_by` (optional): Sort field - `release_date` or `ratings` (default: release_date)
- `sort_order` (optional): Sort order - `asc` or `desc` (default: desc)

**Examples:**

Basic request:
```bash
curl "http://localhost:5000/api/movies"
```

With pagination:
```bash
curl "http://localhost:5000/api/movies?page=2&page_size=50"
```

With filters:
```bash
curl "http://localhost:5000/api/movies?year=2020&language=en"
```

With sorting:
```bash
curl "http://localhost:5000/api/movies?sort_by=ratings&sort_order=desc"
```

Combined:
```bash
curl "http://localhost:5000/api/movies?page=1&page_size=20&year=2020&language=en&sort_by=ratings&sort_order=desc"
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "title": "Toy Story",
      "original_title": "Toy Story",
      "original_language": "en",
      "overview": "Led by Woody, Andy's toys live happily...",
      "release_date": "1995-10-30",
      "status": "Released",
      "homepage": "http://toystory.disney.com/toy-story",
      "budget": 30000000.0,
      "revenue": 373554033.0,
      "runtime": 81,
      "vote_average": 7.7,
      "vote_count": 5415.0,
      "production_company_id": 3,
      "genre_id": 16,
      "languages": ["English"]
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 45000,
    "total_pages": 2250
  },
  "filters": {
    "year": 2020,
    "language": "en"
  },
  "sort": {
    "sort_by": "ratings",
    "sort_order": "desc"
  }
}
```

#### 4. Get Statistics
```
GET /api/stats
```

**Response:**
```json
{
  "success": true,
  "data": {
    "total_movies": 45000,
    "unique_languages": 50,
    "languages": ["en", "fr", "es", "de", ...],
    "oldest_release": "1920-01-01",
    "newest_release": "2024-12-31"
  }
}
```

## Testing

### Run Tests
```bash
pytest tests/ -v
```

### Run Tests with Coverage
```bash
pytest tests/ --cov=app --cov-report=html
```

## Postman Collection

A Postman collection is included for easy API testing.

### Import Collection

1. Open Postman
2. Click "Import" button
3. Select the `postman_collection.json` file
4. The collection will be imported with all endpoints

### Available Requests

- Health Check
- Upload CSV
- Get Movies (Basic)
- Get Movies (With Pagination)
- Get Movies (With Filters)
- Get Movies (With Sorting)
- Get Movies (Combined)
- Get Statistics

## Performance Considerations

### Large File Handling

The system handles large CSV files (up to 1GB) efficiently through:

1. **Chunked Processing**: Files are processed in chunks (default: 10,000 rows)
2. **Streaming**: Data is streamed rather than loaded entirely into memory
3. **Batch Inserts**: Database inserts are done in batches for efficiency
4. **Indexing**: MongoDB indexes on frequently queried fields

### Database Optimization

- Indexes on `release_date`, `vote_average`, and `original_language`
- Compound indexes for common query patterns
- Efficient pagination using skip/limit

## Error Handling

The API provides clear error messages:

- `400 Bad Request`: Invalid input parameters
- `404 Not Found`: Endpoint not found
- `413 Payload Too Large`: File exceeds size limit
- `500 Internal Server Error`: Server-side errors

## Development

### Code Style

The code follows Python best practices:
- Clear variable and function names
- Comprehensive docstrings
- Separation of concerns (models, services, routes)
- Error handling at appropriate levels

### Adding New Features

1. Create feature branch
2. Implement changes following existing patterns
3. Add tests for new functionality
4. Update documentation
5. Submit pull request

## Production Deployment

### Environment Variables

Set appropriate production values:
```
FLASK_ENV=production
FLASK_DEBUG=False
MONGODB_URI=mongodb://production-host:27017/
SECRET_KEY=your-secure-secret-key
```

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Docker Deployment (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

## Troubleshooting

### MongoDB Connection Issues

- Ensure MongoDB is running: `mongod --version`
- Check connection string in `.env`
- Verify network connectivity

### File Upload Issues

- Check file size limits
- Verify CSV format matches expected structure
- Check uploads directory permissions

### Performance Issues

- Adjust `CHUNK_SIZE` in `.env` for optimal performance
- Monitor MongoDB indexes
- Consider adding more indexes for specific query patterns

## License

This project is created for IMDb technical assessment.

## Contact

For questions or issues, please contact the development team.