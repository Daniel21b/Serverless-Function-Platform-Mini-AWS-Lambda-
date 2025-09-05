#!/usr/bin/env python3
"""
Mini Lambda: A Lightweight Serverless Function Platform
Main application entry point for the Flask API Gateway.
"""

from flask import Flask, request, jsonify
import logging
import sys
import os

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.execution_engine import ExecutionEngine
from src.monitoring import MonitoringService
from src.utils import validate_request, format_response

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mini_lambda.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Initialize services
execution_engine = ExecutionEngine()
monitoring_service = MonitoringService()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify the service is running."""
    return jsonify({
        "status": "healthy",
        "service": "Mini Lambda",
        "version": "1.0.0"
    })

@app.route('/execute', methods=['POST'])
def execute_function():
    """
    Execute Python code in a secure sandboxed environment.
    
    Expected JSON payload:
    {
        "code": "print('Hello, World!')"
    }
    
    Returns:
    - 200: Success with output
    - 400: Bad request (invalid JSON or missing code)
    - 408: Request timeout (execution exceeded time limit)
    - 500: Internal server error
    """
    try:
        # Validate request
        validation_result = validate_request(request)
        if not validation_result['valid']:
            logger.warning(f"Invalid request: {validation_result['error']}")
            return jsonify({
                "status": "error",
                "error": validation_result['error']
            }), 400
        
        code = validation_result['code']
        logger.info(f"Received execution request for code: {code[:100]}...")
        
        # Execute the code using the execution engine
        execution_result = execution_engine.execute_code(code)
        
        # Log execution details
        monitoring_service.log_execution(execution_result)
        
        # Format and return response
        if execution_result['status'] == 'success':
            logger.info(f"Execution successful in {execution_result['execution_time']:.3f}s")
            return jsonify(format_response(execution_result)), 200
        elif execution_result['status'] == 'timeout':
            logger.warning(f"Execution timed out after {execution_result['execution_time']:.3f}s")
            return jsonify(format_response(execution_result)), 408
        else:
            logger.error(f"Execution failed: {execution_result.get('error', 'Unknown error')}")
            return jsonify(format_response(execution_result)), 500
            
    except Exception as e:
        logger.error(f"Unexpected error in execute_function: {str(e)}")
        return jsonify({
            "status": "error",
            "error": "Internal server error"
        }), 500

@app.route('/functions', methods=['GET'])
def list_functions():
    """
    List all registered functions (placeholder for future implementation).
    """
    return jsonify({
        "status": "success",
        "message": "Function registry not yet implemented",
        "functions": []
    })

@app.route('/functions', methods=['POST'])
def register_function():
    """
    Register a new function (placeholder for future implementation).
    """
    return jsonify({
        "status": "error",
        "error": "Function registration not yet implemented"
    }), 501

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "status": "error",
        "error": "Endpoint not found"
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({
        "status": "error",
        "error": "Method not allowed"
    }), 405

if __name__ == '__main__':
    logger.info("Starting Mini Lambda serverless function platform...")
    logger.info("Server will be available at http://127.0.0.1:5000")
    logger.info("Available endpoints:")
    logger.info("  GET  /health - Health check")
    logger.info("  POST /execute - Execute Python code")
    logger.info("  GET  /functions - List functions (future)")
    logger.info("  POST /functions - Register function (future)")
    
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,
        use_reloader=False,  # Disable reloader to avoid watchdog compatibility issues
        threaded=True
    )
