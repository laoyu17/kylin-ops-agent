
# 5. Redis部署手册

## 软件概述
Redis是一款高性能的键值存储数据库，支持多种数据结构和持久化方式，常用于缓存、消息队列、会话存储等场景，银河麒麟系统支持Redis 6.x和7.x版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | Redis 5.x |
| 源码编译 | Redis 7.0.15 |

## 安装与配置
### yum安装Redis
1. 安装Redis
```bash
yum -y install redis
```

2. 启动服务并设置开机自启
```bash
systemctl start redis
systemctl enable redis
```

3. 验证安装
```bash
redis-cli ping
```

### 源码编译安装Redis 7.0
1. 安装依赖
```bash
yum -y install gcc make
```

2. 下载并解压源码
```bash
tar -zxvf redis-7.0.15.tar.gz
cd redis-7.0.15
```

3. 编译安装
```bash
make MALLOC=libc
make install PREFIX=/usr/local/redis
```

4. 配置服务
```bash
mkdir -p /etc/redis /var/lib/redis
cp redis.conf /etc/redis/6379.conf
```
修改配置文件关键项：
```bash
vim /etc/redis/6379.conf
bind 0.0.0.0
protected-mode no
requirepass 你的密码
daemonize yes
dir /var/lib/redis
```

5. 配置systemd服务
```bash
cat > /etc/systemd/system/redis.service <<EOF
[Unit]
Description=Redis Server
After=network.target

[Service]
User=root
ExecStart=/usr/local/redis/bin/redis-server /etc/redis/6379.conf
Restart=always

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl start redis
```

## 环境测试
### 基础命令测试
```bash
redis-cli -h 127.0.0.1 -p 6379 -a '密码'
127.0.0.1:6379> SET test "Redis部署成功"
127.0.0.1:6379> GET test
```

---