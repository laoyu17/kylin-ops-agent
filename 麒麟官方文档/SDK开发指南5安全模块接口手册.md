# 麒麟SDK开发指南 3.0 安全模块接口手册
## 水印设置
### 获取水印字体颜色（自1.2.0版本启用）
- **子模块**：水印设置
- **接口类型**：C
- **原型**
```c
int kdk_watermark_get_fontcolor(const char *name, unsigned int *r, unsigned int *g, unsigned int *b);
```
- **描述**：获取水印字体颜色
- **参数**
  - `[in] name`：水印名称
  - `[out] r`：RGB中R色值
  - `[out] g`：RGB中G色值
  - `[out] b`：RGB中B色值
- **返回值**
  - `0`：成功
  - 非`0`：失败
- **备注**：无

### 设置水印字体颜色
- **子模块**：水印设置
- **参数**
  - `name`：水印名称
  - `r`：RGB中R色值
  - `g`：RGB中G色值
  - `b`：RGB中B色值
- **返回值**
  - `0`：成功
  - 非`0`：失败
- **备注**：无

---

## 6.2 应用安全
提供应用联网、防安装卸载、执行控制、分级、行为审计管控及风险提示。
### 安装命令
```bash
sudo apt-get install libkysdk-applicationsec libkysdk-applicationsec-dev
```

### 构建示例
1. **.pro文件构建**
```plaintext
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-applicationsec
```
2. **CMakeLists.txt构建**
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKAPPLICATION kysdk-applicationsec)
target_include_directories(demo PRIVATE ${KYSDKAPPLICATION_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKAPPLICATION_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKAPPLICATION_LIBRARIES})
```

### 6.2.1 应用联网管控
- **头文件路径**：`#include "/usr/include/kysdk/kysdk-security/libkyapplicationsec.h"`
- **so库路径**：`/usr/lib/kysdk/kysdk-security/libkyapplicationsec.so`

#### 设置应用包可联网（自1.2.0版本启用）
- **子模块**：应用联网管控
- **接口类型**：C
- **原型**
```c
int kdk_set_app_can_net(const char* pkgname)
```
- **描述**：设置应用包中所有程序均可联网
- **参数**：`pkgname`：包名
- **返回值**
  - `0`：成功
  - `-5000`：门禁管控禁止访问
  - 非零：失败
- **备注**：无

#### 设置应用包不可联网（自1.2.0版本启用）
- **子模块**：应用联网管控
- **接口类型**：C
- **原型**
```c
int kdk_clear_app_can_net(const char* pkgname)
```
- **描述**：设置应用包中所有程序均不可联网
- **参数**：`pkgname`：包名
- **返回值**
  - `0`：成功
  - `-5000`：门禁管控禁止访问
  - 非零：失败
- **备注**：无

#### 示例代码
```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include "libkyapplicationsec.h"

int main() {
    int rc;
    char* pkgname = "qaxbrowser-safe-stable";
    rc = kdk_set_app_can_net(pkgname);
    printf("setAppCanNet pkgname:%s rc:%d\n", pkgname, rc);
    rc = kdk_clear_app_can_net(pkgname);
    printf("clearAppCanNet pkgname:%s rc:%d\n", pkgname, rc);
    return 0;
}
```

### 6.2.2 应用装卸管控
#### DBus基础信息
- **System Bus**
  - 服务名：`com.kylin.kysdk.applicationsec`
  - 路径：`/com/kylin/kysdk/applicationsec`

##### 6.2.2.1 应用防安装管控
- **Interface**：`com.kylin.kysdk.applicationsec.antiinstall`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 设置黑白名单开关 | dbus | `int SetMode(int mode)` | `mode`：0-不开启；1-白名单；2-黑名单 | 0-成功；-5000-禁止访问 | 自1.2.0.9-0k3.0启用 |
| 获取黑白名单开关 | dbus | `int GetMode()` | 无 | 0-未开启；1-白名单；2-黑名单；-5000 | 自1.2.0.9-0k3.0启用 |
| 添加黑名单应用 | dbus | `int AddBlackPackage(string package)` | `package`：包名 | 0-成功；-1-出错；1-已存在；-5000 | 自1.2.0.9-0k3.0启用 |
| 添加白名单应用 | dbus | `int AddWhitePackage(string package)` | `package`：包名 | 0-成功；-1-出错；1-已存在；-5000 | 自1.2.0.9-0k3.0启用 |
| 删除黑名单应用 | dbus | `int DelBlackPackage(string package)` | `package`：包名 | 0-不存在；1-成功；-1-出错；-5000 | 自1.2.0.9-0k3.0启用 |
| 删除白名单应用 | dbus | `int DelWhitePackage(string package)` | `package`：包名 | 0-不存在；1-成功；-1-出错；-5000 | 自1.2.0.9-0k3.0启用 |
| 批量添加黑名单 | dbus | `int AddBlackPackagesList(Array<String> package_list)` | `package_list`：包名列表 | 0-成功；-1-出错；1-已存在；-5000 | 自1.2.0.9-0k3.0启用 |
| 批量添加白名单 | dbus | `int AddWhitePackagesList(Array<String> package_list)` | `package_list`：包名列表 | 0-成功；-1-出错；1-已存在；-5000 | 自1.2.0.9-0k3.0启用 |
| 判断是否在黑名单 | dbus | `int PackageIsInBlackList(string package)` | `package`：包名 | 0-不在；1-在；-5000 | 自1.2.0.9-0k4.0启用 |
| 判断是否在白名单 | dbus | `int PackageIsInWhilteList(string package)` | `package`：包名 | 0-不在；1-在；-5000 | 自1.2.0.9-0k4.0启用 |
| 获取黑名单列表 | dbus | `Array<String> GetBlackPackageList()` | 无 | 黑名单列表；禁止访问返回空 | 自1.2.0.9-0k4.0启用 |
| 获取白名单列表 | dbus | `Array<String> GetWhitePackageList()` | 无 | 白名单列表；禁止访问返回空 | 自1.2.0.9-0k4.0启用 |
| 清空列表 | dbus | `int ClearPackageList()` | 无 | ≥0-成功；-1-失败；-5000 | 自1.2.0.9-0k3.0启用 |

##### 6.2.2.2 应用防卸载管控
- **Interface**：`com.kylin.kysdk.applicationsec.antiuninstall`

接口功能、类型、原型、参数、返回值、备注规则同**应用防安装管控**，仅子模块为**应用防卸载管控**。

### 6.2.3 应用执行控制
- **头文件/so库**：同应用联网管控

#### 设置应用包可执行（自1.2.0版本启用）
- **子模块**：应用执行控制
- **接口类型**：C
- **原型**
```c
int kdk_set_app_can_exec(const char* pkgname)
```
- **参数**：`pkgname`：包名
- **返回值**：0-成功；-5000-禁止访问；非零-失败

#### 设置应用包不可执行（自1.2.0版本启用）
- **子模块**：应用执行控制
- **接口类型**：C
- **原型**
```c
int kdk_clear_app_can_exec(const char* pkgname)
```
- **参数**：`pkgname`：包名
- **返回值**：0-成功；-5000-禁止访问；非零-失败

#### 示例代码
```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include "libkyapplicationsec.h"

int main() {
    int rc;
    char* pkgname = "qaxbrowser-safe-stable";
    rc = kdk_set_app_can_exec(pkgname);
    printf("setAppCanExec pkgname:%s rc:%d\n", pkgname, rc);
    rc = kdk_clear_app_can_exec(pkgname);
    printf("clearAppCanExec pkgname:%s rc:%d\n", pkgname, rc);
    return 0;
}
```

### 6.2.4 应用分级
- **DBus信息**：服务名`com.kylin.kysdk.applicationsec`，路径`/com/kylin/kysdk/applicationsec`，Interface`com.kylin.kysdk.applicationsec.classify`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 获取权限分级模式 | dbus | `int getStatus()` | 无 | 0-关闭；1-强制；2-兼容；3-仅关隐私；-5000 | 自1.2.0.9-0k7.0启用 |
| 设置分级状态 | dbus | `int setStatus(int status)` | `status`：0-3同上 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 添加kysec配置 | dbus | `int addKysecConf()` | 无 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.24启用 |
| 设置kysec配置 | dbus | `int setKysecConf(String key, int value)` | `key`：kysec_kid=2；`value`：2-开启；3-关闭 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.24启用 |
| 添加策略 | dbus | `int addPolicy(int subType, String subject, String object, int perm)` | `subType`：0-应用；1-文件；`perm`：0x1111-读写删重命名 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 更新策略 | dbus | `int updatePolicy(int subType, String subject, String object, int perm)` | 同上 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 添加隐私资源 | dbus | `int addPrivacyRes(String resource)` | `resource`：路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.30启用 |
| 删除隐私资源 | dbus | `int delPrivacyRes(String resource)` | `resource`：路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.30启用 |
| 按主体获取策略 | dbus | `String getPolicyListBySub(int subType, String subject)` | 同上 | 策略串；禁止访问返回[] | 自1.2.0.9-0k7.0启用 |
| 获取已安装应用 | dbus | `String getInstalledAppList()` | 无 | 应用列表；禁止访问返回[] | 自1.2.0.9-0k7.7启用 |

### 6.2.5 应用风险提示
#### 6.2.5.1 应用风险提示system服务
- **DBus信息**：System Bus，服务名`com.kylin.secriskbox`，路径`/service`，Interface`com.kylin.secriskbox`，信号`signalResult`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 获取系统语言 | dbus | `QString getLanguage()` | 无 | zh_CN/en_CN/bo_CN；空-无权限 | 自1.2.0.9-0k6.1启用 |
| 创建提示 | dbus | `int create(int type, const QString &icon, const QString &title, int &uid)` | `type`：0-弹窗；1-通知；`uid`：用户ID | >0-成功；负-失败；-5000 | 自1.2.0.9-0k6.1启用 |
| 设置弹窗阻屏 | dbus | `int setDialogFull(int id)` | `id`：提示ID | 0-成功；负-失败；-5000 | 仅弹窗 |
| 隐藏关闭按钮 | dbus | `int setDialogHideClose(int id)` | `id`：提示ID | 0-成功；负-失败；-5000 | 仅弹窗 |
| 添加内容图标 | dbus | `int addContentIcon(int id,const QString &icon)` | `id`：提示ID；`icon`：图标名 | 0-成功；负-失败；-5000 | 仅弹窗 |
| 添加内容 | dbus | `int addContent(int id, const QString &content)` | `id`：提示ID；`content`：内容 | 0-成功；负-失败；-5000 | 首行摘要，其余正文 |
| 添加按钮 | dbus | `int addButton(int id, const QString &name, const QString &strActionCmd)` | `id`：提示ID；`name`：按钮名；`cmd`：执行命令 | 0-成功；负-失败；-5000 | 弹窗最多3个，通知最多2个 |
| 设置超时 | dbus | `int setTimeout(int id, int second)` | `id`：提示ID；`second`：秒 | 0-成功；负-失败；-5000 | 弹窗默认30s，通知默认6s |
| 设置弹窗鉴权用户 | dbus | `int setDialogAuth(int id, const QStringList &authList)` | `id`：提示ID；`authList`：管理员列表 | 0-成功；负-失败；-5000 | 仅弹窗 |
| 设置鉴权信息 | dbus | `int setDialogAuthInfo(int id, const QString &info)` | `id`：提示ID；`info`：提示语 | 0-成功；负-失败；-5000 | 仅弹窗 |
| 更新鉴权提示 | dbus | `int updateDialogAuth(int id, const QString &auth)` | `id`：提示ID；`auth`：提示语 | 0-成功；负-失败；-5000 | 仅弹窗 |
| 设置通知折叠 | dbus | `int setNotifyFold(int id, int state)` | `id`：提示ID；`state`：0-折叠；1-不折叠 | 0-成功；负-失败；-5000 | 仅通知 |
| 设置交互模式 | dbus | `int setInteractive(int id,int mode)` | `id`：提示ID；`mode`：0-单次；1-多次 | 0-成功；负-失败；-5000 | 仅弹窗 |
| 展示提示 | dbus | `int show(int id)` | `id`：提示ID | 0-成功；负-失败；-5000 | 需先设置内容/按钮 |
| 关闭提示 | dbus | `int close(int id)` | `id`：提示ID | 0-成功；负-失败；-5000 | 无 |
| 结果信号 | dbus | `void signalResult(int id, int state, const QString &reserved)` | `id`：提示ID；`state`：关闭状态；`reserved`：鉴权信息 | 无 | `state`：-1超时；-2关闭；1-3按钮 |

#### 6.2.5.2 应用风险提示session服务
- **DBus信息**：Session Bus，服务名/路径/Interface/信号同system服务，接口功能、参数、返回值、备注同system服务（无`-6/-7`错误）。

### 6.2.6 应用行为审计
- **头文件/so库**：同应用联网管控

#### 设置审计日志状态（自1.2.0.9-0k0.2启用）
- **子模块**：应用行为审计
- **接口类型**：C
- **原型**
```c
int kdk_set_app_audit_status(int apptype, int status)
```
- **参数**
  - `apptype`：1-麒麟打印；2-麒麟刻录
  - `status`：0-关闭；1-开启
- **返回值**：0-成功；-5000-禁止访问；非零-失败

#### 获取审计日志状态（自1.2.0.9-0k0.2启用）
- **子模块**：应用行为审计
- **接口类型**：C
- **原型**
```c
int kdk_get_app_audit_status(int apptype)
```
- **参数**：`apptype`：1-打印；2-刻录
- **返回值**：0-关闭；1-开启；-5000-禁止访问；其他-失败

#### 示例代码
```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include "libkyapplicationsec.h"

int main()
{
    int rc;
    int status = 1;
    int apptype = 2;
    rc = kdk_set_app_audit_status(apptype, status);
    printf("setAppAuditStatus apptype:%d status:%d rc:%d\n", apptype, status , rc);
    rc = kdk_get_app_audit_status(apptype);
    printf("getAppAuditStatus apptype:%d rc:%d\n", apptype, rc);
    return 0;
}
```

---

## 6.3 进程安全
提供进程管控相关接口
### 安装命令
```bash
sudo apt-get install libkysdk-processsec libkysdk-processsec-dev
```

### 构建示例
1. **.pro文件**
```plaintext
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-processsec
```
2. **CMakeLists.txt**
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKPROCESSSEC kysdk-processsec)
target_include_directories(demo PRIVATE ${KYSDKPROCESSSEC_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKPROCESSSEC_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKPROCESSSEC_LIBRARIES})
```

### 6.3.1 进程防杀死
- **头文件**：`#include "kysdk/kysdk-security/libkyprocesssec.h"`
- **so库**：`/usr/lib/kysdk/kysdk-security/libkyprocesssec.so`
- **DBus**：服务名`com.kylin.kysdk.processsec`，路径`/com/kylin/kysdk/processsec/process`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 设置防杀死 | C | `int kdk_process_set_anti_killed(const char *filepath)` | `filepath`：进程路径 | 0-成功；1-已存在；-5000；其他-失败 | 自1.2.0.9-0k1.0启用 |
| 取消防杀死 | C | `int kdk_process_cancel_anti_killed(const char *filepath)` | `filepath`：进程路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k1.0启用 |
| 获取防杀死列表 | C | `char **kdk_process_get_anti_killed(int *count)` | `count`：节点数 | 列表指针；需手动释放 | 自1.2.0.9-0k7.0启用 |

#### 示例代码
```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libkyprocesssec.h"

int main(int argc, char *argv[]) {
    int rc = 0;
    char **list = NULL;
    int count = 0;
    const char* path = "/usr/bin/kylin-music";
    rc = kdk_process_set_anti_killed(path);
    printf("set process anti kill rc = %d\n", rc);
    rc = kdk_process_cancel_anti_killed(path);
    printf("cancel process anti kill rc = %d\n", rc);
    list = kdk_process_get_anti_killed(&count);
    for(int i = 0; i < count; i++) {
        printf("list[%d] %s\n", i, list[i]);
        free(list[i]);
    }
    if(list) free(list);
    return 0;
}
```

### 6.3.2 进程执行控制
| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 |
|--------|----------|------|------|--------|
| 设置可执行 | C | `int kdk_process_set_executable(const char *filepath)` | `filepath`：路径 | 0-成功；-5000；其他-失败 |
| 取消可执行 | C | `int kdk_process_cancel_executable(const char *filepath)` | `filepath`：路径 | 0-成功；-5000；其他-失败 |

### 6.3.3 关键进程控制
| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 设置关键进程 | C | `int kdk_process_set_key_process(const char *filepath)` | `filepath`：路径 | 0-成功；1-已存在；-5000 | 自1.2.0.9-0k7.0启用 |
| 取消关键进程 | C | `int kdk_process_cancel_key_process(const char *filepath)` | `filepath`：路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 获取关键进程列表 | C | `char **kdk_process_get_key_process(int *count)` | `count`：节点数 | 列表指针；需释放 | 自1.2.0.9-0k7.0启用 |

### 6.3.4 进程联网控制
| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 |
|--------|----------|------|------|--------|
| 允许联网 | C | `int kdk_process_enable_networking(const char *filepath)` | `filepath`：路径 | 0-成功；-5000；其他-失败 |
| 禁止联网 | C | `int kdk_process_disable_networking(const char *filepath)` | `filepath`：路径 | 0-成功；-5000；其他-失败 |

### 6.3.5 内核模块防卸载
| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 按名设置防卸载 | C | `int kdk_kmod_set_anti_unloaded(const char *koname)` | `koname`：模块名 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k1.0启用 |
| 按名取消防卸载 | C | `int kdk_kmod_cancel_anti_unloaded(const char *koname)` | `koname`：模块名 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k1.0启用 |
| 按路径设置防卸载 | C | `int kdk_kmod_set_anti_unloaded_by_path(const char *filepath)` | `filepath`：模块路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 按路径取消防卸载 | C | `int kdk_kmod_cancel_anti_unloaded_by_path(const char *filepath)` | `filepath`：模块路径 | 0-成功；-5000；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 获取防卸载列表 | C | `char **kdk_kmod_get_anti_unloaded(int *count)` | `count`：节点数 | 列表指针；需释放 | 自1.2.0.9-0k7.0启用 |

### 6.3.6 关键进程监控
- **DBus**：服务名`com.kylin.processMonitor`，路径`/com/kylin/processMonitor`，信号`signal_processExit`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 发送退出广播 | DBus | `processExit(String path, String str)` | `path`：进程路径；`str`：预留 | 0-成功；其他-失败 | 自1.2.0.9-0k7.0启用 |
| 设置应急响应 | DBus | `emergencyResponse(Int32 type)` | `type`：1-锁屏；2-重启 | 0-成功；其他-失败 | 自1.2.0.9-0k7.0启用 |

---

## 6.4 设备安全
提供系统设备管控接口
### 安装命令
```bash
sudo apt-get install kysdk-devicesec-daemon libkysdk-devicesec libkysdk-devicesec-dev
```

### 构建示例
1. **.pro文件**
```plaintext
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-devicesec
```
2. **CMakeLists.txt**
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKDEVICESEC kysdk-devicesec)
target_include_directories(demo PRIVATE ${KYSDKDEVICESEC_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKDEVICESEC_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDKDEVICESEC_LIBRARIES})
```

### 6.4.1 网卡管控
- **头文件**：`#include "kysdk/kysdk-security/libkydevicesec_netcard.h"`
- **枚举**
  - `kdk_netcard_type`：0-无线；1-有线
  - `kdk_netcard_status`：0-禁用；1-启用

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 设置网卡状态 | C | `int kdk_device_set_netcard_status(int type, int status)` | `type`：网卡类型；`status`：状态 | 0-成功；-5000；其他-失败 | 自2.3.0.0启用 |
| 获取网卡状态 | C | `int kdk_device_get_netcard_status(int type)` | `type`：网卡类型 | 0-禁用；1-启用；-5000 | 自2.3.0.0启用 |

### 6.4.2 蓝牙管控
- **枚举**
  - 状态：0-禁用；1-启用
  - 类型：0-音频；1-键鼠；2-手机；3-电脑
  - 模式：0-普通；1-黑名单；2-白名单

接口覆盖**状态设置/获取、类型管控、黑白名单增删改查**，均为C接口，返回值规则统一：0-成功；-5000-禁止访问；其他-失败。

### 6.4.3 光驱管控
- **枚举**：1-启用；2-禁用；5-只读
| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 |
|--------|----------|------|------|--------|
| 设置光驱状态 | C | `int kdk_device_set_cdrom_status(int status)` | `status`：枚举值 | 0-成功；-5000；其他-失败 |
| 获取光驱状态 | C | `int kdk_device_get_cdrom_status()` | 无 | 1/2/5；-5000；其他-失败 |

### 6.4.4 打印机管控
支持**全局打印机、USB打印机**的启用/禁用管控，C接口，返回值规则同上。

### 6.4.5 WIFI管控
支持**WIFI开关、黑白名单模式、BSSID黑白名单增删改查**，C接口，返回值规则同上。

### 6.4.6 热点管控
支持**热点开关、黑白名单模式、MAC黑白名单增删改查**，C接口，返回值规则同上。

### 6.4.7 桌管外设管控
#### 安装依赖
```bash
sudo apt install libkysdk-desktopctrl
# 高版本需额外安装
sudo apt install kysdk-devicesec-daemon kysdk-security-daemon libkysdk-devicesec
```

#### 服务启动
```bash
sudo systemctl enable --now kylin-mdm-monitor.service
systemctl enable --now --global storage-mount-monitor.service
sudo systemctl enable --now dbus-com.kylin.mdm.storagecontrol.service
```

#### 子模块接口
1. **USB存储设备管控**：DBus接口，支持禁用/只读/启用
2. **USB设备黑白名单**：按VID/PID增删改查
3. **无线网卡管控**：启用/禁用
4. **光驱管控**：禁用/只读/启用
5. **键鼠管控**：启用/禁用
6. **手机管控**：禁用/只读/启用
7. **热点管控**：管控/不管控
8. **内外网隔离管控**：配置内网IP/DNS、外网地址、检查周期

---

## 6.5 数据安全
- **头文件**：`#include "/usr/include/kysdk/kysdk-security/libkydatasec.h"`
- **so库**：`/usr/lib/kysdk/kysdk-security/libkydatasec.so`

### 对称加密
| 算法 | 接口原型 | 功能 | 参数 | 返回值 |
|------|----------|------|------|--------|
| AES128-ECB加密 | `kdk_cipher_encrypt_aes128_ecb` | 加密 | key/iv/明文/密文 | 0-成功；非0-失败 |
| AES128-ECB解密 | `kdk_cipher_decrypt_aes128_ecb` | 解密 | 同上 | 同上 |
| AES256-CBC加密 | `kdk_cipher_encrypt_aes256_cbc` | 加密 | 同上 | 同上 |
| AES256-CBC解密 | `kdk_cipher_decrypt_aes256_cbc` | 解密 | 同上 | 同上 |
| SM4-CBC加密 | `kdk_cipher_encrypt_sm4_cbc` | 国密加密 | 同上 | 同上 |
| SM4-CBC解密 | `kdk_cipher_decrypt_sm4_cbc` | 国密解密 | 同上 | 同上 |

### 非对称加密
1. **RSA**：密钥生成、加密、解密、签名、验签
2. **SM2**：密钥生成、加密、解密、签名、验签（国密）

### 杂凑算法
- MD5/SHA1/SHA256/SHA384/SHA512/SM3，接口统一：`kdk_xxx(数据，长度，哈希值，哈希长度)`

### 编解码与随机数
- BASE64编解码、安全随机数生成，返回值均为0-成功；非0-失败。

---

## 6.6 文件安全
### 安装命令
```bash
sudo apt-get install libkysdk-filesec-dev libkysdk-filesec
```

### 6.6.1 文件保护
- **头文件**：`#include "/usr/include/kysdk/kysdk-security/libkyfilesec.h"`

| 接口功能 | 接口类型 | 原型 | 参数 | 返回值 | 备注 |
|--------|----------|------|------|--------|------|
| 设置只读 | C | `int kdk_set_file_readonly(const char* filepath)` | 文件路径 | 0-成功；-5000；其他-失败 | 自1.2.0启用 |
| 取消只读 | C | `int kdk_cancel_file_readonly(const char* filepath)` | 文件路径 | 0-成功；-5000；其他-失败 | 自1.2.0启用 |
| 添加文件保护 | C | `int kdk_set_file_protected(const char *path)` | 文件路径 | 0-成功；负-错误；-5000 | 自1.2.0.9-0k3.0启用 |
| 解除文件保护 | C | `int kdk_clear_file_protected(const char *path)` | 文件路径 | 同上 | 同上 |
| 目录批量保护 | C | `int kdk_set_dir_protected(const char *dpath)` | 目录路径 | 成功数量；负-错误；-5000 | 同上 |
| 目录批量解除 | C | `int kdk_clear_dir_protected(const char *dpath)` | 目录路径 | 同上 | 同上 |
| 获取保护列表 | C | `char **kdk_get_file_protected(int *count)` | 节点数 | 列表指针；需释放 | 同上 |

---

## 6.7 网络安全
基于Iptables/Netfilter，提供防火墙、流速管控

### 安装命令
```bash
sudo apt-get install libkysdk-networksec libkysdk-networksec-dev
```

### 6.7.1 通用防火墙配置
- **头文件**：`#include "kysdk/kysdk-security/libkynetworksec.h"`
- 支持**上下文管理、表/链/命令/协议/地址/端口/目标**配置，下发策略，自定义链增删改查。

### 6.7.2 麒麟防火墙
- **头文件**：`#include "kysdk/kysdk-security/libkyfirewall.h"`
- 支持**网络模式切换、规则增删改查、导入导出、网卡绑定**。

### 6.7.3 网络流速管控
- **安装**：`sudo apt-get install kysdk-netflow-control`
- **DBus接口**：网卡流速开关、上下行限速；应用流速JSON配置、查询、清空。

---

## 6.8 用户认证
### 安装命令
```bash
sudo apt-get install libkysdk-userauth libkysdk-userauth-dev
```

### 6.8.1 验证用户信息
- **接口类型**：C
- **原型**
```c
int kdk_authority_check_by_polkit()
```
- **描述**：弹出Polkit窗口验证权限
- **返回值**：1-成功；0-失败

---

## 6.9 安全审计
### 安装命令
```bash
sudo apt-get install audit-status-libs libaudit1 libaudit-dev
```

### 6.9.1 安全审计开关
| 接口 | 类型 | 原型 | 参数 | 返回值 |
|------|------|------|------|--------|
| 获取状态 | C | `int get_audit_status()` | 无 | 0-全关；1-内核开；2-上层开；3-全开；-1-失败 |
| 设置状态 | C | `int set_audit_status(int _switch)` | 0-关闭；1-打开 | 0-成功；-1-失败 |

### 6.9.2 安全审计记录
- 打开/关闭审计连接、记录用户审计日志，支持自定义日志类型与内容。

---

## 6.10 密码设施
### 6.10.1 OpenSSL国密接口
- **头文件**：`openssl/sm2.h`
- 支持**SM2**（加解密、签名验签、Z值计算）、**SM3**（哈希）、**SM4**（加解密）。

### 6.10.2 飞腾国密接口
- 支持FT2000/4、D2000硬件加速，兼容OpenSSL引擎，提供SM2/SM3/SM4硬件加速接口，示例位于`/usr/share/scto-dkms/example`。