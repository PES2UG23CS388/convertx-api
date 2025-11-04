"""Script to create all necessary Python files."""

import os

files = {
    'src/models/job_model.py': '''"""Job model for conversion tracking."""

from datetime import datetime
import uuid


class Job:
    """Mock Job model for testing."""
    
    _jobs = {}  # In-memory storage for testing
    
    def __init__(self, job_id, user_id, filename, source_format, target_format):
        self.id = job_id
        self.user_id = user_id
        self.filename = filename
        self.source_format = source_format
        self.target_format = target_format
        self.status = 'pending'
        self.source_file_path = None
        self.result_file_path = None
        self.error_message = None
        self.created_at = datetime.utcnow()
        self.completed_at = None
    
    @staticmethod
    def create_job(user_id, filename, source_format, target_format):
        """Create a new job."""
        job_id = str(uuid.uuid4())
        job = Job(job_id, user_id, filename, source_format, target_format)
        Job._jobs[job_id] = job
        return job
    
    @staticmethod
    def get(job_id):
        """Get job by ID."""
        return Job._jobs.get(job_id)
    
    class query:
        @staticmethod
        def get(job_id):
            """Query method for compatibility."""
            return Job._jobs.get(job_id)
''',

    'src/api_gateway/app.py': '''"""Mock Flask app for testing."""


class MockDB:
    """Mock database session."""
    
    class session:
        @staticmethod
        def commit():
            pass
        
        @staticmethod
        def remove():
            pass


db = MockDB()


def create_app(config_name='testing'):
    """Create mock Flask app."""
    class MockApp:
        def __init__(self):
            pass
        
        def app_context(self):
            return self
        
        def __enter__(self):
            return self
        
        def __exit__(self, *args):
            pass
    
    return MockApp()
''',

    'src/conversion_engine/__init__.py': '''"""Conversion engine package."""

from src.conversion_engine.converters import ConversionService

__all__ = ['ConversionService']
''',

    'src/conversion_engine/utils.py': '''"""Helper utilities for conversion engine."""

import os


def validate_file_exists(file_path):
    """Validate that file exists."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    return True


def get_file_size(file_path):
    """Get file size in bytes."""
    return os.path.getsize(file_path)


def create_output_path(input_path, target_format):
    """Create output file path with new extension."""
    base_name = os.path.splitext(input_path)[0]
    return f"{base_name}.{target_format}"
''',

    'src/conversion_engine/strategies.py': '''"""Conversion strategies for different file types."""

# Future: Add strategy pattern implementations
''',

    'src/conversion_engine/converters.py': '''"""File conversion service - core conversion logic."""

import json
import csv
import markdown2
import os
from datetime import datetime
from src.models.job_model import Job
from src.api_gateway.app import db


class ConversionService:
    """Handle all file format conversions."""
    
    CONVERTERS = {
        ('csv', 'json'): 'csv_to_json',
        ('md', 'pdf'): 'markdown_to_pdf',
        ('txt', 'json'): 'txt_to_json',
        ('json', 'csv'): 'json_to_csv',
    }
    
    SUPPORTED_FORMATS = ['csv', 'json', 'md', 'pdf', 'txt']
    
    @staticmethod
    def process(job_id):
        """Main process function - converts file based on job."""
        job = Job.query.get(job_id)
        
        if not job:
            return {'success': False, 'error': 'Job not found'}
        
        try:
            job.status = 'in_progress'
            db.session.commit()
            print(f"[INFO] Processing job {job_id}: {job.source_format}→{job.target_format}")
            
            conversion_key = (job.source_format, job.target_format)
            if conversion_key not in ConversionService.CONVERTERS:
                raise ValueError(
                    f'Conversion from {job.source_format} to {job.target_format} not supported'
                )
            
            method_name = ConversionService.CONVERTERS[conversion_key]
            conversion_method = getattr(ConversionService, method_name)
            
            output_dir = os.path.dirname(job.source_file_path)
            base_name = os.path.splitext(os.path.basename(job.filename))[0]
            output_file = os.path.join(output_dir, f"{base_name}.{job.target_format}")
            
            print(f"[INFO] Calling conversion method: {method_name}")
            conversion_method(job.source_file_path, output_file)
            
            job.status = 'completed'
            job.result_file_path = output_file
            job.completed_at = datetime.utcnow()
            db.session.commit()
            
            print(f"[INFO] Job {job_id} completed successfully")
            return {
                'success': True,
                'result_file': output_file,
                'file_size': os.path.getsize(output_file)
            }
        
        except Exception as e:
            error_msg = str(e)
            job.status = 'failed'
            job.error_message = error_msg
            db.session.commit()
            
            print(f"[ERROR] Job {job_id} failed: {error_msg}")
            return {'success': False, 'error': error_msg}
    
    @staticmethod
    def csv_to_json(input_file, output_file):
        """Convert CSV file to JSON."""
        print(f"[CONVERT] CSV → JSON: {input_file}")
        
        try:
            data = []
            with open(input_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    raise ValueError('CSV file is empty or invalid')
                for row in reader:
                    data.append(row)
            
            if not data:
                raise ValueError('CSV file contains no data')
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"[INFO] Conversion successful: {len(data)} rows")
        except Exception as e:
            raise Exception(f'CSV to JSON conversion failed: {str(e)}')
    
    @staticmethod
    def json_to_csv(input_file, output_file):
        """Convert JSON file to CSV."""
        print(f"[CONVERT] JSON → CSV: {input_file}")
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                raise ValueError('JSON must contain array of objects')
            if not data:
                raise ValueError('JSON array is empty')
            
            fieldnames = data[0].keys()
            
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            print(f"[INFO] Conversion successful: {len(data)} rows")
        except Exception as e:
            raise Exception(f'JSON to CSV conversion failed: {str(e)}')
    
    @staticmethod
    def markdown_to_pdf(input_file, output_file):
        """Convert Markdown file to PDF."""
        print(f"[CONVERT] MD → PDF: {input_file}")
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            if not md_content.strip():
                raise ValueError('Markdown file is empty')
            
            html_content = markdown2.markdown(md_content)
            
            pdf_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }}
        h1, h2, h3 {{ color: #333; }}
    </style>
</head>
<body>
{html_content}
</body>
</html>"""
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(pdf_content)
            
            print(f"[INFO] Conversion successful (HTML format for now)")
        except Exception as e:
            raise Exception(f'Markdown to PDF conversion failed: {str(e)}')
    
    @staticmethod
    def txt_to_json(input_file, output_file):
        """Convert TXT file to JSON."""
        print(f"[CONVERT] TXT → JSON: {input_file}")
        
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                raise ValueError('Text file is empty')
            
            lines = content.strip().split('\\n')
            
            data = {
                'content': content,
                'lines': lines,
                'line_count': len(lines),
                'char_count': len(content)
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"[INFO] Conversion successful: {len(lines)} lines")
        except Exception as e:
            raise Exception(f'TXT to JSON conversion failed: {str(e)}')
    
    @staticmethod
    def is_conversion_supported(source_format, target_format):
        """Check if conversion is supported."""
        return (source_format, target_format) in ConversionService.CONVERTERS
    
    @staticmethod
    def get_supported_conversions():
        """Get list of all supported conversions."""
        return list(ConversionService.CONVERTERS.keys())
'''
}

# Create all files
for filepath, content in files.items():
    # Convert forward slashes to backslashes for Windows
    filepath = filepath.replace('/', os.sep)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Write the file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ Created {filepath}")

print("\n✅ All files created successfully!")
