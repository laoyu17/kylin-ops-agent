# part3 SDK开发指南3.0
本文档为SDK开发指南3.0版本正文整理，保留全部接口、参数、返回值、备注、版本说明、构建配置等信息，采用Agent易读的Markdown格式。

## 系统重启
子模块：系统重启

### 立即重启
- 接口类型：C
- 原型：`extern int kdk_restart_schedule_reboot(kdk_timeinfo *time);`
- 描述：设置指定时间重启系统，**入参为负数立刻重启**（自3.0.1.0版本启用）
- 参数：`time` - 指定重启时间
- 返回值：`0` 成功；`-1` 失败
- 备注：入参为负数立刻重启

### 定时重启
- 接口类型：C
- 原型：`extern int kdk_restart_schedule_reboot(kdk_timeinfo *time);`
- 描述：设置在指定时间重启当前系统
- 参数：`time` - 指定的重启时间
- 返回值：`0` 成功；`-1` 失败
- 备注：无

### 取消所有重启任务
| 子模块 | 系统重启 |
| ---- | ---- |
| 接口类型 | C |
| 原型 | `extern bool kdk_restart_cancel_reboot();` |
| 描述 | 取消当前系统上所有的重启任务（自3.0.1.0版本启用） |
| 参数 | 无 |
| 返回值 | `true` 成功；`false` 失败 |
| 备注 | 无 |

### 查询是否存在重启任务
- 子模块：系统重启
- 接口类型：C
- 原型：`extern bool kdk_restart_is_schedule_reboot();`
- 描述：判断系统上是否有重启任务（自3.0.1.0版本启用）
- 参数：无
- 返回值：`true` 有重启任务；`false` 无重启任务
- 备注：无

---

## 3.21 传感器
提供传感器信息获取等相关接口

### 安装命令
```bash
sudo apt-get install libkysdk-sensors libkysdk-sensors-dev
```

### 构建示例
1. pro文件构建
```
PKGCONFIG += kysdk-sensors
CONFIG += link_pkgconfig
```
2. CMakeLists文件构建
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDK kysdk-sensors)
target_include_directories(demo PRIVATE ${KYSDK_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDK_LIBRARY_DIRS})
target_link_libraries(demo PRIVATE ${KYSDK_LIBRARIES})
```

### 基础路径信息
- 头文件路径：`#include "kysdk/kysdk-system/libkysensor.h"`
- so库路径：`/usr/lib/*/libkysensors.so`（`*`为架构目录，如x86_64-linux-gnu）

### 数据结构
```c
// 定义SensorSubFeature结构体
typedef struct {
    char name[256];    // 子功能名称
    char value[256];   // 子功能值
    char unit[64];     // 单位
} SensorSubFeature;

// 定义kdk_sensor_info结构体
typedef struct {
    char feature[10][256];          // 功能名称
    SensorSubFeature subfeatures[256]; // 子功能结构体信息
    int subfeature_count;           // 子模块数量
} kdk_sensor_info;
```

### 传感器核心接口
#### 获取所有传感器芯片名称
- 子模块：传感器
- 接口类型：C
- 原型：`extern char** kdk_sensor_get_name();`
- 描述：获取系统连接的所有传感器芯片名称（自3.0.1.0版本启用）
- 参数：无
- 返回值：`char**` 传感器芯片名称数组指针；`NULL` 失败
- 备注：需调用`kdk_free_name`释放内存

#### 释放传感器名称列表
- 子模块：传感器
- 接口类型：C
- 原型：`extern void kdk_free_name(char** name);`
- 描述：释放`kdk_sensor_get_name`返回的名称列表（自3.0.1.0版本启用）
- 参数：`name` - 待释放的名称数组
- 返回值：`void`
- 备注：无

#### 获取传感器适配器名称
- 子模块：传感器
- 接口类型：C
- 原型：`extern char* kdk_sensor_get_adapter_name(char *sensor);`
- 描述：获取传感器适配器名称（自3.0.1.0版本启用）
- 参数：`sensor` - 传感器芯片名称
- 返回值：`char*` 适配器名称（需`free`释放）；`NULL` 失败
- 备注：无

#### 获取传感器功能与数值
- 子模块：传感器
- 接口类型：C
- 原型：`extern kdk_sensor_info* kdk_sensor_get_feature_value(char *sensor);`
- 描述：获取传感器芯片的功能与对应数值（自3.0.1.0版本启用）
- 参数：`sensor` - 传感器芯片名称
- 返回值：`kdk_sensor_info*` 功能数值结构体指针；`NULL` 失败
- 备注：无

---

## 4 应用支撑SDK
应用支撑层为图形化应用提供控件、主题等开发能力，绑定QT/GTK框架；需安装虚包`libkysdk-application`/`libkysdk-applications-dev`，配套实包如下：
- QT控件类：`libkysdk-qtwidgets`
- wayland协议兼容：`libkysdk-waylandhelper`
- 应用通用模块：`libkysdk-kabase`

### 安装命令
```bash
sudo apt install libkysdk-applications libkysdk-applications-dev
```

## 4.1 QT扩展控件
### 安装命令
```bash
sudo apt install libkysdk-qtwidgets libkysdk-qtwidgets-dev
```

### 构建配置
1. pro文件构建
```
CONFIG += link_pkgconfig
PKGCONFIG += kysdk-qtwidgets
```
2. CMakeLists.txt构建
```cmake
cmake_minimum_required(VERSION 3.5)
find_package(Qt5 COMPONENTS Widgets REQUIRED)
find_package(PkgConfig REQUIRED)
pkg_check_modules(KYSDKQTWIDGETS_PKG kysdk-qtwidgets)
target_include_directories(demo PRIVATE ${KYSDKQTWIDGETS_PKG_INCLUDE_DIRS})
target_link_directories(demo PRIVATE ${KYSDKQTWIDGETS_PKG_LIBRARY_DIRS})
target_link_libraries(demo Qt5::Widgets ${KYSDKQTWIDGETS_PKG_LIBRARIES})
```

### 头文件与命名空间
```cpp
#include "kwidget.h"
using namespace kdk;
```

### 多语言翻译加载（中文/藏文/英文）
```cpp
int main(int argc, char *argv[]) {
    QApplication a(argc, argv);
    QTranslator trans;
    QString locale = QLocale::system().name();
    // 中文
    if(locale == "zh_CN") {
        if(trans.load(":/translations/gui_zh_CN.qm"))
            a.installTranslator(&trans);
    }
    // 藏文
    if(locale == "bo_CN") {
        if(trans.load(":/translations/gui_bo_CN.qm"))
            a.installTranslator(&trans);
    }
    Widget w;
    w.show();
    return a.exec();
}
```

---

## 4.1.1 窗体模块
### 4.1.1.1 基础窗体（KWidget）
- 继承：`QWidget`
- 特性：支持主题/图标切换、标题响应窗口状态、符合UKUI3.1设计
- 结构：`iconBar`(40px)、`windowButtonBar`(40px)、`sideBar`(200px)、`baseBar`

#### 布局枚举
```cpp
enum LayoutType {
    VerticalType,   // 垂直布局
    HorizontalType, // 水平布局
    MixedType       // 混合布局
};
```

#### 核心接口
| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QWidget* sideBar();` |
| 描述 | 获取左边栏widget，可通过setLayout添加自定义内容（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QWidget*` 侧边栏部件 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QWidget* baseBar();` |
| 描述 | 获取主内容区widget，可通过setLayout添加自定义内容（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QWidget*` 主内容区部件 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setIcon(const QIcon& icon);` |
| 描述 | 通过icon设置窗体图标（自1.2.0版本启用） |
| 参数 | `QIcon` 图片资源 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setIcon(const QString& iconName);` |
| 描述 | 通过系统图标名设置窗体图标（如"kylin-music"）（自1.2.0版本启用） |
| 参数 | `QString` 系统图标名 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWidgetName(const QString& widgetName);` |
| 描述 | 设置窗体名称（自1.2.0版本启用） |
| 参数 | `QString` 窗体名 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `KWindowButtonBar* windowButtonBar();` |
| 描述 | 获取窗口三联按钮控件（最大化/最小化/下拉菜单）（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `KWindowButtonBar*` 按钮栏部件 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `KIconBar* iconBar();` |
| 描述 | 获取窗口标题/图标组合控件（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `KIconBar*` 标题图标栏 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setLayoutType(LayoutType type);` |
| 描述 | 设置窗体布局类型（自1.2.0版本启用） |
| 参数 | `LayoutType` 布局枚举 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWindowFlags(Qt::WindowFlags type);` |
| 描述 | 设置窗口标志（自1.2.0版本启用） |
| 参数 | `Qt::WindowFlags` 窗口标志 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWindowFlag(Qt::WindowType flag,bool on = true);` |
| 描述 | 单窗口标志设置（自1.2.0版本启用） |
| 参数 | `flag`-窗口类型；`on`-启用/禁用 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setSidebarFollowMode(bool flag);` |
| 描述 | 设置侧边栏是否跟随系统宽度（自1.2.0版本启用） |
| 参数 | `true`-跟随系统；`false`-自主策略 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `bool sidebarFollowMode();` |
| 描述 | 获取侧边栏宽度跟随策略（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `true`-跟随系统；`false`-自主策略 |
| 备注 | 无 |

### 4.1.1.2 KBubbleWidget（气泡窗体）
- 继承：`QWidget`
- 特性：支持气泡尾部、圆角、毛玻璃、透明度（自2.0.0.0版本启用）

#### 数据结构
```cpp
// 气泡尾部方向
enum TailDirection {
    TopDirection,
    LeftDirection,
    BottomDirection,
    RightDirection,
    None
};
// 气泡尾部位置
enum TailLocation {
    LeftLocation,
    MiddleLocation,
    RightLocation
};
```

#### 核心接口
| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setTailSize(const QSize& size);` |
| 描述 | 设置气泡尾部尺寸（自2.0.0.0版本启用） |
| 参数 | `QSize` 尺寸 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QSize tailSize();` |
| 描述 | 获取气泡尾部尺寸（自2.0.0.0版本启用） |
| 参数 | 无 |
| 返回值 | `QSize` 尾部尺寸 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setTailPosition(TailDirection dirType, TailLocation locType=MiddleLocation);` |
| 描述 | 设置气泡尾部方向与位置（自2.0.0.0版本启用） |
| 参数 | `dirType`-方向；`locType`-位置 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `TailDirection tailDirection();` |
| 描述 | 获取气泡尾部方向（自2.0.0.0版本启用） |
| 参数 | 无 |
| 返回值 | `TailDirection` 方向枚举 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `TailLocation tailLocation();` |
| 描述 | 获取气泡尾部位置（自2.0.0.0版本启用） |
| 参数 | 无 |
| 返回值 | `TailLocation` 位置枚举 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int bottomLeft,int topLeft,int topRight,int bottomRight);` |
| 描述 | 四角分别设置圆角半径（自2.0.0.0版本启用） |
| 参数 | 左下/左上/右上/右下半径 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setBorderRadius(int radius);` |
| 描述 | 统一设置四角圆角（自2.0.0.0版本启用） |
| 参数 | `radius` 圆角值 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setEnableBlur(bool flag);` |
| 描述 | 启用/禁用毛玻璃效果（自2.0.0.0版本启用） |
| 参数 | `true`-启用；`false`-禁用 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `bool enableBlur();` |
| 描述 | 获取毛玻璃状态（自2.0.0.0版本启用） |
| 参数 | 无 |
| 返回值 | `true`-启用；`false`-禁用 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setOpacity(qreal opacity);` |
| 描述 | 设置窗体透明度（自2.0.0.0版本启用） |
| 参数 | `opacity` 透明度值 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `qreal opacity();` |
| 描述 | 获取透明度（自2.0.0.0版本启用） |
| 参数 | 无 |
| 返回值 | `qreal` 透明度 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setHighLightBackground(bool flag);` |
| 描述 | 启用/禁用高亮背景色（自2.4版本启用） |
| 参数 | `true`-启用；`false`-禁用 |
| 返回值 | 无 |
| 备注 | 无 |

---

## 4.1.2 对话框模块
### 4.1.2.1 基础对话框（KDialog）
- 继承：`QDialog`
- 特性：主题/图标响应、符合UKUI3.1样式

#### 核心接口
| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWindowIcon(const QIcon &icon);` |
| 描述 | 设置对话框图标（自1.2.0版本启用） |
| 参数 | `QIcon` 图标 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWindowIcon(const QString& iconName);` |
| 描述 | 按系统图标名设置对话框图标（自1.2.0版本启用） |
| 参数 | `QString` 图标名 |
| 返回值 | 无 |
| 备注 | 示例：dialog->setWindowIcon("kylin-music") |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `void setWindowTitle(const QString &);` |
| 描述 | 设置对话框标题（自1.2.0版本启用） |
| 参数 | `QString` 标题 |
| 返回值 | 无 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QPushButton* maximumButton();` |
| 描述 | 获取最大化按钮（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QPushButton*` 按钮 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QPushButton* minimumButton();` |
| 描述 | 获取最小化按钮（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QPushButton*` 按钮 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QPushButton* closeButton();` |
| 描述 | 获取关闭按钮（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QPushButton*` 按钮 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `KMenuButton* menuButton();` |
| 描述 | 获取下拉菜单按钮（默认隐藏）（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `KMenuButton*` 菜单按钮 |
| 备注 | 无 |

| 子模块 | qt控件扩展模块 |
| ---- | ---- |
| 接口类型 | C++ |
| 原型 | `QWidget* mainWidget();` |
| 描述 | 获取主内容区，可setLayout添加内容（自1.2.0版本启用） |
| 参数 | 无 |
| 返回值 | `QWidget*` 主内容区 |
| 备注 | 示例：dialog->mainWidget()->setLayout(hLayout) |

### 4.1.2.2 关于对话框（KAboutDialog）
- 内容：应用图标、名称、版本、支持邮箱、描述（默认隐藏）
- 核心接口
  - `void setAppIcon(const QIcon& icon)`：设置应用图标
  - `void setAppName(const QString& appName)`：设置应用名称
  - `QString appName()`：获取应用名称
  - `void setAppVersion(const QString& appVersion)`：设置版本号
  - `QString appVersion()`：获取版本号
  - `void setBodyText(const QString& bodyText)`：设置应用描述
  - `QString bodyText()`：获取应用描述
  - `void setAppSupport(const QString& appSupport)`：设置支持邮箱
  - `QString appSupport()`：获取支持邮箱
  - `void setBodyTextVisiable(bool flag)`：显示/隐藏描述
  - `void setAppPrivacyLabelVisible(bool flag)`：显示/隐藏隐私按钮（1.2.0.10）
  - `bool AppPrivacyLabelIsVisible()`：获取隐私按钮状态（1.2.0.10）

### 4.1.2.3 输入对话框（KInputDialog）
- 继承：`QDialog`，兼容`QInputDialog`功能
- 支持类型：文本、多行文本、整型、浮点型输入

#### 静态调用接口
```cpp
// 文本输入
static QString getText(QWidget *parent,const QString &label,QLineEdit::EchoMode mode, const QString &text,bool *ok,Qt::WindowFlags flags, Qt::InputMethodHints inputMethodHints);
// 多行文本
static QString getMultiLineText(QWidget *parent,const QString&label, const QString &text, bool *ok, Qt::WindowFlags flags,Qt::InputMethodHints inputMethodHints);
// 整型输入
static int getInt(QWidget *parent,const QString &label, int value,int min, int max, int step, bool *ok, Qt::WindowFlags flags);
// 浮点型输入
static double getDouble(QWidget *parent,const QString &label,double value, double minValue, double maxValue, int decimals, bool *ok, Qt::WindowFlags flags);
```

#### 数据结构
```cpp
enum InputDialogOption {
    NoButtons,
    UseListViewForComboBoxItems,
    UsePlainTextEditForTextInput
};
enum InputMode {
    TextInput, IntInput, DoubleInput
};
```

#### 核心接口
- `void setInputMode(InputMode mode)`：设置输入模式
- `void setLabelText(const QString &text)`：设置标签文本
- `QString labelText() const`：获取标签文本
- `void setOption(InputDialogOption option, bool on = true)`：设置选项
- `bool testOption(InputDialogOption option) const`：测试选项状态
- `void setTextValue(const QString &text)`：设置文本值
- `QString textValue() const`：获取文本值
- `void setTextEchoMode(QLineEdit::EchoMode mode)`：设置文本显示模式
- `void setComboBoxEditable(bool editable)`：设置组合框可编辑
- `void setComboBoxItems(const QStringList &items)`：设置组合框选项
- 整型/浮点型范围、步长、小数位设置接口
- `void setOkButtonText(const QString &text)`：设置确认按钮文本
- `void setCancelButtonText(const QString &text)`：设置取消按钮文本

### 4.1.2.4 进度对话框（KProgressDialog）
- 继承：`QDialog`，优化进度条样式
- 示例代码
```cpp
KProgressDialog *progress2 = new KProgressDialog(tr("下载"),tr("取消"),0,100,this);
progress2->setSubContent("下载中...");
progress2->setSuffix("MB");
progress2->setWindowTitle("进度对话框");
progress2->setWindowIcon("kylin-music");
progress2->setValue(50);
progress2->setShowDetail(false);
```
- 核心接口：进度范围、当前值、标签、取消按钮、自动关闭/重置、详细信息显示等

### 4.1.2.5 程序卸载对话框（KUninstallDialog）
- 功能：显示应用图标、名称、包名、版本，无卸载行为
- 调用：`KUninstallDialog *uninstallDialog = new KUninstallDialog("browser360-cn-stable","104",this);`
- 接口：获取应用名称/包名/图标/版本/卸载按钮的QLabel/QPushButton

### 4.1.2.6 消息框（KMessageBox）
- 继承：`KDialog`，兼容`QMessageBox`
- 数据结构：图标枚举、按钮角色、标准按钮
- 核心接口：自定义图标、添加/移除按钮、设置文本/信息文本、标准消息框（信息/警告/错误/成功/问题）

### 4.1.2.7 安全问题对话框（KSecurityQuestionDialog）
- 功能：密保问题验证（自2.4版本启用）
- 接口：设置标题、添加问题控件、初始化下拉选项、获取问题/答案控件、确认/取消按钮

---

## 4.1.3 输入框模块
### 4.1.3.1 密码输入框（KPasswordEdit）
- 特性：明文/暗文切换、状态校验（正常/成功/失败）、loading、清除按钮
- 数据结构：`enum LoginState { Ordinary, LoginSuccess, LoginFailed };`
- 核心接口：状态设置、loading、placeholder、清除按钮、显示模式按钮、透明度等

### 4.1.3.2 搜索输入框
- 特性：placeholder、对齐方式、清除按钮、半透明、自定义按钮
- 核心接口：可用状态、清除按钮、placeholder、对齐、清空、半透明、自定义按钮

### 4.1.3.3 文本框（KTextEdit）
- 继承：`QTextEdit`（自2.4版本启用）
- 特性：标签显示、图标、只读状态、背景色
- 核心接口：标签可见、图标、标签文本、只读设置

---

## 4.1.4 按钮模块
### 4.1.4.1 带边框按钮（KBorderButton）
- 继承：`QPushButton`，支持四种构造、自定义调色板
### 4.1.4.2 无边框按钮（KBorderlessButton）
- 继承：`QPushButton`，无边框样式
### 4.1.4.3 下拉菜单按钮（KMenuButton）
- 默认菜单：设置、主题（跟随/浅色/深色）、帮助、关于、退出
### 4.1.4.4 开关按钮（KSwitchButton）
- 继承：`QPushButton`，开关状态、半透明效果
### 4.1.4.5 工具按钮（KToolButton）
- 三种样式、loading、下拉箭头
### 4.1.4.6 KPushButton
- 半透明、圆角、背景色、图标高亮、按钮类型（正常/圆形/阴影）
### 4.1.4.7 KPressButton
- 可选中、loading、圆角、半透明
### 4.1.4.8 KColorButton
- 颜色选择、三种类型（圆形/圆角矩形/勾选矩形）
### 4.1.4.9 KAddFileButton
- 文件/文件夹选择、过滤器设置

---

## 4.1.5 Bar模块
### 4.1.5.1 KIconBar
- 窗口标题/图标栏，支持图标、标题设置
### 4.1.5.2 KWindowButtonBar
- 窗口控制按钮栏，最小化/最大化/关闭/菜单按钮
### 4.1.5.3 进度条（KProgressBar）
- 三种状态（正常/失败/完成）、水平/竖直、进度值显示
### 4.1.5.4 环形进度条（KProgressCircle）
- 三种状态、进度值显示、文本可见控制
### 4.1.5.5 KTabBar
- 三种样式（深色分段/浅色分段/滑动）、圆角、背景色
### 4.1.5.6 导航栏（KNavigationBar）
- 一级/二级/组别item、增删改查item、图标设置
### 4.1.5.7 KPixmapContainer
- 头像消息提示，数值、字体、背景色、图片设置

---

## 4.1.6 滑动条模块
### 4.1.6.1 滑动条（KSlider）
- 类型：平滑、步长、节点、单选
- 接口：节点间隔、类型、显示节点、tooltip、半透明

---

## 4.1.7 消息提示模块
### 4.1.7.1 KBadge（消息气泡）
- 数值显示（最大999，超量显示...）、字体、背景色
### 4.1.7.2 KBallonTip（消息提示框）
- 四种类型（普通/信息/警告/错误）、自动消失、持续时间、边距
### 4.1.7.3 KSecurityLevelBar（密码强度条）
- 等级：低/中/高，等级策略由应用指定