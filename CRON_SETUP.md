# Automated Scheduling with Cron

This guide helps you set up automated email processing on a schedule.

## Quick Setup

### 1. Test the Script

First, make sure the daily run script works:

```bash
./run_daily.sh
```

Check the log file created in `logs/` directory.

### 2. Edit Crontab

```bash
crontab -e
```

### 3. Add Cron Entry

Choose a schedule that works for you:

#### Process emails every hour
```cron
0 * * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

#### Process emails every 4 hours
```cron
0 */4 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

#### Process emails twice daily (9 AM and 5 PM)
```cron
0 9,17 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

#### Process emails once daily at 8 AM
```cron
0 8 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

#### Process emails Monday-Friday at 9 AM
```cron
0 9 * * 1-5 /Users/saze/Documents/projects/faris/run_daily.sh
```

## Cron Syntax Explained

```
* * * * * command
│ │ │ │ │
│ │ │ │ └─── Day of week (0-7, both 0 and 7 are Sunday)
│ │ │ └───── Month (1-12)
│ │ └─────── Day of month (1-31)
│ └───────── Hour (0-23)
└─────────── Minute (0-59)
```

## Important Considerations

### 1. Absolute Paths

Always use absolute paths in cron:

```cron
# ✅ Good
0 9 * * * /Users/saze/Documents/projects/faris/run_daily.sh

# ❌ Bad
0 9 * * * ./run_daily.sh
```

### 2. Environment Variables

Cron runs with a minimal environment. The `run_daily.sh` script handles this by:
- Changing to the script directory
- Activating the virtual environment
- Using absolute paths

### 3. Logging

The script automatically creates logs in `logs/` directory with timestamps:
```
logs/
├── processing_20251104_090001.log
├── processing_20251104_170001.log
└── results_20251104_090001.json
```

### 4. Managing Logs

Add log rotation to prevent disk space issues:

```bash
# Create a log cleanup script
cat > /Users/saze/Documents/projects/faris/cleanup_logs.sh << 'EOF'
#!/bin/bash
# Delete logs older than 30 days
find /Users/saze/Documents/projects/faris/logs -type f -mtime +30 -delete
EOF

chmod +x /Users/saze/Documents/projects/faris/cleanup_logs.sh

# Add to crontab (runs daily at midnight)
0 0 * * * /Users/saze/Documents/projects/faris/cleanup_logs.sh
```

## Testing Cron Jobs

### 1. Test with Near-Future Time

Set a cron job for 2 minutes from now to test:

```bash
# If current time is 14:30, set for 14:32
32 14 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

### 2. Check Cron Logs

On macOS:
```bash
log show --predicate 'process == "cron"' --info --last 1h
```

On Linux:
```bash
grep CRON /var/log/syslog
```

### 3. Verify Script Execution

Check for new log files:
```bash
ls -lt logs/
```

## Troubleshooting

### Cron Job Not Running

1. **Check crontab is installed**:
   ```bash
   crontab -l
   ```

2. **Verify script is executable**:
   ```bash
   ls -l run_daily.sh
   # Should show: -rwxr-xr-x
   ```

3. **Check script path**:
   ```bash
   which run_daily.sh  # Should return the full path
   ```

4. **Test script manually**:
   ```bash
   /Users/saze/Documents/projects/faris/run_daily.sh
   ```

### Permissions Issues

```bash
# Make sure script is executable
chmod +x /Users/saze/Documents/projects/faris/run_daily.sh

# Ensure logs directory exists
mkdir -p /Users/saze/Documents/projects/faris/logs
chmod 755 /Users/saze/Documents/projects/faris/logs
```

### Environment Issues

If cron can't find commands, add PATH to crontab:

```cron
PATH=/usr/local/bin:/usr/bin:/bin
SHELL=/bin/bash

0 9 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

### Ollama Not Available

Make sure Ollama is:
1. Installed system-wide
2. Running as a service
3. Accessible without user interaction

On macOS with Homebrew:
```bash
brew services start ollama
```

On Linux with systemd:
```bash
sudo systemctl enable ollama
sudo systemctl start ollama
```

## Email Notifications

### Setup Email Alerts on Failure

Edit `run_daily.sh` and uncomment the mail command:

```bash
if [ $EXIT_CODE -ne 0 ]; then
    echo "Email processing failed. Check $LOG_FILE for details."
    mail -s "Gmail AI Assistant Error" your-email@example.com < "$LOG_FILE"
fi
```

### Setup System Mail (macOS)

```bash
# Install mail command if needed
# macOS has mail built-in

# Test it
echo "Test message" | mail -s "Test Subject" your-email@example.com
```

## Advanced: Systemd Timer (Linux)

For more control on Linux, use systemd timers instead of cron:

### 1. Create Service File

`/etc/systemd/system/gmail-ai.service`:
```ini
[Unit]
Description=Gmail AI Assistant Email Processing
After=network.target ollama.service

[Service]
Type=oneshot
User=yourusername
WorkingDirectory=/Users/saze/Documents/projects/faris
ExecStart=/Users/saze/Documents/projects/faris/run_daily.sh
StandardOutput=append:/Users/saze/Documents/projects/faris/logs/systemd.log
StandardError=append:/Users/saze/Documents/projects/faris/logs/systemd.log
```

### 2. Create Timer File

`/etc/systemd/system/gmail-ai.timer`:
```ini
[Unit]
Description=Gmail AI Assistant Timer
Requires=gmail-ai.service

[Timer]
OnCalendar=*-*-* 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

### 3. Enable and Start

```bash
sudo systemctl daemon-reload
sudo systemctl enable gmail-ai.timer
sudo systemctl start gmail-ai.timer

# Check status
sudo systemctl status gmail-ai.timer
sudo systemctl list-timers
```

## Best Practices

1. **Start Small**: Begin with once or twice daily
2. **Monitor Logs**: Check logs regularly for first few days
3. **Adjust Frequency**: Based on your email volume
4. **Disk Space**: Implement log rotation
5. **Backup Tokens**: Keep `token.json` backed up securely
6. **Test Changes**: Test any script changes manually before cron runs

## Example Schedules by Use Case

### Heavy Email User (100+ emails/day)
```cron
# Every 2 hours during work hours
0 9-17/2 * * 1-5 /Users/saze/Documents/projects/faris/run_daily.sh
```

### Moderate Email User (20-50 emails/day)
```cron
# Twice daily
0 9,17 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

### Light Email User (<20 emails/day)
```cron
# Once daily in the morning
0 8 * * * /Users/saze/Documents/projects/faris/run_daily.sh
```

### Work Email Only
```cron
# Monday-Friday at 9 AM and 2 PM
0 9,14 * * 1-5 /Users/saze/Documents/projects/faris/run_daily.sh
```

---

**Need Help?** Check the [README.md](README.md) for more information or [ARCHITECTURE.md](ARCHITECTURE.md) for technical details.

