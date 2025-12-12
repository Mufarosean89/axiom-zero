"""
Complete examples demonstrating Axiom Zero end-to-end verification
"""

from typing import Optional

# Example 1: Safe Division
def safe_divide(x: int, y: int) -> Optional[int]:
    """Returns x/y if y != 0, else None"""
    if y == 0:
        return None
    return x // y

# Example 2: Absolute Value
def abs_value(n: int) -> int:
    """Returns absolute value of n"""
    if n < 0:
        return -n
    return n

# Example 3: Maximum of Two Numbers
def max_two(a: int, b: int) -> int:
    """Returns maximum of a and b"""
    if a > b:
        return a
    return b

# Example 4: Factorial (Recursive)
def factorial(n: int) -> int:
    """
    Returns factorial of n
    Precondition: n >= 0
    """
    if n == 0:
        return 1
    return n * factorial(n - 1)

# Example 5: List Sum
def list_sum(nums: list) -> int:
    """Returns sum of all numbers in list"""
    total = 0
    for num in nums:
        total += num
    return total

# Example 6: GCD (Greatest Common Divisor)
def gcd(a: int, b: int) -> int:
    """Returns GCD of a and b using Euclidean algorithm"""
    while b != 0:
        a, b = b, a % b
    return abs(a)

# Example 7: Is Even
def is_even(n: int) -> bool:
    """Returns True if n is even"""
    return n % 2 == 0

# Example 8: Clamp Value
def clamp(value: int, min_val: int, max_val: int) -> int:
    """Clamps value between min_val and max_val"""
    if value < min_val:
        return min_val
    if value > max_val:
        return max_val
    return value

# Example 9: Safe List Access
def safe_get(lst: list, index: int, default=None):
    """Returns lst[index] if valid, else default"""
    if 0 <= index < len(lst):
        return lst[index]
    return default

# Example 10: Power of Two Check
def is_power_of_two(n: int) -> bool:
    """Returns True if n is a power of two"""
    if n <= 0:
        return False
    return (n & (n - 1)) == 0
