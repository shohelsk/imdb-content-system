import os
from werkzeug.utils import secure_filename
from config.settings import Config

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def validate_pagination_params(page, page_size):
    """
    Validate pagination parameters
    
    Returns:
        Tuple of (validated_page, validated_page_size, error_message)
    """
    try:
        page = int(page) if page else 1
        page_size = int(page_size) if page_size else Config.DEFAULT_PAGE_SIZE
        
        if page < 1:
            return 1, page_size, "Page number must be >= 1"
        
        if page_size < 1:
            return page, Config.DEFAULT_PAGE_SIZE, "Page size must be >= 1"
        
        if page_size > Config.MAX_PAGE_SIZE:
            return page, Config.MAX_PAGE_SIZE, f"Page size cannot exceed {Config.MAX_PAGE_SIZE}"
        
        return page, page_size, None
        
    except ValueError:
        return 1, Config.DEFAULT_PAGE_SIZE, "Invalid pagination parameters"

def validate_sort_params(sort_by, sort_order):
    """
    Validate sorting parameters
    
    Returns:
        Tuple of (validated_sort_by, validated_sort_order, error_message)
    """
    valid_sort_fields = ['release_date', 'ratings']
    valid_sort_orders = ['asc', 'desc']
    
    if sort_by and sort_by not in valid_sort_fields:
        return None, None, f"Invalid sort_by. Must be one of: {', '.join(valid_sort_fields)}"
    
    if sort_order and sort_order not in valid_sort_orders:
        return sort_by, 'desc', f"Invalid sort_order. Must be one of: {', '.join(valid_sort_orders)}"
    
    return sort_by or 'release_date', sort_order or 'desc', None

def validate_filter_params(year, language):
    """
    Validate filter parameters
    
    Returns:
        Tuple of (filters_dict, error_message)
    """
    filters = {}
    
    if year:
        try:
            year_int = int(year)
            if year_int < 1800 or year_int > 2100:
                return None, "Year must be between 1800 and 2100"
            filters['year'] = year_int
        except ValueError:
            return None, "Invalid year format"
    
    if language:
        # Basic validation - just check it's not empty
        if len(language.strip()) > 0:
            filters['language'] = language.strip()
    
    return filters, None


