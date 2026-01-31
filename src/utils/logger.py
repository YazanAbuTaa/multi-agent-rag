"""Logging configuration using loguru."""

import sys
from loguru import logger
from src.config import settings


def setup_logger(name: str = None):
    """
    Setup and configure logger.
    
    Args:
        name: Logger name (module name)
        
    Returns:
        Configured logger instance
    """
    # Remove default handler
    logger.remove()
    
    # Add custom handler based on configuration
    if settings.log_format == "json":
        logger.add(
            sys.stdout,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            level=settings.log_level,
            serialize=True,
        )
    else:
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
            level=settings.log_level,
            colorize=True,
        )
    
    # Add file handler for production
    if not settings.debug:
        logger.add(
            "logs/genie_{time}.log",
            rotation="500 MB",
            retention="10 days",
            level=settings.log_level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        )
    
    return logger.bind(module=name) if name else logger
