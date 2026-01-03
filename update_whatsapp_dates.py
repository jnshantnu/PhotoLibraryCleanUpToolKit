import os
import re
import subprocess
import datetime
import sys

def update_dates(directory):
    # Regex to match dates in filenames like:
    # 00000753-PHOTO-2018-12-01-22-39-09.jpg
    # 00000780-VIDEO-2018-12-01-22-39-24.mp4
    # GIF-2024-03-31-11-26-31.mp4
    pattern = re.compile(r'(?:PHOTO|VIDEO|GIF)-(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})')
    
    count = 0
    errors = 0

    if not os.path.exists(directory):
        print(f"Directory not found: {directory}")
        return

    for filename in os.listdir(directory):
        match = pattern.search(filename)
        if match:
            year, month, day, hour, minute, second = match.groups()
            
            # Format required by SetFile: 'MM/DD/YYYY HH:MM:SS'
            setfile_date = f"{month}/{day}/{year} {hour}:{minute}:{second}"
            
            filepath = os.path.join(directory, filename)
            
            try:
                # Update creation date (-d) and modification date (-m) using SetFile (macOS only)
                subprocess.run(['SetFile', '-d', setfile_date, '-m', setfile_date, filepath], check=True)
                
                # Also update access and modification time using os.utime just to be fully consistent across POSIX APIs
                dt = datetime.datetime(int(year), int(month), int(day), int(hour), int(minute), int(second))
                timestamp = dt.timestamp()
                os.utime(filepath, (timestamp, timestamp))
                
                count += 1
                if count % 100 == 0:
                    print(f"Processed {count} files...")
            except Exception as e:
                print(f"Error processing {filename}: {e}")
                errors += 1
        else:
            # Silently skip files that don't match the pattern (like .DS_Store)
            pass

    print(f"Done! Successfully updated dates for {count} files.")
    if errors > 0:
        print(f"Encountered errors on {errors} files.")

if __name__ == "__main__":
    target_directory = input("Enter the directory path containing the media files: ").strip()
    if target_directory:
        print(f"Starting date update for files in {target_directory}")
        update_dates(target_directory)
    else:
        print("No directory provided. Exiting.")
