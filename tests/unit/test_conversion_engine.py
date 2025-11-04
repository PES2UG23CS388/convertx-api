"""Unit tests for conversion engine."""

import pytest
import os
import json
import csv
import tempfile
from src.conversion_engine.converters import ConversionService
from src.api_gateway.app import create_app, db
from src.models.job_model import Job

# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def app():
    """Create test app."""
    app = create_app('testing')
    with app.app_context():
        yield app


@pytest.fixture
def tmp_files():
    """Create temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir

# ============================================================================
# CSV TO JSON TESTS
# ============================================================================

def test_csv_to_json_valid(tmp_files):
    """Test valid CSV to JSON conversion."""
    # Create test CSV file
    csv_file = os.path.join(tmp_files, "test.csv")
    with open(csv_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'age'])
        writer.writeheader()
        writer.writerows([
            {'name': 'John', 'age': '30'},
            {'name': 'Jane', 'age': '25'}
        ])
    
    json_file = os.path.join(tmp_files, "test.json")
    
    # Convert
    ConversionService.csv_to_json(csv_file, json_file)
    
    # Verify
    assert os.path.exists(json_file)
    with open(json_file) as f:
        data = json.load(f)
    
    assert len(data) == 2
    assert data[0]['name'] == 'John'
    assert data[1]['name'] == 'Jane'


def test_csv_to_json_empty_file(tmp_files):
    """Test CSV to JSON with empty file."""
    csv_file = os.path.join(tmp_files, "empty.csv")
    with open(csv_file, 'w') as f:
        f.write("")
    
    json_file = os.path.join(tmp_files, "output.json")
    
    with pytest.raises(Exception):
        ConversionService.csv_to_json(csv_file, json_file)


def test_csv_to_json_multiple_columns(tmp_files):
    """Test CSV with multiple columns."""
    csv_file = os.path.join(tmp_files, "multi.csv")
    with open(csv_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'name', 'email', 'age'])
        writer.writeheader()
        writer.writerow({'id': '1', 'name': 'Alice', 'email': 'alice@test.com', 'age': '28'})
    
    json_file = os.path.join(tmp_files, "multi.json")
    ConversionService.csv_to_json(csv_file, json_file)
    
    with open(json_file) as f:
        data = json.load(f)
    
    assert len(data[0]) == 4
    assert data[0]['email'] == 'alice@test.com'

# ============================================================================
# JSON TO CSV TESTS
# ============================================================================

def test_json_to_csv_valid(tmp_files):
    """Test valid JSON to CSV conversion."""
    # Create test JSON file
    json_file = os.path.join(tmp_files, "test.json")
    data = [
        {'id': '1', 'name': 'John'},
        {'id': '2', 'name': 'Jane'}
    ]
    with open(json_file, 'w') as f:
        json.dump(data, f)
    
    csv_file = os.path.join(tmp_files, "test.csv")
    
    # Convert
    ConversionService.json_to_csv(json_file, csv_file)
    
    # Verify
    assert os.path.exists(csv_file)
    with open(csv_file) as f:
        rows = list(csv.DictReader(f))
    
    assert len(rows) == 2
    assert rows[0]['name'] == 'John'


def test_json_to_csv_empty_array(tmp_files):
    """Test JSON with empty array."""
    json_file = os.path.join(tmp_files, "empty.json")
    with open(json_file, 'w') as f:
        json.dump([], f)
    
    csv_file = os.path.join(tmp_files, "output.csv")
    
    with pytest.raises(Exception):
        ConversionService.json_to_csv(json_file, csv_file)


def test_json_to_csv_invalid_format(tmp_files):
    """Test JSON with non-array data."""
    json_file = os.path.join(tmp_files, "invalid.json")
    with open(json_file, 'w') as f:
        json.dump({'key': 'value'}, f)
    
    csv_file = os.path.join(tmp_files, "output.csv")
    
    with pytest.raises(Exception):
        ConversionService.json_to_csv(json_file, csv_file)

# ============================================================================
# TEXT TO JSON TESTS
# ============================================================================

def test_txt_to_json_valid(tmp_files):
    """Test valid TXT to JSON conversion."""
    # Create test TXT file
    txt_file = os.path.join(tmp_files, "test.txt")
    content = "Line 1\nLine 2\nLine 3"
    with open(txt_file, 'w') as f:
        f.write(content)
    
    json_file = os.path.join(tmp_files, "test.json")
    
    # Convert
    ConversionService.txt_to_json(txt_file, json_file)
    
    # Verify
    assert os.path.exists(json_file)
    with open(json_file) as f:
        data = json.load(f)
    
    assert data['line_count'] == 3
    assert len(data['lines']) == 3
    assert data['lines'][0] == 'Line 1'


def test_txt_to_json_empty_file(tmp_files):
    """Test TXT to JSON with empty file."""
    txt_file = os.path.join(tmp_files, "empty.txt")
    with open(txt_file, 'w') as f:
        f.write("")
    
    json_file = os.path.join(tmp_files, "output.json")
    
    with pytest.raises(Exception):
        ConversionService.txt_to_json(txt_file, json_file)


def test_txt_to_json_single_line(tmp_files):
    """Test TXT with single line."""
    txt_file = os.path.join(tmp_files, "single.txt")
    with open(txt_file, 'w') as f:
        f.write("Single line content")
    
    json_file = os.path.join(tmp_files, "single.json")
    ConversionService.txt_to_json(txt_file, json_file)
    
    with open(json_file) as f:
        data = json.load(f)
    
    assert data['line_count'] == 1
    assert data['char_count'] == 19

# ============================================================================
# MARKDOWN TO PDF TESTS
# ============================================================================

def test_markdown_to_pdf_valid(tmp_files):
    """Test valid Markdown to PDF conversion."""
    # Create test Markdown file
    md_file = os.path.join(tmp_files, "test.md")
    content = """# Title

This is a test markdown file.

## Section 1
Content here.
"""
    with open(md_file, 'w') as f:
        f.write(content)
    
    pdf_file = os.path.join(tmp_files, "test.pdf")
    
    # Convert
    ConversionService.markdown_to_pdf(md_file, pdf_file)
    
    # Verify
    assert os.path.exists(pdf_file)


def test_markdown_to_pdf_empty_file(tmp_files):
    """Test Markdown to PDF with empty file."""
    md_file = os.path.join(tmp_files, "empty.md")
    with open(md_file, 'w') as f:
        f.write("")
    
    pdf_file = os.path.join(tmp_files, "output.pdf")
    
    with pytest.raises(Exception):
        ConversionService.markdown_to_pdf(md_file, pdf_file)


def test_markdown_to_pdf_complex(tmp_files):
    """Test Markdown with complex formatting."""
    md_file = os.path.join(tmp_files, "complex.md")
    content = """# Main Title

## Features
- Feature 1
- Feature 2

**Bold text** and *italic text*

"""
    with open(md_file, 'w') as f:
        f.write(content)
    
    pdf_file = os.path.join(tmp_files, "complex.pdf")
    ConversionService.markdown_to_pdf(md_file, pdf_file)
    
    assert os.path.exists(pdf_file)
    # Check file has content
    assert os.path.getsize(pdf_file) > 0

# ============================================================================
# VALIDATION TESTS
# ============================================================================

def test_is_conversion_supported():
    """Test conversion support validation."""
    assert ConversionService.is_conversion_supported('csv', 'json')
    assert ConversionService.is_conversion_supported('md', 'pdf')
    assert ConversionService.is_conversion_supported('txt', 'json')
    assert ConversionService.is_conversion_supported('json', 'csv')
    assert not ConversionService.is_conversion_supported('xyz', 'abc')


def test_get_supported_conversions():
    """Test getting list of supported conversions."""
    conversions = ConversionService.get_supported_conversions()
    assert ('csv', 'json') in conversions
    assert ('md', 'pdf') in conversions
    assert ('txt', 'json') in conversions
    assert ('json', 'csv') in conversions
    assert len(conversions) == 4

# ============================================================================
# INTEGRATION TESTS (with database)
# ============================================================================

def test_process_job_success(app, tmp_files):
    """Test full job processing."""
    with app.app_context():
        # Create test file
        csv_file = os.path.join(tmp_files, "test.csv")
        with open(csv_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['name'])
            writer.writeheader()
            writer.writerow({'name': 'Test'})
        
        # Create job
        job = Job.create_job('user1', 'test.csv', 'csv', 'json')
        job.source_file_path = csv_file
        
        # Process
        result = ConversionService.process(job.id)
        
        # Verify
        assert result['success']
        assert os.path.exists(result['result_file'])
        
        # Check job status updated
        job = Job.query.get(job.id)
        assert job.status == 'completed'
        assert job.result_file_path is not None


def test_process_job_invalid_conversion(app):
    """Test job with unsupported conversion."""
    with app.app_context():
        # Create job with unsupported conversion
        job = Job.create_job('user1', 'test.xyz', 'xyz', 'abc')
        job.source_file_path = '/tmp/test.xyz'
        
        # Process
        result = ConversionService.process(job.id)
        
        # Verify failure
        assert not result['success']
        assert 'not supported' in result['error']
        
        # Check job status
        job = Job.query.get(job.id)
        assert job.status == 'failed'


def test_process_nonexistent_job():
    """Test processing nonexistent job."""
    result = ConversionService.process('nonexistent-id')
    assert not result['success']
    assert 'not found' in result['error'].lower()
