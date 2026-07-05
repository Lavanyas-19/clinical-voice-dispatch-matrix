import os
from pathlib import Path

class AppSettings:
    """
    Unifies the environment configurations, folder paths, 
    and connection paths across the microservices ecosystem.
    """
    # 1. Resolve basic file tree properties
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    
    # 2. Infrastructure Server definitions
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    
    # 3. Database Ledger configuration parameters
    DB_NAME: str = "platform_history.db"
    
    @property
    def database_url(self) -> str:
        """Returns absolute path layout matching local SQLite requirements."""
        os.makedirs(self.DATA_DIR, exist_ok=True)
        return str(self.DATA_DIR / self.DB_NAME)

# Instantiate a single configuration context proxy object for global imports
settings = AppSettings()