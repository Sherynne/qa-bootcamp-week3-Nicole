

# Function without parameters
def greet():
    print("Hello Nicole")

greet()


# Function with parameters
def greet_user(name):
    print("Hello", name)

greet_user("Nicole")


# Function with a return value
def add_numbers(a, b):
    return a + b

result = add_numbers(10, 20)
print(result)


# Function with a default parameter
def welcome(name="Guest"):
    print("Welcome", name)

welcome()
welcome("Nicole")