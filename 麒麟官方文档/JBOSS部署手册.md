
# 12. JBOSS部署手册

## 软件概述
JBoss（现名WildFly）是一款开源Java EE应用服务器，支持Jakarta EE规范，常用于企业级Java应用部署，银河麒麟系统支持WildFly 20+版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| 二进制安装 | WildFly 26.1.3 |

## 安装与配置
### 部署WildFly
1. 确保已安装Java环境（OpenJDK 11+）
2. 下载WildFly二进制包
```bash
wget https://download.jboss.org/wildfly/26.1.3.Final/wildfly-26.1.3.Final.tar.gz
```

3. 解压并配置
```bash
tar -zxvf wildfly-26.1.3.Final.tar.gz -C /usr/local
mv /usr/local/wildfly-26.1.3.Final /usr/local/wildfly
```

4. 创建专用用户并授权
```bash
useradd -r wildfly
chown -R wildfly:wildfly /usr/local/wildfly
```

5. 配置服务脚本与systemd服务
```bash
cp /usr/local/wildfly/docs/contrib/scripts/systemd/launch.sh /usr/local/wildfly/bin/
chmod +x /usr/local/wildfly/bin/*.sh
cp /usr/local/wildfly/docs/contrib/scripts/systemd/wildfly.service /etc/systemd/system/
systemctl daemon-reload
systemctl start wildfly
```

## 环境测试
### 访问测试
```bash
curl http://localhost:8080
```
执行成功返回WildFly默认欢迎页面。

---
