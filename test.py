# Dummy script for testing Git integration

def greet(name: str) -> str:
    """Return a greeting message."""
    return f"Hello, {name}! Welcome to Databricks."


def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


if __name__ == "__main__":
    print(greet("world"))
    print(f"2 + 3 = {add_numbers(2, 3)}")
