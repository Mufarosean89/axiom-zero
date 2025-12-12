from typing import Optional

def safe_divide(x: int, y: int) -> Optional[int]:
    """
    Returns x/y if y != 0, else None
    
    This is a safety-critical function that must handle division by zero.
    """
    if y == 0:
        return None
    return x // y
