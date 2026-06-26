
# 11. Tomcat部署手册

## 软件概述
Tomcat是一款开源Java Servlet容器，用于运行Java Web应用，支持Servlet和JSP规范，常用于企业级Java Web服务部署，银河麒麟系统支持Tomcat 9/10版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| 二进制安装 | Tomcat 9.0.88 / 10.1.20 |

## 安装与配置
### 部署Tomcat 9
1. 确保已安装Java环境（OpenJDK 8+）
2. 下载Tomcat二进制包
```bash
wget https://archive.apache.org/dist/tomcat/tomcat-9/v9.0.88/bin/apache-tomcat-9.0.88.tar.gz
```

3. 解压并配置
```bash
tar -zxvf apache-tomcat-9.0.88.tar.gz -C /usr/local
mv /usr/local/apache-tomcat-9.0.88 /usr/local/tomcat
```

4. 创建专用用户并授权
```bash
useradd -r tomcat
chown -R tomcat:tomcat /usr/local/tomcat
```

5. 配置systemd服务
```bash
cat > /etc/systemd/system/tomcat.service <<EOF
[Unit]
Description=Tomcat Server
After=network.target

[Service]
User=tomcat
Group=tomcat
ExecStart=/usr/local/tomcat/bin/startup.sh
ExecStop=/usr/local/tomcat/bin/shutdown.sh
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl start tomcat
```

## 环境测试
### 访问测试
```bash
curl http://localhost:8080
```
执行成功返回Tomcat默认欢迎页面。

---
