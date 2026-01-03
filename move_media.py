import os
import shutil
import argparse

def is_media_file(filename):
    media_extensions = {
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.heic', '.tiff', '.webp', # Images
        '.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm', '.m4v','.mpg','.mpeg'     # Videos
    }
    _, ext = os.path.splitext(filename)
    return ext.lower() in media_extensions

def get_unique_filename(destination_dir, filename):
    base, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    while os.path.exists(os.path.join(destination_dir, new_filename)):
        new_filename = f"{base}_{counter}{ext}"
        counter += 1
    return new_filename

def move_media_to_main(main_folder):
    if not os.path.exists(main_folder) or not os.path.isdir(main_folder):
        print(f"Error: The path '{main_folder}' is not a valid directory.")
        return

    main_folder = os.path.abspath(main_folder)
    print(f"Scanning directory: {main_folder}")

    files_moved = 0
    errors = 0

    # Walk through all directories and files using os.walk
    # It visits the root first, so files moved to main won't suddenly be moved again
    for root, dirs, files in os.walk(main_folder):
        # Skip the main folder itself since files are already there
        if root == main_folder:
            continue

        for file in files:
            if is_media_file(file):
                source_path = os.path.join(root, file)
                
                # Check for filename collisions and fix them
                dest_filename = get_unique_filename(main_folder, file)
                dest_path = os.path.join(main_folder, dest_filename)

                try:
                    shutil.move(source_path, dest_path)
                    print(f"Moved: '{os.path.relpath(source_path, main_folder)}' -> '{dest_filename}'")
                    files_moved += 1
                except Exception as e:
                    print(f"Failed to move {source_path}: {e}")
                    errors += 1

    print("\n--- Operation Complete ---")
    print(f"Total files moved: {files_moved}")
    if errors > 0:
        print(f"Total errors encountered: {errors}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Move all photos and videos from subfolders to the main folder.")
    parser.add_argument("folder_path", nargs="?", help="Path to the main directory")
    args = parser.parse_args()

    target_folder = args.folder_path
    if not target_folder:
        target_folder = input("Please enter the main folder location: ")
        
    target_folder = target_folder.strip().strip("'\"")
    move_media_to_main(target_folder)
