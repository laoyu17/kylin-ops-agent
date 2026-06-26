
# 13. Jmeter部署手册

## 软件概述
JMeter是一款开源性能测试工具，支持Web、数据库、API等多种场景的压力测试，常用于性能验证和负载测试，银河麒麟系统支持JMeter 5.6.x版本。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP系列 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| 二进制安装 | JMeter 5.6.3 |

## 安装与配置
### 部署JMeter
1. 确保已安装Java环境（OpenJDK 8+）
2. 下载JMeter二进制包
```bash
wget https://mirrors.aliyun.com/apache/jmeter/binaries/apache-jmeter-5.6.3.tgz
```

3. 解压并配置
```bash
tar -zxvf apache-jmeter-5.6.3.tgz -C /usr/local
mv /usr/local/apache-jmeter-5.6.3 /usr/local/jmeter
```

4. 配置环境变量
```bash
echo 'export JMETER_HOME=/usr/local/jmeter' >> /etc/profile
echo 'export PATH=$JMETER_HOME/bin:$PATH' >> /etc/profile
source /etc/profile
```

5. 验证安装
```bash
jmeter -v
```

## 环境测试
### 命令行测试
创建简单测试计划并执行：
```bash
jmeter -n -t test.jmx -l result.jtl
```

---
