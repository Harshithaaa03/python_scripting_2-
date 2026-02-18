import os
import shutil
import logging
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import getpass


# Configuration

MONITORED_DIR = './sample_input'  # Production/shared directory
SHADOW_DIR = './shadow'           # Secure backup location
LOG_FILE = './logs/recovery.log'

# Ensure directories exist
os.makedirs(SHADOW_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# Logging Setup
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Helper Function
def restore_file(file_path):
    """
    Restore a deleted file from the shadow directory.
    """
    shadow_path = os.path.join(SHADOW_DIR, os.path.relpath(file_path, MONITORED_DIR))
    if os.path.exists(shadow_path):
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        shutil.copy2(shadow_path, file_path)
        logging.info(f"Restored file: {file_path}")
        print(f"[INFO] Restored file: {file_path}")
    else:
        logging.warning(f"File missing in shadow directory: {file_path}")
        print(f"[WARNING] File missing in shadow directory: {file_path}")

def backup_file(file_path):
    """
    Backup a file to the shadow directory.
    """
    shadow_path = os.path.join(SHADOW_DIR, os.path.relpath(file_path, MONITORED_DIR))
    os.makedirs(os.path.dirname(shadow_path), exist_ok=True)
    shutil.copy2(file_path, shadow_path)
    logging.info(f"Backed up file: {file_path}")

# Event Handler
class DeletionHandler(FileSystemEventHandler):
    def on_deleted(self, event):
        if not event.is_directory:
            user = getpass.getuser()
            logging.info(f"File deleted: {event.src_path} by {user}")
            restore_file(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            backup_file(event.src_path)

    def on_created(self, event):
        if not event.is_directory:
            backup_file(event.src_path)

# Observer Setup
if __name__ == "__main__":
    print(f"[INFO] Monitoring {MONITORED_DIR} for deletions...")
    event_handler = DeletionHandler()
    observer = Observer()
    observer.schedule(event_handler, path=MONITORED_DIR, recursive=True)
    observer.start()
    try:
        while True:
            pass  
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
