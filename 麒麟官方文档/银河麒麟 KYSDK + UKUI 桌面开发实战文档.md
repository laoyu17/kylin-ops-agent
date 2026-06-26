# 银河麒麟 KYSDK + UKUI 桌面开发实战文档
## 文档简介
本文档面向**银河麒麟桌面操作系统**开发者，完整讲解官方 KYSDK 开发套件与 UKUI 桌面环境的实战开发方案，内容模块化拆分、章节相互独立，可根据业务需求**按需查阅、单独落地**。

整体分为两大板块：
1. **KYSDK 核心模块**：包含单例应用、分级日志、UKUI 风格控件、系统软硬件信息、窗口管理、系统通知、时间服务、统一配置 8 大常用能力，提供安装命令、工程配置、API 说明、完整可运行代码；
2. **UKUI 桌面交互**：讲解文件管理器插件、D-Bus 标准通知、主题样式框架、任务栏托盘、桌面快捷方式五大桌面生态开发场景，适配 FreeDesktop 通用规范。

所有示例基于 Qt5 开发，同时支持 `qmake` / `CMake` 两种工程构建方式，兼容银河麒麟 V10、V11 主流桌面版本。

---

# 一、KYSDK 使用示例
麒麟自研开发者套件（KYSDK）是银河麒麟专属生态开发工具集，采用模块化架构，深度适配系统，降低应用移植、系统集成、UI 适配成本。整体分为**应用支撑、桌面环境、系统能力、基础开发、系统安全、AI** 六大模块。

## 1.1 创建单例应用（kysdk-alm）
### 1.1.1 功能介绍
`kysdk-alm` 是基于 Qt 的单实例应用组件，核心能力：
- 保证应用仅运行单个进程实例
- 进程间消息通信
- 跨平台兼容（Windows/Linux/macOS）
- 唤醒并激活已存在的应用窗口

### 1.1.2 安装与工程配置
#### 模块安装
```bash
# 需先切换至维护模式执行包管理命令
sudo apt install libkysdk-alm-dev
```

#### qmake 配置（.pro 文件）
```qmake
# 方式1：直接指定库与头文件路径
LIBS += -lkysdk-alm
INCLUDEPATH += /usr/include/kysdk/applications/

# 方式2：使用 pkg-config（推荐）
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-alm
```

#### CMake 配置（CMakeLists.txt）
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(Qt5 COMPONENTS Widgets REQUIRED)
find_package(PkgConfig REQUIRED)

pkg_check_modules(KYSDK_ALM_PKG kysdk-alm)
target_include_directories(demo PRIVATE ${KYSDK_ALM_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_ALM_PKG_LIBRARY_DIRS})
target_link_libraries(demo Qt5::Widgets ${KYSDK_ALM_PKG_LIBRARIES})
```

#### 代码引入
```cpp
#include "singleapplication.h"
using namespace kdk;
```

### 1.1.3 核心 API
```cpp
class QtSingleApplication : public QApplication {
public:
    // 构造函数
    QtSingleApplication(int &argc, char **argv, bool GUIenabled = true);
    QtSingleApplication(const QString &id, int &argc, char **argv);

    // 检查是否已有应用实例在运行
    bool isRunning();
    // 向已有实例发送进程间消息
    bool sendMessage(const QString &message, int timeout = 5000);
    // 设置被唤醒时激活的窗口
    void setActivationWindow(QWidget *aw, bool activateOnMessage = true);
};
```

### 1.1.4 使用示例
```cpp
// main.cpp
#include <QApplication>
#include <QDebug>
#include <QWidget>
#include "singleapplication.h"

using namespace kdk;

int main(int argc, char *argv[])
{
    QtSingleApplication app(argc, argv);

    // 判断实例是否已存在
    if (app.isRunning()) {
        qDebug() << "app is running";
        app.sendMessage("running", 4000);
        return 0;
    }

    QWidget widget;
    // 配置最小化后重新拉起的目标窗口
    app.setActivationWindow(&widget);
    widget.show();

    return app.exec();
}
```

---

## 1.2 格式化日志输出（kysdk-log）
### 1.2.1 功能介绍
`kysdk-log` 分级日志组件，用于调试与问题追踪：
- 9 级日志：`TRACE/DEBUG/INFO/NOTICE/WARNING/ERROR/CRIT/ALERT/EMERG`
- 自动嵌入**文件名、函数名、行号**
- 支持同步/异步写入、自定义日志目录、自动换行

### 1.2.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-log-dev
```

#### qmake 配置
```qmake
LIBS += -lkysdk-log
INCLUDEPATH += /usr/include/kysdk/kysdk-base/

# pkg-config 方式
CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-log
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_LOG_PKG kysdk-log)
target_include_directories(demo PRIVATE ${KYSDK_LOG_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_LOG_PKG_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_LOG_PKG_LIBRARIES})
```

### 1.2.3 核心 API
| 接口 | 描述 | 日志级别 |
| ---- | ---- | ---- |
| `klog_trace(fmt, ...)` | 输出 TRACE 日志 | 8 |
| `klog_debug(fmt, ...)` | 输出 DEBUG 日志 | 7 |
| `klog_info(fmt, ...)` | 输出 INFO 日志 | 6 |
| `klog_notice(fmt, ...)` | 输出 NOTICE 日志 | 5 |
| `klog_warning(fmt, ...)` | 输出 WARNING 日志 | 4 |
| `klog_err(fmt, ...)` | 输出 ERROR 日志 | 3 |
| `klog_crit(fmt, ...)` | 输出 CRIT 日志 | 2 |
| `klog_alert(fmt, ...)` | 输出 ALERT 日志 | 1 |
| `klog_emerg(fmt, ...)` | 输出 EMERG 日志 | 0 |
| `klog_calltrace()` | 自动打印函数调用栈 | - |
| `kdk_logger_init(const char *ini)` | 初始化日志系统 | - |
| `kdk_logger_flush()` | 手动刷新日志缓冲区 | - |
| `kdk_logger_setdir(const char* dpath)` | 设置日志存储目录 | - |
| `kdk_logger_set_autowrap(int autowarp)` | 开启/关闭日志自动换行 | - |

### 1.2.4 使用示例
```c
// main.c
#include <libkylog.h>
#include <unistd.h>

void test_function() {
    klog_calltrace(); // 自动记录函数调用栈
    klog_debug("This is a debug message\n");
    klog_info("Process ID: %d\n", getpid());
    klog_warning("This is a warning message\n");
    klog_err("This is an error message\n");
}

int main(int argc, char *argv[]) {
    // 初始化日志
    if (kdk_logger_init(NULL) != 0) {
        klog_emerg("Failed to initialize logger\n");
        return -1;
    }

    kdk_logger_setdir("myapp_log");    // 设置日志目录
    kdk_logger_set_autowrap(1);        // 开启自动换行
    klog_info("Application started\n");

    test_function();
    kdk_logger_flush();                // 刷新缓冲区

    klog_info("Application exiting\n");
    return 0;
}
```

---

## 1.3 搭建 UKUI 风格图形界面（kysdk-qtwidgets）
### 1.3.1 功能介绍
`kysdk-qtwidgets` 提供一套**原生 UKUI 风格 Qt 控件**，自动跟随系统主题切换：图标、深浅色、窗口样式、强调色、半透明效果。

### 1.3.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-qtwidgets-dev
```

#### qmake 配置
```qmake
LIBS += -lkysdk-qtwidgets
INCLUDEPATH += /usr/include/kysdk/applications/

# pkg-config 方式
CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-qtwidgets
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_QTWIDGETS_PKG kysdk-qtwidgets)
target_include_directories(demo PRIVATE ${KYSDK_QTWIDGETS_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_QTWIDGETS_PKG_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_QTWIDGETS_PKG_LIBRARIES})
```

### 1.3.3 核心控件列表
| 控件名 | 功能描述 |
| ---- | ---- |
| `kaboutdialog` | 应用关于对话框 |
| `kbackgroundgroup` | 圆角背景容器控件 |
| `kbubblewidget` | 气泡弹窗（支持毛玻璃、透明度） |
| `kborderbutton` / `kborderlessbutton` | 带边框/无边框按钮 |
| `kdialog` | 自定义标题栏对话框 |
| `kpasswordedit` | 密码输入框（明文切换、加载态） |
| `ksearchlineedit` | 搜索框（自带补全、清空按钮） |
| `kslider` | 样式化滑动条 |
| `kswitchbutton` | 开关按钮 |
| `ktabbar` | 多样式页签组件 |
| `kwindowbuttonbar` | 窗口最大化/最小化/关闭三联按钮 |

### 1.3.4 使用示例
#### 主程序 main.cpp
```cpp
#include <QApplication>
#include <QTranslator>
#include "testwidget.h"

using namespace kdk;

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    QTranslator trans;
    // 加载系统翻译文件
    QString locale = QLocale::system().name();
    if (locale == "zh_CN") {
        if (trans.load(":/translations/gui_zh_CN.qm")) {
            a.installTranslator(&trans);
        }
    }

    TestWidget widget;
    widget.setWidgetName("TestWidget");
    widget.setIcon("kylin-music");
    widget.show();
    return a.exec();
}
```

#### 头文件 testwidget.h
```cpp
#ifndef TESTWIDGET_H
#define TESTWIDGET_H

#include "kwidget.h"
#include <QSlider>
using namespace kdk;

class TestWidget : public KWidget
{
    Q_OBJECT
public:
    TestWidget(QWidget *parent = nullptr);
    ~TestWidget();
    QSlider *slider;
};

#endif // TESTWIDGET_H
```

#### 实现文件 testwidget.cpp（控件组合示例）
```cpp
#include <QAction>
#include <QApplication>
#include <QDesktopWidget>
#include <QVBoxLayout>
#include <QHBoxLayout>

#include "kaboutdialog.h"
#include "kballontip.h"
#include "kborderbutton.h"
#include "kborderlessbutton.h"
#include "kpasswordedit.h"
#include "kprogressbar.h"
#include "kprogressdialog.h"
#include "ksearchlineedit.h"
#include "kslider.h"
#include "kswitchbutton.h"
#include "ktabbar.h"
#include "kwindowbuttonbar.h"
#include "testwidget.h"

TestWidget::TestWidget(QWidget *parent)
    : KWidget(parent)
{
    setMinimumSize(640, 800);
    setSizePolicy(QSizePolicy::Fixed, QSizePolicy::Fixed);
    // 窗口居中
    QDesktopWidget *screen = QApplication::desktop();
    move((screen->width() - width()) / 2, (screen->height() - height()) / 2);
    setWindowTitle("UKUI 控件演示");

    QVBoxLayout *vLayout = new QVBoxLayout();
    // 边框按钮
    KBorderButton *pLeftBtn = new KBorderButton(this);
    pLeftBtn->setText("Left");
    KBorderButton *pRightBtn = new KBorderButton(this);
    pRightBtn->setText("Right");

    // 开关按钮
    KSwitchButton *switch1 = new KSwitchButton(this);
    switch1->setFixedSize(100, 26);
    KSwitchButton *switch2 = new KSwitchButton(this);
    switch2->setFixedSize(100, 26);

    // 搜索框
    KSearchLineEdit *searchBar = new KSearchLineEdit(this);

    // 滑动条
    KSlider *slider = new KSlider(Qt::Horizontal, this);
    slider->setSliderType(KSliderType::NodeSlider);
    slider->setRange(0, 100);
    slider->setValue(33);

    // 密码输入框
    KPasswordEdit *pwdEdit = new KPasswordEdit(this);
    pwdEdit->setFixedWidth(200);
    pwdEdit->setText("123456");

    // 进度条
    KProgressBar *progressBar = new KProgressBar(this);
    progressBar->setRange(0, 100);
    progressBar->setValue(80);

    // 页签组件
    KTabBar *tabBar = new KTabBar(KTabBarStyle::SegmentLight, this);
    tabBar->addTab("标签1");
    tabBar->addTab("标签2");
    tabBar->addTab("标签3");

    // 布局组装
    QHBoxLayout *h1 = new QHBoxLayout();
    h1->addWidget(pLeftBtn);
    h1->addWidget(pRightBtn);
    vLayout->addLayout(h1);

    QHBoxLayout *h2 = new QHBoxLayout();
    h2->addWidget(switch1);
    h2->addWidget(switch2);
    vLayout->addLayout(h2);

    vLayout->addWidget(searchBar);
    vLayout->addWidget(slider);
    vLayout->addWidget(pwdEdit);
    vLayout->addWidget(progressBar);
    vLayout->addWidget(tabBar);

    baseBar()->setLayout(vLayout);
    setLayoutType(HorizontalType);
}

TestWidget::~TestWidget()
{
}
```

---

## 1.4 获取系统版本和硬件信息（kysdk-sysinfo / kysdk-hardware）
### 1.4.1 功能介绍
- `kysdk-sysinfo`：获取系统名称、版本、内核、架构、主机名、系统负载等系统信息；
- `kysdk-hardware`：获取 CPU、内存、主板、BIOS、磁盘、网卡、显卡等硬件信息。

### 1.4.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-sysinfo-dev libkysdk-hardware-dev
```

#### qmake 配置
```qmake
CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-sysinfo kysdk-hardware
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_SYSINFO_PKG kysdk-sysinfo)
pkg_check_modules(KYSDK_HARDWARE_PKG kysdk-hardware)

target_include_directories(demo PRIVATE ${KYSDK_SYSINFO_PKG_INCLUDE_DIRS} ${KYSDK_HARDWARE_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_SYSINFO_PKG_LIBRARY_DIRS} ${KYSDK_HARDWARE_PKG_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_SYSINFO_PKG_LIBRARIES} ${KYSDK_HARDWARE_PKG_LIBRARIES})
```

### 1.4.3 核心 API 摘要
#### 系统信息接口（kysdk-sysinfo）
- `char* kdk_system_get_systemName()`：系统名称（需手动 free）
- `char* kdk_system_get_kernelVersion()`：内核版本（需手动 free）
- `char* kdk_system_get_architecture()`：系统架构（aarch64/x86_64，需手动 free）
- `char* kdk_system_get_serialNumber()`：系统序列号（需手动 free）

#### 硬件信息接口（kysdk-hardware）
- `const char* kdk_cpu_get_model()`：CPU 型号
- `unsigned int kdk_cpu_get_corenums()`：CPU 核心数
- `const char *kdk_board_get_vendor()`：主板厂商（需手动 free）
- `char *kdk_bios_get_vendor()`：BIOS 厂商（需手动 free）

### 1.4.4 使用示例
#### 示例1：获取系统版本信息
```c
#include <libkysysinfo.h>
#include <stdio.h>
#include <stdlib.h>

int main()
{
    char *res = NULL;
    res = kdk_system_get_architecture();
    printf("系统架构：%s\n", res);
    free(res);

    res = kdk_system_get_systemName();
    printf("系统名称：%s\n", res);
    free(res);

    res = kdk_system_get_version(0);
    printf("简略版本：%s\n", res);
    free(res);

    res = kdk_system_get_kernelVersion();
    printf("内核版本：%s\n", res);
    free(res);

    return 0;
}
```

#### 示例2：获取 CPU 信息
```c
#include <stdio.h>
#include <libkycpu.h>
#include <stdlib.h>

int main()
{
    printf("CPU 架构：%s\n", kdk_cpu_get_arch());
    printf("CPU 厂商：%s\n", kdk_cpu_get_vendor());
    printf("CPU 型号：%s\n", kdk_cpu_get_model());
    printf("CPU 主频：%s MHz\n", kdk_cpu_get_freq_MHz());
    printf("核心数：%u\n", kdk_cpu_get_corenums());

    char *run_time = kdk_cpu_get_running_time();
    printf("CPU 运行时长：%s\n", run_time);
    free(run_time);

    return 0;
}
```

#### 示例3：获取 BIOS 信息
```c
#include <stdio.h>
#include <libkybios.h>
#include <stdlib.h>

int main()
{
    char *vendor = kdk_bios_get_vendor();
    char *version = kdk_bios_get_version();
    printf("BIOS 厂商：%s\n", vendor);
    printf("BIOS 版本：%s\n",version);

    kdk_bios_free(vendor);
    kdk_bios_free(version);
    return 0;
}
```

---

## 1.5 窗口管理（kysdk-waylandhelper）
### 1.5.1 功能介绍
封装 Wayland/X11 底层协议，统一窗口管理能力：窗口置顶/最大化/最小化、虚拟桌面、窗口层级、圆角、焦点控制、窗口事件监听等。

### 1.5.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-waylandhelper-dev libkf5windowsystem-dev
```

#### qmake 配置
```qmake
LIBS += -lkysdk-waylandhelper
INCLUDEPATH += /usr/include/kysdk/applications/

# pkg-config 方式
CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-waylandhelper
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_WAYLANDHELPER_PKG kysdk-waylandhelper)
target_include_directories(demo PRIVATE ${KYSDK_WAYLANDHELPER_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_WAYLANDHELPER_PKG_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_WAYLANDHELPER_PKG_LIBRARIES})
```

### 1.5.3 核心 API 与信号
核心类：`WindowManager`（单例模式）
- 基础方法：`maximizeWindow/minimizeWindow/keepWindowAbove/closeWindow`
- 信息获取：`getwindowInfo/getWindowTitle/currentActiveWindow`
- 桌面控制：`showDesktop/hideDesktop/currentDesktop`
- 事件信号：`windowAdded/windowRemoved/activeWindowChanged`

### 1.5.4 使用示例
#### main.cpp
```cpp
#include "widget.h"
#include <QApplication>

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    a.setApplicationDisplayName("窗口管理演示");
    Widget w;
    w.show();
    return a.exec();
}
```

#### widget.h
```cpp
#ifndef WIDGET_H
#define WIDGET_H

#include <QWidget>
#include <QPushButton>
#include <QVBoxLayout>
#include <windowmanager/windowmanager.h>

using namespace kdk;

class Widget : public QWidget
{
    Q_OBJECT
public:
    Widget(QWidget *parent = nullptr);
    ~Widget();

private slots:
    void onMaximizeClicked();
    void onMinimizeClicked();
    void onKeepAboveClicked();
    void onShowDesktopClicked();
    void onGetWindowInfoClicked();

private:
    QPushButton *maximizeBtn;
    QPushButton *minimizeBtn;
    QPushButton *keepAboveBtn;
    QPushButton *showDesktopBtn;
    QPushButton *getWindowInfoBtn;
    WindowId m_lastestWindowId;
};

#endif // WIDGET_H
```

#### widget.cpp
```cpp
#include "widget.h"
#include <QDebug>
#include <QMessageBox>

Widget::Widget(QWidget *parent)
    : QWidget(parent)
{
    setWindowTitle("窗口管理工具");
    resize(400, 300);
    QVBoxLayout *layout = new QVBoxLayout(this);

    maximizeBtn = new QPushButton("最大化窗口", this);
    minimizeBtn = new QPushButton("最小化窗口", this);
    keepAboveBtn = new QPushButton("窗口置顶", this);
    showDesktopBtn = new QPushButton("显示桌面", this);
    getWindowInfoBtn = new QPushButton("查看窗口信息", this);

    layout->addWidget(maximizeBtn);
    layout->addWidget(minimizeBtn);
    layout->addWidget(keepAboveBtn);
    layout->addWidget(showDesktopBtn);
    layout->addWidget(getWindowInfoBtn);

    // 绑定槽函数
    connect(maximizeBtn, &QPushButton::clicked, this, &Widget::onMaximizeClicked);
    connect(minimizeBtn, &QPushButton::clicked, this, &Widget::onMinimizeClicked);
    connect(keepAboveBtn, &QPushButton::clicked, this, &Widget::onKeepAboveClicked);
    connect(showDesktopBtn, &QPushButton::clicked, this, &Widget::onShowDesktopClicked);
    connect(getWindowInfoBtn, &QPushButton::clicked, this, &Widget::onGetWindowInfoClicked);

    // 监听窗口新增事件
    connect(WindowManager::self(), &WindowManager::windowAdded, this, [=](const WindowId &windowId) {
        if ((quint32)getpid() == WindowManager::getPid(windowId)) {
            m_lastestWindowId = windowId;
        }
    });
}

Widget::~Widget(){}

void Widget::onMaximizeClicked()
{
    WindowManager::maximizeWindow(winId());
}

void Widget::onMinimizeClicked()
{
    WindowManager::minimizeWindow(winId());
}

void Widget::onKeepAboveClicked()
{
    static bool isKeepAbove = false;
    WindowManager::keepWindowAbove(m_lastestWindowId);
    keepAboveBtn->setText(isKeepAbove ? "窗口置顶" : "取消置顶");
    isKeepAbove = !isKeepAbove;
}

void Widget::onShowDesktopClicked()
{
    static bool isShow = false;
    if (!isShow) {
        WindowManager::showDesktop();
        showDesktopBtn->setText("恢复窗口");
    } else {
        WindowManager::hideDesktop();
        showDesktopBtn->setText("显示桌面");
    }
    isShow = !isShow;
}

void Widget::onGetWindowInfoClicked()
{
    WindowInfo info = WindowManager::getwindowInfo(m_lastestWindowId);
    QString msg = QString("窗口信息:\n标题: %1\n活动状态: %2\n最大化: %3\n最小化: %4\n置顶: %5")
        .arg(WindowManager::getWindowTitle(winId()))
        .arg(info.isActive() ? "是" : "否")
        .arg(info.isMaximized() ? "是" : "否")
        .arg(info.isMinimized() ? "是" : "否")
        .arg(info.isKeepAbove() ? "是" : "否");
    QMessageBox::information(this, "窗口详情", msg);
}
```

---

## 1.6 发送系统通知（kysdk-notification）
### 1.6.1 功能介绍
快速发送系统桌面通知，支持：标题/内容/图标、自定义操作按钮、超时控制、更新/关闭已有通知。

### 1.6.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-notification-dev
```

#### qmake 配置
```qmake
LIBS += -lkysdk-notification
INCLUDEPATH += /usr/include/kysdk/desktop/

# pkg-config 方式
CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-notification
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_NOTIFICATION_PKG kysdk-notification)
target_include_directories(demo PRIVATE ${KYSDK_NOTIFICATION_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_NOTIFICATION_PKG_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_NOTIFICATION_PKG_LIBRARIES})
```

### 1.6.3 核心 API
- `uint notify()`：发送通知，返回唯一通知 ID
- `setSummary/setBodyText`：设置通知标题、正文
- `setAppIcon/setAppName`：设置应用图标、名称
- `addAction()`：添加通知点击按钮
- `closeNotification(uint id)`：关闭指定通知

### 1.6.4 使用示例
```cpp
// main.cpp
#include <QApplication>
#include <QDebug>
#include "knotifier.h"

using namespace kdk;

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    KNotifier notifier;

    // 基础配置
    notifier.setAppName("示例应用");
    notifier.setAppIcon("kylin-music");
    notifier.setSummary("新消息提醒");
    notifier.setBodyText("您有3条未读消息");

    // 设置默认跳转应用 + 自定义按钮
    notifier.setDefaultAction("kylin-message");
    notifier.addAction("kylin-message", "查看");
    notifier.addAction("kylin-settings", "设置");

    // 发送通知
    uint id = notifier.notify();
    qDebug() << "通知ID：" << id;

    return a.exec();
}
```

---

## 1.7 系统时间获取（kysdk-systime）
### 1.7.1 功能介绍
获取系统时间/日期、星期，支持 12/24 小时制切换、多格式转换、监听时间变更。

### 1.7.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-systime-dev
```

#### qmake 配置
```qmake
LIBS += -lkysdk-systime
INCLUDEPATH += /usr/include/kysdk/system/

CONFIG += link_pkgconfig
PKGCONFIG += kysdk-systime
```

### 1.7.3 核心 API 摘要
- `kdk_system_set_12_timeformat()`：切换 12 小时制
- `kdk_system_set_24_timeformat()`：切换 24 小时制
- `kdk_system_nowtime()`：获取当前时间（适配系统格式）
- `kdk_system_nowdate()`：获取当前日期
- `kdk_system_get_longformat_date()` / `kdk_system_get_shortformat_date()`：长短格式日期

### 1.7.4 使用示例
```c
#include <stdio.h>
#include <libkydate.h>
#include <stdlib.h>

int main()
{
    char* value = NULL;

    kdk_system_set_12_timeformat();
    value = kdk_system_nowtime();
    printf("12小时制时间：%s\n", value);
    free(value);

    kdk_system_set_24_timeformat();
    value = kdk_system_nowtime();
    printf("24小时制时间：%s\n", value);
    free(value);

    value = kdk_system_second();
    printf("时分秒：%s\n",value);
    free(value);

    value = kdk_system_get_longformat_date();
    printf("长格式日期：%s\n", value);
    free(value);

    value = kdk_system_get_shortformat_date();
    printf("短格式日期：%s\n", value);
    free(value);

    return 0;
}
```

---

## 1.8 系统统一配置管理（kysdk-conf2）
### 1.8.1 功能介绍
多层级配置管理组件，支持：配置读写、默认值、取值范围校验、配置变更监听、文件自动重载。

### 1.8.2 安装与工程配置
#### 模块安装
```bash
sudo apt install libkysdk-conf2-dev libkysdk-conf2-tools
```

#### qmake 配置
```qmake
LIBS += -lkyconf2
INCLUDEPATH += /usr/include/kysdk/kysdk-base/

CONFIG += link_pkgconfig  
PKGCONFIG += kysdk-conf2
```

#### CMake 配置
```cmake
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK_CONF2_PKG kysdk-conf2)
target_include_directories(demo PRIVATE ${KYSDK_CONF2_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_CONF2_LIBRARY_DIRS})
target_link_libraries(demo ${KYSDK_CONF2_PKG_LIBRARIES})
```

### 1.8.3 核心 API
- `KSettings *kdk_conf2_new(const char *id,const char *version)`：创建配置句柄
- `kdk_conf2_get_value / kdk_conf2_set_value`：读写配置项
- `kdk_conf2_connect_signal()`：注册配置变更回调
- `kdk_conf2_reset()`：恢复默认值

### 1.8.4 使用示例
```c
#include <stdio.h>
#include <stdlib.h>
#include <libkyconf2.h>

// 配置变更回调函数
static void on_key_changed(KSettings *setting, char *key, void *user_data)
{
    char *value = kdk_conf2_get_value(setting, key);
    printf("%s 已变更为：%s\n", key, value);
    free(value);
}

int main(int argc, char *argv[])
{
    KSettings *setting = kdk_conf2_new("test.notice", NULL);
    if (NULL == setting)
    {
        printf("获取配置句柄失败\n");
        return -1;
    }

    // 注册变更监听
    kdk_conf2_connect_signal(setting, "changed::int", on_key_changed, NULL);

    // 读取默认值
    char *value = kdk_conf2_get_default_value(setting, "int");
    if (NULL != value)
    {
        printf("默认值：%s\n", value);
        free(value);
    }

    // 读取当前值
    value = kdk_conf2_get_value(setting, "int");
    if (NULL != value)
    {
        printf("当前值：%s\n", value);
        free(value);
    }

    // 修改配置
    int ret = kdk_conf2_set_value(setting, "int", "8081");
    if (0 != ret)
    {
        printf("设置配置失败\n");
    }

    // 恢复默认值
    kdk_conf2_reset(setting, "int");
    kdk_conf2_reload();

    // 释放句柄
    kdk_conf2_ksettings_destroy(setting);
    return 0;
}
```

---

# 二、UKUI 桌面环境交互示例
## 2.1 文件管理器(Peony)插件开发
### 2.1.1 简介
Peony 是 UKUI 默认文件管理器，支持**右键菜单插件**、**文件角标插件**两类扩展；插件为 Qt 动态库，需放置到指定目录：
- 常规版本：`/usr/lib/x86_64-linux-gnu/peony-extensions`
- V11 磐石版本：`/opt/system/lib/peony-extensions`

#### 依赖安装
```bash
sudo apt install libpeony3 libpeony-dev peony peony-common
```

### 2.1.2 接口说明
1. **右键菜单插件**：实现 `MenuPluginInterface`，重写 `menuActions` 方法添加自定义菜单项；
2. **文件角标插件**：实现 `EmblemPluginInterface` + `EmblemProvider`，为指定文件/文件夹添加图标角标。

### 2.1.3 完整代码示例
#### 1. 角标插件头文件 `peony-test-emblems-icon-plugin.h`
```cpp
#ifndef PEONYTESTEMBLEMSICONPLUGIN_H
#define PEONYTESTEMBLEMSICONPLUGIN_H
#include <emblem-plugin-iface.h>
#include <emblem-provider.h>
#include <QObject>
#include <QtPlugin>

namespace Peony {
class PeonyTestEmblemsIconPlugin : public QObject, public EmblemPluginInterface
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID EmblemPluginInterface_iid FILE "common.json")
    Q_INTERFACES(Peony::EmblemPluginInterface)
public:
    explicit PeonyTestEmblemsIconPlugin(QObject *parent = nullptr);
    PluginInterface::PluginType pluginType() override {return PluginInterface::EmblemPlugin;}
    const QString name() override {return tr("Peony 角标扩展");}
    const QString description() override {return tr("自定义文件角标插件");}
    const QIcon icon() override {return QIcon::fromTheme("");}
    void setEnable(bool enable) override {m_enable = enable;}
    bool isEnable() override {return m_enable;}
    EmblemProvider *create() override;

private:
    bool m_enable;
};
}
#endif
```

#### 2. 角标插件实现 `peony-test-emblems-icon-plugin.cpp`
```cpp
#include "peony-test-emblems-icon-plugin.h"
#include "metadataemblemprovider.h"
#include <QTranslator>
#include <QLocale>
#include <QApplication>

using namespace Peony;

PeonyTestEmblemsIconPlugin::PeonyTestEmblemsIconPlugin(QObject *parent) : QObject (parent)
{
    QTranslator *t = new QTranslator(this);
    t->load(":/translations/peony-test-emblems-icon-plugin_"+QLocale::system().name());
    QApplication::installTranslator(t);
}

EmblemProvider *PeonyTestEmblemsIconPlugin::create()
{
    return MetadataEmblemProvider::getInstance();
}
```

#### 3. 角标逻辑 `metadataemblemprovider.h`
```cpp
#ifndef METADATAEMBLEMPROVIDER_H
#define METADATAEMBLEMPROVIDER_H
#include "emblem-provider.h"
#include <QObject>

#define MUSIC_EMBLEM    "folder-music-symbolic"

class MetadataEmblemProvider : public Peony::EmblemProvider
{
    Q_OBJECT
public:
    static MetadataEmblemProvider *getInstance();
    const QString emblemKey() override;
    QStringList getFileEmblemIcons(const QString &uri) override;

private:
    explicit MetadataEmblemProvider(QObject *parent = nullptr);
    QString m_uri;
};
#endif
```

#### 4. 角标逻辑实现 `metadataemblemprovider.cpp`
```cpp
#include "metadataemblemprovider.h"
static MetadataEmblemProvider *global_instance = nullptr;

MetadataEmblemProvider *MetadataEmblemProvider::getInstance()
{
    if(!global_instance)
        global_instance = new MetadataEmblemProvider;
    return global_instance;
}

const QString MetadataEmblemProvider::emblemKey()
{
    return MUSIC_EMBLEM;
}

// 匹配路径添加角标
QStringList MetadataEmblemProvider::getFileEmblemIcons(const QString &uri)
{
    QStringList list;
    if(uri.contains("snap")){
        list.append("emblem-photos-symbolic");
        list.append("emblem-music-symbolic");
    }
    return list;
}

MetadataEmblemProvider::MetadataEmblemProvider(QObject *parent)
{
    Q_UNUSED(parent);
}
```

#### 5. 右键菜单插件头文件 `peony-test-menu.h`
```cpp
#ifndef PEONYTESTMENUPLUGIN_H
#define PEONYTESTMENUPLUGIN_H
#include <menu-plugin-iface.h>
#include <QObject>

namespace Peony {
class PeonyTestMenuPlugin : public QObject, public MenuPluginInterface
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID MenuPluginInterface_iid FILE "common.json")
    Q_INTERFACES(Peony::MenuPluginInterface)
public:
    explicit PeonyTestMenuPlugin(QObject *parent = nullptr);
    PluginInterface::PluginType pluginType() override {return PluginInterface::MenuPlugin;}
    const QString name() override {return tr("Peony 右键菜单扩展");}
    const QString description() override {return tr("自定义右键菜单项");}
    const QIcon icon() override {return QIcon::fromTheme("");}
    void setEnable(bool enable) override {m_enable = enable;}
    bool isEnable() override {return m_enable;}

    QString testPlugin() override {return "test";}
    QList<QAction *> menuActions(Types types, const QString &uri, const QStringList &selectionUris) override;

private:
    bool m_enable;
};
}
#endif
```

#### 6. 右键菜单实现 `peony-test-menu.cpp`
```cpp
#include <QAction>
#include <QMenu>
#include <QUrl>
#include <QTranslator>
#include <QLocale>
#include <QApplication>
#include "peony-test-menu.h"

using namespace Peony;

PeonyTestMenuPlugin::PeonyTestMenuPlugin(QObject *parent) : QObject (parent)
{
    QTranslator *t = new QTranslator(this);
    t->load(":/translations/peony-test-menu_"+QLocale::system().name());
    QApplication::installTranslator(t);
}

QList<QAction *> PeonyTestMenuPlugin::menuActions(Types types, const QString &uri, const QStringList &selectionUris)
{
    QList<QAction *> actions;
    QUrl url(uri);

    // 回收站/最近文件不展示菜单
    if (uri.startsWith("trash://") || uri.startsWith("recent://"))
        return actions;

    // 桌面/文件管理器目录下展示自定义菜单
    if (types == MenuPluginInterface::DirectoryView || types == MenuPluginInterface::DesktopWindow) {
        if (url.scheme() == "file" && selectionUris.count() == 1) {
            QAction *mainAct = new QAction(tr("自定义菜单测试"), nullptr);
            QMenu *subMenu = new QMenu(nullptr);
            subMenu->addAction(tr("添加角标"));
            subMenu->addAction(tr("移除角标"));
            mainAct->setMenu(subMenu);
            actions << mainAct;
        }
    }
    return actions;
}
```

### 2.1.4 部署方式
1. 编译生成 `.so` 动态库；
2. 将库文件 + 配套 `common.json` 放入对应插件目录；
3. 重启文件管理器 `peony -q && peony` 即可生效。

---

## 2.2 系统通知（D-Bus 标准接口）
### 2.2.1 协议简介
UKUI 通知服务遵循 **FreeDesktop Notifications 1.2 规范**，基于 D-Bus 通信：
- 服务名：`org.freedesktop.Notifications`
- 对象路径：`/org/freedesktop/Notifications`
- 接口名：`org.freedesktop.Notifications`

### 2.2.2 核心 D-Bus 方法与信号
#### 方法
1. `Notify`：发送/更新通知
2. `CloseNotification`：关闭指定通知
3. `GetServerInformation`：获取通知服务信息

#### 信号
1. `NotificationClosed`：通知被关闭
2. `ActionInvoked`：用户点击通知按钮

### 2.2.3 Qt D-Bus 完整示例
```cpp
#include <QApplication>
#include <QPushButton>
#include <QVBoxLayout>
#include <QDebug>
#include <QDBusConnection>
#include <QDBusInterface>
#include <QDBusReply>
#include <QVariantMap>

class NotificationDemo : public QWidget {
    Q_OBJECT
public:
    NotificationDemo(QWidget *parent = nullptr) : QWidget(parent) {
        QVBoxLayout *layout = new QVBoxLayout(this);
        QPushButton *sendBtn = new QPushButton("发送通知", this);
        QPushButton *updateBtn = new QPushButton("更新通知", this);
        QPushButton *closeBtn = new QPushButton("关闭通知", this);

        layout->addWidget(sendBtn);
        layout->addWidget(updateBtn);
        layout->addWidget(closeBtn);

        connect(sendBtn, &QPushButton::clicked, this, &NotificationDemo::sendNotification);
        connect(updateBtn, &QPushButton::clicked, this, &NotificationDemo::updateNotification);
        connect(closeBtn, &QPushButton::clicked, this, &NotificationDemo::closeNotification);

        // 监听通知按钮点击信号
        QDBusConnection::sessionBus().connect(
            "org.freedesktop.Notifications",
            "/org/freedesktop/Notifications",
            "org.freedesktop.Notifications",
            "ActionInvoked",
            this,
            SLOT(onActionInvoked(uint,QString))
        );
    }

private slots:
    void sendNotification() {
        QDBusInterface iface(
            "org.freedesktop.Notifications",
            "/org/freedesktop/Notifications",
            "org.freedesktop.Notifications",
            QDBusConnection::sessionBus()
        );

        QStringList actions;
        actions << "view" << "查看详情" << "settings" << "设置";
        QVariantMap hints;
        hints["urgency"] = 1;

        QDBusReply<uint> reply = iface.call(
            "Notify", "DBus示例应用", 0,
            "dialog-information", "新消息", "您有3条未读消息",
            actions, hints, 5000
        );

        if (reply.isValid()) {
            currentId = reply.value();
            qDebug() << "通知ID：" << currentId;
        }
    }

    void updateNotification() {
        if (currentId == 0) return;
        QDBusInterface iface("org.freedesktop.Notifications", "/org/freedesktop/Notifications",
                             "org.freedesktop.Notifications", QDBusConnection::sessionBus());
        iface.call("Notify", "DBus示例应用", currentId, "dialog-warning",
                   "通知已更新", "您有5条未读消息", QStringList(), QVariantMap(), 3000);
    }

    void closeNotification() {
        if (currentId == 0) return;
        QDBusInterface iface("org.freedesktop.Notifications", "/org/freedesktop/Notifications",
                             "org.freedesktop.Notifications", QDBusConnection::sessionBus());
        iface.call("CloseNotification", currentId);
        currentId = 0;
    }

    void onActionInvoked(uint id, QString actionKey) {
        qDebug() << "通知" << id << " 触发动作：" << actionKey;
    }

private:
    uint currentId = 0;
};

int main(int argc, char *argv[]) {
    QApplication app(argc, argv);
    if (!QDBusConnection::sessionBus().isConnected()) {
        qDebug() << "D-Bus 连接失败";
        return 1;
    }
    NotificationDemo demo;
    demo.resize(300, 200);
    demo.show();
    return app.exec();
}

#include "main.moc"
```

---

## 2.3 UKUI 主题框架
### 2.3.1 简介
UKUI 主题基于 Qt `QPlatformTheme` / `QStyle` 实现，应用无需额外编码即可自动适配系统深浅色、强调色、图标主题。提供**属性扩展**实现控件定制样式。

### 2.3.2 控件扩展样式（通过 `setProperty` 设置）
#### QPushButton / QToolButton
```cpp
// 窗口关闭按钮（红色）
button->setProperty("isWindowButton", 0x02);
// 窗口常规按钮（灰色）
button->setProperty("isWindowButton", 0x01);
// 高亮按钮
button->setProperty("isImportant", true);
// 圆形按钮
button->setProperty("isRoundButton", true);
// 半透明效果
button->setProperty("needTranslucent", true);
```

#### 输入框/复选框/进度条
```cpp
// 半透明
lineedit->setProperty("needTranslucent", true);
checkbox->setProperty("needTranslucent", true);
progress->setProperty("needTranslucent", true);
```

#### Tab 页签
```cpp
// 设置圆角
tabBar->setProperty("setRadius", 8);
// 显示分割线
tabBar->setProperty("useTabbarSeparateLine", true);
```

### 2.3.3 开发规范
1. **禁止重写 QStyle 绘制逻辑**：保留 Qt 原生 `paintEvent`、`sizeHint`，否则主题失效；
2. **尽量不使用 QSS**：QSS 会与 UKUIStyle 冲突，推荐使用 `QProxyStyle` 定制样式；
3. **颜色修改使用 QPalette**：跟随系统主题切换；
4. **不全局替换 QStyle**：避免系统主题切换时样式被覆盖；
5. **图标规范**：应用图标放置到 `hicolor` 主题目录，保证多桌面兼容。

---

## 2.4 任务栏托盘
### 2.4.1 协议简介
UKUI 任务栏托盘基于 **SNI(StatusNotifierItem)** 协议，替代传统 SystemTray，通过 D-Bus 封装，图标、菜单样式自动跟随任务栏。

### 2.4.2 Qt 托盘实现示例
```cpp
#include <QApplication>
#include <QSystemTrayIcon>
#include <QMenu>
#include <QAction>

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);

    // 创建托盘对象
    QSystemTrayIcon* trayIcon = new QSystemTrayIcon();
    trayIcon->setIcon(QIcon::fromTheme("kylin-music"));
    trayIcon->setToolTip("银河麒麟托盘示例");

    // 右键菜单
    QMenu* trayMenu = new QMenu();
    QAction* quitAction = new QAction("退出程序", trayMenu);
    QObject::connect(quitAction, &QAction::triggered, &a, &QApplication::quit);
    trayMenu->addAction(quitAction);
    trayIcon->setContextMenu(trayMenu);

    // 显示托盘
    trayIcon->setVisible(true);
    return a.exec();
}
```

---

## 2.5 桌面快捷方式（.desktop 文件）
### 2.5.1 标准规范
遵循 FreeDesktop Desktop Entry 规范，`.desktop` 是 INI 格式文本文件，用于创建启动器、关联文件类型、设置开机自启。

### 2.5.2 核心字段说明
| 字段 | 必选 | 说明 |
| ---- | ---- | ---- |
| `Type` | 是 | 类型：`Application`/`Link`/`Directory` |
| `Name` | 是 | 应用显示名称 |
| `Exec` | 是(Application) | 启动命令，支持 `%f/%F/%u/%U` 等参数 |
| `Icon` | 否 | 图标名称/路径 |
| `Terminal` | 否 | 是否终端运行：`true/false` |
| `Categories` | 推荐 | 应用分类（分号分隔） |
| `MimeType` | 否 | 关联文件类型/URL 协议 |

### 2.5.3 示例 .desktop 文件
```ini
[Desktop Entry]
Name=闹钟
Name[zh_CN]=闹钟
GenericName=Kylin Alarm
Comment=UKUI 系统闹钟
Comment[zh_CN]=银河麒麟桌面闹钟工具
Exec=/usr/bin/ukui-clock
Icon=kylin-alarm-clock
Terminal=false
Type=Application
Categories=System;Utility;
StartupNotify=false
MimeType=text/plain;x-scheme-handler/alarm;
```

### 2.5.4 部署路径
1. **用户级应用**：`~/.local/share/applications/`
2. **系统级应用**：`/usr/share/applications/`
3. **桌面快捷方式**：`~/桌面/`
4. **开机自启（用户）**：`~/.config/autostart/`
5. **开机自启（系统）**：`/etc/xdg/autostart/`

### 2.5.5 MIME 类型关联命令
```bash
# 查询文件 MIME 类型
xdg-mime query filetype test.txt

# 查询某类型默认应用
xdg-mime query default text/plain

# 设置默认应用
xdg-mime default myapp.desktop text/plain

# 更新桌面数据库（修改 MimeType 后必执行）
sudo update-desktop-database
```