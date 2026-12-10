-- Garante permissao ao usuario da aplicacao para criar o banco temporario
-- utilizado pelo comando 'python manage.py test' sem usar o usuario root.
CREATE USER IF NOT EXISTS 'desafio_user'@'%';
GRANT ALL PRIVILEGES ON `test_%`.* TO 'desafio_user'@'%';
FLUSH PRIVILEGES;
