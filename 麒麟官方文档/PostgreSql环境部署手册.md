

# 7. PostgreSQL环境部署手册

## 软件概述
PostgreSQL是一款开源对象关系型数据库管理系统，支持复杂查询、事务和扩展功能，常用于企业级应用、地理信息系统等场景，银河麒麟系统支持PostgreSQL 10/12/14版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | PostgreSQL 10/12 |
| 二进制安装 | PostgreSQL 14 |

## 安装与配置
### yum安装PostgreSQL
1. 安装PostgreSQL
```bash
yum -y install postgresql-server postgresql-contrib
```

2. 初始化数据库
```bash
postgresql-setup --initdb
```

3. 启动服务并设置开机自启
```bash
systemctl start postgresql
systemctl enable postgresql
```

4. 修改配置文件
编辑`/var/lib/pgsql/data/pg_hba.conf`，修改认证方式：
```bash
host  all  all  0.0.0.0/0  md5
```
编辑`/var/lib/pgsql/data/postgresql.conf`，设置监听地址：
```bash
listen_addresses = '*'
```

5. 重启服务并设置密码
```bash
systemctl restart postgresql
su - postgres
psql
ALTER USER postgres WITH PASSWORD '你的密码';
```

## 环境测试
### 连接测试
```bash
psql -h 127.0.0.1 -U postgres -d postgres
postgres=# CREATE DATABASE test;
postgres=# \c test
test=# CREATE TABLE user(id serial primary key, name text);
```

---