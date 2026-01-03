import os
import sys

def check_file_readable(filepath):
    """Attempt to read a file to check for I/O errors (like Mac Error code -36)."""
    try:
        # Try opening and reading the file in chunks to catch read errors on specific bytes.
        chunk_size = 1024 * 1024  # 1MB chunks
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
        return True, ""
    except IOError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)

def main():
    print("--- Corrupted File Finder ---")
    directory = input("Enter the directory path to check for corrupted files (e.g. /path/to/folder): ").strip()
    
    # Expand user path (e.g. ~/Documents)
    directory = os.path.expanduser(directory)
    
    if not os.path.isdir(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return
        
    print(f"\nScanning directory: {directory}...")
    
    corrupt_files = []
    
    # Walk through the directory and all its subdirectories
    for root, dirs, files in os.walk(directory):
        for file in files:
            filepath = os.path.join(root, file)
            # Skip symbolic links to avoid loops or reading outside intended folders
            if os.path.islink(filepath):
                continue
            
            # Print the file currently being checked. It will be overwrityes
            
            is_good, error_msg = check_file_readable(filepath)
            
            if not is_good:
                sys.stdout.write("\n") # Newline since the \r line was printed
                print(f"[CORRUPT] {filepath}")
                print(f"  Error: {error_msg}")
                corrupt_files.append(filepath)
                
    sys.stdout.write("\n")
    print("\n--- Scan Complete ---")
    
    if not corrupt_files:
        print("No corrupted files found! All files appear to be readable.")
        return
        
    print(f"\nFound {len(corrupt_files)} corrupted files:")
    for f in corrupt_files:
        print(f" - {f}")
        
    # Ask for deletion confirmation
    print("\nWARNING: Deletion is permanent.")
    while True:
        response = input("Do you want to delete these corrupted files? (yes/no): ").strip().lower()
        if response in ['yes', 'y', 'no', 'n']:
            break
        print("Please answer 'yes' or 'no'.")
    
    if response in ['yes', 'y']:
        print("\nDeleting files...")
        for f in corrupt_files:
            try:
                os.remove(f)
                print(f"Deleted: {f}")
            except Exception as e:
                print(f"Failed to delete {f}: {str(e)}")
        print("Deletion process completed.")
    else:
        print("\nOperation cancelled. No files were deleted.")

if __name__ == "__main__":
    main()
