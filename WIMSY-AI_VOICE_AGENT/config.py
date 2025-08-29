# Global store for API keys
API_KEYS = {
    "gemini": None,
    "murf": None,
    "assembly": None,
    "tavily": None,
    "openweather": None
}

def get_api_key(name):
    """Get an API key by name
    
    Args:
        name: The name of the API key (gemini, murf, assembly, tavily)
        
    Returns:
        The API key value or None if not set
    """
    return API_KEYS.get(name)

def set_api_key(name, value):
    """Set an API key
    
    Args:
        name: The name of the API key (gemini, murf, assembly, tavily)
        value: The API key value
    """
    API_KEYS[name] = value

def set_api_keys(keys):
    """Set multiple API keys at once
    
    Args:
        keys: Dictionary of API keys
    """
    for name, value in keys.items():
        if name in API_KEYS:
            API_KEYS[name] = value
