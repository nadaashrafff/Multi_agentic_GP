"""
Utility functions for parsing LLM responses.

Handles different response formats from various LLM providers (Gemini, Ollama, etc.)
"""

import logging

logger = logging.getLogger(__name__)


def extract_text_from_response(content) -> str:
    """
    Extract plain text from LLM response.content regardless of format.
    
    Handles three different response formats:
    1. Dict: {'type': 'text', 'text': '...', 'extras': {...}}
    2. List: [{'type': 'text', 'text': '...'}, ...]
    3. String: "plain text"
    
    Args:
        content: The response.content from an LLM invocation
    
    Returns:
        str: Extracted text content
    
    Examples:
        >>> # Gemini dict format
        >>> content = {'type': 'text', 'text': 'Hello world', 'extras': {}}
        >>> extract_text_from_response(content)
        'Hello world'
        
        >>> # Gemini list format
        >>> content = [{'type': 'text', 'text': 'Hello'}, {'type': 'text', 'text': 'world'}]
        >>> extract_text_from_response(content)
        'Hello'
        
        >>> # String format (Ollama/fallback)
        >>> content = "Hello world"
        >>> extract_text_from_response(content)
        'Hello world'
    """
    # Handle dict format (Gemini primary format)
    if isinstance(content, dict):
        # Try to get 'text' key first
        if 'text' in content:
            return str(content['text'])
        # Fallback to string representation of entire dict
        logger.warning(f"Dict response without 'text' key: {content}")
        return str(content)
    
    # Handle list format (Gemini secondary format)
    elif isinstance(content, list):
        if not content:
            logger.warning("Received empty list as response content")
            return ""
        
        # Get first element
        first_item = content[0]
        
        # If first item is a dict with 'text', extract it
        if isinstance(first_item, dict) and 'text' in first_item:
            return str(first_item['text'])
        
        # Otherwise just stringify the first item
        return str(first_item)
    
    # Handle string format (Ollama/default)
    else:
        return str(content) if content is not None else ""
