import os
import argparse
import hashlib

def compute_file_hash(filepath, chunk_size=1024 * 1024):
    """Compute a SHA-256 hash of a file's contents, reading in chunks."""
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                hasher.update(chunk)
        return hasher.hexdigest()
    except OSError as e:
        print(f"Error reading file {filepath}: {e}")
        return None

def get_duplicates(root_dir):
    """
    Find duplicate files based on name, file type (extension), size, and content hash.
    Prefers keeping the file in the root directory and marking the ones in subdirectories for deletion.
    """
    # Dictionary to store file matches. Key: (name, extension, size), Value: list of paths
    file_registry = {}
    
    # Traverse the directory tree
    for dirpath, _, filenames in os.walk(root_dir):
        for filename in filenames:
            # Skip hidden files like .DS_Store
            if filename.startswith('.'):
                continue
                
            filepath = os.path.join(dirpath, filename)
            
            try:
                 # Check if it is a file (and not a symlink to a dir, etc)
                if not os.path.isfile(filepath):
                    continue
                size = os.path.getsize(filepath)
            except OSError as e:
                print(f"Error reading file {filepath}: {e}")
                continue
            
            # Split filename into name and extension
            name, ext = os.path.splitext(filename)
            
            # Use lower() to make comparison case-insensitive (useful on macOS)
            key = (name.lower(), ext.lower(), size)
            
            if key not in file_registry:
                file_registry[key] = []
            file_registry[key].append(filepath)
            
    duplicates_to_delete = []

    for key, paths in file_registry.items():
        if len(paths) <= 1:
            continue

        # Name/extension/size matching alone isn't enough to call files
        # duplicates - group by content hash so distinct files that happen
        # to share a name and size are never marked for deletion.
        hash_groups = {}
        for p in paths:
            file_hash = compute_file_hash(p)
            if file_hash is None:
                continue
            hash_groups.setdefault(file_hash, []).append(p)

        for hash_paths in hash_groups.values():
            if len(hash_paths) <= 1:
                continue

            # Try to find one that is directly in the root directory
            root_file = None
            for p in hash_paths:
                if os.path.dirname(p) == root_dir:
                    root_file = p
                    break

            if root_file:
                # Keep root_file, mark others as duplicates for deletion
                for p in hash_paths:
                    if p != root_file:
                        duplicates_to_delete.append((p, root_file))
            else:
                # None are in the root directory.
                # Keep the shallowest one, mark the rest for deletion.
                # Sort by directory depth (number of path separators), not
                # raw string length, so a longer-but-shallower path wins.
                hash_paths.sort(key=lambda x: x.count(os.sep))
                root_file = hash_paths[0]
                for p in hash_paths[1:]:
                    duplicates_to_delete.append((p, root_file))

    return duplicates_to_delete

def main():
    parser = argparse.ArgumentParser(description="Find and delete duplicate files by comparing name, type, and size.")
    parser.add_argument("root_dir", help="The root directory to scan for duplicates.")
    args = parser.parse_args()
    
    root_dir = os.path.abspath(args.root_dir)
    
    if not os.path.isdir(root_dir):
        print(f"Error: '{root_dir}' is not a valid directory.")
        return
        
    print(f"Scanning for duplicates in: {root_dir}")
    print("Criteria for duplicate: Same name, same file type, and same size.\n")
    
    duplicates = get_duplicates(root_dir)
    
    if not duplicates:
        print("No duplicates found. All files are unique.")
        return
        
    print(f"Found {len(duplicates)} duplicate files:")
    for duplicate_path, kept_path in duplicates:
        print(f" - MARKED FOR DELETION: {duplicate_path}")
        print(f"   (Duplicate of: {kept_path})")
    
    print() # newline
    confirm = input(f"Do you want to delete these {len(duplicates)} duplicate files? (yes/no): ")
    
    if confirm.lower() in ['yes', 'y']:
        deleted_count = 0
        error_count = 0
        for duplicate_path, _ in duplicates:
            try:
                os.remove(duplicate_path)
                print(f"Deleted: {duplicate_path}")
                deleted_count += 1
            except OSError as e:
                print(f"Error deleting {duplicate_path}: {e}")
                error_count += 1
                
        print(f"\nSuccessfully deleted {deleted_count} files.")
        if error_count > 0:
            print(f"Failed to delete {error_count} files.")
    else:
        print("Deletion cancelled. No files were modified.")

if __name__ == "__main__":
    main()
