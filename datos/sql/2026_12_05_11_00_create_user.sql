CREATE USER 'admin_examenes'@'localhost' IDENTIFIED BY 'Examenes2026!';
GRANT ALL PRIVILEGES ON calendario_examenes.* TO 'admin_examenes'@'localhost';
FLUSH PRIVILEGES;