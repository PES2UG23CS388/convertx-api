"""Mock Flask app for testing."""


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
