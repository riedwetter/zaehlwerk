# Tests

`python3 tests/alle.py` führt alles außer `backup_smb.py` aus. Die Ablesungen darin sind erfunden.

`backup_smb.py <Ordner der Freigabe>` braucht einen Samba-Server auf diesem Rechner mit dem Benutzer `smbtest` (Passwort `Gehe!m-1`):

- Port 4455, SMB 2 erlaubt, `server signing = mandatory`
- Port 4456, `server min protocol = SMB3`
- beide mit der Freigabe `backup` und mit `nurlesen` (derselbe Ordner, `read only = yes`)
