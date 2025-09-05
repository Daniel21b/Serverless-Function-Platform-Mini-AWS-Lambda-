"""
Utility functions for request validation and response formatting.
"""

import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def validate_request(request) -> Dict[str, Any]:
    """
    Validate incoming request for code execution.
    
    Args:
        request: Flask request object
        
    Returns:
        Dict containing validation result with 'valid' boolean and 'code' or 'error'
    """
    try:
        # Check if request has JSON data
        if not request.is_json:
            return {
                'valid': False,
                'error': 'Request must be JSON'
            }
        
        # Parse JSON data
        data = request.get_json()
        if not data:
            return {
                'valid': False,
                'error': 'Empty JSON payload'
            }
        
        # Check if 'code' field exists
        if 'code' not in data:
            return {
                'valid': False,
                'error': 'Missing required field: code'
            }
        
        code = data['code']
        
        # Validate code is a string
        if not isinstance(code, str):
            return {
                'valid': False,
                'error': 'Code must be a string'
            }
        
        # Check if code is not empty
        if not code.strip():
            return {
                'valid': False,
                'error': 'Code cannot be empty'
            }
        
        # Basic security checks
        if len(code) > 10000:  # 10KB limit
            return {
                'valid': False,
                'error': 'Code exceeds maximum length of 10,000 characters'
            }
        
        # Check for potentially dangerous imports/operations
        dangerous_patterns = [
            'import os',
            'import sys',
            'import subprocess',
            'import socket',
            'import urllib',
            'import requests',
            'import http',
            'eval(',
            'exec(',
            '__import__',
            'open(',
            'file(',
            'input(',
            'raw_input(',
        ]
        
        code_lower = code.lower()
        for pattern in dangerous_patterns:
            if pattern in code_lower:
                logger.warning(f"Potentially dangerous pattern detected: {pattern}")
                # Note: We're not blocking these for now, but logging them
                # In a production environment, you might want to block them
        
        return {
            'valid': True,
            'code': code
        }
        
    except json.JSONDecodeError as e:
        return {
            'valid': False,
            'error': f'Invalid JSON: {str(e)}'
        }
    except Exception as e:
        logger.error(f"Unexpected error in validate_request: {str(e)}")
        return {
            'valid': False,
            'error': 'Request validation failed'
        }

def format_response(execution_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format execution result for API response.
    
    Args:
        execution_result: Result from execution engine
        
    Returns:
        Formatted response dictionary
    """
    response = {
        'status': execution_result['status']
    }
    
    if execution_result['status'] == 'success':
        response['output'] = execution_result['output']
        response['execution_time'] = execution_result['execution_time']
    elif execution_result['status'] == 'timeout':
        response['output'] = f"Execution timed out after {execution_result['execution_time']:.1f} seconds."
        response['execution_time'] = execution_result['execution_time']
    else:  # error
        response['output'] = execution_result.get('error', 'Unknown error occurred')
        response['execution_time'] = execution_result.get('execution_time', 0)
    
    return response

def sanitize_output(output: str, max_length: int = 5000) -> str:
    """
    Sanitize output to prevent potential security issues.
    
    Args:
        output: Raw output string
        max_length: Maximum length for output
        
    Returns:
        Sanitized output string
    """
    if not output:
        return ""
    
    # Truncate if too long
    if len(output) > max_length:
        output = output[:max_length] + "\n... (output truncated)"
    
    # Remove any potential control characters that could cause issues
    # Keep only printable characters and common whitespace
    sanitized = ""
    for char in output:
        if char.isprintable() or char in '\n\t\r ':
            sanitized += char
        else:
            sanitized += '?'
    
    return sanitized
