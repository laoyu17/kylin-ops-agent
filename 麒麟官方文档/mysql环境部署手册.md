
# 4. MySQL环境部署手册

## 软件概述
MySQL是一款开源关系型数据库管理系统，支持事务处理、主从复制等功能，广泛应用于企业级数据存储场景，银河麒麟系统支持MySQL 5.7和8.0版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | MySQL 5.7 / 8.0 |
| 二进制安装 | MySQL 8.0.33 |

## 安装与配置
### yum安装MySQL
1. 卸载系统自带MariaDB
```bash
yum -y remove mariadb*
```

2. 安装MySQL官方源（可选）
```bash
wget https://dev.mysql.com/get/mysql80-community-release-el8-5.noarch.rpm
rpm -ivh mysql80-community-release-el8-5.noarch.rpm
```

3. 安装MySQL服务
```bash
yum -y install mysql-community-server
```

4. 启动服务并设置开机自启
```bash
systemctl start mysqld
systemctl enable mysqld
```

5. 初始化配置
查看临时密码：
```bash
grep 'temporary password' /var/log/mysqld.log
```
登录并修改密码：
```bash
mysql -uroot -p
ALTER USER 'root'@'localhost' IDENTIFIED BY '新密码';
```

### 二进制安装MySQL 8.0
1. 下载对应架构的安装包并解压
```bash
tar -zxvf mysql-8.0.33-linux-aarch64.tar.xz -C /usr/local
mv /usr/local/mysql-8.0.33-linux-aarch64 /usr/local/mysql
```

2. 创建用户和数据目录
```bash
useradd -r mysql
mkdir -p /var/lib/mysql /var/log/mysql
chown -R mysql:mysql /usr/local/mysql /var/lib/mysql
```

3. 初始化数据库
```bash
/usr/local/mysql/bin/mysqld --initialize --user=mysql --datadir=/var/lib/mysql
```

4. 配置my.cnf
```bash
cat > /etc/my.cnf <<EOF
[mysqld]
datadir=/var/lib/mysql
socket=/var/lib/mysql/mysql.sock
user=mysql
port=3306
EOF
```

5. 配置systemd服务
```bash
cp /usr/local/mysql/support-files/mysql.server /etc/init.d/mysqld
chmod +x /etc/init.d/mysqld
chkconfig --add mysqld
```

## 环境测试
### 连接测试
```bash
mysql -uroot -p'密码' -e "SHOW DATABASES;"
```

### 远程访问配置
```sql
CREATE USER 'test'@'%' IDENTIFIED BY '密码';
GRANT ALL PRIVILEGES ON *.* TO 'test'@'%';
FLUSH PRIVILEGES;
```

---