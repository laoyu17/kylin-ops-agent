# KylinSdk V3.0 开发指南
## 版本迭代信息
| 编写版本 | 发布说明 | 编写人 | 编写日期 | 审核人 | 审核日期 | 批准人 | 批准日期 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| V1.0 | 基础版本，包含常用c接口封装 | SDK研发人员 | 2021年6月 | 陈志开 | 2021年6月 | 刘云鹤 | 2021年7月 |
| V2.0 | 基础开发、系统能力、应用支撑、系统安全四大级划分，丰富大量API内容 | SDK研发人员 | 2022年6月 | 陈志开 | 2022年6月 | 刘云鹤 | 2022年7月 |
| V2.2 | 完善SDK开发指南资料，丰富系统能力和应用支撑控件 | SDK研发人员 | 2023年6月 | 陈志开 | 2023年6月 | 刘云鹤 | 2023年7月 |
| V2.3 | 完善SDK开发配套组件，例如doc、man手册、symobls文件等，增加少量控件 | SDK研发人员 | 2024年1月 | 陈志开 | 2024年3月 | 刘云鹤 | 2024年3月 |
| V2.4 | 增加系统配置管理模块，扩展应用支撑控件，精细化系统协议管控 | SDK研发人员 | 2024年6月 | - | - | - | - |
| V2.5 | 丰富系统能力覆盖场景，实现控件的多样化 | SDK研发人员 | 2024年9月 | - | - | - | - |
| V3.0 | 丰富标准化接口设计，丰富功能组件，完善管控 | SDK研发人员 | 2025年10月 | - | - | - | - |

---

# 1 概述
KylinSdk自研开发者套件（以下简称kysdk）是在银河麒麟操作系统上，为生态建设与软件开发提供安全、可靠、快捷、稳定的开发者接口。相比于社区中其他的开发者套件或框架，kysdk更加聚焦于解决麒麟桌面操作系统的兼容、适配、移植、优化等方面的问题。

kysdk当前聚焦模块：桌面环境SDK、应用支撑SDK、系统能力SDK、基础开发SDK、系统安全SDK、通用中间层，同时充分考虑兼容性。

本文档用于帮助开发者在银河麒麟系统上高效查询、理解kysdk接口声明与使用方式，降低学习成本。

## SDK整体模块介绍
| 模块 | 描述 |
| ---- | ---- |
| 桌面环境SDK | 提供桌面环境相关功能接口，统一封装常用功能，提升开发效率、应用兼容性与扩展性 |
| 应用支撑SDK | 聚焦应用显示层，提供麒麟扩展控件，支持统一UI框架、窗口管理、系统互动，降低开发与迁移成本 |
| 系统能力SDK | 提供系统/硬件信息、运行时信息等能力，提升开发效率，聚焦业务开发 |
| 基础开发SDK | 提供日志管理、字符串处理等开发基础能力，提升开发效率 |
| 系统安全SDK | 统筹系统安全能力与内生安全能力 |
| 通用中间层 | 聚焦应用迁移/适配，提供本地资源权限解决方案 |
| AI SDK | 聚焦传统AI与生成式AI，提供应用AI集成能力 |

---

# 2 部署方式
## 2.1 银河麒麟系统
```bash
sudo apt-get install libkysdk-base-dev libkysdk-system-dev libkysdk-desktop-dev libkysdk-security-dev
```

## 2.2 非银河麒麟系统
1. 在`/etc/apt/sources.list.d/`创建`kysdk.list`，添加软件源：
```bash
deb http://archive.kylinos.cn/kylin/KYLIN-ALL developer-kits main restricted universe
```
2. 更新软件源：
```bash
sudo apt update
```

---

# 3 系统能力SDK
系统能力SDK封装操作系统信息、硬件管理、安全策略、网络管理等系统级能力。

## 3.1 安装命令
- C接口：`sudo apt-get install libkysdk-system libkysdk-system-dev`
- DBus接口：`sudo apt-get install libkysdk-system-dbus`
- Python接口：`sudo apt-get install libkysdk-system-python`
- Java接口：`sudo apt-get install libkysdk-system-java`
- WebSocket接口：`sudo apt-get install libkysdk-system-javascript-websocket`
- HTTP接口：`sudo apt-get install libkysdk-system-javascript-http`

## 3.2 系统信息
以自研/组合/封装方式实现OS相关功能，屏蔽系统与平台差异。

### 3.2.1 系统时钟
系统时间整分/修改时，`com.kylin.kysdk.TimeServer` DBus服务发出报时信号。

#### 3.2.1.1 安装依赖
```bash
sudo apt-get install libdbus-1-dev libdbus-glib-1-dev libkysdk-systime libkysdk-systime-dev
```

#### 3.2.1.2 构建配置
1. .pro项目
```qmake
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-systime
```
2. CMake项目
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKSYSTIME kysdk-systime)
target_include_directories(demo PRIVATE ${KYSDKSYSTIME_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKSYSTIME_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKSYSTIME_LIBRARIES})
```

#### 3.2.1.3 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkydate.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkydate.so`
- DBus服务：
  - 时间服务：`com.kylin.kysdk.TimeServer`，路径`/com/kylin/kysdk/Timer`，接口`com.kylin.kysdk.TimeInterface`
  - 日期服务：`com.kylin.kysdk.DateServer`，路径`/com/kylin/kysdk/Date`，接口`com.kylin.kysdk.DateInterface`

#### 3.2.1.4 数据结构
```c
typedef struct _kdk_dateinfo{
    char *date;   // 日期
    char *time;   // 时间
    char *timesec;// 带秒时间
}kdk_dateinfo;

typedef struct _kdk_logn_dateinfo{
    char *date;   // 日期
    char *time;   // 时间
    char *week;   // 星期
}kdk_logn_dateinfo;

typedef struct _kdk_timeinfo{
    char *timesec;// 带秒时间
    char *time;   // 时间
}kdk_timeinfo;
```

#### 3.2.1.5 C接口全集
| 子模块 | 接口类型 | 函数原型 | 功能描述 | 入参 | 返回值 | 启用版本 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| 系统时钟 | C | void TimeChangeSignal(const char* t) | 系统时间修改报时 | t:当前时间 | 无 | 1.2.0 |
| 系统时钟 | C | void TimeSignal(const char* t) | 系统时间整分报时 | t:当前时间 | 无 | 1.2.0 |
| 系统时钟 | C | char** kdk_system_get_dateformat() | 获取系统支持日期格式 | 无 | 格式列表 | 2.0.0 |
| 系统时钟 | C | void kdk_date_freeall(char **list) | 回收格式列表 | list:列表 | 无 | 2.0.0 |
| 系统时钟 | C | int kdk_system_set_dateformat(char *date) | 设置日期格式 | date:格式 | 0成功 | 2.0.0 |
| 系统时钟 | C | int kdk_system_set_24_timeformat() | 设置24小时制 | 无 | 0成功 | 2.0.0 |
| 系统时钟 | C | int kdk_system_set_12_timeformat() | 设置12小时制 | 无 | 0成功 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_get_now_dateformat() | 获取当前日期格式 | 无 | 格式字符串 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_get_now_timeformat() | 获取当前时间格式 | 无 | 格式字符串 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_shortweek() | 获取短格式星期 | 无 | 星期字符串 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_longweek() | 获取长格式星期 | 无 | 星期字符串 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_second() | 获取当前秒级时间 | 无 | 时间字符串 | 2.0.0 |
| 系统时钟 | C | kdk_dateinfo* kdk_system_tran_dateformat(struct tm *ptr) | 时间格式转换 | ptr:时间 | 日期结构体 | 2.0.0 |
| 系统时钟 | C | void kdk_free_dateinfo(kdk_dateinfo *date) | 释放日期结构体 | date:结构体 | 无 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_nowtime() | 获取当前时间 | 无 | 时间字符串 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_nowdate() | 获取当前日期 | 无 | 日期字符串 | 2.0.0 |
| 系统时钟 | C | kdk_logn_dateinfo* kdk_system_logn_dateinfo(char *user) | 获取未登录时间日期 | user:用户名 | 日期结构体 | 2.0.0 |
| 系统时钟 | C | void kdk_free_logn_dateinfo(kdk_logn_dateinfo *date) | 释放未登录日期结构体 | date:结构体 | 无 | 2.0.0 |
| 系统时钟 | C | char* kdk_system_gjx_time(char *date) | 工具箱时间转换 | date:时间 | 转换后字符串 | 2.0.0 |
| 系统时钟 | C | int kdk_system_set_long_dateformat(char *format) | 设置日期长格式 | format:格式 | 0成功 | 2.2.3.5 |
| 系统时钟 | C | int kdk_system_set_short_dateformat(char *format) | 设置日期短格式 | format:格式 | 0成功 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_get_longformat_date() | 获取长格式日期 | 无 | 日期字符串 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_get_shortformat_date() | 获取短格式日期 | 无 | 日期字符串 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_get_longformat() | 获取长格式定义 | 无 | 格式字符串 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_get_shortformat() | 获取短格式定义 | 无 | 格式字符串 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_longformat_transform(struct tm *ptr) | 长格式转换 | ptr:时间 | 日期字符串 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_shortformat_transform(struct tm *ptr) | 短格式转换 | ptr:时间 | 日期字符串 | 2.2.3.5 |
| 系统时钟 | C | kdk_logn_dateinfo* kdk_system_login_lock_dateinfo(char *user) | 获取登录锁屏时间 | user:用户名 | 日期结构体 | 2.2.3.5 |
| 系统时钟 | C | kdk_timeinfo* kdk_system_timeformat_transform(struct tm *ptr) | 时间格式转换 | ptr:时间 | 时间结构体 | 2.2.3.5 |
| 系统时钟 | C | void kdk_free_timeinfo(kdk_timeinfo *time) | 释放时间结构体 | time:结构体 | 无 | 2.2.3.5 |
| 系统时钟 | C | char* kdk_system_tran_absolute_date(struct tm *ptr) | 绝对日期转相对日期 | ptr:日期 | 相对日期 | 2.4.1.0 |
| 系统时钟 | C | char* kdk_system_tran_absolute_date_longformat(struct tm *ptr) | 长格式相对日期转换 | ptr:日期 | 相对日期 | 3.0.1.0 |

### 3.2.2 硬件信息获取
#### 3.2.2.1 安装依赖
```bash
sudo apt-get install libkysdk-hardware libkysdk-hardware-dev
```

#### 3.2.2.2 构建配置
1. .pro项目
```qmake
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-hardware
```
2. CMake项目
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKHARDWARE kysdk-hardware)
target_include_directories(demo PRIVATE ${KYSDKHARDWARE_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKHARDWARE_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKHARDWARE_LIBRARIES})
```

##### 3.2.2.2.1 CPU信息
- 头文件：`#include "kysdk/kysdk-system/libkycpu.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`

###### C接口
| 函数原型 | 功能 | 返回值 | 启用版本 |
| ---- | ---- | ---- | ---- |
| const char* kdk_cpu_get_arch() | 获取CPU架构 | 架构字符串 | 1.2.0 |
| const char* kdk_cpu_get_vendor() | 获取CPU厂商 | 厂商字符串 | 1.2.0 |
| const char* kdk_cpu_get_model() | 获取CPU型号 | 型号字符串 | 1.2.0 |
| const char* kdk_cpu_get_freq_MHz() | 获取额定主频 | 主频字符串 | 1.2.0 |
| unsigned int kdk_cpu_get_corenums() | 获取核心数 | 核心数量 | 1.2.0 |
| const char* kdk_cpu_get_virt() | 获取虚拟化支持 | 虚拟化类型 | 1.2.0 |
| unsigned int kdk_cpu_get_process() | 获取线程数 | 线程数量 | 1.2.0 |
| float kdk_cpu_get_max_freq_MHz() | 获取最大频率 | 频率值 | 2.4.1.0 |
| float kdk_cpu_get_min_freq_MHz() | 获取最小频率 | 频率值 | 2.4.1.0 |
| char* kdk_cpu_get_running_time() | 获取运行时间 | 时间字符串 | 2.4.1.0 |
| unsigned int kdk_cpu_get_sockets() | 获取插槽数 | 插槽数量 | 2.4.1.0 |
| unsigned int kdk_cpu_get_L1d_cache() | 获取L1数据缓存 | 缓存大小 | 2.4.1.0 |
| unsigned int kdk_cpu_get_L1i_cache() | 获取L1指令缓存 | 缓存大小 | 2.4.1.0 |
| unsigned int kdk_cpu_get_L2_cache() | 获取L2缓存 | 缓存大小 | 2.4.1.0 |
| unsigned int kdk_cpu_get_L3_cache() | 获取L3缓存 | 缓存大小 | 2.4.1.0 |

###### 示例代码
```c
#include "libkycpu.h"
#include <stdio.h>
#include <stdlib.h>

int main() {
    printf("架构:%s\n", kdk_cpu_get_arch());
    printf("厂商:%s\n", kdk_cpu_get_vendor());
    printf("型号:%s\n", kdk_cpu_get_model());
    printf("主频:%s MHz\n", kdk_cpu_get_freq_MHz());
    printf("核心数:%u\n", kdk_cpu_get_corenums());
    printf("虚拟化:%s\n", kdk_cpu_get_virt());
    printf("线程数:%u\n", kdk_cpu_get_process());
    printf("最大频率:%0.2f MHz\n", kdk_cpu_get_max_freq_MHz());
    printf("最小频率:%0.2f MHz\n", kdk_cpu_get_min_freq_MHz());
    char *run_time = kdk_cpu_get_running_time();
    printf("运行时间:%s\n", run_time);
    free(run_time);
    return 0;
}
```

##### 3.2.2.2.2 网卡信息
- 头文件：`#include "kysdk/kysdk-system/libkync.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`

核心接口：获取网卡列表、状态、MAC、IP、厂商、驱动、速率、收发数据等。

##### 3.2.2.2.3 BIOS信息
- 头文件：`#include "kysdk/kysdk-system/libkybiosinfo.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`
接口：获取厂商、版本、SMBIOS版本、BIOS时间、模式。

##### 3.2.2.2.4 主板信息
- 头文件：`#include "kysdk/kysdk-system/libkyboardinfo.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`
接口：获取名称、厂商、生产日期、序列号。

##### 3.2.2.2.5 USB设备信息
- 头文件：`#include "kysdk/kysdk-system/libkyusb.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`
数据结构：`DriverInfo`、`UsbInfo`、`UsbDeviceDescriptor`
接口：获取设备列表、总线信息、挂载状态、厂商、版本、速度、描述符。

##### 3.2.2.2.6 蓝牙设备信息
- 头文件：`#include "kysdk/kysdk-system/libkybluetooth.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkybluetooth.so`
接口：获取设备ID、制造商、版本、名称、地址、连接模式等。

##### 3.2.2.2.7 显卡信息
- 头文件：`#include "kysdk/kysdk-system/libkydisplay.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhw.so`
接口：获取厂商、型号、物理ID、总线地址、频率、功能。

##### 3.2.2.2.8 显示器信息
- 头文件：`#include "kysdk/kysdk-system/libkyedid.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyedid.so`
数据结构：`BrightnessInfo`、`ChromaticityCoordinates`
接口：获取接口、尺寸、分辨率、型号、厂商、亮度、色度、刷新率。

##### 3.2.2.2.9 风扇信息
- 头文件：`#include "kysdk/kysdk-system/libkyfan.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyfan.so`
接口：获取风扇名称、转速。

##### 3.2.2.2.10 键盘/鼠标/声卡/光驱/摄像头/电源
- 头文件：`#include "kysdk/kysdk-system/libkyhw.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyhwinfo.so`
数据结构：`HWInfo`、`Power`
接口：按类型获取硬件信息、电源状态、电量、温度。

### 3.2.3 磁盘信息
#### 安装依赖
```bash
sudo apt-get install libkysdk-disk libkysdk-disk-dev
```
- 头文件：`#include "kysdk/kysdk-system/libkydiskinfo.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkydiskinfo.so`

数据结构：`kdk_disk_type`、`kdk_disk_interface_type`、`kdk_disk_format`、`kdk_diskinfo`
接口：获取磁盘列表、详情、分区、容量、类型、序列号、运行时长、分区管理。

### 3.2.4 包列表信息
#### 安装依赖
```bash
sudo apt-get install libkysdk-package libkysdk-package-dev
```
- 头文件：`#include "kysdk/kysdk-system/libkypackages.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkypackage.so`

数据结构：`kdk_package_t`、`kdk_app_info`
接口：获取包列表、版本、安装状态、默认应用、开始菜单应用、包安装/卸载。

### 3.2.5 系统资源信息
#### 安装依赖
```bash
sudo apt-get install libkysdk-proc libkysdk-proc-dev
```
- 头文件：`#include "kysdk/kysdk-system/libkyrtinfo.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyrtinfo.so`

接口：获取内存总/用/闲、Swap、CPU使用率、开机时长、缓存、脏页。

### 3.2.5.2 进程信息
- 头文件：`#include "kysdk/kysdk-system/libkyprocess.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkyrtinfo.so`

接口：获取进程CPU/内存占用、状态、端口、启动/运行时间、属主、命令行。

### 3.2.6 操作系统基础信息
#### 安装依赖
```bash
sudo apt-get install libkysdk-sysinfo libkysdk-sysinfo-dev
```
- 头文件：`#include "kysdk/kysdk-system/libkysysinfo.h"`
- SO库：`/usr/lib/aarch64-linux-gnu/libkysysinfo.so`

数据结构：`version_t`、`kdk_loadavg`、`kdk_service_list`
接口：获取系统架构、名称、版本、激活状态、内核版本、登录用户、主机信息、服务列表。

---

# 4 应用支撑SDK
## 4.1 QT扩展控件
- 窗体模块：基础窗体、KBubbleWidget
- 对话框模块：基础/关于/输入/进度/卸载对话框、消息框、安全问题对话框
- 输入框模块：密码、搜索、文本框
- 按钮模块：带边框/无边框/下拉/开关/工具按钮、KPushButton等
- Bar模块：KIconBar、进度条、KProgressCircle、导航栏
- 滑动条模块：标准滑动条
- 消息提示：KBadge、KBallonTip、安全等级条
- 容器模块：KBackgroundGroup、KButtonBox、KComboBoxFrame等
- 其他：面包屑、标签、拖拽控件、文件部件、流式布局

## 4.2 Wayland-helper
WindowManager、WindowInfo、UkuiStyleHelper

## 4.3 应用通用功能模块
日志模块、系统相关模块、D-Bus模块（即将废弃）、系统信息模块

---

# 5 基础开发SDK
## 5.1 日志模块
日志记录、日志转储
## 5.2 定时器
定时功能
## 5.3 常用工具模块
C字符串扩展、数据结构、单位进制转换
## 5.4 配置文件操作
配置文件读写
## 5.5 Gsettings配置
GSettings配置操作
## 5.6 埋点数据
埋点采集
## 5.7 统一配置
统一配置管理

---

# 6 系统安全SDK
## 6.1 桌面管控
控制面板、开始菜单、桌面应用、软件商店、登录、电源、屏保、任务栏、壁纸、水印管控
## 6.2 应用安全
联网管控、装卸管控、执行控制、应用分级、风险提示、行为审计
## 6.3 进程安全
防杀、执行控制、关键进程管控、联网控制、内核模块防卸载、监控
## 6.4 设备安全
网卡、蓝牙、光驱、打印机、WIFI、热点、外设（USB/键鼠/手机）、内外网隔离管控
## 6.5 数据安全
数据保护相关能力
## 6.6 文件安全
文件保护
## 6.7 网络安全
通用防火墙、麒麟防火墙、网络流速管控
## 6.8 用户认证
用户信息验证
## 6.9 安全审计
审计开关、审计记录
## 6.10 密码设施
OpenSSL/飞腾/海光/兆芯/龙芯国密接口
## 6.11 账户安全
认证调用/实现接口
## 6.12 安全模块
LSM安全模块
## 6.13 密钥管理
进程密钥管理

---

# 7 通用中间层方案
## 7.1 核心功能
应用迁移与外设适配
## 7.2 支持外设
身份证读卡器、扫描仪、打印机、手写板、高拍仪（均提供标准接口）

---

# 8 桌面环境SDK
## 8.1 声音模块
系统音效
## 8.2 通知模块
系统通知
## 8.3 快捷键模块
快捷键注册与响应
## 8.4 应用行为模块
应用行为监听
## 8.5 主题模块
系统主题切换

---

# 9 AI SDK
## 9.1 概述
面向端侧的传统AI+生成式AI集成SDK
## 9.2 部署方式
前提条件、安装部署、适配机型
## 9.3 API使用流程
使用步骤、模型配置
## 9.4 传统AI能力
- 文字识别：会话、配置、解析、错误码、示例
- 音频处理：语音识别/合成、配置、结果处理、错误码、示例
- 向量化：文本/图像向量化、解析、错误码、示例
## 9.5 生成式AI能力
- 文本生成：会话、参数、解析、错误码、示例
- 图像生成：会话、配置、结果、错误码、示例
## 9.6 通用错误码
全模块统一错误码定义
## 9.7 相关Demo
提供功能演示示例工程

---

# 10 专用名词解释
（文档未展开具体内容）