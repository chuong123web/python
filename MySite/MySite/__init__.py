import pymysql
pymysql.install_as_MySQLdb()

# Fake version để tương thích với Django 5.x
pymysql.version_info = (2, 2, 1, "final", 0)
