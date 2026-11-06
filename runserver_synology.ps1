$env:GDS_NAS_BACKUP_PROTOCOL = "local"
$env:GDS_NAS_BACKUP_ROOT = "C:\Proyectos\SynologyDrive"

python manage.py runserver 127.0.0.1:8000
