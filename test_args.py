
import sys
import os

print("--- Argument Test Script ---")
print(f"Number of arguments: {len(sys.argv)}")
print(f"Argument List: {sys.argv}")

# Try to list the directory if path is provided
if len(sys.argv) > 2 and sys.argv[1] == '--path':
    path = sys.argv[2]
    print(f"Attempting to access path: {path}")
    if os.path.exists(path):
        print(f"Path exists. Contents: {os.listdir(path)}")
    else:
        print("Path does not exist.")
print("--- End of Script ---")
