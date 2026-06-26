# Go环境部署手册


## 软件概述
### Go介绍
Go语言，又称 Golang，是由Google的Robert Griesemer、Rob Pike及Ken Thompson开发的一种静态强类型、编译型语言。它的语法与C语言相近，但在功能上提供了内存安全、垃圾回收（GC）、结构形态以及CSP-style并发计算等特性。

Go语言的目标是兼具Python等动态语言的开发速度和C/C++等编译型语言的性能与安全性。它提供了一个即时编译器（JIT），可以实时编译部分代码为机器码，从而提高了程序的执行速度。Go语言使用垃圾回收器来管理内存，这使得开发人员无需手动分配和释放内存。

Go语言在并发编程方面表现出色，其内置的goroutine机制可以轻松开发多核和联网的机器级程序，并且协程允许开发人员以更易于理解和控制的方式编写并发程序。此外，Go语言还提供了强大的标准库，包含大量易于使用和高效的函数与工具，用于处理文件、网络、加密、并发等常见任务。

Go语言的编译器支持多种操作系统和体系结构，具备跨平台特性，可在不同平台轻松运行。同时，Go语言拥有庞大的开源社区，提供大量开源项目、库和工具，可加速开发流程。

### Go适用场景
Go语言是一种非常适合构建高效、可靠和并发性强的软件系统的编程语言，主要适用场景如下：
- 服务器端开发：适合构建高性能服务器端应用，轻量级goroutine与高效并发机制可轻松处理大量并发请求，内存开销低，谷歌、Dropbox、Netflix等公司均使用其构建服务器端应用。
- 网络编程：应用广泛，拥有丰富的网络编程库与强大并发性能，适用于Web服务器、微服务、网络爬虫、实时通信系统等高负载网络应用。
- 云计算：在云原生开发领域表现出色，轻量级与快速编译的特点适配云原生应用构建。
- 分布式系统：可构建数据库代理器、中间件（如etcd），并发特性与channel机制可高效处理分布式系统的并发与通信问题。
- 数据库操作：支持数据库查询、更新、管理等操作。
- 游戏服务端：高效并发处理能力可支撑大量玩家同时在线场景。

---

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器操作系统 V10 SP1 SP2 SP3 | X86-64 |
| 银河麒麟服务器操作系统 V10 SP1 SP2 SP3 | ARM64 |

### 安装方式
| 安装方式 | 版本号 |
| ---- | ---- |
| yum安装 | Go 1.15.7 |
| 二进制安装 | Go 1.19.4 |
| 源码编译安装 | Go 1.19.4 |

---

## 安装与配置
### yum源安装go 1.15.7版本
1. 使用yum命令安装go
```bash
yum -y install golang
```
2. 查看安装版本
```bash
go version
```
3. 执行后显示对应go版本即为安装成功。

### 二进制安装go 1.19.4版本
1. 下载二进制文件
下载地址：https://golang.google.cn/dl/
架构选择：x86-64架构选`x86-64`，ARM64架构选`ARM64`。

2. 解压二进制包
将下载的二进制包解压到/usr/local目录
```bash
tar -zxvf go1.19.4.linux-arm64.tar.gz -C /usr/local
```

3. 配置环境变量
在/etc/profile文件结尾添加go环境变量
```bash
echo 'export PATH=$PATH:/usr/local/go/bin' >> /etc/profile
```

4. 加载环境变量
```bash
source /etc/profile
```

5. 验证安装版本
```bash
go version
```
6. 执行后显示对应go版本即为安装成功。

### 源码编译安装go 1.19.4
1. 安装源内golang
1.4版本前Go用C实现构建工具，1.5版本起实现自举，需先安装早期版本，此处以1.15.7为例。

2. 配置临时环境变量
```bash
export GOROOT_BOOTSTRAP=/usr/lib/golang
export GOROOT_FINAL=/usr/lib/golang
export GOHOSTOS=linux
export GOHOSTARCH=arm64
```

3. 下载golang 1.19.4源码
下载地址：https://golang.google.cn/dl/

4. 解压源码包
```bash
tar -zxvf go1.19.4.src.tar.gz -C /usr/local
cd /usr/local/go/src
```

5. 执行脚本编译安装
```bash
./all.bash
```

6. 卸载老版本golang
```bash
yum remove golang
```

7. 配置新版本环境变量
在/etc/profile文件结尾添加go环境变量
```bash
echo 'export PATH=$PATH:/usr/local/go/bin ' >> /etc/profile
```

8. 加载环境变量
```bash
source /etc/profile
```

9. 验证go版本
```bash
go version
```
10. 执行后显示对应go版本即为安装成功。

---

## Go环境测试
### 创建实例
创建`hello.go`文件（Go语言源文件后缀为`.go`），代码如下：
```go
package main
import "fmt"
func main() {
    fmt.Println("Hello, World!")
}
```

### 测试实例
使用`go run`命令执行代码
```bash
go run hello.go
```
执行成功输出：
```
Hello, World!
```

### 编译测试
使用`go build`生成二进制文件
```bash
go build hello.go
```

### 执行实例
运行编译后的二进制文件
```bash
./hello
```
执行成功输出：
```
Hello, World!
```
