import pytest
import json
import os
from app import create_app
from app.models.movie import MovieModel

@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app('testing')
    yield app

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()

@pytest.fixture
def movie_model():
    """Create movie model for testing"""
    model = MovieModel()
    yield model
    # Cleanup after tests
    model.clear_collection()
    model.close()

class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client):
        """Test health check returns 200"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'

class TestUploadEndpoint:
    """Test CSV upload endpoint"""
    
    def test_upload_no_file(self, client):
        """Test upload without file"""
        response = client.post('/api/upload')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'No file provided' in data['error']
    
    def test_upload_invalid_file_type(self, client):
        """Test upload with invalid file type"""
        data = {
            'file': (open(__file__, 'rb'), 'test.txt')
        }
        response = client.post('/api/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

class TestMoviesEndpoint:
    """Test movies retrieval endpoint"""
    
    def test_get_movies_empty(self, client, movie_model):
        """Test getting movies from empty database"""
        movie_model.clear_collection()
        response = client.get('/api/movies')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert len(data['data']) == 0
    
    def test_get_movies_with_pagination(self, client, movie_model):
        """Test pagination parameters"""
        response = client.get('/api/movies?page=1&page_size=10')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'pagination' in data
        assert data['pagination']['page'] == 1
        assert data['pagination']['page_size'] == 10
    
    def test_get_movies_invalid_page(self, client):
        """Test invalid page parameter"""
        response = client.get('/api/movies?page=-1')
        assert response.status_code == 400
    
    def test_get_movies_with_filters(self, client):
        """Test filtering parameters"""
        response = client.get('/api/movies?year=2020&language=en')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'filters' in data
    
    def test_get_movies_with_sorting(self, client):
        """Test sorting parameters"""
        response = client.get('/api/movies?sort_by=ratings&sort_order=desc')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['sort']['sort_by'] == 'ratings'
        assert data['sort']['sort_order'] == 'desc'
    
    def test_get_movies_invalid_sort_field(self, client):
        """Test invalid sort field"""
        response = client.get('/api/movies?sort_by=invalid_field')
        assert response.status_code == 400

class TestStatsEndpoint:
    """Test statistics endpoint"""
    
    def test_get_stats(self, client):
        """Test getting statistics"""
        response = client.get('/api/stats')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data


