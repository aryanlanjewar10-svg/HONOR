
import time
from functools import wraps

def output_decorator(operation):

    def deco(func):

        @wraps(func)
        def value(*args, **kwargs):

            print("\n" + "=" * 40)
            print(f" OPERATION : {operation}")
            print(f" FUNCTION  : {func.__name__}")
            print(f" INPUT     : {args}")

            start_time = time.time()

            try:
                result = func(*args, **kwargs)

                end_time = time.time()

                print(f" OUTPUT    : {result}")
                print(f" STATUS    : SUCCESS")
                print(f" TIME      : {end_time - start_time:.6f} seconds")

                return result

            except Exception as e:

                print(f" ERROR     : {e}")
                print(f" STATUS    : FAILED")

                raise

            finally:
                print("=" * 40)

        return value

    return deco

@output_decorator("Adding")
def add(a, b):
    return a + b


@output_decorator("Subtracting")
def subtract(a, b):
    return a - b


@output_decorator("Multiplying")
def multiply(a, b):
    return a * b


@output_decorator("Dividing")
def divide(a, b):
    return a / b


@output_decorator("Power")
def power(a, b):
    return a ** b


# Main program

def main():

    print("\n DECORATOR-BASED CALCULATOR")

    while True:

        print("\n1. Addition")
        print("2. Subtraction")
        print("3. Multiplication")
        print("4. Division")
        print("5. Power")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "6":
            print("Thank you for using calculator!")
            break

        if choice not in ("1", "2", "3", "4", "5"):
            print("Invalid choice!")
            continue

        try:
            a = float(input("Enter first number: "))
            b = float(input("Enter second number: "))

            if choice == "1":
                add(a, b)

            elif choice == "2":
                subtract(a, b)

            elif choice == "3":
                multiply(a, b)

            elif choice == "4":
                divide(a, b)

            elif choice == "5":
                power(a, b)

        except ValueError:
            print("Please enter valid numbers!")

        except ZeroDivisionError:
            print("Cannot divide by zero!")


if __name__ == "__main__":
    main()
    
