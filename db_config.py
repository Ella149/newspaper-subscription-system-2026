"""数据库连接配置。

连接参数全部来自环境变量，代码仓库中不保存任何真实凭据。本地运行前设置：

    Windows PowerShell
        $env:DB_USER = "root"
        $env:password = "你的本地密码"

    Linux / macOS
        export DB_USER=root
        export DB_PASSWORD  <你的本地密码>
"""

import os

DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "db_newspaper"),
    "charset": "utf8mb4",
}
