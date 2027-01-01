# Backup and restore example

This fixture writes a tiny JSON store, takes a snapshot, changes the data, and restores the snapshot.

```sh
python3 -m unittest discover -s examples/backup-app -p 'test_*.py' -v
```

A passing restore test is evidence for the backups gate on this fixture only. It does not prove a real database backup.
