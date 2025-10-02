#!/bin/bash

# NVIDIA Partner Database Automated Backup Script
# This script creates automated backups of the PostgreSQL database
# Designed to run every 2 hours via cron

# Configuration
BACKUP_DIR="/home/ryan/projects/partner_db/backups"
DB_NAME="nvidia_partner_db"
DB_USER="postgres"
DB_PASSWORD="postgres"
CONTAINER_NAME="nvidia-partner-postgres"
RETENTION_DAYS=7

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Generate timestamp for backup filename
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_${DB_NAME}_${TIMESTAMP}.sql"

# Log file for backup operations
LOG_FILE="$BACKUP_DIR/backup.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Function to clean up old backups with weekly retention
cleanup_old_backups() {
    local temp_dir="/tmp/backup_cleanup_$$"
    mkdir -p "$temp_dir"
    
    # Get current time for calculations
    local current_time=$(date +%s)
    local seven_days_ago=$((current_time - (7 * 24 * 3600)))
    
    log_message "Starting backup cleanup with weekly retention..."
    
    # Find all backup files older than 7 days
    find "$BACKUP_DIR" -name "backup_${DB_NAME}_*.sql.gz" -type f | while read -r backup_file; do
        # Extract timestamp from filename
        local filename=$(basename "$backup_file")
        local timestamp=$(echo "$filename" | sed -n 's/backup_'${DB_NAME}'_\([0-9]\{8\}_[0-9]\{6\}\)\.sql\.gz/\1/p')
        
        if [ -n "$timestamp" ]; then
            # Convert timestamp to epoch time
            local backup_date=$(echo "$timestamp" | cut -d'_' -f1)
            local backup_time=$(echo "$timestamp" | cut -d'_' -f2)
            local formatted_datetime="${backup_date:0:4}-${backup_date:4:2}-${backup_date:6:2} ${backup_time:0:2}:${backup_time:2:2}:${backup_time:4:2}"
            local backup_epoch=$(date -d "$formatted_datetime" +%s 2>/dev/null)
            
            if [ -n "$backup_epoch" ] && [ "$backup_epoch" -lt "$seven_days_ago" ]; then
                # This backup is older than 7 days, categorize by week
                local week_year=$(date -d "$formatted_datetime" +%Y-%V)
                echo "$backup_epoch $backup_file" >> "$temp_dir/week_${week_year}.txt"
            fi
        fi
    done
    
    # For each week, keep only the most recent backup
    for week_file in "$temp_dir"/week_*.txt; do
        if [ -f "$week_file" ]; then
            # Sort by timestamp (first column) and keep all but the most recent
            sort -n "$week_file" | head -n -1 | while read -r epoch file_path; do
                if [ -f "$file_path" ]; then
                    log_message "Deleting old backup: $(basename "$file_path")"
                    rm -f "$file_path"
                fi
            done
            
            # Log which backup we're keeping for this week
            local kept_backup=$(sort -n "$week_file" | tail -n 1 | cut -d' ' -f2-)
            if [ -n "$kept_backup" ]; then
                log_message "Keeping weekly backup: $(basename "$kept_backup")"
            fi
        fi
    done
    
    # Clean up temporary directory
    rm -rf "$temp_dir"
}

# Start backup process
log_message "Starting database backup..."

# Check if container is running
if ! docker ps | grep -q "$CONTAINER_NAME"; then
    log_message "ERROR: Container $CONTAINER_NAME is not running. Skipping backup."
    exit 1
fi

# Create backup using pg_dump
if docker exec "$CONTAINER_NAME" pg_dump -U "$DB_USER" "$DB_NAME" > "$BACKUP_FILE" 2>/dev/null; then
    # Get backup file size
    BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    log_message "SUCCESS: Database backup completed successfully"
    log_message "Backup file: $BACKUP_FILE (Size: $BACKUP_SIZE)"
    
    # Compress the backup to save space
    gzip "$BACKUP_FILE"
    COMPRESSED_SIZE=$(du -h "${BACKUP_FILE}.gz" | cut -f1)
    log_message "Backup compressed: ${BACKUP_FILE}.gz (Size: $COMPRESSED_SIZE)"
    
    # Clean up old backups with weekly retention
    cleanup_old_backups
    log_message "Cleaned up old backups (kept recent $RETENTION_DAYS days + one per week)"
    
else
    log_message "ERROR: Database backup failed"
    exit 1
fi

# Verify backup integrity
if [ -f "${BACKUP_FILE}.gz" ]; then
    log_message "Backup verification completed"
else
    log_message "ERROR: Backup file not found after creation"
    exit 1
fi

log_message "Backup process completed successfully"
exit 0
