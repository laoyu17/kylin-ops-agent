# 10. Nginx环境部署手册

## 软件概述
Nginx是一款高性能的Web服务器和反向代理软件，支持高并发连接和负载均衡，常用于Web服务、API网关、静态资源服务等场景，银河麒麟系统支持Nginx 1.20+版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | Nginx 1.20.1 |
| 源码编译 | Nginx 1.25.3 |

## 安装与配置
### yum安装Nginx
1. 安装Nginx
```bash
yum -y install nginx
```

2. 启动服务并设置开机自启
```bash
systemctl start nginx
systemctl enable nginx
```

3. 验证服务状态
```bash
systemctl status nginx
```

### 源码编译安装Nginx 1.25.3
1. 安装依赖
```bash
yum -y install gcc pcre-devel openssl-devel zlib-devel
```

2. 下载并解压源码
```bash
tar -zxvf nginx-1.25.3.tar.gz
cd nginx-1.25.3
```

3. 配置编译选项
```bash
./configure --prefix=/usr/local/nginx --with-http_ssl_module --with-http_stub_status_module
```

4. 编译安装
```bash
make && make install
```

5. 配置systemd服务
```bash
cat > /etc/systemd/system/nginx.service <<EOF
[Unit]
Description=Nginx Server
After=network.target

[Service]
ExecStart=/usr/local/nginx/sbin/nginx
ExecReload=/usr/local/nginx/sbin/nginx -s reload
ExecStop=/usr/local/nginx/sbin/nginx -s stop
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl start nginx
```

## 环境测试
### 访问测试
```bash
curl http://localhost
```
执行成功返回Nginx默认欢迎页面。

---