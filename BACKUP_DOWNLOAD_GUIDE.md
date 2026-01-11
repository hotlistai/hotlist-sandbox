# Hostinger Backup Download Guide

## Important: API Limitation

The Hostinger API currently **does not support downloading website/hosting backups** programmatically. Backups can only be downloaded through:
1. hPanel web interface (recommended for most users)
2. SSH/SFTP (for automated downloads)
3. FTP (alternative method)

## Method 1: Download via hPanel (Web Interface)

This is the official and most straightforward method:

### Steps:
1. Log in to [hPanel](https://hpanel.hostinger.com/)
2. Go to **Websites → Dashboard**
3. Click on **Backups** in the sidebar
4. You'll see a list of all available backups by date
5. Click the **Download** button next to the latest backup
6. Choose to download:
   - **Full Backup** (Files + Database)
   - **Files Only**
   - **Database Only**

## Method 2: Automated Download via SSH/SFTP

For automated backup downloads, use SSH/SFTP to access your hosting account.

### Prerequisites:
- SSH/SFTP credentials from hPanel
- `sshpass` or SSH key authentication
- `lftp` or `scp` installed

### Using SFTP Script (see download-backup-sftp.sh)

The included script automates the backup download process using SFTP.

## Method 3: Manual SFTP Download

```bash
# Connect to your hosting via SFTP
sftp username@your-domain.com

# Navigate to backup directory
cd backups

# List available backups
ls -la

# Download the latest backup
get latest-backup.tar.gz /local/path/

# Exit
bye
```

## Method 4: Using FTP

1. Get your FTP credentials from hPanel
2. Use an FTP client (FileZilla, WinSCP, etc.)
3. Connect to your hosting account
4. Navigate to the backup directory
5. Download the backup files

## Backup File Structure

Hostinger backups typically include:
- **Files**: Website files, themes, plugins, uploads
- **Database**: SQL dump of your database(s)
- **Format**: Usually `.tar.gz` or `.zip`

## Important Notes

- Backups are stored for a limited time (typically 7-30 days depending on your plan)
- Large backups may take time to download
- Ensure you have sufficient local storage space
- Always verify backup integrity after download
