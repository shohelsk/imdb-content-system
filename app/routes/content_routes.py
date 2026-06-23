from flask import Blueprint, request, jsonify
from werkzeug.exceptions import RequestEntityTooLarge
from app.services.upload_service import UploadService
from app.models.movie import MovieModel
from app.utils.validators import (
    allowed_file, 
    validate_pagination_params,
    validate_sort_params,
    validate_filter_params
)
import logging

logger = logging.getLogger(__name__)

bp = Blueprint('content', __name__, url_prefix='/api')

upload_service = UploadService()
movie_model = MovieModel()

@bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'IMDb Content System'
    }), 200

@bp.route('/upload', methods=['POST'])
def upload_csv():
    """
    Upload CSV file endpoint
    
    Expected: multipart/form-data with 'file' field
    Returns: Upload status and statistics
    """
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'Invalid file type. Only CSV files are allowed'
            }), 400
        
        # Process the upload
        result = upload_service.process_upload(file)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
            
    except RequestEntityTooLarge:
        return jsonify({
            'success': False,
            'error': 'File size exceeds maximum allowed size (1GB)'
        }), 413
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error during upload'
        }), 500

@bp.route('/movies', methods=['GET'])
def get_movies():
    """
    Get movies with pagination, filtering, and sorting
    
    Query Parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 20, max: 100)
        - year: Filter by release year
        - language: Filter by original language
        - sort_by: Sort field (release_date, ratings)
        - sort_order: Sort order (asc, desc)
    
    Returns: Paginated list of movies
    """
    try:
        # Get query parameters
        page = request.args.get('page', 1)
        page_size = request.args.get('page_size', 20)
        year = request.args.get('year')
        language = request.args.get('language')
        sort_by = request.args.get('sort_by', 'release_date')
        sort_order = request.args.get('sort_order', 'desc')
        
        # Validate pagination
        page, page_size, error = validate_pagination_params(page, page_size)
        if error:
            return jsonify({
                'success': False,
                'error': error
            }), 400
        
        # Validate sorting
        sort_by, sort_order, error = validate_sort_params(sort_by, sort_order)
        if error:
            return jsonify({
                'success': False,
                'error': error
            }), 400
        
        # Validate filters
        filters, error = validate_filter_params(year, language)
        if error:
            return jsonify({
                'success': False,
                'error': error
            }), 400
        
        # Get movies from database
        result = movie_model.get_movies(
            page=page,
            page_size=page_size,
            filters=filters,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        return jsonify({
            'success': True,
            'data': result['movies'],
            'pagination': {
                'page': result['page'],
                'page_size': result['page_size'],
                'total_items': result['total'],
                'total_pages': result['total_pages']
            },
            'filters': filters,
            'sort': {
                'sort_by': sort_by,
                'sort_order': sort_order
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving movies: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@bp.route('/stats', methods=['GET'])
def get_stats():
    """
    Get database statistics
    
    Returns: Statistics about uploaded content
    """
    try:
        stats = upload_service.get_upload_stats()
        
        if stats:
            return jsonify({
                'success': True,
                'data': stats
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Unable to retrieve statistics'
            }), 500
            
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500
