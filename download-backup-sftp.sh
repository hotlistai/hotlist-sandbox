#!/bin/bash

# Hostinger Backup Download Script via SFTP
# This script downloads the latest backup from your Hostinger hosting account

# Configuration (update these values)
SFTP_HOST="your-domain.com"
SFTP_USER="your-username"
SFTP_PORT="22"
REMOTE_BACKUP_DIR="/backups"
LOCAL_BACKUP_DIR="./hostinger-backups"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Hostinger Backup Download Script ===${NC}\n"

# Check if required tools are installed
if ! command -v sftp &> /dev/null; then
    echo -e "${RED}Error: sftp is not installed${NC}"
    echo "Please install openssh-client: sudo apt-get install openssh-client"
    exit 1
fi

# Create local backup directory if it doesn't exist
mkdir -p "$LOCAL_BACKUP_DIR"

echo -e "${YELLOW}Connection Details:${NC}"
echo "Host: $SFTP_HOST"
echo "User: $SFTP_USER"
echo "Port: $SFTP_PORT"
echo -e "\n${YELLOW}This script will prompt for your password${NC}\n"

# Create SFTP batch file to list and download latest backup
SFTP_BATCH_FILE=$(mktemp)
cat > "$SFTP_BATCH_FILE" << EOF
cd $REMOTE_BACKUP_DIR
ls -lt
EOF

echo -e "${GREEN}Connecting to Hostinger and listing backups...${NC}\n"

# List backups
sftp -P "$SFTP_PORT" -b "$SFTP_BATCH_FILE" "$SFTP_USER@$SFTP_HOST"

if [ $? -ne 0 ]; then
    echo -e "${RED}Error: Failed to connect or list backups${NC}"
    rm "$SFTP_BATCH_FILE"
    exit 1
fi

echo -e "\n${YELLOW}Please enter the backup filename you want to download:${NC}"
read -p "Filename: " BACKUP_FILE

if [ -z "$BACKUP_FILE" ]; then
    echo -e "${RED}Error: No filename provided${NC}"
    rm "$SFTP_BATCH_FILE"
    exit 1
fi

# Create download batch file
cat > "$SFTP_BATCH_FILE" << EOF
cd $REMOTE_BACKUP_DIR
lcd $LOCAL_BACKUP_DIR
get $BACKUP_FILE
bye
EOF

echo -e "\n${GREEN}Downloading backup: $BACKUP_FILE${NC}"
echo -e "${GREEN}Destination: $LOCAL_BACKUP_DIR/$BACKUP_FILE${NC}\n"

# Download the backup
sftp -P "$SFTP_PORT" -b "$SFTP_BATCH_FILE" "$SFTP_USER@$SFTP_HOST"

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}✓ Backup downloaded successfully!${NC}"
    echo -e "${GREEN}Location: $LOCAL_BACKUP_DIR/$BACKUP_FILE${NC}"

    # Get file size
    if [ -f "$LOCAL_BACKUP_DIR/$BACKUP_FILE" ]; then
        FILE_SIZE=$(du -h "$LOCAL_BACKUP_DIR/$BACKUP_FILE" | cut -f1)
        echo -e "${GREEN}Size: $FILE_SIZE${NC}"
    fi
else
    echo -e "${RED}Error: Failed to download backup${NC}"
    rm "$SFTP_BATCH_FILE"
    exit 1
fi

# Cleanup
rm "$SFTP_BATCH_FILE"

echo -e "\n${GREEN}=== Download Complete ===${NC}"
