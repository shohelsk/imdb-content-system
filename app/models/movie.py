from pymongo import MongoClient, ASCENDING, DESCENDING
from config.settings import Config
import logging

logger = logging.getLogger(__name__)

class MovieModel:
    """MongoDB model for movie/show data"""
    
    def __init__(self):
        self.client = MongoClient(Config.MONGODB_URI)
        self.db = self.client[Config.DATABASE_NAME]
        self.collection = self.db['movies']
        self._create_indexes()
    
    def _create_indexes(self):
        """Create indexes for efficient querying"""
        try:
            # Index for release_date (used in sorting and filtering)
            self.collection.create_index([('release_date', ASCENDING)])
            self.collection.create_index([('release_date', DESCENDING)])
            
            # Index for vote_average (ratings - used in sorting)
            self.collection.create_index([('vote_average', ASCENDING)])
            self.collection.create_index([('vote_average', DESCENDING)])
            
            # Index for original_language (used in filtering)
            self.collection.create_index([('original_language', ASCENDING)])
            
            # Compound index for common query patterns
            self.collection.create_index([
                ('original_language', ASCENDING),
                ('release_date', DESCENDING)
            ])
            
            logger.info("Database indexes created successfully")
        except Exception as e:
            logger.error(f"Error creating indexes: {str(e)}")
    
    def insert_batch(self, movies):
        """Insert a batch of movies"""
        try:
            if movies:
                result = self.collection.insert_many(movies, ordered=False)
                return len(result.inserted_ids)
            return 0
        except Exception as e:
            logger.error(f"Error inserting batch: {str(e)}")
            raise
    
    def get_movies(self, page=1, page_size=20, filters=None, sort_by=None, sort_order='asc'):
        """
        Retrieve movies with pagination, filtering, and sorting
        
        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            filters: Dictionary of filters (year, language)
            sort_by: Field to sort by (release_date, vote_average)
            sort_order: Sort order ('asc' or 'desc')
        """
        try:
            # Build query
            query = {}
            
            if filters:
                # Filter by year
                if 'year' in filters and filters['year']:
                    year = int(filters['year'])
                    query['release_date'] = {
                        '$gte': f'{year}-01-01',
                        '$lte': f'{year}-12-31'
                    }
                
                # Filter by language
                if 'language' in filters and filters['language']:
                    query['original_language'] = filters['language']
            
            # Build sort
            sort_field = 'release_date'
            if sort_by == 'ratings':
                sort_field = 'vote_average'
            elif sort_by == 'release_date':
                sort_field = 'release_date'
            
            sort_direction = DESCENDING if sort_order == 'desc' else ASCENDING
            
            # Calculate skip
            skip = (page - 1) * page_size
            
            # Execute query
            cursor = self.collection.find(query, {'_id': 0}).sort(
                sort_field, sort_direction
            ).skip(skip).limit(page_size)
            
            movies = list(cursor)
            
            # Get total count
            total_count = self.collection.count_documents(query)
            
            return {
                'movies': movies,
                'total': total_count,
                'page': page,
                'page_size': page_size,
                'total_pages': (total_count + page_size - 1) // page_size
            }
        except Exception as e:
            logger.error(f"Error retrieving movies: {str(e)}")
            raise
    
    def clear_collection(self):
        """Clear all documents from collection (useful for testing)"""
        try:
            result = self.collection.delete_many({})
            logger.info(f"Cleared {result.deleted_count} documents from collection")
            return result.deleted_count
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            raise
    
    def get_stats(self):
        """Get collection statistics"""
        try:
            total_movies = self.collection.count_documents({})
            
            # Get unique languages
            languages = self.collection.distinct('original_language')
            
            # Get year range - filter out None and empty strings
            oldest = self.collection.find_one(
                {
                    'release_date': {'$ne': None, '$ne': '', '$exists': True}
                },
                sort=[('release_date', ASCENDING)]
            )
            newest = self.collection.find_one(
                {
                    'release_date': {'$ne': None, '$ne': '', '$exists': True}
                },
                sort=[('release_date', DESCENDING)]
            )
            
            # Filter out None from languages
            valid_languages = [lang for lang in languages if lang]
            
            return {
                'total_movies': total_movies,
                'unique_languages': len(valid_languages),
                'languages': sorted(valid_languages),
                'oldest_release': oldest.get('release_date') if oldest else None,
                'newest_release': newest.get('release_date') if newest else None
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            raise
    
    def close(self):
        """Close database connection"""
        self.client.close()


