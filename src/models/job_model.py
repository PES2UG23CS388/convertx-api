"""Job model for conversion tracking."""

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
