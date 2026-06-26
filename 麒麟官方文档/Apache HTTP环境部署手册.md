

# 9. Apache HTTP环境部署手册

## 软件概述
Apache HTTP Server是一款开源Web服务器软件，支持多种模块和配置方式，常用于静态网站、反向代理等场景，银河麒麟系统支持Apache 2.4版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | Apache 2.4.37 |

## 安装与配置
### yum安装Apache
1. 安装Apache服务
```bash
yum -y install httpd
```

2. 启动服务并设置开机自启
```bash
systemctl start httpd
systemctl enable httpd
```

3. 验证服务状态
```bash
systemctl status httpd
```

4. 配置网站根目录
默认根目录为`/var/www/html`，创建测试页面：
```bash
echo "<h1>Apache部署成功</h1>" > /var/www/html/index.html
```

5. 配置虚拟主机（可选）
编辑`/etc/httpd/conf.d/vhost.conf`：
```bash
<VirtualHost *:80>
    ServerName test.kylin.com
    DocumentRoot /var/www/test
    <Directory /var/www/test>
        AllowOverride All
        Require all granted
    </Directory>
</VirtualHost>
```

## 环境测试
### 访问测试
```bash
curl http://localhost
```
执行成功返回测试页面内容。

---


