import structlog
import logging
import sys
import time
from typing import Any, Dict
from pathlib import Path

def add_file_line(logger: structlog.BoundLogger, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Custom processor to add file name and line number to log entries.
    """
    # Get the caller's frame (skipping structlog internal calls)
    frame = sys._getframe(3)
    
    # Extract file path and line number
    file_path = frame.f_code.co_filename
    line_no = frame.f_lineno
    
    # Convert absolute path to relative path for cleaner output
    relative_path = Path(file_path).relative_to(Path.cwd())
    
    # Add to event dict
    event_dict["file"] = str(relative_path)
    event_dict["line"] = line_no
    
    return event_dict

def setup_logger(log_level: str = "INFO") -> structlog.BoundLogger:
    """
    Set up and configure the structured logger.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Configured structured logger instance
    """
    # Configure standard logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper())
    )
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            add_file_line,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        wrapper_class=structlog.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    return structlog.get_logger()