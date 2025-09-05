"""
Monitoring and logging service for tracking function executions.
"""

import json
import os
import time
import logging
from datetime import datetime
from typing import Dict, Any, List
from collections import defaultdict

logger = logging.getLogger(__name__)

class MonitoringService:
    """
    Handles monitoring, logging, and metrics collection for function executions.
    """
    
    def __init__(self, log_dir: str = "logs"):
        """
        Initialize the monitoring service.
        
        Args:
            log_dir: Directory to store execution logs
        """
        self.log_dir = log_dir
        self.metrics = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'timeout_executions': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'executions_by_hour': defaultdict(int),
            'executions_by_status': defaultdict(int)
        }
        
        # Create log directory if it doesn't exist
        os.makedirs(self.log_dir, exist_ok=True)
        
        logger.info(f"MonitoringService initialized with log directory: {self.log_dir}")
    
    def log_execution(self, execution_result: Dict[str, Any]) -> None:
        """
        Log execution details and update metrics.
        
        Args:
            execution_result: Result from execution engine
        """
        try:
            # Create log entry
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'status': execution_result['status'],
                'execution_time': execution_result.get('execution_time', 0),
                'return_code': execution_result.get('return_code', -1),
                'output_length': len(execution_result.get('output', '')),
                'error': execution_result.get('error', None)
            }
            
            # Write to daily log file
            self._write_to_daily_log(log_entry)
            
            # Update metrics
            self._update_metrics(execution_result)
            
            # Log to application logger
            logger.info(f"Execution logged: {execution_result['status']} in {execution_result.get('execution_time', 0):.3f}s")
            
        except Exception as e:
            logger.error(f"Failed to log execution: {str(e)}")
    
    def _write_to_daily_log(self, log_entry: Dict[str, Any]) -> None:
        """
        Write execution log to daily log file.
        
        Args:
            log_entry: Log entry to write
        """
        try:
            # Create filename based on current date
            date_str = datetime.now().strftime('%Y-%m-%d')
            log_file = os.path.join(self.log_dir, f"executions_{date_str}.jsonl")
            
            # Append log entry to file
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
                
        except Exception as e:
            logger.error(f"Failed to write to daily log: {str(e)}")
    
    def _update_metrics(self, execution_result: Dict[str, Any]) -> None:
        """
        Update execution metrics.
        
        Args:
            execution_result: Result from execution engine
        """
        try:
            status = execution_result['status']
            execution_time = execution_result.get('execution_time', 0)
            current_hour = datetime.now().strftime('%Y-%m-%d %H:00')
            
            # Update counters
            self.metrics['total_executions'] += 1
            self.metrics['executions_by_status'][status] += 1
            self.metrics['executions_by_hour'][current_hour] += 1
            
            # Update status-specific counters
            if status == 'success':
                self.metrics['successful_executions'] += 1
            elif status == 'error':
                self.metrics['failed_executions'] += 1
            elif status == 'timeout':
                self.metrics['timeout_executions'] += 1
            
            # Update execution time metrics
            self.metrics['total_execution_time'] += execution_time
            if self.metrics['total_executions'] > 0:
                self.metrics['average_execution_time'] = (
                    self.metrics['total_execution_time'] / self.metrics['total_executions']
                )
                
        except Exception as e:
            logger.error(f"Failed to update metrics: {str(e)}")
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get current execution metrics.
        
        Returns:
            Dictionary containing current metrics
        """
        return {
            'metrics': self.metrics.copy(),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_execution_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent execution history.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of recent execution logs
        """
        try:
            # Get today's log file
            date_str = datetime.now().strftime('%Y-%m-%d')
            log_file = os.path.join(self.log_dir, f"executions_{date_str}.jsonl")
            
            if not os.path.exists(log_file):
                return []
            
            # Read recent entries
            entries = []
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # Get last 'limit' entries
            for line in lines[-limit:]:
                try:
                    entry = json.loads(line.strip())
                    entries.append(entry)
                except json.JSONDecodeError:
                    continue
            
            return entries
            
        except Exception as e:
            logger.error(f"Failed to get execution history: {str(e)}")
            return []
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get system health status based on recent executions.
        
        Returns:
            Dictionary containing health status
        """
        try:
            recent_history = self.get_execution_history(limit=50)
            
            if not recent_history:
                return {
                    'status': 'healthy',
                    'message': 'No recent executions',
                    'last_execution': None
                }
            
            # Calculate success rate from recent executions
            total_recent = len(recent_history)
            successful_recent = sum(1 for entry in recent_history if entry['status'] == 'success')
            success_rate = (successful_recent / total_recent) * 100 if total_recent > 0 else 0
            
            # Get last execution time
            last_execution = recent_history[-1]['timestamp'] if recent_history else None
            
            # Determine health status
            if success_rate >= 90:
                health_status = 'healthy'
            elif success_rate >= 70:
                health_status = 'degraded'
            else:
                health_status = 'unhealthy'
            
            return {
                'status': health_status,
                'success_rate': success_rate,
                'total_recent_executions': total_recent,
                'successful_recent_executions': successful_recent,
                'last_execution': last_execution,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get health status: {str(e)}")
            return {
                'status': 'unknown',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def cleanup_old_logs(self, days_to_keep: int = 30) -> None:
        """
        Clean up old log files to prevent disk space issues.
        
        Args:
            days_to_keep: Number of days of logs to keep
        """
        try:
            import glob
            from datetime import datetime, timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            
            # Find all log files
            log_pattern = os.path.join(self.log_dir, "executions_*.jsonl")
            log_files = glob.glob(log_pattern)
            
            deleted_count = 0
            for log_file in log_files:
                try:
                    # Extract date from filename
                    filename = os.path.basename(log_file)
                    date_str = filename.replace('executions_', '').replace('.jsonl', '')
                    file_date = datetime.strptime(date_str, '%Y-%m-%d')
                    
                    # Delete if older than cutoff
                    if file_date < cutoff_date:
                        os.remove(log_file)
                        deleted_count += 1
                        logger.info(f"Deleted old log file: {log_file}")
                        
                except Exception as e:
                    logger.warning(f"Failed to process log file {log_file}: {str(e)}")
            
            logger.info(f"Cleanup completed: deleted {deleted_count} old log files")
            
        except Exception as e:
            logger.error(f"Failed to cleanup old logs: {str(e)}")
