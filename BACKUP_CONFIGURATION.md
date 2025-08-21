# Database Backup Configuration

**Date**: August 21, 2024  
**Status**: ✅ ACTIVE  
**Backup Frequency**: Every 2 hours  
**Retention**: 7 days  

## Backup System Overview

The NVIDIA Partner Database now has automated backups running every 2 hours to ensure data protection and disaster recovery capabilities.

## Backup Schedule

**Cron Schedule**: `0 */2 * * *`  
**Execution Times**: 00:00, 02:00, 04:00, 06:00, 08:00, 10:00, 12:00, 14:00, 16:00, 18:00, 20:00, 22:00

## Backup Configuration

### Script Location
- **Backup Script**: `scripts/backup_database.sh`
- **Backup Directory**: `backups/`
- **Log File**: `backups/backup.log`

### Database Details
- **Database Name**: `nvidia_partner_db`
- **Container Name**: `nvidia-partner-postgres`
- **User**: `postgres`
- **Password**: `postgres`

### Retention Policy
- **Backup Retention**: 7 days
- **Automatic Cleanup**: Old backups are automatically removed
- **Compression**: All backups are compressed with gzip to save space

## Backup Process

1. **Health Check**: Verifies Docker container is running
2. **Database Dump**: Creates SQL dump using `pg_dump`
3. **Compression**: Compresses backup file with gzip
4. **Verification**: Confirms backup file integrity
5. **Cleanup**: Removes backups older than 7 days
6. **Logging**: Records all operations in backup log

## Manual Backup Commands

### Create Immediate Backup
```bash
# Manual backup with timestamp
docker compose exec postgres pg_dump -U postgres nvidia_partner_db > backup_manual_$(date +%Y%m%d_%H%M%S).sql

# Test automated backup script
./scripts/backup_database.sh
```

### Restore from Backup
```bash
# Restore from compressed backup
gunzip -c backups/backup_nvidia_partner_db_YYYYMMDD_HHMMSS.sql.gz | docker compose exec -T postgres psql -U postgres -d nvidia_partner_db

# Restore from uncompressed backup
docker compose exec -T postgres psql -U postgres -d nvidia_partner_db < backup_file.sql
```

## Monitoring

### Check Backup Status
```bash
# View recent backups
ls -la backups/

# Check backup log
cat backups/backup.log

# View cron jobs
crontab -l
```

### Backup Verification
- Backup files are automatically compressed and verified
- Log file records all backup operations
- Failed backups are logged with ERROR status
- Container health is checked before each backup

## Troubleshooting

### Common Issues
1. **Container Not Running**: Backup will be skipped and logged
2. **Permission Issues**: Ensure script is executable (`chmod +x`)
3. **Disk Space**: Monitor backup directory size
4. **Cron Issues**: Check system cron service status

### Manual Cron Job Management
```bash
# Edit cron jobs
crontab -e

# List current cron jobs
crontab -l

# Remove all cron jobs
crontab -r
```

## Security Notes

- Backup files contain sensitive database information
- Ensure backup directory has appropriate permissions
- Consider encrypting backups for production environments
- Monitor backup access and file permissions

## Future Enhancements

- [ ] Backup encryption
- [ ] Off-site backup replication
- [ ] Backup performance monitoring
- [ ] Automated backup testing
- [ ] Backup notification system
- [ ] Cloud storage integration

## Contact

For backup system issues or modifications, contact the backend team.
