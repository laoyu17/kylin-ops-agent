
---

# 1. JAVA环境部署手册

## 软件概述
Java是一种广泛使用的计算机编程语言，具有跨平台、面向对象、分布式等特性，常用于企业级应用开发、Web服务、大数据处理等场景。银河麒麟服务器操作系统通过JDK（Java Development Kit）提供Java运行环境支持，主流版本为OpenJDK 8/11/17，兼容Oracle JDK。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP1/SP2/SP3 | X86-64 |
| 银河麒麟服务器操作系统 V10 SP1/SP2/SP3 | ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | OpenJDK 1.8.0 / 11 / 17 |
| 二进制安装 | Oracle JDK 8u411 / OpenJDK 17 |

## 安装与配置
### yum安装OpenJDK
1. 查看可用版本
```bash
yum search openjdk
```

2. 安装指定版本（以OpenJDK 1.8为例）
```bash
yum -y install java-1.8.0-openjdk java-1.8.0-openjdk-devel
```

3. 配置环境变量
```bash
echo 'export JAVA_HOME=/usr/lib/jvm/java-1.8.0-openjdk' >> /etc/profile
echo 'export PATH=$JAVA_HOME/bin:$PATH' >> /etc/profile
source /etc/profile
```

4. 验证安装
```bash
java -version
javac -version
```

### 二进制安装JDK
1. 下载对应架构的JDK包（Oracle或OpenJDK）
2. 解压到指定目录
```bash
tar -zxvf jdk-8u411-linux-aarch64.tar.gz -C /usr/local
mv /usr/local/jdk1.8.0_411 /usr/local/jdk
```

3. 配置环境变量
```bash
echo 'export JAVA_HOME=/usr/local/jdk' >> /etc/profile
echo 'export PATH=$JAVA_HOME/bin:$PATH' >> /etc/profile
source /etc/profile
```

4. 验证安装
```bash
java -version
```

## 环境测试
### 编写测试程序
创建`Test.java`文件：
```java
public class Test {
    public static void main(String[] args) {
        System.out.println("Java环境部署成功！");
    }
}
```

### 编译与运行
```bash
javac Test.java
java Test
```
执行成功输出：`Java环境部署成功！`




