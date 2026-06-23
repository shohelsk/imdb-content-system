import os
import logging
from werkzeug.utils import secure_filename
from app.models.movie import MovieModel
from app.utils.csv_processor import CSVProcessor
from config.settings import Config

logger = logging.getLogger(__name__)

class UploadService:
    """Service for handling CSV uploads and data processing"""
    
    def __init__(self):
        self.movie_model = MovieModel()
        self.csv_processor = CSVProcessor(chunk_size=Config.CHUNK_SIZE)
    
    def process_upload(self, file):
        """
        Process uploaded CSV file
        
        Args:
            file: FileStorage object from Flask request
            
        Returns:
            Dictionary with upload results
        """
        try:
            # Secure the filename
            filename = secure_filename(file.filename)
            filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
            
            # Save the file
            file.save(filepath)
            logger.info(f"File saved to {filepath}")
            
            # Validate CSV structure
            is_valid, message = self.csv_processor.validate_csv_structure(filepath)
            if not is_valid:
                os.remove(filepath)
                return {
                    'success': False,
                    'error': message
                }
            
            # Process CSV in chunks
            total_inserted = 0
            chunk_count = 0
            
            for chunk_data in self.csv_processor.process_csv(filepath):
                inserted = self.movie_model.insert_batch(chunk_data)
                total_inserted += inserted
                chunk_count += 1
                logger.info(f"Chunk {chunk_count}: Inserted {inserted} records")
            
            # Clean up the uploaded file
            os.remove(filepath)
            logger.info(f"Removed temporary file {filepath}")
            
            return {
                'success': True,
                'message': 'CSV processed successfully',
                'records_inserted': total_inserted,
                'chunks_processed': chunk_count
            }
            
        except Exception as e:
            logger.error(f"Error processing upload: {str(e)}")
            # Clean up file if it exists
            if os.path.exists(filepath):
                os.remove(filepath)
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_upload_stats(self):
        """Get statistics about uploaded data"""
        try:
            return self.movie_model.get_stats()
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return None


