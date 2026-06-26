
# 3. QT系列软件工具手册

## 软件概述
Qt是一个跨平台的C++图形用户界面应用程序开发框架，支持桌面、嵌入式等多平台开发，银河麒麟系统下可通过Qt Creator进行开发，支持Qt5/Qt6版本，适配ARM和X86架构。

## 环境说明及安装方式
### 适用的操作系统版本
| 操作系统版本 | 操作系统架构 |
| ---- | ---- |
| 银河麒麟服务器/桌面操作系统 V10 | X86-64 / ARM64 |

### 安装方式
| 安装方式 | 推荐版本 |
| ---- | ---- |
| yum安装 | Qt5.14 / Qt5.15 |
| 源码编译 | Qt5.15 / Qt6.2 |

## 安装与配置
### yum安装Qt Creator及开发库
1. 安装基础依赖
```bash
yum -y install qtcreator qt5-qtbase-devel qt5-qmake qt5-linguist
```

2. 安装开发工具链
```bash
yum -y install gcc g++ make cmake
```

3. 验证安装
```bash
qmake -v
qtcreator --version
```

### 源码编译Qt（以Qt5.15为例）
1. 安装编译依赖
```bash
yum -y install libx11-devel libxext-devel libxcb-devel libxcb-xkb-devel
yum -y install libxcb-util-devel libxcb-icccm4-devel libxcb-image-devel
```

2. 下载源码并解压
```bash
tar -zxvf qt-everywhere-src-5.15.2.tar.gz
cd qt-everywhere-src-5.15.2
```

3. 配置编译选项
```bash
./configure -prefix /usr/local/qt5.15 -opensource -confirm-license -make libs
```

4. 编译与安装
```bash
make -j4
make install
```

5. 配置环境变量
```bash
echo 'export PATH=/usr/local/qt5.15/bin:$PATH' >> /etc/profile
echo 'export QTDIR=/usr/local/qt5.15' >> /etc/profile
source /etc/profile
```

## 开发工具使用
### Qt Creator配置
1. 打开Qt Creator，配置编译器（GCC）和构建套件（Kit）
2. 新建Qt Widgets项目，验证编译运行
3. 配置交叉编译环境（如需ARM开发）

---