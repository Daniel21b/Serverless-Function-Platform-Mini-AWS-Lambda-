# Mini Lambda: A Lightweight Serverless Function Platform

A lightweight, on-demand serverless framework inspired by AWS Lambda. This project allows users to upload and execute small code snippets (functions) in isolated environments without managing servers. It's designed to showcase core concepts in systems design, distributed processing, and cloud-native architecture.

## 🔹 Project Goal

The goal of this project is to build a functional serverless platform from the ground up. This demonstrates a deep understanding of how modern cloud services operate, from API handling to sandboxed code execution and monitoring. It serves as a practical application of backend engineering and software architecture principles.

## ✨ Core Features

- **Function Execution**: Execute Python code snippets via a REST API with secure subprocess isolation
- **API Gateway**: A central REST endpoint (built with Flask) to trigger function executions securely and efficiently
- **Sandbox Execution Engine**: 
  - Secure Isolation: Executes user code in isolated subprocesses to prevent interference with the host system
  - Resource Management: Implements strict timeouts (5 seconds) to handle long-running or malicious code gracefully
- **Monitoring & Logging**: Captures logs, execution time, and status (success/failure) for every function invocation
- **User-Friendly Interface**: REST API for executing functions and viewing execution history

## ⚙️ System Design Overview

The platform is designed as a set of modular services that work together to handle the lifecycle of a serverless function:

1. **User/Developer** interacts with the platform via the API Gateway
2. **API Gateway** validates the request and forwards it to the Execution Engine
3. **Execution Engine** runs the code in a secure sandbox, enforcing resource limits
4. **Monitoring & Logging** service captures all relevant data throughout the process

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, Flask
- **Sandboxing**: Python subprocess module with secure environment isolation
- **Storage**: File-based logging system (with future database migration path)
- **API Testing**: cURL, Postman, or any HTTP client

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip for package management

### Installation & Running the Server

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd Serverless-Function-Platform-Mini-AWS-Lambda-
   ```

2. **Install the required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Flask application:**
   ```bash
   python main.py
   ```

   The server will start on http://127.0.0.1:5000

## 📖 API Usage

You can interact with the server using any API client or curl.

### Execute a Function

Send a POST request to the `/execute` endpoint with the Python code you want to run.

**Endpoint:** `POST /execute`

**Body:**
```json
{
  "code": "import sys; print(f'Hello from a serverless function on Python {sys.version_info.major}.{sys.version_info.minor}!')"
}
```

**Example curl Request:**
```bash
curl -X POST -H "Content-Type: application/json" \
-d '{"code": "for i in range(5):\n  print(f\"Line {i+1}\")"}' \
http://127.0.0.1:5000/execute
```

### ✅ Success Response (200 OK)

If the code executes successfully within the time limit, you'll receive its standard output.

```json
{
  "status": "success",
  "output": "Line 1\nLine 2\nLine 3\nLine 4\nLine 5",
  "execution_time": 0.123
}
```

### ❌ Error Response (Timeout - 408 Request Timeout)

If the code takes longer than the defined timeout (5 seconds).

```json
{
  "status": "timeout",
  "output": "Execution timed out after 5.0 seconds.",
  "execution_time": 5.001
}
```

### ❌ Error Response (Execution Error - 500 Internal Server Error)

If the code has syntax errors or runtime errors.

```json
{
  "status": "error",
  "output": "Execution failed: SyntaxError: invalid syntax",
  "execution_time": 0.045
}
```

### Health Check

**Endpoint:** `GET /health`

```bash
curl http://127.0.0.1:5000/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Mini Lambda",
  "version": "1.0.0"
}
```

## 🏗️ Project Structure

```
Serverless-Function-Platform-Mini-AWS-Lambda-/
├── main.py                 # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/                   # Source code package
│   ├── __init__.py        # Package initialization
│   ├── execution_engine.py # Secure code execution engine
│   ├── monitoring.py      # Logging and metrics service
│   └── utils.py           # Utility functions
└── logs/                  # Execution logs (created automatically)
    └── executions_YYYY-MM-DD.jsonl
```

## 🔒 Security Features

- **Subprocess Isolation**: Code runs in separate processes with limited environment access
- **Timeout Protection**: 5-second execution limit prevents infinite loops
- **Output Sanitization**: Removes potentially dangerous control characters
- **Resource Limits**: Memory and execution time constraints
- **Input Validation**: Comprehensive request validation and sanitization

## 📊 Monitoring & Logging

The platform automatically logs all executions with:
- Execution timestamp
- Status (success/error/timeout)
- Execution time
- Output length
- Error details (if any)

Logs are stored in daily JSONL files in the `logs/` directory for easy analysis.

## 🗺️ Project Roadmap

This project is being built iteratively. Future enhancements include:

- [ ] **Full Function Registry**: Implement endpoints to save, list, and manage functions by name
- [ ] **Dockerized Execution**: Integrate Docker for superior sandboxing and multi-language support (Node.js)
- [ ] **Persistent Database**: Move from a file-based registry to a robust database like SQLite or PostgreSQL
- [ ] **Async Worker Queue**: Implement a task queue (like Celery/Redis) to handle function executions asynchronously
- [ ] **Web Dashboard**: Build a simple React or Streamlit frontend for easier management
- [ ] **Function Versioning**: Support multiple versions of the same function
- [ ] **Rate Limiting**: Implement API rate limiting and usage quotas
- [ ] **Authentication**: Add user authentication and authorization

## 🧪 Testing

Test the platform with various code examples:

```bash
# Simple print statement
curl -X POST -H "Content-Type: application/json" \
-d '{"code": "print(\"Hello, Mini Lambda!\")"}' \
http://127.0.0.1:5000/execute

# Mathematical calculation
curl -X POST -H "Content-Type: application/json" \
-d '{"code": "result = sum(range(1, 101)); print(f\"Sum of 1-100: {result}\")"}' \
http://127.0.0.1:5000/execute

# Loop with output
curl -X POST -H "Content-Type: application/json" \
-d '{"code": "for i in range(3):\n  print(f\"Iteration {i+1}\")"}' \
http://127.0.0.1:5000/execute
```

## 📄 License

Distributed under the MIT License. See LICENSE for more information.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

If you have any questions or issues, please open an issue on GitHub.
