
import os
import sys
import shutil
import logging
import argparse
import hashlib

from pathlib import Path
from datetime import datetime


# ==================================================
# WINDOWS AUTOMATIC BACKUP SYSTEM
# ==================================================

DEFAULT_SOURCE = Path.home() / "Documents"
DEFAULT_DESTINATION = Path.home() / "Backups"

LOG_FILE = Path(__file__).resolve().parent / "backup.log"


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==================================================
# BACKUP STATISTICS
# ==================================================

stats = {
    "copied": 0,
    "skipped": 0,
    "failed": 0,
    "verified": 0
}


# ==================================================
# SHA256 CHECKSUM
# ==================================================

def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# ==================================================
# CHECK SOURCE AND DESTINATION
# ==================================================

def validate_paths(source, destination):

    source = Path(source).expanduser().resolve()
    destination = Path(destination).expanduser().resolve()

    if not source.exists() or not source.is_dir():

        raise ValueError("Source directory does not exist.")

    if source == destination:

        raise ValueError("Source and destination cannot be the same.")

    if source in destination.parents:

        raise ValueError(
            "Backup destination cannot be inside source directory."
        )

    if destination in source.parents:

        raise ValueError(
            "Source cannot be inside backup destination."
        )

    return source, destination


# ==================================================
# COPY FILES SAFELY
# ==================================================

def copy_directory(source, destination):

    global stats

    try:

        destination.mkdir(parents=True, exist_ok=True)

    except OSError as error:

        print("Cannot create directory:", destination)
        print("Reason:", error)

        logging.error("Directory creation failed: %s", error)

        stats["failed"] += 1

        return

    try:

        entries = list(source.iterdir())

    except PermissionError:

        print("SKIPPED - Access denied:", source)

        logging.warning("Access denied: %s", source)

        stats["skipped"] += 1

        return

    except OSError as error:

        print("SKIPPED:", source, error)

        logging.warning("Cannot read directory: %s - %s", source, error)

        stats["skipped"] += 1

        return

    for item in entries:

        target = destination / item.name

        try:

            if item.is_symlink():

                print("SKIPPED - Symbolic link:", item)

                stats["skipped"] += 1

                continue

            if item.is_dir():

                copy_directory(item, target)

            elif item.is_file():

                try:

                    shutil.copy2(item, target)

                    stats["copied"] += 1

                    print("COPIED:", item.name)

                except PermissionError:

                    print("SKIPPED - Access denied:", item)

                    logging.warning("Access denied: %s", item)

                    stats["skipped"] += 1

                except OSError as error:

                    print("FAILED:", item, error)

                    logging.error("Copy failed: %s - %s", item, error)

                    stats["failed"] += 1

        except PermissionError:

            print("SKIPPED - Access denied:", item)

            logging.warning("Access denied: %s", item)

            stats["skipped"] += 1

        except OSError as error:

            print("FAILED:", item, error)

            logging.error("Processing failed: %s - %s", item, error)

            stats["failed"] += 1


# ==================================================
# VERIFY BACKUP USING SHA256
# ==================================================

def verify_backup(source, backup):

    global stats

    print("\nVerifying backup...")

    for original in source.rglob("*"):

        try:

            if original.is_symlink() or not original.is_file():
                continue

            relative_path = original.relative_to(source)

            copied_file = backup / relative_path

            if not copied_file.is_file():

                continue

            original_hash = calculate_hash(original)

            copied_hash = calculate_hash(copied_file)

            if original_hash == copied_hash:

                stats["verified"] += 1

            else:

                print("VERIFICATION FAILED:", relative_path)

                logging.error("Checksum mismatch: %s", relative_path)

                stats["failed"] += 1

        except (PermissionError, OSError) as error:

            print("VERIFICATION SKIPPED:", original)

            logging.warning(
                "Verification could not access %s: %s",
                original,
                error
            )

            stats["skipped"] += 1


# ==================================================
# CREATE BACKUP
# ==================================================

def create_backup(source, destination):

    global stats

    stats = {
        "copied": 0,
        "skipped": 0,
        "failed": 0,
        "verified": 0
    }

    try:

        source, destination = validate_paths(source, destination)

        destination.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        backup_folder = destination / f"backup_{timestamp}"

        backup_folder.mkdir()

        print("\n" + "=" * 55)
        print("       WINDOWS AUTOMATIC BACKUP SYSTEM")
        print("=" * 55)

        print("\nSource:", source)

        print("Destination:", backup_folder)

        print("\nBackup started...\n")

        logging.info("Backup started: %s", source)

        copy_directory(source, backup_folder)

        verify_backup(source, backup_folder)

        print("\n" + "=" * 55)
        print("              BACKUP SUMMARY")
        print("=" * 55)

        print("Files copied:", stats["copied"])

        print("Files verified:", stats["verified"])

        print("Items skipped:", stats["skipped"])

        print("Errors:", stats["failed"])

        print("Backup location:", backup_folder)

        if stats["failed"] == 0:

            print("\nBackup operation completed without copy errors.")

            logging.info(
                "Backup completed: copied=%s verified=%s skipped=%s failed=%s",
                stats["copied"],
                stats["verified"],
                stats["skipped"],
                stats["failed"]
            )

        else:

            print("\nBackup completed with errors. Check the log.")

            logging.warning(
                "Backup completed with errors: %s",
                stats
            )

        if stats["skipped"] > 0:

            print("WARNING: Some files or folders were skipped.")

        return stats["failed"] == 0 and stats["skipped"] == 0

    except Exception as error:

        print("\nBACKUP FAILED:", error)

        logging.exception("Backup failed")

        return False


# ==================================================
# RESTORE BACKUP
# ==================================================

def restore_backup(backup_path, restore_path):

    backup_path = Path(backup_path).expanduser().resolve()

    restore_path = Path(restore_path).expanduser().resolve()

    if not backup_path.is_dir():

        print("Backup folder does not exist.")

        return False

    if restore_path.exists():

        print("Restore destination already exists.")

        print("Choose a new destination directory.")

        return False

    try:

        print("\nStarting restore...")

        shutil.copytree(
            backup_path,
            restore_path
        )

        print("\nRestore completed successfully!")

        print("Restored location:", restore_path)

        logging.info(
            "Restore successful: %s",
            restore_path
        )

        return True

    except Exception as error:

        print("Restore failed:", error)

        logging.exception("Restore failed")

        return False


# ==================================================
# LIST BACKUPS
# ==================================================

def list_backups(destination):

    destination = Path(destination).expanduser().resolve()

    if not destination.is_dir():

        print("Backup directory does not exist.")

        return

    print("\nAVAILABLE BACKUPS")

    print("-" * 45)

    backups = sorted(
        destination.glob("backup_*"),
        reverse=True
    )

    if not backups:

        print("No backups found.")

        return

    for index, backup in enumerate(backups, start=1):

        if backup.is_dir():

            print(index, backup.name)


# ==================================================
# MAIN MENU
# ==================================================

def main():

    parser = argparse.ArgumentParser(
        description="Windows Automatic Backup System"
    )

    parser.add_argument(
        "--source",
        default=str(DEFAULT_SOURCE)
    )

    parser.add_argument(
        "--destination",
        default=str(DEFAULT_DESTINATION)
    )

    parser.add_argument(
        "--restore",
        help="Backup folder to restore"
    )

    parser.add_argument(
        "--restore-to",
        help="New restore directory"
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List available backups"
    )

    args = parser.parse_args()

    print("\nWINDOWS AUTOMATIC BACKUP SYSTEM")

    if args.list:

        list_backups(args.destination)

    elif args.restore:

        if not args.restore_to:

            parser.error("--restore requires --restore-to")

        restore_backup(
            args.restore,
            args.restore_to
        )

    else:

        create_backup(
            args.source,
            args.destination
        )


if __name__ == "__main__":

    main()
