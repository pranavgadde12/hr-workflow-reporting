"""
Validators - Business rule validation utilities
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class RequestValidator:
    """Validates requests against business rules."""
    
    @staticmethod
    def validate_role_change(request: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate role change request.
        
        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []
        
        required_fields = ['employee_id', 'new_role', 'effective_date', 'manager_id']
        for field in required_fields:
            if field not in request or not request[field]:
                errors.append(f"Missing required field: {field}")
        
        # Validate date format
        if 'effective_date' in request:
            if not RequestValidator._is_valid_date(request['effective_date']):
                errors.append("Invalid date format")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_access_request(request: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate access request.
        
        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []
        
        required_fields = ['employee_id', 'systems', 'access_level']
        for field in required_fields:
            if field not in request or not request[field]:
                errors.append(f"Missing required field: {field}")
        
        # Validate access level
        valid_levels = ['viewer', 'editor', 'admin']
        if 'access_level' in request and request['access_level'] not in valid_levels:
            errors.append(f"Invalid access level: {request['access_level']}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def _is_valid_date(date_str: str) -> bool:
        """Check if date string is valid."""
        from datetime import datetime
        try:
            datetime.fromisoformat(date_str)
            return True
        except (ValueError, TypeError):
            return False


class AccessLevelValidator:
    """Validates access levels and permissions."""
    
    VALID_ACCESS_LEVELS = {
        'viewer': 1,
        'editor': 2,
        'admin': 3,
        'superuser': 4
    }
    
    @staticmethod
    def is_valid_level(level: str) -> bool:
        """Check if access level is valid."""
        return level in AccessLevelValidator.VALID_ACCESS_LEVELS
    
    @staticmethod
    def can_grant_level(granter_level: str, grantee_level: str) -> bool:
        """Check if granter can grant a level."""
        if not (AccessLevelValidator.is_valid_level(granter_level) and 
                AccessLevelValidator.is_valid_level(grantee_level)):
            return False
        
        granter_rank = AccessLevelValidator.VALID_ACCESS_LEVELS[granter_level]
        grantee_rank = AccessLevelValidator.VALID_ACCESS_LEVELS[grantee_level]
        
        return granter_rank > grantee_rank
