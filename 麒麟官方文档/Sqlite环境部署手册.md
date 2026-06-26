

# 6. Sqlite部署手册

## 软件概述
SQLite是一款轻量级嵌入式数据库，无需独立服务器进程，支持事务处理和SQL标准，常用于桌面应用、移动应用和小型服务场景，银河麒麟系统默认集成SQLite 3.x版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器/桌面操作系统 V10 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | SQLite 3.32+ |
| 源码编译 | SQLite 3.45.1 |

## 安装与配置
### yum安装SQLite
1. 安装SQLite及开发库
```bash
yum -y install sqlite sqlite-devel
```

2. 验证安装
```bash
sqlite3 --version
```

### 源码编译安装SQLite 3.45.1
1. 下载并解压源码
```bash
tar -zxvf sqlite-autoconf-3450100.tar.gz
cd sqlite-autoconf-3450100
```

2. 配置编译选项
```bash
./configure --prefix=/usr/local/sqlite
```

3. 编译安装
```bash
make
make install
```

4. 配置环境变量
```bash
echo 'export PATH=/usr/local/sqlite/bin:$PATH' >> /etc/profile
source /etc/profile
```

## 环境测试
### 创建数据库与表
```bash
sqlite3 test.db
sqlite> CREATE TABLE user(id INTEGER PRIMARY KEY, name TEXT);
sqlite> INSERT INTO user VALUES(1, 'test');
sqlite> SELECT * FROM user;
```

---