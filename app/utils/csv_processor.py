import pandas as pd
import logging
from typing import Generator, Dict, Any
import ast

logger = logging.getLogger(__name__)

class CSVProcessor:
    """Process large CSV files in chunks"""
    
    def __init__(self, chunk_size=10000):
        self.chunk_size = chunk_size
    
    def process_csv(self, file_path: str) -> Generator[list, None, None]:
        """
        Process CSV file in chunks and yield cleaned data
        
        Args:
            file_path: Path to CSV file
            
        Yields:
            List of movie dictionaries
        """
        try:
            # Read CSV in chunks to handle large files
            chunk_iterator = pd.read_csv(
                file_path,
                chunksize=self.chunk_size,
                low_memory=False
            )
            
            for chunk_num, chunk in enumerate(chunk_iterator, 1):
                logger.info(f"Processing chunk {chunk_num} with {len(chunk)} rows")
                
                # Clean and transform the chunk
                cleaned_data = self._clean_chunk(chunk)
                
                if cleaned_data:
                    yield cleaned_data
                    
        except Exception as e:
            logger.error(f"Error processing CSV: {str(e)}")
            raise
    
    def _clean_chunk(self, chunk: pd.DataFrame) -> list:
        """
        Clean and transform a chunk of data
        
        Args:
            chunk: DataFrame chunk
            
        Returns:
            List of cleaned movie dictionaries
        """
        movies = []
        
        for _, row in chunk.iterrows():
            try:
                movie = self._transform_row(row)
                if movie:
                    movies.append(movie)
            except Exception as e:
                logger.warning(f"Error processing row: {str(e)}")
                continue
        
        return movies
    
    def _transform_row(self, row: pd.Series) -> Dict[str, Any]:
        """
        Transform a single row into a movie document
        
        Args:
            row: Pandas Series representing a row
            
        Returns:
            Dictionary representing a movie
        """
        try:
            # Parse languages if it's a string representation of a list
            languages = []
            if pd.notna(row.get('languages')):
                try:
                    languages = ast.literal_eval(str(row['languages']))
                    if not isinstance(languages, list):
                        languages = [str(row['languages'])]
                except:
                    languages = [str(row['languages'])]
            
            movie = {
                'title': str(row['title']) if pd.notna(row.get('title')) else None,
                'original_title': str(row['original_title']) if pd.notna(row.get('original_title')) else None,
                'original_language': str(row['original_language']) if pd.notna(row.get('original_language')) else None,
                'overview': str(row['overview']) if pd.notna(row.get('overview')) else None,
                'release_date': str(row['release_date']) if pd.notna(row.get('release_date')) else None,
                'status': str(row['status']) if pd.notna(row.get('status')) else None,
                'homepage': str(row['homepage']) if pd.notna(row.get('homepage')) else None,
                'budget': float(row['budget']) if pd.notna(row.get('budget')) else 0.0,
                'revenue': float(row['revenue']) if pd.notna(row.get('revenue')) else 0.0,
                'runtime': int(row['runtime']) if pd.notna(row.get('runtime')) else 0,
                'vote_average': float(row['vote_average']) if pd.notna(row.get('vote_average')) else 0.0,
                'vote_count': float(row['vote_count']) if pd.notna(row.get('vote_count')) else 0.0,
                'production_company_id': int(row['production_company_id']) if pd.notna(row.get('production_company_id')) else None,
                'genre_id': int(row['genre_id']) if pd.notna(row.get('genre_id')) else None,
                'languages': languages
            }
            
            return movie
            
        except Exception as e:
            logger.warning(f"Error transforming row: {str(e)}")
            return None
    
    def validate_csv_structure(self, file_path: str) -> tuple[bool, str]:
        """
        Validate CSV file structure
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        required_columns = [
            'title', 'original_title', 'original_language', 'overview',
            'release_date', 'status', 'vote_average', 'vote_count'
        ]
        
        try:
            # Read just the first few rows to check structure
            df = pd.read_csv(file_path, nrows=5)
            
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return False, f"Missing required columns: {', '.join(missing_columns)}"
            
            return True, "CSV structure is valid"
            
        except Exception as e:
            return False, f"Error validating CSV: {str(e)}"


