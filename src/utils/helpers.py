"""
Utility helper functions
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


def generate_id(prefix: str = "") -> str:
    """Generate unique ID."""
    unique_id = str(uuid.uuid4())
    return f"{prefix}_{unique_id}" if prefix else unique_id


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Format datetime to ISO format string."""
    if dt is None:
        dt = datetime.utcnow()
    return dt.isoformat()


def get_age_in_days(date_str: str) -> int:
    """Calculate days since a date."""
    from datetime import datetime
    date = datetime.fromisoformat(date_str)
    age = datetime.utcnow() - date
    return age.days


def mask_sensitive_data(data: Dict[str, Any], 
                       sensitive_fields: list = None) -> Dict[str, Any]:
    """Mask sensitive fields in data dictionary."""
    if sensitive_fields is None:
        sensitive_fields = ['password', 'api_key', 'secret', 'ssn']
    
    masked = data.copy()
    for field in sensitive_fields:
        if field in masked:
            masked[field] = "***MASKED***"
    
    return masked


def paginate(items: list, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
    """Paginate a list of items."""
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    
    return {
        'items': items[start:end],
        'page': page,
        'page_size': page_size,
        'total': total,
        'pages': (total + page_size - 1) // page_size
    }
