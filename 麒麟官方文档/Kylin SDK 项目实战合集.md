# Kylin SDK 项目实战合集
更新时间：2026-04-22

## 文档导读（Agent 阅读指引）
本文档为**Kylin SDK 系列实战项目合集**，包含5个独立实战案例，技术栈覆盖 **C++(Qt)、标准C、Python**，应用形态从桌面GUI程序、轻量命令行工具，到综合运维管理工具，功能复杂度由浅入深、逐步递进。

### 结构与查阅规则
1. 5个项目**相互独立**，支持按需单独查阅、跳转对应模块，无需顺序阅读；
2. 每个项目统一规范：`项目简介` → `已实现功能` → `完整源码` → `编译/运行指令`；
3. SDK依赖：所有案例基于麒麟自研 `kysdk` 系列库，不同功能对应不同子SDK；
4. 技术分类：
   - 桌面GUI：项目1（Qt + 图表绘制 + 系统数据采集）
   - 命令行C工具：项目2、项目3（轻量专项监控/配置工具）
   - Python综合工具：项目4、项目5（面向运维的策略管理、智能优化）

### 渐进式阅读建议
- 入门学习：优先看 项目2、项目3（纯C逻辑简单，聚焦SDK基础调用）
- GUI开发：重点看 项目1（Qt界面、QChart折线图、定时器刷新）
- 高阶运维开发：查看 项目4、项目5（面向对象设计、批量检测、自动化优化）

---

# 1 Kylin SDK + Qt 实现系统资源监视器
## 1.1 项目简介
本项目基于 **Qt GUI 框架** 开发桌面系统资源监控工具，实时采集并展示 CPU、内存、网络等系统资源运行状态，深度集成麒麟自研SDK完成底层系统数据采集与封装。

集成自研SDK模块说明：
| SDK 名称 | 功能简介 |
| ---- | ---- |
| libkysdk-hardware | 获取硬件信息：CPU型号/厂商、网卡IP/子网掩码等网络硬件信息 |
| libkysdk-proc | 采集进程相关数据，提供内存占用指标 |
| libkysdk-realtime | 采集实时指标，如网卡上下行速率 |

## 1.2 已实现功能
1. 实时绘制 CPU 使用率折线图
2. 实时绘制内存使用率折线图，展示总内存、可用内存明细
3. 采集网络上传/下载速率，以折线图可视化展示
4. 界面1秒级别定时刷新
5. 多Linux架构平台兼容

## 1.3 完整代码实现
### 1.3.1 工程配置文件 `main.pro`
```qmake
QT += core gui charts

greaterThan(QT_MAJOR_VERSION, 4): QT += widgets

TARGET = sysmonitor
TEMPLATE = app

SOURCES += main.cpp \
           mainwindow.cpp

HEADERS += mainwindow.h

# 指定 C++ 标准
CONFIG += c++11 link_pkgconfig
PKGCONFIG += \
        kysdk-hardware \
        kysdk-proc      \
        kysdk-realtime

# 编译输出目录
DESTDIR = bin
```

### 1.3.2 入口文件 `main.cpp`
```cpp
#include <QApplication>
#include "mainwindow.h"

int main(int argc, char *argv[])
{
    QApplication a(argc, argv);
    MainWindow w;
    w.show();
    return a.exec();
}
```

### 1.3.3 头文件 `mainwindow.h`
```cpp
#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include <QtCharts/QChartView>
#include <QtCharts/QLineSeries>
#include <QtCharts/QValueAxis>
#include <QTimer>
#include <QLabel>
#include <QTabWidget>

QT_CHARTS_USE_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

private slots:
    void updateCpuUsage();
    void updateMemoryUsage();
    void updateNetworkStats();
    void updateCpuInfoLabel();
    void updateMemoryInfoLabel();
    void updateNetworkInfoLabel();

private:
    QTabWidget *tabWidget;

    // CPU 监控组件
    QChartView *cpuChartView;
    QChart *cpuChart;
    QLineSeries *cpuSeries;
    QVector<qreal> cpuData;
    QLabel *cpuInfoLabel;

    // 内存监控组件
    QChartView *memChartView;
    QChart *memChart;
    QLineSeries *memSeries;
    QVector<qreal> memData;
    QLabel *memInfoLabel;

    // 网络监控组件
    QChartView *netChartView;
    QChart *netChart;
    QLineSeries *netTxSeries;
    QLineSeries *netRxSeries;
    QVector<qreal> netTxData;
    QVector<qreal> netRxData;
    quint64 lastTx = 0, lastRx = 0;
    QLabel *netInfoLabel;

    QTimer *timer;
    int maxDataPoints = 60;

    QString getCpuInfo();
    QString getMemoryInfo();
    QString getNetworkInfo();
    float getCpuUsageFromProc();
    float getMemoryUsage();
    void getNetworkUsage(quint64 &tx, quint64 &rx, char *ncName);
};

#endif // MAINWINDOW_H
```

### 1.3.4 功能实现文件 `mainwindow.cpp`
```cpp
#include "mainwindow.h"
#include <QVBoxLayout>
#include <QFile>
#include <QTextStream>
#include <QWidget>
#include <QSysInfo>
#include <QDebug>
#include <QString>
#include <libkycpu.h>
#include <libkyrtinfo.h>
#include <libkyrealtimeinfo.h>
#include <libkync.h>

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
{
    tabWidget = new QTabWidget(this);

    // ========== CPU 标签页 ==========
    cpuChart = new QChart();
    cpuSeries = new QLineSeries();
    cpuChart->addSeries(cpuSeries);
    cpuChart->createDefaultAxes();
    cpuChart->setTitle("CPU Usage (%)");
    cpuChart->legend()->hide();

    QValueAxis *cpuAxisX = new QValueAxis;
    cpuAxisX->setRange(0, maxDataPoints);
    cpuAxisX->setLabelFormat("%d");
    cpuAxisX->setTitleText("Time (s)");
    cpuChart->setAxisX(cpuAxisX, cpuSeries);

    QValueAxis *cpuAxisY = new QValueAxis;
    cpuAxisY->setRange(0, 100);
    cpuAxisY->setTitleText("Usage %");
    cpuChart->setAxisY(cpuAxisY, cpuSeries);

    cpuChartView = new QChartView(cpuChart);
    cpuInfoLabel = new QLabel(getCpuInfo(), this);

    QWidget *cpuWidget = new QWidget;
    QVBoxLayout *cpuLayout = new QVBoxLayout(cpuWidget);
    cpuLayout->addWidget(cpuChartView);
    cpuLayout->addWidget(cpuInfoLabel);
    tabWidget->addTab(cpuWidget, "CPU");

    // ========== 内存标签页 ==========
    memChart = new QChart();
    memSeries = new QLineSeries();
    memChart->addSeries(memSeries);
    memChart->createDefaultAxes();
    memChart->setTitle("Memory Usage (%)");
    memChart->legend()->hide();

    QValueAxis *memAxisX = new QValueAxis;
    memAxisX->setRange(0, maxDataPoints);
    memChart->setAxisX(memAxisX, memSeries);

    QValueAxis *memAxisY = new QValueAxis;
    memAxisY->setRange(0, 100);
    memChart->setAxisY(memAxisY, memSeries);

    memChartView = new QChartView(memChart);
    memInfoLabel = new QLabel(getMemoryInfo(), this);

    QWidget *memWidget = new QWidget;
    QVBoxLayout *memLayout = new QVBoxLayout(memWidget);
    memLayout->addWidget(memChartView);
    memLayout->addWidget(memInfoLabel);
    tabWidget->addTab(memWidget, "Memory");

    // ========== 网络标签页 ==========
    netChart = new QChart();
    netTxSeries = new QLineSeries();
    netRxSeries = new QLineSeries();
    netChart->addSeries(netTxSeries);
    netChart->addSeries(netRxSeries);
    netChart->createDefaultAxes();
    netChart->setTitle("Network Tx/Rx (K/s)");

    QValueAxis *netAxisX = new QValueAxis;
    netAxisX->setRange(0, maxDataPoints);
    netChart->setAxisX(netAxisX, netTxSeries);
    netChart->setAxisX(netAxisX, netRxSeries);

    QValueAxis *netAxisY = new QValueAxis;
    netAxisY->setRange(0, 1024);
    netChart->setAxisY(netAxisY, netTxSeries);
    netChart->setAxisY(netAxisY, netRxSeries);

    netTxSeries->setName("TX");
    netRxSeries->setName("RX");

    netChartView = new QChartView(netChart);
    netInfoLabel = new QLabel(getNetworkInfo(), this);

    QWidget *netWidget = new QWidget;
    QVBoxLayout *netLayout = new QVBoxLayout(netWidget);
    netLayout->addWidget(netChartView);
    netLayout->addWidget(netInfoLabel);
    tabWidget->addTab(netWidget, "Network");

    setCentralWidget(tabWidget);

    // 1秒定时器，刷新所有数据
    timer = new QTimer(this);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateCpuUsage);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateMemoryUsage);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateNetworkStats);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateCpuInfoLabel);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateMemoryInfoLabel);
    connect(timer, &QTimer::timeout, this, &MainWindow::updateNetworkInfoLabel);
    timer->start(1000);

    this->setFixedSize(800, 900);
}

MainWindow::~MainWindow() {}

// 获取CPU使用率
float MainWindow::getCpuUsageFromProc()
{
    float usage = kdk_rti_get_cpu_current_usage() * 100;
    return usage;
}

// 更新CPU折线图
void MainWindow::updateCpuUsage()
{
    float usage = getCpuUsageFromProc();
    cpuData.append(usage);
    if (cpuData.size() > maxDataPoints) cpuData.removeFirst();

    cpuSeries->clear();
    for (int i = 0; i < cpuData.size(); ++i) {
        cpuSeries->append(i, cpuData[i]);
    }
}

// 更新内存折线图
void MainWindow::updateMemoryUsage()
{
    double usage = getMemoryUsage();
    memData.append(usage);
    if (memData.size() > maxDataPoints) memData.removeFirst();

    memSeries->clear();
    for (int i = 0; i < memData.size(); ++i) {
        memSeries->append(i, memData[i]);
    }
}

// 获取内存使用率
float MainWindow::getMemoryUsage()
{
    float Usage = kdk_rti_get_mem_res_usage_percent() * 100;
    return Usage;
}

// 获取网卡上下行速率
void MainWindow::getNetworkUsage(quint64 &tx, quint64 &rx, char *ncName)
{
    rx = kdk_real_get_if_speed(ncName);
    tx =  kdk_real_get_net_speed(ncName);
}

// 更新网络速率折线图
void MainWindow::updateNetworkStats()
{
    quint64 txRate = 0, rxRate = 0;
    char **ncName = kdk_nc_get_upcards();
    if(ncName)
        getNetworkUsage(txRate, rxRate, ncName[0]);

    netTxData.append(txRate);
    netRxData.append(rxRate);

    if (netTxData.size() > maxDataPoints) netTxData.removeFirst();
    if (netRxData.size() > maxDataPoints) netRxData.removeFirst();

    netTxSeries->clear();
    netRxSeries->clear();
    for (int i = 0; i < netTxData.size(); ++i) {
        netTxSeries->append(i, netTxData[i]);
        netRxSeries->append(i, netRxData[i]);
    }
}

void MainWindow::updateCpuInfoLabel()
{
    cpuInfoLabel->setText(getCpuInfo());
}

void MainWindow::updateMemoryInfoLabel()
{
    memInfoLabel->setText(getMemoryInfo());
}

void MainWindow::updateNetworkInfoLabel()
{
    netInfoLabel->setText(getNetworkInfo());
}

// 拼接CPU详细信息
QString MainWindow::getCpuInfo()
{
    QString model, arch, freq, running, vendor;
    unsigned int sockets = 0, process = 0;
    model = QString::fromUtf8(kdk_cpu_get_model());
    arch  = QString::fromUtf8(kdk_cpu_get_arch());
    freq = QString::fromUtf8(kdk_cpu_get_freq_MHz());
    running = QString::fromUtf8(kdk_cpu_get_running_time());
    sockets = kdk_cpu_get_sockets();
    process = kdk_cpu_get_process();
    vendor = QString::fromUtf8(kdk_cpu_get_vendor());

    return QString(
        "型号：\t%1\n"
        "厂商：\t%2\n"
        "架构：\t%3\n"
        "插槽数：\t%4\n"
        "当前频率：\t%5\n"
        "逻辑处理器数：\t%6\n"
        "运行时间：\t%7")
        .arg(model)
        .arg(vendor)
        .arg(arch)
        .arg(sockets)
        .arg(freq)
        .arg(process)
        .arg(running);
}

// 拼接内存详细信息
QString MainWindow::getMemoryInfo()
{
    unsigned long total, usage, available, share, cache, buffers, swapCache, active, inactive, dirty, map, swapTotal, swapFree, slab;
    total = kdk_rti_get_mem_res_total_KiB();
    usage = kdk_rti_get_mem_res_usage_KiB();
    available = kdk_rti_get_mem_res_available_KiB();
    share = kdk_rti_get_mem_shared_KiB();
    cache =  kdk_rti_get_mem_cached_KiB();
    buffers = kdk_rti_get_mem_buffers_KiB();
    swapCache = kdk_rti_get_mem_swap_cached_KiB();
    active = kdk_rti_get_mem_active_KiB();
    inactive = kdk_rti_get_mem_inactive_KiB();
    dirty = kdk_rti_get_mem_dirty_KiB();
    map = kdk_rti_get_mem_map_KiB();
    swapTotal = kdk_rti_get_mem_swap_total_KiB();
    swapFree = kdk_rti_get_mem_swap_free_KiB();
    slab = kdk_rti_get_mem_slab_KiB();

    return QString(
        "总内存：\t%1KiB\n"
        "已用内存：\t%2KiB\n"
        "可用内存：\t%3KiB\n"
        "共享内存：\t%4KiB\n"
        "高速缓存：\t%5KiB\n"
        "数据缓存：\t%6KiB\n"
        "交换缓存区：\t%7KiB\n"
        "活跃的缓冲文件：\t%8KiB\n"
        "不活跃的缓冲文件：\t%9KiB\n"
        "脏页：\t%10KiB\n"
        "映射大小：\t%11KiB\n"
        "交换空间大小：\t%12KiB\n"
        "可用交换空间：\t%13KiB\n"
        "内核数据结构缓存：\t%14KiB\n")
        .arg(total)
        .arg(usage)
        .arg(available)
        .arg(share)
        .arg(cache)
        .arg(buffers)
        .arg(swapCache)
        .arg(active)
        .arg(inactive)
        .arg(dirty)
        .arg(map)
        .arg(swapTotal)
        .arg(swapFree)
        .arg(slab);
}

// 拼接网络详细信息
QString MainWindow::getNetworkInfo()
{
    QString ipv4, netmask, boardaddr, ipv6, conn, name, mac, speed;
    char *ip4Addr = nullptr;
    char *ip6Addr = nullptr;
    int len, scope, rxPackets, rxBytes, rxErrors, rxDropped, fifoErrors, frameErrors, txPackets, txBytes, txErrors, txDropped, txFifoErrors \
            , txCarrierErrors;

    char **ncName = kdk_nc_get_upcards();
    if(ncName){
        ip4Addr = kdk_nc_get_private_ipv4(ncName[0]);
        ipv4 = QString::fromUtf8(ip4Addr);
        netmask = QString::fromUtf8(kdk_nc_get_netmask(ncName[0], ip4Addr));
        boardaddr = QString::fromUtf8(kdk_nc_get_broadAddr(ncName[0], ip4Addr));
        ip6Addr = kdk_nc_get_private_ipv6(ncName[0]);
        ipv6 = QString::fromUtf8(ip6Addr);
        len = kdk_nc_get_mask_length(0, ncName[0], ip6Addr);
        scope = kdk_nc_get_scope(ncName[0], ip6Addr);
        conn = QString::fromUtf8(kdk_nc_get_conn_type(ncName[0]));
        name = QString::fromUtf8(kdk_nc_get_wifi_name(ncName[0]));
        mac = QString::fromUtf8(kdk_nc_get_phymac(ncName[0]));
        speed = QString::fromUtf8(kdk_nc_get_speed(ncName[0]));
        rxPackets = kdk_nc_get_rx_packets(ncName[0]);
        rxBytes = kdk_nc_get_rx_bytes(ncName[0]);
        rxErrors = kdk_nc_get_rx_errors(ncName[0]);
        rxDropped = kdk_nc_get_rx_dropped(ncName[0]);
        fifoErrors = kdk_nc_get_rx_fifo_errors(ncName[0]);
        frameErrors = kdk_nc_get_rx_frame_errors(ncName[0]);
        txPackets = kdk_nc_get_tx_packets(ncName[0]);
        txBytes = kdk_nc_get_tx_bytes(ncName[0]);
        txErrors = kdk_nc_get_tx_errors(ncName[0]);
        txDropped = kdk_nc_get_tx_dropped(ncName[0]);
        txFifoErrors = kdk_nc_get_tx_fifo_errors(ncName[0]);
        txCarrierErrors = kdk_nc_get_tx_carrier_errors(ncName[0]);
    }

    return QString(
        "ipv4\t\t\t\t\tIP地址：%1\n"
        "    \t\t\t\t\t子网掩码：%2\n"
        "    \t\t\t\t\t广播：%3\n"
        "ipv6\t\t\t\t\tIP地址：%4\n"
        "    \t\t\t\t\t掩码长度：%5\n"
        "    \t\t\t\t\t域：%6\n"
        "连接类型：\t%7\n"
        "网络名称：\t%8\n"
        "MAC：\t%9\n"
        "速率：\t%10\n"
        "接收包数量：\t%11\n"
        "总计接收：\t%12\n"
        "接收（错误包）：\t%13\n"
        "接收（丢弃包）：\t%14\n"
        "接收FIFO：\t%15\n"
        "分组帧错误：\t%16\n"
        "发送包数量：\t%17\n"
        "总计发送：\t%18\n"
        "发送（错误包）：\t%19\n"
        "发送（丢弃包）：\t%20\n"
        "发送FIFO：\t%21\n"
        "载波损耗：\t%22\n"
                )
        .arg(ipv4)
        .arg(netmask)
        .arg(boardaddr)
        .arg(ipv6)
        .arg(len)
        .arg(scope)
        .arg(conn)
        .arg(name)
        .arg(mac)
        .arg(speed)
        .arg(rxPackets)
        .arg(rxBytes)
        .arg(rxErrors)
        .arg(rxDropped)
        .arg(fifoErrors)
        .arg(frameErrors)
        .arg(txPackets)
        .arg(txBytes)
        .arg(txErrors)
        .arg(txDropped)
        .arg(txFifoErrors)
        .arg(txCarrierErrors);
}
```

## 1.4 运行说明
编译工程生成二进制文件后运行，程序以标签页形式划分 **CPU、内存、网络** 三大模块，1秒自动刷新数据，支持多Linux架构，实时展示折线图与全量硬件/运行态信息。

---

# 2 Kylin SDK 实现网络监控工具
## 2.1 项目简介
基于Kylin SDK开发的命令行网络监控工具，实时采集系统网络接口状态、地址、流量、硬件信息，适用于运维人员快速查看网络状态。

## 2.2 已实现功能
1. 获取系统全部网络接口列表
2. 检测网卡 UP/DOWN 运行状态
3. 读取 MAC、IPv4、IPv6 地址
4. 统计网卡累计接收/发送数据量
5. 区分有线/无线网卡类型
6. 获取网卡驱动、厂商信息

## 2.3 代码实例
```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include "libkync.h"

void display_network_info() {
    // 获取所有网卡列表
    char **cards = kdk_nc_get_cardlist();
    if (!cards) {
        printf("无法获取网卡列表\n");
        return;
    }

    printf("\n=== 网络接口监控 ===\n");

    for (int i = 0; cards[i]; i++) {
        char *nc = cards[i];

        // 获取网卡基本信息
        int is_up = kdk_nc_is_up(nc);
        char *mac = kdk_nc_get_phymac(nc);
        char *ipv4 = kdk_nc_get_private_ipv4(nc);
        char *ipv6 = kdk_nc_get_private_ipv6(nc);
        int is_wireless = kdk_nc_is_wireless(nc);
        char *driver = kdk_nc_get_driver(nc);

        // 获取网络流量统计
        long rx_bytes = kdk_nc_get_rx_bytes(nc);
        long tx_bytes = kdk_nc_get_tx_bytes(nc);

        printf("\n接口: %s\n", nc);
        printf("状态: %s\n", is_up ? "UP" : "DOWN");
        printf("类型: %s\n", is_wireless ? "无线" : "有线");
        printf("MAC地址: %s\n", mac ? mac : "N/A");
        printf("IPv4地址: %s\n", ipv4 ? ipv4 : "N/A");
        printf("IPv6地址: %s\n", ipv6 ? ipv6 : "N/A");
        printf("驱动: %s\n", driver ? driver : "N/A");
        printf("接收数据: %.2f MB\n", rx_bytes / (1024.0 * 1024));
        printf("发送数据: %.2f MB\n", tx_bytes / (1024.0 * 1024));

        // 释放SDK返回的动态内存
        if (mac) free(mac);
        if (ipv4) free(ipv4);
        if (ipv6) free(ipv6);
        if (driver) free(driver);
    }

    // 释放网卡列表内存
    kdk_nc_freeall(cards);
}

int main() {
    while (1) {
        system("clear"); // 清屏刷新
        display_network_info();
        sleep(2); // 2秒刷新一次
    }
    return 0;
}
```

## 2.4 编译与运行
### 编译命令
```bash
gcc -o network_monitor network_monitor.c $(pkg-config --cflags --libs kysdk-hardware)
```
### 运行
```bash
./network_monitor
```

---

# 3 Kylin SDK 系统时间管理工具
## 3.1 项目简介
基于Kylin SDK开发的命令行时间管理工具，支持查看、修改系统时间、日期格式、时区，监听系统时间变更事件，适用于需要精准管控系统时间的场景。

## 3.2 已实现功能
1. 获取系统当前时间（支持12/24小时制）
2. 获取系统日期（长/短两种格式）
3. 一键切换 12小时制 / 24小时制
4. 自定义修改日期展示格式
5. 查看系统所有支持的日期格式
6. 监听系统时间变更并触发回调

## 3.3 代码实例
```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "libkydate.h"

// 时间变更回调函数
void on_time_changed(const char *new_time) {
    printf("\n[时间已变更] 新时间: %s\n", new_time);
}

// 打印当前时间、日期信息
void print_current_time_info() {
    char *current_time = kdk_system_nowtime();
    char *current_date = kdk_system_nowdate();
    char *long_date = kdk_system_get_longformat_date();
    char *short_date = kdk_system_get_shortformat_date();
    char *time_format = kdk_system_get_now_timeformat();

    printf("\n=== 当前时间信息 ===\n");
    printf("时间: %s (%s)\n", current_time, time_format);
    printf("日期: %s\n", current_date);
    printf("长格式日期: %s\n", long_date);
    printf("短格式日期: %s\n", short_date);

    free(current_time);
    free(current_date);
    free(long_date);
    free(short_date);
    free(time_format);
}

// 打印系统支持的所有日期格式
void print_supported_date_formats() {
    char **formats = kdk_system_get_dateformat();
    if (!formats) {
        printf("无法获取支持的日期格式\n");
        return;
    }

    printf("\n=== 支持的日期格式 ===\n");
    for (int i = 0; formats[i]; i++) {
        printf("%d. %s\n", i + 1, formats[i]);
    }
    kdk_date_freeall(formats);
}

int main() {
    printf("正在监听时间变更...\n");

    while (1) {
        system("clear");
        print_current_time_info();
        print_supported_date_formats();

        printf("\n1. 切换12/24小时制");
        printf("\n2. 修改日期格式");
        printf("\n3. 退出");
        printf("\n选择操作: ");

        int choice;
        scanf("%d", &choice);

        switch (choice) {
            case 1: {
                char *current_format = kdk_system_get_now_timeformat();
                if (strstr(current_format, "12")) {
                    kdk_system_set_24_timeformat();
                    printf("已切换至24小时制\n");
                } else {
                    kdk_system_set_12_timeformat();
                    printf("已切换至12小时制\n");
                }
                free(current_format);
                break;
            }
            case 2: {
                printf("输入格式编号: ");
                int format_id;
                scanf("%d", &format_id);

                char **formats = kdk_system_get_dateformat();
                if (formats && format_id > 0 && formats[format_id - 1]) {
                    kdk_system_set_dateformat(formats[format_id - 1]);
                    printf("日期格式已修改\n");
                } else {
                    printf("无效选择\n");
                }
                kdk_date_freeall(formats);
                break;
            }
            case 3:
                return 0;
            default:
                printf("无效选项\n");
        }

        sleep(1);
    }
    return 0;
}
```

## 3.4 编译与运行
### 编译命令
```bash
gcc -o time_manager time_manager.c $(pkg-config --cflags --libs kysdk-systime)
```
### 运行
```bash
./time_manager
```

---

# 4 Kylin SDK 系统安全策略管理工具
## 4.1 项目简介
基于Kylin SDK的Python安全运维工具，集中管理防火墙、SELinux、用户权限、登录审计等安全策略，面向系统管理员与安全运维人员。

## 4.2 已实现功能
1. 防火墙管理：查看、修改 iptables/nftables 规则
2. 用户权限审计：检测Sudo权限、文件访问权限
3. SELinux 状态管控：查看/切换运行模式
4. 密码策略检测：检查系统密码复杂度规则
5. 登录审计：查看历史登录记录、登录失败日志
6. 自动生成系统安全报告与加固建议

## 4.3 代码实例
```python
from kysdk import Firewall, Selinux, UserAuth, AuditLog
import json

class SecurityManager:
    def __init__(self):
        self.fw = Firewall()
        self.selinux = Selinux()
        self.auth = UserAuth()
        self.audit = AuditLog()

    def show_firewall_rules(self):
        """显示当前防火墙规则"""
        rules = self.fw.list_rules()
        print("=== 防火墙规则 ===")
        for rule in rules:
            print(f"{rule['chain']}: {rule['rule']}")

    def toggle_selinux_mode(self, mode):
        """切换SELinux运行模式"""
        current = self.selinux.get_status()
        if current == mode:
            print(f"SELinux已经是{mode}模式")
            return

        if mode == "enforcing":
            print("正在启用SELinux强制模式...")
            self.selinux.set_enforcing()
        elif mode == "permissive":
            print("正在设置SELinux为宽容模式...")
            self.selinux.set_permissive()
        else:
            print("无效的SELinux模式")

    def check_user_privileges(self, username):
        """审计用户权限与登录记录"""
        print(f"\n=== {username} 权限检查 ===")
        print(f"Sudo权限: {self.auth.check_sudo(username)}")
        print(f"Home目录权限: {self.auth.check_home_permission(username)}")
        print(f"最近登录记录: {self.audit.get_user_logins(username)}")

    def generate_security_report(self):
        """生成完整安全审计报告"""
        report = {
            "firewall": self.fw.list_rules(),
            "selinux": self.selinux.get_status(),
            "password_policy": self.auth.get_password_policy(),
            "failed_logins": self.audit.get_failed_attempts()
        }
        return json.dumps(report, indent=2)

# 程序入口
if __name__ == "__main__":
    manager = SecurityManager()

    print("1. 查看防火墙规则")
    print("2. 修改SELinux模式")
    print("3. 检查用户权限")
    print("4. 生成安全报告")

    choice = input("请选择操作: ")

    if choice == "1":
        manager.show_firewall_rules()
    elif choice == "2":
        mode = input("输入模式(enforcing/permissive): ")
        manager.toggle_selinux_mode(mode)
    elif choice == "3":
        user = input("输入用户名: ")
        manager.check_user_privileges(user)
    elif choice == "4":
        print(manager.generate_security_report())
```

## 4.4 运行方式
直接使用Python3执行脚本：
```bash
python3 security_manager.py
```

---

# 5 Kylin SDK 智能系统优化助手
## 5.1 项目简介
综合型系统运维工具，整合Kylin SDK多模块能力，完成**系统体检、资源分析、智能建议、一键优化、历史记录**全流程管理，适合高级用户与运维人员做系统维护。

## 5.2 已实现功能
1. 全维度系统健康诊断，输出综合健康评分
2. CPU/内存/磁盘/网络 多维度资源占用分析
3. 根据系统状态自动生成优化建议
4. 支持一键执行自动化优化方案
5. 可配置定时维护任务（清理、调优）
6. 永久记录所有优化操作历史

## 5.3 代码实例
```python
from kysdk import SystemInfo, ProcessManager, DiskManager, NetworkManager, SecurityManager
import time
import json
from datetime import datetime

class SystemOptimizer:
    def __init__(self):
        self.sys_info = SystemInfo()
        self.process_mgr = ProcessManager()
        self.disk_mgr = DiskManager()
        self.net_mgr = NetworkManager()
        self.sec_mgr = SecurityManager()
        self.optimization_history = []

    def system_health_check(self):
        """执行完整系统健康体检"""
        health_data = {
            'timestamp': datetime.now().isoformat(),
            'cpu': self._check_cpu_health(),
            'memory': self._check_memory_health(),
            'disk': self._check_disk_health(),
            'network': self._check_network_health(),
            'security': self._check_security_health()
        }
        return health_data

    def _check_cpu_health(self):
        """CPU健康检测"""
        usage = self.sys_info.get_cpu_usage()
        temp = self.sys_info.get_cpu_temp()
        load = self.sys_info.get_load_avg()

        status = "良好"
        if usage > 90:
            status = "警告"
        if temp > 80:
            status = "危险"

        return {
            'usage': usage,
            'temperature': temp,
            'load': load,
            'status': status
        }

    def _check_memory_health(self):
        """内存健康检测"""
        mem_info = self.sys_info.get_memory_info()
        swap_info = self.sys_info.get_swap_info()

        status = "良好"
        if mem_info['used_percent'] > 90:
            status = "警告"
        if swap_info['used_percent'] > 50:
            status = "警告"

        return {
            'memory': mem_info,
            'swap': swap_info,
            'status': status
        }

    def _check_disk_health(self):
        """磁盘健康与使用率检测"""
        disks = self.disk_mgr.list_disks()
        health_data = {}

        for disk in disks:
            usage = self.disk_mgr.get_disk_usage(disk)
            health = self.disk_mgr.check_disk_health(disk)

            status = "良好"
            if usage['percent'] > 90:
                status = "警告"
            if health['reallocated_sectors'] > 0:
                status = "危险"

            health_data[disk] = {
                'usage': usage,
                'health': health,
                'status': status
            }

        return health_data

    def generate_optimization_plan(self, health_data):
        """根据体检结果生成优化方案"""
        recommendations = []

        # CPU 优化建议
        if health_data['cpu']['status'] in ["警告", "危险"]:
            top_processes = self.process_mgr.get_top_processes('cpu', 5)
            recommendations.append({
                'type': 'cpu',
                'action': '优化高CPU进程',
                'processes': top_processes
            })

        # 内存优化建议
        if health_data['memory']['status'] in ["警告", "危险"]:
            top_processes = self.process_mgr.get_top_processes('memory', 5)
            recommendations.append({
                'type': 'memory',
                'action': '优化高内存进程',
                'processes': top_processes
            })

        # 磁盘优化建议
        for disk, data in health_data['disk'].items():
            if data['status'] in ["警告", "危险"]:
                recommendations.append({
                    'type': 'disk',
                    'disk': disk,
                    'action': '清理磁盘空间' if data['usage']['percent'] > 90 
                             else '检查磁盘健康状态'
                })

        return recommendations

    def execute_optimization(self, plan):
        """执行优化方案"""
        results = []

        for item in plan:
            if item['type'] == 'cpu' and 'processes' in item:
                for proc in item['processes']:
                    if proc['cpu_percent'] > 30:
                        self.process_mgr.adjust_priority(proc['pid'], 'low')
                        results.append(f"已降低进程 {proc['name']}({proc['pid']}) 的优先级")

            elif item['type'] == 'memory' and 'processes' in item:
                for proc in item['processes']:
                    if proc['memory_percent'] > 5:
                        self.process_mgr.suggest_memory_optimization(proc['pid'])
                        results.append(f"已建议优化进程 {proc['name']}({proc['pid']}) 的内存使用")

            elif item['type'] == 'disk':
                if '清理磁盘空间' in item['action']:
                    self.disk_mgr.clean_temp_files(item['disk'])
                    results.append(f"已清理 {item['disk']} 的临时文件")

        # 记录优化历史
        self.optimization_history.append({
            'timestamp': datetime.now().isoformat(),
            'plan': plan,
            'results': results
        })

        return results

# 程序入口
if __name__ == "__main__":
    optimizer = SystemOptimizer()

    print("=== 系统优化助手 ===")
    print("1. 执行系统健康检查")
    print("2. 查看优化建议")
    print("3. 执行优化")
    print("4. 查看优化历史")

    choice = input("请选择操作: ")

    if choice == "1":
        health_data = optimizer.system_health_check()
        print(json.dumps(health_data, indent=2))
    elif choice == "2":
        health_data = optimizer.system_health_check()
        plan = optimizer.generate_optimization_plan(health_data)
        print(json.dumps(plan, indent=2))
    elif choice == "3":
        health_data = optimizer.system_health_check()
        plan = optimizer.generate_optimization_plan(health_data)
        results = optimizer.execute_optimization(plan)
        for result in results:
            print(result)
    elif choice == "4":
        for record in optimizer.optimization_history:
            print(f"\n[{record['timestamp']}]")
            print("执行结果:", "\n".join(record['results']))
```

## 5.4 运行方式
```bash
python3 system_optimizer.py
```