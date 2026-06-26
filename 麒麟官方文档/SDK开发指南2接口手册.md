# 麒麟SDK开发指南 3.0 接口手册
## 3.1 获取操作系统基础信息
### 核心C接口（按启用版本排序）
| 接口名称 | 启用版本 | 接口类型 | 函数原型 | 功能描述 | 参数 | 返回值 | 备注 |
|--------|----------|----------|----------|----------|------|--------|------|
| 获取机器类型 | 2.5.1.0 | C | `extern MachineType kdk_system_get_machine_type();` | 获取设备机器类型 | 无 | `MachineType` 设备类型枚举 | 无 |
| 获取操作系统产线 | 2.5.1.2 | C | `extern const char *kdk_system_get_production_line();` | 获取系统产线 | 无 | `const char*`：如`XC/HWE/Wayland`；`Unknown`失败 | 无需free |
| 获取系统大版本号 | 2.5.1.2 | C | `extern const char* kdk_system_get_major_version();` | 获取系统大版本 | 无 | `const char*`：如`V10/V10-SP1/V11`；`Unknown`失败 | 无需free |
| 获取次级版本号 | 2.5.1.2 | C | `extern const char *kdk_system_get_minor_version();` | 获取次级版本 | 无 | `const char*`；`Unknown`失败 | 无需free |
| 获取版本代号 | 2.5.1.2 | C | `extern const char *kdk_system_get_version_alias();` | 获取版本代号 | 无 | `const char*`；`Unknown`失败 | 无需free |
| 获取序列名 | 2.5.1.2 | C | `extern const char *kdk_system_get_serial_name();` | 获取系统序列名 | 无 | `const char*`；`Unknown`失败 | 无需free |
| 获取操作系统版本信息 | 2.5.1.2 | C | `extern const kdk_production_inner_info kdk_system_get_production_inner_version();` | 获取内部版本信息 | 无 | `kdk_production_inner_info`结构体；`Unknown`失败 | 无 |
| 获取定制版本信息 | 2.5.1.2 | C | `extern const kdk_custom_info kdk_system_get_custom_version();` | 获取定制版本 | 无 | `kdk_custom_info`结构体 | 无 |
| 停止服务 | 3.0.1.0 | C | `extern void kdk_system_set_service_shutdown(char *service);` | 停止系统服务 | `service`：服务名（XXX.service） | void | 无 |
| 重启服务 | 3.0.1.0 | C | `extern void kdk_system_set_service_restart(char *service);` | 重启系统服务 | `service`：服务名 | void | 无 |
| 重载服务 | 3.0.1.0 | C | `extern void kdk_system_set_service_reload(char *service);` | 重载系统服务 | `service`：服务名 | void | 无 |
| 检查服务是否活跃 | 3.0.1.0 | C | `extern bool kdk_system_is_service_active(char *service);` | 检查服务运行状态 | `service`：服务名 | `true`活跃/`false`未活跃 | 无 |
| 设置服务自启动 | 3.0.1.0 | C | `extern int kdk_system_set_service_startup(char *service);` | 开启服务自启动 | `service`：服务名 | 0成功/-1失败 | 无 |
| 禁止服务自启动 | 3.0.1.0 | C | `extern int kdk_system_disable_service_startup(char *service);` | 关闭服务自启动 | `service`：服务名 | 0成功/-1失败 | 无 |
| 检查服务自启动状态 | 3.0.1.0 | C | `extern int kdk_system_check_service_startup(char *service);` | 检查服务是否支持自启动 | `service`：服务名 | 1支持/0不支持 | 无 |

### 多语言调用方式
#### 1. 基础引用方式
- DBus：服务名`com.kylin.kysdk.service`，路径`/com/kylin/kysdk/sysinfo`，接口`com.kylin.kysdk.sysinfo`
- Python：`from kysdk import Sysinfo`
- WebSocket：依赖`/usr/lib/kysdk-dbus-websocket/html/js/qwebchannel.js`
- Java：`import kylin.kysdk.java.SysInfoMethod;`

#### 2. 常用接口跨语言对照表
| 功能 | DBus | Python | WebSocket | HTTP | Java |
|------|------|--------|-----------|------|------|
| 获取系统架构 | `QString getSystemArchitecture()` | `getSystemArchitecture()->str` | `sysinfo.getSystemArchitecture()` | `http://127.0.0.1:8888/sysinfo/getSystemArchitecture` | `String getSystemArchitecture()` |
| 获取系统名称 | `QString getSystemName()` | `getSystemName()->str` | `sysinfo.getSystemName()` | `http://127.0.0.1:8888/sysinfo/getSystemName` | `String getSystemName()` |
| 获取系统版本 | `QString getSystemVersion(bool verbose)`<br>0简略/1详细 | `getSystemVersion(default=0)->str` | `sysinfo.getSystemVersion(pid)` | `http://127.0.0.1:8888/sysinfo/getSystemVersion?systemversion=parameter` | `String getSystemVersion(bool verbose)` |
| 获取激活状态 | `int getSystemActivationStatus()` | `getSystemActivationStatus()->int` | `sysinfo.getSystemActivationStatus()` | `http://127.0.0.1:8888/sysinfo/getSystemActivationStatus` | `int getSystemActivationStatus()` |
| 获取服务序列号 | `QString getSystemSerialNumber()` | `getSystemSerialNumber()->str` | `sysinfo.getSystemSerialNumber()` | `http://127.0.0.1:8888/sysinfo/getSystemSerialNumber` | `String getSystemSerialNumber()` |
| 获取内核版本 | `QString getSystemKernelVersion()` | `getSystemKernelVersion()->str` | `sysinfo.getSystemKernelVersion()` | `http://127.0.0.1:8888/sysinfo/getSystemKernelVersion` | `String getSystemKernelVersion()` |
| 获取当前登录用户 | `QString getSystemEffectUser()` | `getSystemEffectUser()->str` | `sysinfo.getSystemEffectUser()` | `http://127.0.0.1:8888/sysinfo/getSystemEffectUser` | `String getSystemEffectUser()` |
| 获取项目编号 | `QString getSystemProjectName()` | `getSystemProjectName()->str` | `sysinfo.getSystemProjectName()` | `http://127.0.0.1:8888/sysinfo/getSystemProjectName` | `String getSystemProjectName()` |
| 获取项目子编号 | `QString getSystemProjectSubName()` | `getSystemProjectSubName()->str` | `sysinfo.getSystemProjectSubName()` | `http://127.0.0.1:8888/sysinfo/getSystemProjectSubName` | `String getSystemProjectSubName()` |
| 获取产品标识码 | `unsigned int getSystemProductFeatures()` | `getSystemProductFeatures()->int` | `sysinfo.getSystemProductFeatures()` | `http://127.0.0.1:8888/sysinfo/getSystemProductFeatures` | `UInt32 getSystemProductFeatures()` |
| 获取虚拟机类型 | `QString getSystemHostVirtType()` | `getSystemHostVirtType()->str` | `sysinfo.getSystemHostVirtType()` | `http://127.0.0.1:8888/sysinfo/getSystemHostVirtType` | `String getSystemHostVirtType()` |
| 获取云平台类型 | `QString getSystemHostCloudPlatform()` | `getSystemHostCloudPlatform()->str` | `sysinfo.getSystemHostCloudPlatform()` | `http://127.0.0.1:8888/sysinfo/getSystemHostCloudPlatform` | `String getSystemHostCloudPlatform()` |
| 获取OS版本 | `QString getSystemOSVersion()` | `getSystemOSVersion()->str` | `sysinfo.getSystemOSVersion()` | `http://127.0.0.1:8888/sysinfo/getSystemOSVersion` | `String getSystemOSVersion()` |
| 获取Update版本 | `QString getSystemUpdateVersion()` | `getSystemUpdateVersion()->str` | `sysinfo.getSystemUpdateVersion()` | `http://127.0.0.1:8888/sysinfo/getSystemUpdateVersion` | `String getSystemUpdateVersion()` |
| 是否专用机 | `bool getSystemIsZYJ()` | `getSystemIsZYJ()->bool` | `sysinfo.getSystemIsZYJ()` | `http://127.0.0.1:8888/sysinfo/getSystemIsZYJ` | `boolean getSystemIsZYJ()` |
| 获取分辨率 | `QStringList getSysLegalResolution()` | `getSysLegalResolution()->list` | `sysinfo.getSysLegalResolution()` | `http://127.0.0.1:8888/sysinfo/getSysLegalResolution` | `List getSysLegalResolution()` |

#### 3. 激活状态返回值定义
- 0：未激活（试用期）
- 1：已激活
- 2：已过期
- -1：接口内部错误

#### 4. 产品标识码返回值定义
- 0000：信息异常
- 0001：仅PC特性
- 0010：仅平板特性
- 0011：支持平板+PC特性

### C语言示例代码
```c
#include <libkysysinfo.h>
#include <stdio.h>
#include <stdlib.h>

void callbacke(char *old_user, char *new_user, void *userdata) {
    printf("%s %s\n", old_user, new_user);
}

int main() {
    char *res = NULL;
    // 获取系统架构
    res = kdk_system_get_architecture(); 
    printf("架构:%s\n", res);
    free(res);

    // 获取系统名称
    res = kdk_system_get_systemName(); 
    printf("系统名称:%s\n", res);
    free(res);

    // 获取系统简略/详细版本
    res = kdk_system_get_version(0); 
    printf("系统简略版本:%s\n", res);
    free(res);
    res = kdk_system_get_version(1); 
    printf("系统详细版本:%s\n", res);
    free(res);

    // 获取内核版本
    res = kdk_system_get_kernelVersion(); 
    printf("内核版本:%s\n", res);
    free(res);

    // 获取序列号
    res = kdk_system_get_serialNumber(); 
    printf("序列号:%s\n", res);
    free(res);

    // 获取激活状态
    int p, d;
    int act = kdk_system_get_activationStatus(&p, &d);
    printf("激活状态码:%d\n",act);
    printf("激活状态:%s\n", act == 1 ? "已激活" : act == 0 ? "未激活" : "已过期");

    // 获取当前用户
    res = kdk_system_get_eUser(); 
    printf("当前用户:%s\n", res);

    // 其他接口调用...
    return 0;
}
```

### Python示例代码
```python
from kysdk import Sysinfo
sysinfo = Sysinfo()

# 调用基础接口
sysinfo.getSystemArchitecture()
sysinfo.getSystemName()
sysinfo.getSystemVersion(0)
sysinfo.getSystemActivationStatus()
sysinfo.getSystemSerialNumber()
sysinfo.getSystemKernelVersion()
sysinfo.getSystemEffectUser()
sysinfo.getSystemProjectName()
sysinfo.getSystemProjectSubName()
sysinfo.getSystemProductFeatures()
sysinfo.getSystemHostVirtType()
sysinfo.getSystemHostCloudPlatform()
sysinfo.getSystemOSVersion()
sysinfo.getSystemUpdateVersion()
sysinfo.getSystemIsZYJ()
sysinfo.getSysLegalResolution()
```

---

## 3.1.7 获取网络信息
### 安装命令
```bash
sudo apt-get install libkysdk-net libkysdk-net-dev
```

### 构建示例
#### 1. .pro文件（Qt项目）
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-net
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKNET kysdk-net)
target_include_directories(demo PRIVATE ${KYSDKNET_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKNET_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKNET_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkynetinfo.h"`
- SO库路径：`/usr/lib/aarch64-linux-gnu/libkynetinfo.so`
- DBus：服务`com.kylin.kysdk.Net`，路径`/com/kylin/kysdk/Net`，接口`com.kylin.kysdk.Net`
- 信号：`NetStateChangeSignal(int state)`（网络状态变化）

### 核心数据结构
```c
// 路由信息
typedef struct route {
    char name[32];   // 网卡名
    char addr[16];   // 网关地址
    struct route *next;
} routeMapList, *prouteMapList;

// 防火墙规则数据
typedef struct chain_data {
    char target[128];    // 动作：ACCEPT/DROP
    char prot[128];      // 协议：TCP/UDP/ICMP
    char opt[128];       // 附加选项
    char source[128];    // 源地址
    char destination[128];// 目标地址
    char option[128];    // 其他选项
    struct chain_data *next;
} chainData, *pChainData;

// 防火墙链
typedef struct chain {
    char total[32];      // 链名
    char policy[32];     // 链策略
    pChainData data;     // 规则数据
    struct chain *next;
} Chain, *pChain;

// DHCPv4配置
typedef struct _Dhcp4Config {
    char *broadcast_address;
    int dad_wait_time;
    int dhcp_lease_time;
    int dhcp_message_type;
    char *dhcp_server_identifier;
    char *domain_name_servers;
    char *expiry;
    char *ip_address;
    char *network_number;
    char *next_server;
    int requested_broadcast_address;
    // 省略其余字段...
    char *routers;
    char *server_name;
    char *subnet_mask;
} Dhcp4Config;

// DHCPv6配置
typedef struct _Dhcp6Config {
    int dad_wait_time;
    char *dhcp6_client_id;
    char *dhcp6_name_servers;
    char *dhcp6_server_id;
    int requested_dhcp6_client_id;
    int requested_dhcp_domain_search;
    int requested_dhp6_name_servers;
} Dhcp6Config;

// 网络连接类型
enum NetLinkType {
    LINK_TYPE_UNKNOWN,
    LINK_TYPE_WIFI,
    LINK_TYPE_ETHERNET,
    LINK_TYPE_WIFI_ETHERNET
};
```

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取端口状态 | 2.0.0.0 | `extern int kdk_net_get_port_stat(int port);` | 获取单端口状态 | 端口号 | 状态码/-1失败 | 0-FREE/10-LISTEN |
| 获取多端口状态 | 2.0.0.0 | `int kdk_net_get_multiple_port_stat(int start, int end, int *result);` | 获取端口段状态 | 起始/结束端口，结果数组 | 0成功/-1失败 | 结果数组需预分配 |
| 获取默认网关 | 2.0.0.0 | `extern prouteMapList kdk_net_get_route();` | 获取网关信息 | 无 | 网关结构体/NULL | 需`kdk_net_free_route`释放 |
| 获取防火墙规则 | 2.0.0.0 | `extern pChain kdk_net_get_iptable_rules();` | 获取防火墙信息 | 无 | 防火墙结构体/NULL | 需`kdk_net_free_chain`释放 |
| 获取子网掩码 | 2.2.3.5 | `extern void kdk_net_get_netmask(IN const char *nc, OUT char *mask);` | 获取网卡子网掩码 | 网卡名，掩码缓存 | 无 | 无 |
| 获取进程端口 | 2.2.3.5 | `extern char **kdk_net_get_proc_port();` | 获取进程对应端口 | 无 | 端口列表/NULL | 需`kdk_net_freeall`释放 |
| 获取UP状态端口 | 2.2.3.5 | `extern char **kdk_net_get_up_port();` | 获取启用端口 | 无 | 端口列表/NULL | 需`kdk_net_freeall`释放 |
| 获取hosts配置 | 2.2.3.5 | `extern char* kdk_net_get_hosts();` | 获取hosts | 无 | 配置字符串/NULL | 需free |
| 获取DNS配置 | 2.2.3.5 | `extern char** kdk_net_get_resolv_conf();` | 获取resolv.conf | 无 | DNS列表/NULL | 需`kdk_net_freeall`释放 |
| 获取网络连接类型 | 2.4.1.0 | `extern int kdk_net_get_link_type();` | 获取联网类型 | 无 | 类型枚举 | 无 |
| 检查网络连通性 | 2.4.1.0 | `extern int kdk_net_get_link_status(char *ip, char *port);` | 检查IP端口连通 | IP，端口 | 1连通/0未连通 | 无 |
| 获取已连接网卡 | 2.4.1.0 | `extern char** kdk_net_get_link_ncNmae();` | 获取启用网卡名 | 无 | 网卡列表/NULL | 无 |
| 获取主网络协议 | 2.4.1.0 | `extern char* kdk_net_get_primary_conType();` | 获取网卡协议 | 无 | 协议字符串/NULL | 需free |
| 获取WiFi模式 | 2.4.1.0 | `extern char* kdk_net_get_wifi_mode(char *nc);` | 获取无线模式 | 无线网卡名 | 模式字符串/NULL | 需free |
| 域名转IP | 2.4.1.0 | `extern char** kdk_net_get_addr_by_name(char *name);` | 域名解析 | 域名 | IP列表/NULL | 需free |
| IP转域名 | 2.4.1.0 | `extern char* kdk_net_get_name_by_addr(char *ip);` | 反向解析 | IP | 域名/NULL | 需free |
| 获取IPv4 DHCP配置 | 2.4.1.0 | `extern Dhcp4Config *kdk_net_get_ipv4_dhcp_config();` | 获取DHCPv4 | 无 | 配置结构体/NULL | 无 |
| 获取IPv6 DHCP配置 | 2.4.1.0 | `extern Dhcp6Config *kdk_net_get_ipv6_dhcp_config();` | 获取DHCPv6 | 无 | 配置结构体/NULL | 无 |

### 多语言调用对照表
| 功能 | DBus | Python | WebSocket | HTTP | Java |
|------|------|--------|-----------|------|------|
| 获取端口状态 | `int getPortState(int port)` | `getPortState(port)->int` | `net.getPortState(pid)` | `http://127.0.0.1:8888/net/getPortState?port=parameter` | `int getPortState(int port)` |
| 获取多端口状态 | `QStringList getMultiplePortStat(int start, int end)` | `getMultiplePortStat(start, end)->list` | `net.getMultiplePortStat(beginpid, endpid)` | `http://127.0.0.1:8888/net/getMultiplePortStat?startid=start&endid=end` | `List getMultiplePortStat(int start, int end)` |
| 获取网关 | `QStringList getGatewayInfo()` | `getGatewayInfo()->list` | `net.getGatewayInfo()` | `http://127.0.0.1:8888/net/getGatewayInfo` | `List getGatewayInfo()` |
| 获取防火墙 | `QStringList getFirewallState()` | `getFirewallState()->list` | `net.getFirewallState()` | `http://127.0.0.1:8888/net/getFirewallState` | `List getFirewallState()` |

### C语言示例代码
```c
#include "libkynetinfo.h"
#include "stdio.h"
#include "stdlib.h"

int main(int argc, char *argv[]) {
    // 获取网关
    prouteMapList list = kdk_net_get_route(), tmp = list;
    while (tmp) {
        printf("%s default route %s\n", tmp->name, tmp->addr);
        tmp = tmp->next;
    }
    kdk_net_free_route(list);

    // 获取端口状态
    if (argc < 2) 
        printf("please input test port num\n");
    else 
        printf("port:%s's state %d\n", argv[1], kdk_net_get_port_stat(atoi(argv[1])));

    // 获取防火墙规则
    pChain chain = kdk_net_get_iptable_rules();
    pChain tmpchain = chain;
    while(tmpchain) {
        printf("Chain: %s\tpolice: %s\n",tmpchain->total,tmpchain->policy);
        pChainData tmpData = tmpchain->data;
        while (tmpData) {
            printf("target: %s\tprot: %s\n",tmpData->target,tmpData->prot);
            tmpData = tmpData->next;
        }
        tmpchain = tmpchain->next;
    }
    kdk_net_free_chain(chain);

    // 其余接口调用...
    return 0;
}
```

---

## 3.1.8 获取系统运行时信息
### 安装命令
```bash
sudo apt-get install libkysdk-realtime libkysdk-realtime-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-realtime
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKREALTIME kysdk-realtime)
target_include_directories(demo PRIVATE ${KYSDKREALTIME_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKREALTIME_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKREALTIME_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyrealtimeinfo.h"`
- SO库路径：`/usr/lib/aarch64-linux-gnu/libkyrealtime.so`
- DBus：服务`com.kylin.kysdk.service`，路径`/com/kylin/kysdk/runinfo`，接口`com.kylin.kysdk.runinfo`
- Python：`from kysdk import Runinfo`
- Java：`import kylin.kysdk.java.RunInfoMethod;`

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取上传网速 | 2.0.0.0 | `extern float kdk_real_get_net_speed(const char *nc);` | 上传瞬时网速 | 网卡名 | 速率/-1失败 | 无 |
| 获取下载网速 | 2.2.3.5 | `extern float kdk_real_get_if_speed(const char *nc);` | 下载瞬时网速 | 网卡名 | 速率/-1失败 | 无 |
| 获取CPU温度 | 2.0.0.0 | `extern double kdk_real_get_cpu_temperature();` | CPU温度 | 无 | 温度/-1失败 | 无 |
| 获取磁盘温度 | 2.0.0.0 | `extern int kdk_real_get_disk_temperature(const char *name);` | 磁盘温度 | 磁盘路径(/dev/sda) | 温度/-1失败 | 无 |
| 获取磁盘转速 | 2.0.0.0 | `extern int kdk_real_get_disk_rate(const char *name);` | 磁盘转速 | 磁盘路径 | 转速/-1失败 | 无 |
| 获取磁盘读取字节 | 3.0.1.0 | `extern unsigned long long kdk_real_get_disk_read(const char *diskname);` | 磁盘读字节 | 磁盘名 | 字节数/0失败 | 无 |
| 获取磁盘写字节 | 3.0.1.0 | `extern unsigned long long kdk_real_get_disk_write(const char *diskname);` | 磁盘写字节 | 磁盘名 | 字节数/0失败 | 无 |
| 获取进程CPU指令数 | 3.0.1.0 | `extern int kdk_real_get_cpu_instructions(int pid, int sleepTime);` | 进程CPU指令 | PID，采样时间 | 指令数/-1失败 | 默认sleepTime=1 |
| 获取CPU内核态占比 | 3.0.1.0 | `extern float kdk_real_get_cpu_kernel_modes_per();` | 内核态CPU占比 | 无 | 百分比/0失败 | 无 |
| 获取CPU用户态占比 | 3.0.1.0 | `extern float kdk_real_get_cpu_user_modes_per();` | 用户态CPU占比 | 无 | 百分比/0失败 | 无 |

### 多语言调用对照表
| 功能 | DBus | Python | WebSocket | HTTP | Java |
|------|------|--------|-----------|------|------|
| 获取实时网速 | `double getNetSpeed(const QString nc)` | `getNetSpeed(netcard)->int` | `runinfo.getNetSpeed(pid)` | `http://127.0.0.1:8888/runinfo/getNetSpeed?netspeed=parameter` | `double getNetSpeed(String nc)` |
| 获取CPU温度 | `double getCpuTemperature()` | `getCpuTemperature()->int` | `runinfo.getCpuTemperature()` | `http://127.0.0.1:8888/runinfo/getCpuTemperature` | `double getCpuTemperature()` |
| 获取磁盘温度 | `double getDiskTemperature(const QString diskpath)` | `getDiskTemperature(disk_path)->int` | `runinfo.getDiskTemperature(pid)` | `http://127.0.0.1:8888/runinfo/getDiskTemperature?diskpath=parameter` | `double getDiskTemperature(String diskpath)` |
| 获取磁盘转速 | `int getDiskRate(const QString diskpath)` | `getDiskRate(disk_path)->int` | `runinfo.getDiskRate(pid)` | `http://127.0.0.1:8888/runinfo/getDiskRate?diskpath=parameter` | `int getDiskRate(String diskpath)` |

### C语言示例代码
```c
#include "stdio.h"
#include "libkyrealtimeinfo.h"

int main() {
    // 获取上传/下载网速
    printf("netSpeed : %f\n", kdk_real_get_net_speed("enaftgm1i0"));
    printf("ifnetSpeed : %f\n", kdk_real_get_if_speed("enaftgm1i0"));

    // 获取CPU温度
    printf("cpuTemp: %f\n", kdk_real_get_cpu_temperature());

    // 获取磁盘信息
    printf("diskTemp : %d\n", kdk_real_get_disk_temperature("/dev/nvme0n1"));
    printf("diskRate : %d\n", kdk_real_get_disk_rate("/dev/nvme0n1"));

    return 0;
}
```

---

## 3.1.9 获取当前地理信息
### 安装命令
```bash
sudo apt-get install libkysdk-location libkysdk-location-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-location
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKLOCATION kysdk-location)
target_include_directories(demo PRIVATE ${KYSDKLOCATION_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKLOCATION_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKLOCATION_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkylocation.h"`
- SO库路径：`/usr/lib/aarch64-linux-gnu/libkylocation.so`
- DBus：服务`com.kylin.kysdk.service`，路径`/com/kylin/kysdk/gps`，接口`com.kylin.kysdk.gps`
- Python：`from kysdk import Gps`
- Java：`import kylin.kysdk.java.GpsMethod;`

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取地理位置 | 2.0.0.0 | `extern char *kdk_loaction_get();` | 获取本机地理位置 | 无 | JSON字符串/NULL | 需free |
| 获取地理位置 | 3.0.1.0 | `extern char *kdk_location_get();` | 获取本机地理位置 | 无 | JSON字符串/NULL | 需free |

### 多语言调用对照表
| 功能 | DBus | Python | WebSocket | HTTP | Java |
|------|------|--------|-----------|------|------|
| 获取GPS信息 | `QString getGPSInfo()` | `getGPSInfo()->str` | `gps.getGPSInfo()` | `http://127.0.0.1:8888/gps/getGPSInfo` | `String getGPSInfo()` |

### C语言示例代码
```c
#include "stdio.h"
#include "libkylocation.h"

int main() {
    char *location = kdk_location_get();
    printf("location: %s\n", location);
    if(location) 
        free(location);
    return 0;
}
```

---

## 3.2 电源管理
### 安装命令
```bash
sudo apt install libkysdk-powermanagement libkysdk-powermanagement-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-powermanagement
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKPOWER kysdk-powermanagement)
target_include_directories(demo PRIVATE ${KYSDKPOWER_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKPOWER_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKPOWER_LIBRARIES})
```

### 3.2.1 锁屏设置（C++接口）
- 头文件：`#include libkylockscreen.h`
- SO库：`/usr/lib/*/libpowermanager.so`

| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 设置禁止锁屏 | 1.2.0 | `uint32_t kdk_set_inhibit_lockscreen(const char *appName , const char *reason)` | 禁止锁屏 | 应用名，原因 | 0失败/＞0成功 | 无 |
| 取消禁止锁屏 | 1.2.0 | `int kdk_un_inhibit_lockscreen(uint32_t flag)` | 恢复锁屏 | 禁止接口返回值 | 0成功/-1失败 | 无 |

### 3.2.2 电源管理（C接口）
- 头文件：`#include libkypowermanager.h`
- DBus：服务`com.kylin.kysdk.PowerManagerServer`，路径`/com/kylin/kysdk/PowerManager`

| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取息屏时间 | 2.4.1.0 | `int kdk_power_get_screenidle_timeout()` | 自动息屏延时 | 无 | 秒数 | 无 |
| 检查设备活动状态 | 2.4.1.0 | `int kdk_power_is_active()` | 是否活跃 | 无 | 0活跃/其他不活跃 | 无 |
| 获取电源模式 | 2.4.1.0 | `int kdk_power_get_mode()` | 电源模式 | 无 | 0性能/1平衡/2能效 | 无 |
| 获取休眠方式 | 2.4.1.0 | `char* kdk_power_is_hibernate()` | 休眠类型 | 无 | 字符串/NULL | 需free |
| 设置休眠 | 3.0.1.0 | `extern int kdk_power_set_hibernate(void);` | 进入休眠 | 无 | 0成功/-1失败 | 无 |
| 设置挂起 | 3.0.1.0 | `extern int kdk_power_set_suspend(void);` | 进入挂起 | 无 | 0成功/-1失败 | 无 |
| 检查休眠支持 | 3.0.1.0 | `extern bool kdk_power_is_support_hibernate(void);` | 是否支持休眠 | 无 | true支持/false不支持 | 无 |
| 检查挂起支持 | 3.0.1.0 | `extern bool kdk_power_is_support_suspend(void);` | 是否支持挂起 | 无 | true支持/false不支持 | 无 |

---

## 3.3 文件管理
### 安装命令
```bash
sudo apt install libkysdk-filesystem libkysdk-filesystem-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-filesystem
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKFILESYSTEM kysdk-filesystem)
target_include_directories(demo PRIVATE ${KYSDKFILESYSTEM_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKFILESYSTEM_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKFILESYSTEM_LIBRARIES})
```

### 3.3.1 文件监听（C++接口）
- 头文件：`#include /usr/include/kysdk/kysdk-system/libkyfilewatcher.hpp`
- SO库：`/usr/lib/*/libkykyfilewatcher.so`

| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 递归添加监听 | 1.2.0 | `QStringList addWatchTargetRecursive(QString url, FileWatcherType type = PERIODIC, int attr = OPEN\|CLOSE\|MODIFY\|DELETE, int maxdepth = 5, int recurType = DIR\|REGULAR)` | 添加监听路径 | 路径，监听类型，属性，深度 | 监听列表 | 目录默认递归 |
| 批量添加监听 | 1.2.0 | `QStringList addWatchTargetListRecursive(QStringList urlList, FileWatcherType type = PERIODIC, int attr, int maxdepth = 5, int recurType = DIR\|REGULAR)` | 批量添加 | 路径列表 | 监听列表 | 无 |
| 移除监听 | 1.2.0 | `QStringList removeWatchTargetRecursive(QString url, int maxdepth = 5, int recurType = ALLFILE)` | 移除路径 | 路径，深度 | 监听列表 | 无 |
| 清空监听 | 1.2.0 | `void clearWatchList()` | 清空所有监听 | 无 | 无 | 无 |
| 暂停监听 | 1.2.0 | `void pauseWatcher()` | 暂停监听 | 无 | 无 | 无 |
| 恢复监听 | 1.2.0 | `void restartWatcher()` | 恢复监听 | 无 | 无 | 无 |

---

## 3.4 AI能力（OCR文字识别）
### 安装命令
```bash
sudo apt install libkysdk-ocr libkysdk-ocr-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-ocr
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKOCR kysdk-ocr)
target_include_directories(demo PRIVATE ${KYSDKOCR_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKOCR_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKOCR_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyocr.hpp"`
- SO库：`/usr/lib/*/libkyocr.so`

### 核心C++接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取文字框 | 1.2.0 | `Std::vector<std::vector<Point>> kdk::kdkOCR::getRect(const std::string &imagePath)` | 获取文字区域 | 图片路径 | 文字框坐标矩阵 | 无 |
| 获取文字内容 | 1.2.0 | `Std::vector<std::string> getCls(const std::string &imagePath,int nums)` | 识别文字 | 图片路径，并发数 | 文字字符串列表 | 无 |

---

## 3.5 打印机管理
### 安装命令
```bash
sudo apt-get install libkysdk-hardware libkysdk-hardware-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-hardware
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKHARDWARE kysdk-hardware)
target_include_directories(demo PRIVATE ${KYSDKHARDWARE_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKHARDWARE_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKHARDWARE_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyprinter.h"`
- SO库：`/usr/lib/*/libkyprinter.so`
- DBus：服务`com.kylin.kysdk.service`，路径`/com/kylin/kysdk/print`，接口`com.kylin.kysdk.print`
- Python：`from kysdk import Print`
- Java：`import kylin.kysdk.java.PrintMethod;`

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取打印机列表 | 2.0.0.0 | `char** kdk_printer_get_list()` | 所有打印机 | 无 | 列表/NULL | 需`kdk_printer_freeall` |
| 获取可用打印机 | 2.0.0.0 | `char** kdk_printer_get_available_list()` | 空闲打印机 | 无 | 列表/NULL | 需`kdk_printer_freeall` |
| 设置打印参数 | 2.0.0.0 | `void kdk_printer_set_options(int number_up,const char *media,const char *number_up_layout,const char *sides)` | 设置打印配置 | 每页页数，纸张，布局，单双面 | 无 | one-sided单面 |
| 打印本地文件 | 2.0.0.0 | `int kdk_printer_print_local_file(const char *printername, char *filepath)` | 打印文件 | 打印机名，文件路径 | 作业ID | 无 |
| 取消所有作业 | 2.0.0.0 | `int kdk_printer_cancel_all_jobs(const char *printername)` | 取消作业 | 打印机名 | 0成功/-1失败 | 无 |
| 获取打印机状态 | 2.0.0.0 | `int kdk_printer_get_status(const char *printername)` | 打印机状态 | 打印机名 | 状态码 | 非实时 |
| 获取作业状态 | 2.0.0.0 | `int kdk_printer_get_job_status(const char *printername, int jobid)` | 作业状态 | 打印机名，作业ID | 状态码 | 延迟获取 |
| 解析URL文件名 | 2.0.0.0 | `char* kdk_printer_get_filename(const char *url)` | 提取文件名 | URL | 字符串/NULL | 需free |
| 下载网络文件 | 2.0.0.0 | `int kdk_printer_print_download_remote_file(const char *url, const char *filepath)` | 下载文件 | URL，保存路径 | 状态码 | 无 |

### 多语言调用对照表（部分）
| 功能 | HTTP接口 |
|------|----------|
| 获取打印机列表 | `http://127.0.0.1:8888/printer/getPrinterList` |
| 获取可用打印机 | `http://127.0.0.1:8888/printer/getPrinterAvailableList` |
| 设置打印参数 | `http://127.0.0.1:8888/printer/setPrinterOptions?pagenum=¶meter2&cputype=¶meter4` |
| 打印本地文件 | `http://127.0.0.1:8888/printer/getPrinterPrintLocalFile?printername=¶meter2` |

### C语言示例代码
```c
#include "libkyprinter.h"
#include <stdio.h>

int main() {
    int index = 0;
    // 获取可用打印机
    char **printers = kdk_printer_get_available_list();
    while (printers[index]) {
        printf("%zd: %s\n", index + 1, printers[index]);
        // 取消作业
        kdk_printer_cancel_all_jobs(printers[index]);
        // 设置参数：2页/张，A4，长边双面
        kdk_printer_set_options(2, "A4", "lrtb", "two-sided-long-edge");
        index++;
    }
    kdk_printer_freeall(printers);
    return 0;
}
```

---

## 3.6 进程资源管理
### 安装命令
```bash
sudo apt install libkysdk-processmanage
```

### 核心信息
- 作用：设置关键进程OOM分值，防止被系统OOM杀死
- DBus：服务`com.kylin.processStateManage`，路径`com/kylin/processStateManage`，接口`com.kylin.processStateManage`
- 权限：进程需加入SDK白名单才可调用

### 核心接口
| 接口名称 | 启用版本 | 接口类型 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|----------|------|------|--------|------|
| 设置当前进程OOM | 2.0.0.0 | C | `int SetOomScore(int score)` | 设置进程OOM分值 | score：-1000~1000 | 0成功 | 无 |
| 设置子进程OOM | 2.0.0.0 | DBus | `int SetOomScoreChild(int score)` | 设置子进程OOM | score：-1000~1000 | 0成功 | 无 |

---

## 3.7 JPEG编码与图像处理
### 安装命令
```bash
sudo apt-get install libkysdk-imageproc libkysdk-imageproc-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-imageproc
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKIMAGE kysdk-imageproc)
target_include_directories(demo PRIVATE ${KYSDKIMAGE_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKIMAGE_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKIMAGE_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyimageproc.h"`
- SO库：`/usr/lib/*/libkyimageproc.so`

### 3.7.1 JPEG编码器
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 初始化编码器 | 2.3.0.0 | `void* kdk_jpeg_encoder_init()` | 初始化 | 无 | 编码器句柄 | 无 |
| JPEG编码 | 2.3.0.0 | `int kdk_jpeg_encode_to_file(void *handle, char *srcFile, char *destFile)` | 编码保存 | 句柄，源文件，目标文件 | 0成功/-1失败 | 无 |
| 释放编码器 | 2.3.0.0 | `void kdk_jpeg_encoder_release(void* handle)` | 释放资源 | 句柄 | 无 | 无 |

### 3.7.2 图像处理
#### 核心数据结构
```c
// 透明度类型
typedef enum _AlphaType {
    UNKNOWN,
    OPAQUE,
    PREMUL,
    UNPREMUL
} AlphaType;

// 像素格式
typedef enum _PixelMapFormat {
    UNKNOWN_PIXEL,
    RGB_565 = 2,
    RGBA_8888,
    RGB_888 = 5,
    ALPHA_8,
    RGBA_F169,
    NV21
} PixelMapFormat;

// 图片尺寸
struct Size {
    int height;
    int width;
};

// 图片初始化参数
typedef struct _kdk_image_init {
    AlphaType alphaType;
    PixelMapFormat pixelFormat;
    struct Size size;
} kdk_image_init;
```

#### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 创建图片 | 2.5.1.0 | `extern void* kdk_image_create_pixelmap(kdk_image_init init);` | 创建空白图 | 初始化参数 | 图片句柄/NULL | 无 |
| 加载图片 | 2.5.1.0 | `extern void* kdk_image_load_pixelmap(char * srcpath);` | 加载本地图 | 图片路径 | 图片句柄/NULL | 无 |
| 获取图片信息 | 2.5.1.0 | `extern kdk_image_info *kdk_image_get_image_info(void *handle);` | 获取宽高等 | 句柄 | 信息结构体 | 需`kdk_free_image_info` |
| 设置透明度 | 2.5.1.0 | `extern void kdk_image_set_opacity(void *handle, float rate);` | 设置透明度 | 句柄，0-1 | 无 | 无 |
| 缩放图片 | 2.5.1.0 | `extern void kdk_image_set_scale(void *handle, int xrate, int yrate);` | 缩放 | 句柄，宽高倍数 | 无 | 无 |
| 旋转图片 | 2.5.1.0 | `extern void kdk_image_set_rotate(void *handle, int angle);` | 旋转 | 句柄，角度 | 无 | 无 |
| 翻转图片 | 2.5.1.0 | `extern void kdk_image_set_flip(void *handle, bool horizontal, bool vertical);` | 翻转 | 句柄，水平/垂直 | 无 | 无 |
| 保存图片 | 2.5.1.0 | `extern int kdk_image_save(void *handle, char *dstpath);` | 保存 | 句柄，保存路径 | 0成功/-1失败 | 无 |

---

## 3.8 系统设置
### 安装命令
```bash
sudo apt-get install libkysdk-accounts libkysdk-accounts-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-accounts
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKACCOUNTS kysdk-accounts)
target_include_directories(demo PRIVATE ${KYSDKACCOUNTS_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKACCOUNTS_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKACCOUNTS_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyaccounts.h"`
- SO库：`/usr/bin/*/libkysdk-accounts.so`

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 创建用户 | 2.4.1.0 | `char* kdk_system_create_user(char* name, char* fullName, int accountType)` | 创建用户 | 用户名，全名，0标准/1管理员 | 家目录/NULL | 需free |
| 修改密码 | 2.4.1.0 | `bool kdk_system_change_password(char* username, char* password, unsigned int *err_num)` | 改密码 | 用户名，新密码，错误码 | 成功与否 | 错误码：0成功/1验证失败/2用户不存在 |
| 检查用户存在 | 2.4.1.0 | `bool kdk_system_check_has_user(char *username)` | 用户是否存在 | 用户名 | true存在/false不存在 | 无 |
| 获取加密公钥 | 2.4.1.0 | `char* kdk_login_get_public_encrypt()` | RSA公钥 | 无 | 公钥字符串 | 无 |
| 登录验证 | 2.4.1.0 | `bool kdk_login_send_password(const char* username, unsigned char* password, int length)` | 密码登录 | 用户名，加密密码，长度 | 成功与否 | 无 |
| 检查麒麟ID登录 | 2.5.1.0 | `extern char* kdk_kylinid_check_login();` | 麒麟ID状态 | 无 | 用户名/-1/NULL | 无 |
| 获取麒麟ID Token | 2.5.1.0 | `extern char* kdk_kylinid_get_user_token();` | 用户Token | 无 | Token/NULL | 无 |

---

## 3.9 电池信息
### 安装命令
```bash
sudo apt-get install libkysdk-battery libkysdk-battery-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-battery
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKBATTERY kysdk-battery)
target_include_directories(demo PRIVATE ${KYSDKBATTERY_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKBATTERY_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKBATTERY_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkybattery.h"`
- SO库：`/usr/lib/*/libkybattery.so`

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取电量百分比 | 2.4.1.0 | `float kdk_battery_get_soc()` | 剩余电量 | 无 | 百分比 | 无 |
| 获取充电状态 | 2.4.1.0 | `BatteryChargeState kdk_battery_get_charge_state()` | 充电状态 | 无 | 枚举：0未知/1充电/2放电/3满电 | 无 |
| 获取健康状态 | 2.4.1.0 | `BatteryHealthState kdk_battery_get_health_state()` | 电池健康 | 无 | 枚举：1正常/2过热/3过压 | 无 |
| 获取充电器类型 | 2.4.1.0 | `BatteryPluggedType kdk_battery_get_plugged_type()` | 充电器类型 | 无 | 枚举：3市电/4USB/12无线 | 无 |
| 获取电池电压 | 2.4.1.0 | `float kdk_battery_get_voltage()` | 电池电压 | 无 | 伏特 | 无 |
| 获取电池温度 | 2.4.1.0 | `float kdk_battery_get_temperature()` | 电池温度 | 无 | 摄氏度 | 无 |
| 检查电池支持 | 2.4.1.0 | `bool kdk_battery_is_present()` | 是否支持电池 | 无 | true支持/false不支持 | 无 |

---

## 3.10 存储模块
### 安装命令
```bash
sudo apt install libkysdk-storage libkysdk-storage-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-storage
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKSYSTIME kysdk-storage)
target_include_directories(demo PRIVATE ${KYSDKSYSTIME_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKSYSTIME_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKSYSTIME_LIBRARIES})
```

### 核心信息
- 头文件：`#include /usr/include/kysdk/kysdk-system/libkystorage.h`
- SO库：`/usr/lib/*/libkystorage.so`

### 核心数据结构
```c
// 文件信息
typedef struct _FileInfo {
    char name[256];
    int is_dir;
    struct _FileInfo *next;
} FileInfo;

// 压缩算法
typedef enum _kdk_compress_algorithm {
    COMPRESS_ALGORITHM_ZIP,
    COMPRESS_ALGORITHM_GZIP,
    COMPRESS_ALGORITHM_BZIP2,
    COMPRESS_ALGORITHM_XZ,
    COMPRESS_ALGORITHM_LZ4,
    COMPRESS_ALGORITHM_ZSTD,
    COMPRESS_ALGORITHM_7Z
} kdk_compress_algorithm;
```

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取桌面路径 | 2.5.1.0 | `char *kdk_storage_get_default_desktop_path()` | 桌面路径 | 无 | 字符串/NULL | 需free |
| 获取下载路径 | 2.5.1.0 | `char *kdk_storage_get_default_download_path()` | 下载路径 | 无 | 字符串/NULL | 需free |
| 获取文件MIME | 2.5.1.0 | `char *kdk_storage_get_file_ContentType(char *filename)` | 文件类型 | 文件路径 | 字符串/NULL | 需free |
| 获取文件大小 | 2.5.1.0 | `long kdk_storage_get_file_size(char *filename)` | 文件大小 | 文件路径 | 大小/0失败 | 无 |
| 读取文件 | 2.5.1.0 | `int kdk_storage_read_file(const char *filename, char *buffer, size_t size)` | 读文件 | 路径，缓存，大小 | 长度/-1失败 | 无 |
| 写入文件 | 2.5.1.0 | `int kdk_storage_write_file(const char *filename, const char *data, size_t length)` | 写文件 | 路径，数据，长度 | 长度/-1失败 | 无 |
| 移动文件 | 2.5.1.0 | `int kdk_storage_move_file(const char *source, const char *destination)` | 移动文件 | 源路径，目标路径 | 0成功/-1失败 | 无 |
| 列出文件 | 2.5.1.0 | `FileInfo *kdk_storage_list_files(const char *path)` | 遍历目录 | 路径 | 链表/NULL | 需`kdk_storage_free_file_info` |
| 数据压缩 | 3.0.1.0 | `int kdk_storage_data_compress(IN kdk_compress_algorithm algorithm, IN char *iData, IN int iSize, OUT char *oData, IN OUT int *oSize);` | 压缩数据 | 算法，源数据，目标缓存 | 0成功/-1/-2不支持 | 无 |
| 文件压缩 | 3.0.1.0 | `int kdk_storage_file_compress(kdk_compress_algorithm algorithm, char *source_file, char *dest_file);` | 压缩文件 | 算法，源文件，目标文件 | 0成功/-1失败 | 无 |

---

## 3.11 搜索模块
### 安装命令
```bash
sudo apt install libkysdk-search libkysdk-search-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-search
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKSYSTIME kysdk-search)
target_include_directories(demo PRIVATE ${KYSDKSYSTIME_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKSYSTIME_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKSYSTIME_LIBRARIES})
```

### 核心信息
- 头文件：`#include /usr/include/kysdk/kysdk-system/libkysearch.h`
- SO库：`/usr/lib/*/libkysearch.so`

### 核心枚举
```c
// 文件类型
enum FileType {
    FileType_ALL,
    FileType_FOLDER,
    FileType_IMAGE,
    FileType_VIDEO,
    FileType_TEXT,
    FileType_AUDIO,
    FileType_WPS,
    FileType_OTHER
};

// 文件大小
enum FileSize {
    FileSize_ALL,
    FileSize_EMPTY,
    FileSize_MINIMUM,
    FileSize_SMALL,
    FileSize_MEDIUM,
    FileSize_LARGE,
    FileSize_HUGE,
    FileSize_MAXIMUM
};

// 修改时间
enum FileTime {
    FileTime_ALL,
    FileTime_TODAY,
    FileTime_TWEEK,
    FileTime_TMONTH,
    FileTime_TYEAR,
    FileTime_ONE_YEAR_AGO
};
```

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 模糊搜索文件 | 2.5.1.0 | `char **kdk_search_get_term_by_directory(char *directory, char *term)` | 目录模糊搜索 | 目录，关键字 | 路径列表/NULL | 需free |
| 精准搜索文件 | 2.5.1.0 | `char **kdk_search_full_get_term_by_directory(char *directory, char *term)` | 目录精准搜索 | 目录，关键字 | 路径列表/NULL | 需free |
| 条件搜索 | 2.5.1.0 | `char **kdk_search_get_term_by_filter(char *directory, char *term, enum FileType type, enum FileSize size, enum FileTime t)` | 过滤搜索 | 目录，关键字，类型，大小，时间 | 路径列表/NULL | 需free |
| 搜索图片 | 2.5.1.0 | `KdkImageInfo *kdk_search_get_image_by_directory(char *directory, char *image)` | 图片搜索 | 目录，图片名 | 图片信息链表 | 需`kdk_search_free_image_info` |
| 浏览器搜索 | 2.5.1.0 | `void kdk_search_by_browser(char *key)` | 联网搜索 | 关键字 | 无 | 默认百度 |
| 搜索并启动应用 | 2.5.1.0 | `void kdk_search_by_application(char *key)` | 应用搜索 | 应用名 | 无 | 无 |

---

## 3.12 即插即用设备信息
### 安装命令
```bash
sudo apt-get install libkysdk-pnp libkysdk-pnp-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-pnp
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK kysdk-pnp)
target_include_directories(demo PRIVATE ${KYSDK_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDK_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkypnp.h"`
- SO库：`/usr/lib/*/libkypnp.so`

### 核心数据结构
```c
// 回调函数
typedef void (*KdkPnpCallback)(char *action, char *sys_path);

// PNP设备信息
typedef struct _kdk_pnp_info {
    char *sysname;
    char *sysnum;
    char *id;
    char *status;
    char *mem;
    char *hid;
    char *control;
    struct _kdk_pnp_info *next;
} kdk_pnp_info;
```

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 获取PNP设备信息 | 3.0.1.0 | `kdk_pnp_info* kdk_pnp_get_info();` | 获取所有PNP设备 | 无 | 设备链表/NULL | 无 |
| 释放设备信息 | 3.0.1.0 | `void kdk_pnp_free_info(kdk_pnp_info* info);` | 释放内存 | 设备链表 | 无 | 无 |
| 注册连接回调 | 3.0.1.0 | `int kdk_pnp_register_switch_connect_handle(KdkPnpCallback call_back, void *user_data);` | 监听设备连接 | 回调，用户数据 | ID/0失败 | 无 |
| 注销连接回调 | 3.0.1.0 | `int kdk_pnp_unregister_switch_connect_handle();` | 取消监听 | 无 | 0成功/-1失败 | 无 |
| 注册断开回调 | 3.0.1.0 | `int kdk_pnp_register_switch_disconnect_handle(KdkPnpCallback call_back, void *user_data);` | 监听设备断开 | 回调，用户数据 | ID/0失败 | 无 |
| 注销断开回调 | 3.0.1.0 | `int kdk_pnp_unregister_switch_disconnect_handle(void);` | 取消监听 | 无 | 0成功/-1失败 | 无 |

---

## 3.13 统一资源标识
### 安装命令
```bash
sudo apt-get install libkysdk-uri libkysdk-uri-dev
```

### 构建示例
#### 1. .pro文件
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-uri
```

#### 2. CMakeLists.txt
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK kysdk-uri)
target_include_directories(demo PRIVATE ${KYSDK_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDK_LIBRARIES})
```

### 核心信息
- 头文件：`#include "kysdk/kysdk-system/libkyuri.h"`
- SO库：`/usr/lib/*/libkyuri.so`

### 核心数据结构
```c
// URL解析字段枚举
typedef enum {
    PARSE_SCHEMA = 1,
    PARSE_USER,
    PARSE_PASSWORD,
    PARSE_HOST,
    PARSE_PATH,
    PARSE_PORT,
    PARSE_QUERY,
    PARSE_FRAGMENT
} ParseAction;

// URL解析结果
typedef struct {
    char *scheme;
    char *user;
    char *password;
    char *host;
    char *port;
    char *path;
    char *query;
    char *fragment;
} URLScheme;

// 下载回调
typedef void (*kdk_url_download_callback)(int code, const char *err_string);
```

### 核心C接口
| 接口名称 | 启用版本 | 函数原型 | 功能 | 参数 | 返回值 | 备注 |
|--------|----------|----------|------|------|--------|------|
| 检查URL合法性 | 3.0.1.0 | `int kdk_uri_check_is_url(char *url);` | 验证URL | URL字符串 | 0