# Hostinger API MCP Server Setup

This repository contains the configuration for integrating Hostinger API with Claude via Model Context Protocol (MCP).

## Overview

The Hostinger API MCP server allows Claude to interact with Hostinger's API for managing domains, hosting, and other Hostinger services.

## Prerequisites

- Node.js and npm installed
- A Hostinger account
- Hostinger API token

## Setup Instructions

### 1. Get Your Hostinger API Token

1. Log in to your Hostinger account
2. Navigate to [API Tokens](https://hpanel.hostinger.com/api-tokens)
3. Create a new API token
4. Copy the token (you'll need it for the next step)

### 2. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and replace `your_api_token_here` with your actual Hostinger API token:
   ```
   HOSTINGER_API_TOKEN=your_actual_token_here
   ```

### 3. Configure Claude Desktop

Add the MCP server configuration to your Claude Desktop settings:

**For macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

**For Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Add the following configuration:

```json
{
  "mcpServers": {
    "hostinger-mcp": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "hostinger-api-mcp@latest"
      ],
      "env": {
        "API_TOKEN": "your_hostinger_api_token_here"
      }
    }
  }
}
```

Replace `your_hostinger_api_token_here` with your actual Hostinger API token.

### 4. Restart Claude Desktop

After adding the configuration, restart Claude Desktop for the changes to take effect.

## Configuration Files

- `mcp-config.json` - MCP server configuration template
- `.env.example` - Environment variable template
- `.gitignore` - Ensures sensitive data isn't committed

## Downloading Backups

**Important:** The Hostinger API currently doesn't support downloading website/hosting backups programmatically. However, this repository includes tools to help you download backups:

### Available Methods:

1. **hPanel Web Interface** (Recommended)
   - Log in to [hPanel](https://hpanel.hostinger.com/)
   - Go to Websites → Dashboard → Backups
   - Download your backups directly

2. **Automated SFTP Download** (For automation)
   - Use the included `download-backup.py` Python script
   - Or use the `download-backup-sftp.sh` Bash script
   - Both scripts connect via SFTP and download backups

### Quick Start - Download Latest Backup:

**Using Python Script (Recommended):**
```bash
# Install required library
pip install paramiko

# Configure your credentials in the script or use environment variables
export SFTP_HOST="your-domain.com"
export SFTP_USER="your-username"

# Run the script
python3 download-backup.py
```

**Using Bash Script:**
```bash
# Edit the script with your credentials
nano download-backup-sftp.sh

# Run the script
./download-backup-sftp.sh
```

For detailed instructions, see [BACKUP_DOWNLOAD_GUIDE.md](BACKUP_DOWNLOAD_GUIDE.md)

## Usage

Once configured, you can ask Claude to:
- Manage your Hostinger domains
- Check hosting status
- Manage DNS records
- And more, depending on the capabilities of the hostinger-api-mcp package

Example prompts:
- "List my Hostinger domains"
- "Check the status of my hosting account"
- "Show me the DNS records for example.com"

## Security Notes

- **Never commit your actual API token to version control**
- The `.env` file is ignored by git to prevent accidental exposure
- Keep your API token secure and rotate it regularly
- Consider using environment-specific tokens for different purposes

## Troubleshooting

### MCP Server Not Connecting

1. Verify your API token is correct
2. Ensure Node.js and npm are properly installed
3. Check Claude Desktop logs for error messages
4. Try running `npx hostinger-api-mcp@latest` manually to test the package

### API Token Issues

1. Verify the token hasn't expired
2. Check token permissions in Hostinger panel
3. Generate a new token if needed

## Resources

- [Hostinger API Documentation](https://developers.hostinger.com/)
- [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- [Claude Desktop Documentation](https://docs.anthropic.com/)

## License

MIT
