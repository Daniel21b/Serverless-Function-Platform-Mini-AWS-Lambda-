"""
Secure execution engine for running user code in isolated subprocesses.
"""

import subprocess
import tempfile
import os
import time
import logging
from typing import Dict, Any
from .utils import sanitize_output

logger = logging.getLogger(__name__)

class ExecutionEngine:
    """
    Handles secure execution of Python code in isolated subprocesses.
    """
    
    def __init__(self, timeout: int = 5, max_memory: int = 100 * 1024 * 1024):
        """
        Initialize the execution engine.
        
        Args:
            timeout: Maximum execution time in seconds (default: 5)
            max_memory: Maximum memory usage in bytes (default: 100MB)
        """
        self.timeout = timeout
        self.max_memory = max_memory
        logger.info(f"ExecutionEngine initialized with timeout={timeout}s, max_memory={max_memory/1024/1024:.1f}MB")
    
    def execute_code(self, code: str) -> Dict[str, Any]:
        """
        Execute Python code in a secure subprocess.
        
        Args:
            code: Python code to execute
            
        Returns:
            Dictionary containing execution results
        """
        start_time = time.time()
        
        try:
            # Create a temporary file for the code
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
                # Write the code to the temporary file
                temp_file.write(code)
                temp_file_path = temp_file.name
            
            try:
                # Execute the code in a subprocess with timeout
                result = subprocess.run(
                    [sys.executable, temp_file_path],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                    cwd=tempfile.gettempdir(),  # Run in temp directory
                    env=self._get_safe_environment()
                )
                
                execution_time = time.time() - start_time
                
                # Process the results
                if result.returncode == 0:
                    # Success
                    output = sanitize_output(result.stdout)
                    logger.info(f"Code executed successfully in {execution_time:.3f}s")
                    return {
                        'status': 'success',
                        'output': output,
                        'execution_time': execution_time,
                        'return_code': result.returncode
                    }
                else:
                    # Execution error
                    error_output = sanitize_output(result.stderr or result.stdout)
                    logger.warning(f"Code execution failed with return code {result.returncode}")
                    return {
                        'status': 'error',
                        'error': f"Execution failed: {error_output}",
                        'execution_time': execution_time,
                        'return_code': result.returncode
                    }
                    
            except subprocess.TimeoutExpired:
                # Timeout
                execution_time = time.time() - start_time
                logger.warning(f"Code execution timed out after {execution_time:.3f}s")
                return {
                    'status': 'timeout',
                    'error': f'Execution timed out after {self.timeout} seconds',
                    'execution_time': execution_time,
                    'return_code': -1
                }
                
            except Exception as e:
                # Unexpected error
                execution_time = time.time() - start_time
                logger.error(f"Unexpected error during code execution: {str(e)}")
                return {
                    'status': 'error',
                    'error': f'Execution engine error: {str(e)}',
                    'execution_time': execution_time,
                    'return_code': -1
                }
                
        finally:
            # Clean up temporary file
            try:
                if 'temp_file_path' in locals():
                    os.unlink(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to clean up temporary file: {str(e)}")
    
    def _get_safe_environment(self) -> Dict[str, str]:
        """
        Create a safe environment for subprocess execution.
        
        Returns:
            Dictionary of environment variables
        """
        # Start with a minimal environment
        safe_env = {
            'PATH': os.environ.get('PATH', ''),
            'PYTHONPATH': '',
            'PYTHONIOENCODING': 'utf-8',
            'LANG': 'en_US.UTF-8',
            'LC_ALL': 'en_US.UTF-8'
        }
        
        # Remove potentially dangerous environment variables
        dangerous_vars = [
            'PYTHONPATH', 'PYTHONSTARTUP', 'PYTHONHOME',
            'LD_LIBRARY_PATH', 'LD_PRELOAD',
            'HOME', 'USER', 'USERNAME',
            'TMPDIR', 'TMP', 'TEMP'
        ]
        
        for var in dangerous_vars:
            if var in safe_env:
                del safe_env[var]
        
        return safe_env
    
    def validate_code_safety(self, code: str) -> Dict[str, Any]:
        """
        Perform additional safety checks on code before execution.
        
        Args:
            code: Python code to validate
            
        Returns:
            Dictionary with validation results
        """
        issues = []
        
        # Check for potentially problematic patterns
        problematic_patterns = [
            ('import os', 'File system access'),
            ('import sys', 'System access'),
            ('import subprocess', 'Process execution'),
            ('import socket', 'Network access'),
            ('import urllib', 'Network access'),
            ('import requests', 'Network access'),
            ('import http', 'Network access'),
            ('eval(', 'Code evaluation'),
            ('exec(', 'Code execution'),
            ('__import__', 'Dynamic imports'),
            ('open(', 'File operations'),
            ('file(', 'File operations'),
            ('input(', 'User input'),
            ('raw_input(', 'User input'),
        ]
        
        code_lower = code.lower()
        for pattern, description in problematic_patterns:
            if pattern in code_lower:
                issues.append(f"Potentially unsafe: {description} ({pattern})")
        
        # Check for infinite loops (basic check)
        if 'while True:' in code_lower and 'break' not in code_lower:
            issues.append("Potential infinite loop detected")
        
        return {
            'safe': len(issues) == 0,
            'issues': issues
        }

# Import sys at module level for subprocess execution
import sys
