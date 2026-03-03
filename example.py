"""
Example Python file to demonstrate the AI Code Analyzer.
"""


def calculate_sum(numbers):
    """Calculate the sum of a list of numbers."""
    total = 0
    for num in numbers:
        total = total + num
    return total


def calculate_sum_comprehension(numbers):
    return sum([num for num in numbers])


class DataProcessor:
    """Process and transform data."""
    
    def __init__(self, data):
        self.data = data
        self.processed = False
    
    def process(self):
        """Process the data."""
        self.processed = True
        return self.data
    
    def get_data(self):
        return self.data


class UserManager:
    """Manage user information."""
    
    def __init__(self):
        self.users = []
    
    def add_user(self, name, email):
        user = {"name": name, "email": email}
        self.users.append(user)
        return user
    
    def get_users(self):
        return self.users


def main():
    """Main function."""
    numbers = [1, 2, 3, 4, 5]
    result = calculate_sum(numbers)
    print(f"Sum: {result}")
    
    processor = DataProcessor([1, 2, 3])
    processor.process()
    
    manager = UserManager()
    manager.add_user("John", "john@example.com")


if __name__ == "__main__":
    main()
