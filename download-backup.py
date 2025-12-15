#!/usr/bin/env python3
"""
Hostinger Backup Download Script via SFTP
Downloads the latest backup from your Hostinger hosting account
"""

import os
import sys
import paramiko
from datetime import datetime
from pathlib import Path

# Configuration
CONFIG = {
    'host': 'your-domain.com',
    'port': 22,
    'username': 'your-username',
    'remote_backup_dir': '/backups',
    'local_backup_dir': './hostinger-backups'
}

class Colors:
    GREEN = '\033[0;32m'
    RED = '\033[0;31m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    NC = '\033[0m'

def print_header():
    print(f"{Colors.GREEN}{'='*50}")
    print("Hostinger Backup Download Script")
    print(f"{'='*50}{Colors.NC}\n")

def get_password():
    import getpass
    return getpass.getpass(f"{Colors.YELLOW}Enter your SFTP password: {Colors.NC}")

def list_backups(sftp, remote_dir):
    """List all backups in the remote directory"""
    try:
        print(f"{Colors.BLUE}Fetching backup list...{Colors.NC}\n")
        files = sftp.listdir_attr(remote_dir)

        # Filter and sort by modification time (newest first)
        backups = [(f.filename, f.st_size, f.st_mtime) for f in files
                   if f.filename.endswith(('.tar.gz', '.zip', '.tar', '.gz'))]
        backups.sort(key=lambda x: x[2], reverse=True)

        if not backups:
            print(f"{Colors.RED}No backup files found in {remote_dir}{Colors.NC}")
            return []

        print(f"{Colors.GREEN}Available backups:{Colors.NC}\n")
        for idx, (filename, size, mtime) in enumerate(backups, 1):
            size_mb = size / (1024 * 1024)
            date = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"  {idx}. {filename}")
            print(f"     Size: {size_mb:.2f} MB | Modified: {date}\n")

        return backups
    except Exception as e:
        print(f"{Colors.RED}Error listing backups: {e}{Colors.NC}")
        return []

def download_backup(sftp, remote_path, local_path):
    """Download a backup file with progress indication"""
    try:
        file_size = sftp.stat(remote_path).st_size
        downloaded = 0

        print(f"{Colors.BLUE}Downloading: {os.path.basename(remote_path)}{Colors.NC}")
        print(f"{Colors.BLUE}Size: {file_size / (1024*1024):.2f} MB{Colors.NC}\n")

        def progress_callback(transferred, total):
            nonlocal downloaded
            downloaded = transferred
            percent = (transferred / total) * 100
            bar_length = 40
            filled = int(bar_length * transferred / total)
            bar = '=' * filled + '-' * (bar_length - filled)
            mb_downloaded = transferred / (1024 * 1024)
            mb_total = total / (1024 * 1024)
            print(f"\r[{bar}] {percent:.1f}% ({mb_downloaded:.2f}/{mb_total:.2f} MB)", end='')
            sys.stdout.flush()

        sftp.get(remote_path, local_path, callback=progress_callback)
        print(f"\n\n{Colors.GREEN}✓ Download completed successfully!{Colors.NC}")
        print(f"{Colors.GREEN}Location: {local_path}{Colors.NC}\n")
        return True
    except Exception as e:
        print(f"\n{Colors.RED}Error downloading backup: {e}{Colors.NC}")
        return False

def main():
    print_header()

    # Check if paramiko is installed
    try:
        import paramiko
    except ImportError:
        print(f"{Colors.RED}Error: paramiko library is not installed{Colors.NC}")
        print(f"Install it with: pip install paramiko")
        sys.exit(1)

    # Get configuration from environment variables if available
    host = os.getenv('SFTP_HOST', CONFIG['host'])
    port = int(os.getenv('SFTP_PORT', CONFIG['port']))
    username = os.getenv('SFTP_USER', CONFIG['username'])
    remote_dir = os.getenv('REMOTE_BACKUP_DIR', CONFIG['remote_backup_dir'])
    local_dir = os.getenv('LOCAL_BACKUP_DIR', CONFIG['local_backup_dir'])

    # Create local backup directory
    Path(local_dir).mkdir(parents=True, exist_ok=True)

    print(f"{Colors.YELLOW}Connection Details:{Colors.NC}")
    print(f"Host: {host}")
    print(f"User: {username}")
    print(f"Port: {port}\n")

    # Get password
    password = get_password()

    # Connect to SFTP
    try:
        print(f"\n{Colors.BLUE}Connecting to Hostinger...{Colors.NC}")
        transport = paramiko.Transport((host, port))
        transport.connect(username=username, password=password)
        sftp = paramiko.SFTPClient.from_transport(transport)
        print(f"{Colors.GREEN}✓ Connected successfully{Colors.NC}\n")
    except Exception as e:
        print(f"{Colors.RED}Connection failed: {e}{Colors.NC}")
        sys.exit(1)

    try:
        # List backups
        backups = list_backups(sftp, remote_dir)
        if not backups:
            sys.exit(1)

        # Ask user which backup to download
        print(f"{Colors.YELLOW}Which backup would you like to download?{Colors.NC}")
        print(f"{Colors.YELLOW}Enter a number (1-{len(backups)}) or press Enter for the latest:{Colors.NC} ", end='')
        choice = input().strip()

        if not choice:
            choice = 1
        else:
            try:
                choice = int(choice)
                if choice < 1 or choice > len(backups):
                    print(f"{Colors.RED}Invalid choice{Colors.NC}")
                    sys.exit(1)
            except ValueError:
                print(f"{Colors.RED}Invalid input{Colors.NC}")
                sys.exit(1)

        # Get selected backup
        filename, size, mtime = backups[choice - 1]
        remote_path = f"{remote_dir}/{filename}"
        local_path = os.path.join(local_dir, filename)

        print()

        # Download
        success = download_backup(sftp, remote_path, local_path)

        if success:
            print(f"{Colors.GREEN}{'='*50}")
            print("Download Complete!")
            print(f"{'='*50}{Colors.NC}")

    finally:
        sftp.close()
        transport.close()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Download cancelled by user{Colors.NC}")
        sys.exit(0)
