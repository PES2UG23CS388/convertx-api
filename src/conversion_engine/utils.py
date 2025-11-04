"""Helper utilities for conversion engine."""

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
