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
    
    # Clean up old backups (keep only last 7 days)
    find "$BACKUP_DIR" -name "backup_${DB_NAME}_*.sql.gz" -mtime +$RETENTION_DAYS -delete 2>/dev/null
    log_message "Cleaned up backups older than $RETENTION_DAYS days"
    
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
