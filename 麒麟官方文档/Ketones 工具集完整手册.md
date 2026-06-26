# Ketones 工具集完整手册

## Agent 渐进式阅读导读

本文档为 **Ketones eBPF 全栈观测工具集** 标准化手册，支持 Agent 渐进式、按需展开查阅，无需全量加载。核心规则与阅读优先级如下：

- **整体架构**：工具按 14 大场景分类（应用、系统库、系统调用、VFS、套接字、调度器、文件系统、网络协议栈、卷管理、虚拟内存、块设备、设备驱动、CPU、通用工具），覆盖 Linux 系统全维度性能观测、故障排查、行为审计场景。

- **单工具标准化结构**：所有工具统一遵循「核心功能 → Hook 点位 → 命令用法 → 实操示例 → 参数说明」固定结构，可单独检索、局部读取。

- **核心能力**：基于 eBPF 技术实现无侵入、低开销观测，支持用户态/内核态探针（kprobe/uprobe/tracepoint/USDT），适配应用、数据库、网络、IO、内存、CPU 全链路问题定位。

- **按需阅读策略**：可根据排查场景（慢查询、内存泄漏、网络丢包、IO 阻塞、调度延迟等）直接跳转对应分类，无需通读全文。

## 基础信息

更新时间：2024\-07\-24

版本 Commit\-ID：ccdd6f1f8c3b9de287a67ef9584d63da7f7af6e0

文档说明：本文档完整介绍 Ketones 工具集的功能划分、工具详情、Hook 点位、使用方法及实操示例，为系统性能优化、故障排查提供参考。

## 工具总览分类表

|工具类别|包含工具|
|---|---|
|应用|bashreadline、mysqld\-qslower、ucalls、uflow、uobjnew、ustat、uthreads、ugc、dbstat、dbslower、bpflist、javagc、reset\-trace、tplist|
|系统库|gethostlatency|
|系统调用|syscount、sigsnoop\(killsnoop\)、execsnoop、exitsnoop、pidpersec、opensnoop、statsnoop、syncsnoop、setuids、capable|
|VFS|filetop、filelife、vfscount、funccount、vfsstat、cachestat、cachetop、dcstat、dcsnoop、mountsnoop、filesnoop、filegone、icstat、writeback、readahead、adaptive\-readahead|
|Sockets|sofdsnoop|
|调度器|cpudist、cpuwalk、runqueue\-latency、runqlen、runqslower、offcputime、wakeuptime、offwaketime、softirqs|
|文件系统|fsdist \(btrfsdist、ext4dist、nfsdist、xfsdist、zfsdist、bcachefsdist\)、fsslower \(btrfsslower、ext4slower、nfsslower、xfsslower、bcachefs\)|
|网络协议栈|tcptop、tcplife、tcptracer、tcpconnect、tcpaccept、tcpconnlat、tcpretrans、tcpsubnet、tcpdrop、tcpstates、tcplinks、tcppktlat、tcprst、tcprtt、tcpsynbl、bindsnoop、solisten|
|Volume Manager|mdflush|
|虚拟内存|slabratetop、oomkill、memleak、shmsnoop、drsnoop|
|块设备|biotop、biosnoop、biolatency、bitesize、biopattern、biostacks|
|设备驱动|hardirqs、criticalstat、ttysnoop、klockstat|
|CPUs|llcstat、cpufreq、loads、numamove、numasched、profile|
|其它|funclatency、funcslower、inject、ksnoop、naptime、stackcount、stacksnoop、swapin、threadsnoop、trace、wqlat|

# 一、应用类工具

## 1\.1 bashreadline

**核心功能**：监听所有 Shell 终端执行的命令，实时捕获终端操作行为。

**Hook 点位**：readline（uretprobe）

**使用语法**：`bashreadline \[\-s \&lt;path/to/libreadline\.so\&gt;\]`

**实操示例**：

- `bashreadline`：默认监听所有终端命令

- `bashreadline \-s /usr/lib/libreadline\.so`：指定 readline 库路径监听

**参数说明**：

- \-s/\-\-shared：指定 libreadline\.so 库文件路径

- \-v/\-\-verbose：开启调试日志

- \-?/\-\-help：查看帮助信息

- \-V/\-\-version：查看工具版本

## 1\.2 mysqld\-qslower

**核心功能**：追踪 MySQL 服务慢查询，自定义延迟阈值，筛选超时的 SQL 语句，用于数据库性能优化。

**Hook 点位**：mysql:query\_\_start、mysql:query\_\_done（USDT）

**使用语法**：`mysqld\-qslower PID \[min\_ms\]`

**实操示例**：

- `mysqld\-qslower 1218`：监控 PID 1218 的 MySQL 进程，筛选 1ms 以上慢查询

- `mysqld\-qslower 1218 0\.1`：筛选 0\.1ms 以上的超短延迟慢查询

**参数说明**：

- \-v/\-\-verbose：开启调试日志

- \-?/\-\-help：查看帮助信息

- \-V/\-\-version：查看工具版本

## 1\.3 ucalls

**核心功能**：统计 Java、Perl、PHP、Python 等多高级语言方法调用及系统调用的次数、延迟，生成调用统计摘要，分析进程运行交互行为。

**关联工具**：javacalls、perlcalls、phpcalls、pythoncalls、rubycalls、tclcalls

**Hook 点位**：语言自定义 USDT 探针、sys\_enter、sys\_exit（tracepoint）

**使用语法**：`ucalls \[\-l \{java,perl,php,python,ruby,tcl\}\] \[\-h\] \[\-T TOP\] \[\-L\] \[\-S\] \[\-v\] \[\-m\] pid \[interval\]`

**实操示例**：

- `ucalls \-l java 185`：追踪 PID185 Java 进程方法调用，回车输出统计

- `ucalls \-l python 2020 1`：每秒输出 Python 进程调用统计

- `ucalls \-l java 185 \-S`：同时统计 Java 方法调用与系统调用

- `ucalls \-l ruby 1344 \-T 10`：展示 Top10 高频 Ruby 方法调用

**参数说明**：

- \-l/\-\-language：指定追踪语言，不填则仅追踪系统调用

- \-L/\-\-latency：统计方法执行延迟（递归调用除外）

- \-m/\-\-milliseconds：毫秒级展示延迟（默认微秒）

- \-S/\-\-syscalls：开启系统调用延迟统计（有性能开销）

- \-T/\-\-top：指定展示高频/慢调用 Top 数量

- \-v/\-\-verbose：开启调试日志

## 1\.4 uflow

**核心功能**：追踪高级语言方法的进入/退出事件，可视化输出方法调用流程图，实现轻量调试追踪。

**关联工具**：javaflow、perlflow、phpflow、pythonflow、rubyflow、tclflow

**Hook 点位**：各语言方法 entry/return 自定义 USDT 探针

**使用语法**：`uflow \[\-C CLASS\] \[\-M METHOD\] \[\-l \{java,perl,php,python,ruby,tcl\}\] pid \[\-v\]`

**实操示例**：

- `uflow \-l java 185`：追踪 PID185 Java 进程所有方法调用流程

- `uflow \-M indexOf \-l java 185`：仅追踪 indexOf 前缀方法

- `uflow \-C \&\#39;\&lt;stdin\&gt;\&\#39; \-l python 180`：仅追踪 Python REPL 定义的方法

**参数说明**：

- \-C/\-\-class：按类名前缀过滤追踪

- \-l/\-\-language：指定追踪语言

- \-M/\-\-method：按方法名前缀过滤追踪

- \-v/\-\-verbose：开启调试日志

## 1\.5 uobjnew

**核心功能**：统计 C/Java/Ruby/Tcl 语言的对象分配事件，按数量、占用内存大小排序展示高频分配对象，定位内存频繁创建问题。

**关联工具**：cobjnew、javaobjnew、rubyobjnew、tclobjnew

**Hook 点位**：libc:malloc、hotspot:object\_\_alloc、ruby/tcl 系列对象创建 USDT 探针

**使用语法**：`uobjnew \[\-h\] \[\-l \{c,java,ruby,tcl\}\] \[\-C TOP\_COUNT\] \[\-S TOP\_SIZE\] \[\-v\] pid \[interval\]`

**实操示例**：

- `uobjnew \-l java 145`：统计 Java 进程对象分配情况

- `uobjnew \-l c 2020 1`：每秒输出 C 语言 malloc 分配统计

- `uobjnew \-l ruby 6712 \-C 10`：展示 Top10 高频 Ruby 分配对象

**参数说明**：

- \-C/\-\-top\-count：按分配数量排序展示 Top 对象

- \-S/\-\-top\-size：按占用内存大小排序展示 Top 对象

- \-l/\-\-language：指定追踪语言

- \-\-interval：指定统计刷新间隔

## 1\.6 ustat

**核心功能**：采集 Java/Node/Perl/PHP/Python 等多语言进程的垃圾回收、方法调用、对象分配、线程创建、异常抛出等全维度运行时统计数据，分析进程运行状态。

**关联工具**：javastat、nodestat、perlstat、phpstat、pythonstat、rubystat、tclstat

**Hook 点位**：各语言 GC、线程、类加载、对象创建、方法调用、异常 USDT 探针

**使用语法**：`ustat \[\-l \{java,node,perl,php,python,ruby,tcl\}\] \[\-C\] \[\-S \{cload,excp,gc,method,objnew,thread\}\] \[\-r MAXROWS\] \[\-d\] \[interval \[count\]\]`

**实操示例**：

- `ustat`：默认每秒输出所有语言进程运行统计

- `ustat \-l java`：仅统计 Java 进程数据

- `ustat 5 10`：每5秒统计一次，共输出10次

**参数说明**：

- \-C/\-\-noclear：不清空屏幕输出

- \-S/\-\-sort：指定排序维度（类加载、异常、GC、方法、对象、线程）

- \-r/\-\-maxrows：最大输出行数，默认20行

- \-l/\-\-language：指定追踪语言，默认全语言

## 1\.7 uthreads

**核心功能**：追踪 C 线程、Java 线程的创建与销毁事件，监控线程生命周期变化。

**关联工具**：javathreads

**Hook 点位**：hotspot:thread\_\_start/stop、libc:pthread\_start（USDT）

**使用语法**：`uthreads \[\-h\] \[\-l \{c,java,none\}\] \[\-v\] pid`

**实操示例**：

- `uthreads \-l java 185`：追踪 Java 进程线程事件

- `uthreads \-l none 12245`：仅追踪进程 pthread 线程事件

## 1\.8 ugc

**核心功能**：监控 Node、Python、Ruby 语言的垃圾回收事件，统计 GC 耗时、标记、清扫阶段信息，分析内存回收性能。

**关联工具**：nodegc、pythongc、rubygc

**Hook 点位**：gc\_\_start、gc\_\_done、gc\_\_mark\_\_begin/end、gc\_\_sweep\_\_begin/end（USDT）

**使用语法**：`ugc \[\-v\] \[\-m\] \[\-M MSEC\] \[\-F FILTER\] \{node,python,ruby\} pid`

**实操示例**：

- `ugc \-l node 185`：监控 Node 进程 GC 事件

- `ugc \-l ruby 1344 \-m`：毫秒级展示 Ruby GC 耗时

- `ugc \-M 10 \-l node 185`：仅统计耗时10ms以上的 Node GC

## 1\.9 dbstat

**核心功能**：以直方图形式统计 MySQL、PostgreSQL 数据库查询延迟，直观展示查询性能分布。

**Hook 点位**：query\_\_start、query\_\_done（USDT/uprobe）

**使用语法**：`dbstat \[OPTION\.\.\.\] \[interval \[count\]\]`

**实操示例**：

- `dbstat postgres`：统计 PostgreSQL 查询延迟分布

- `dbstat mysql \-m 5`：仅统计5ms以上的 MySQL 查询

## 1\.10 dbslower

**核心功能**：自定义延迟阈值，抓取 MySQL、PostgreSQL 超时慢查询，精准定位低效 SQL。

**Hook 点位**：query\_\_start、query\_\_done（USDT/uprobe）

**使用语法**：`dbslower \[\-v\] \[\-p PID \[PID \.\.\.\]\] \[\-b PATH\_TO\_BINARY\] \[\-m THRESHOLD\] \{mysql,postgres\}`

**实操示例**：

- `dbslower mysql \-p 480 \-m 30`：监控480进程，抓取30ms以上MySQL慢查询

## 1\.11 bpflist

**核心功能**：查看系统当前运行的 BPF 程序、映射、挂载探针信息，排查 eBPF 工具占用与运行状态。

**Hook 点位**：无

**使用语法**：`bpflist \[\-v\]`

## 1\.12 javagc

**核心功能**：专项监控 Java 进程 GC 耗时，筛选超时 GC 事件，定位 Java 内存卡顿问题。

**Hook 点位**：hotspot:mem\_\_pool\_\_gc\_\_begin/end（USDT）

**使用语法**：`javagc \[\-\-help\] \[\-t GC time\] PID`

## 1\.13 reset\-trace

**核心功能**：重置系统 tracing 状态，关闭所有追踪探针，清理追踪资源。

**Hook 点位**：无

**使用语法**：`reset\-trace \[\-Fhqv\]`

## 1\.14 tplist

**核心功能**：列出系统所有内核 tracepoint、用户 USDT 探针及格式，用于探针发现、有效性验证，配合追踪工具使用。

**Hook 点位**：无

**使用语法**：`tplist \[\-p PID\] \[\-l LIB\] \[\-v\] \[filter\]`

# 二、系统库工具

## 2\.1 gethostlatency

**核心功能**：追踪域名解析（getaddrinfo/gethostbyname）调用延迟，诊断 DNS 查询卡顿问题。

**Hook 点位**：handle\_entry\_gethost、handle\_return\_gethost（kprobe/kretprobe）

**使用语法**：`gethostlatency \[\-h\] \[\-p PID\] \[\-l LIBC\]`

# 三、系统调用工具

## 3\.1 syscount

**核心功能**：统计全局/指定进程系统调用的调用次数、延迟，分析系统 CPU 内核态占用过高问题。

**Hook 点位**：sys\_enter、sys\_exit（tracepoint）

**使用语法**：`syscount \[OPTION\.\.\.\]`

## 3\.2 sigsnoop（killsnoop）

**核心功能**：跟踪系统所有信号发送事件，支持过滤失败信号、指定进程/信号，排查进程被杀、信号异常问题。

**Hook 点位**：kill/tkill/tgkill 系统调用、signal\_generate（tracepoint）

**使用语法**：`sigsnoop \[\-h\] \[\-x\] \[\-k\] \[\-n\] \[\-p PID\] \[\-s SIGNAL\]`

## 3\.3 execsnoop

**核心功能**：追踪 exec 系列系统调用，捕获短时瞬时进程，记录进程 PID、父 PID、启动参数，排查高频短命进程问题。

**Hook 点位**：execve/execveat 系统调用（tracepoint）

**使用语法**：`execsnoop \[\-h\] \[\-T\] \[\-t\] \[\-x\] \[\-u UID\] \[\-q\] \[\-n NAME\] \[\-l LINE\] \[\-U\] \[\-c CG\]`

## 3\.4 exitsnoop

**核心功能**：监控进程退出事件，记录进程运行时长、退出码，分析进程异常退出场景。

**Hook 点位**：sched\_process\_exit（tracepoint）

**使用语法**：`exitsnoop \[\-h\] \[\-t\] \[\-x\] \[\-p PID\] \[\-T\] \[\-c CG\]`

## 3\.5 pidpersec

**核心功能**：统计系统每秒新建进程数量，发现高频 fork 导致的性能损耗。

**Hook 点位**：sched\_process\_fork（tp\_btf、raw\_tp）

**使用语法**：`pidpersec \[\-v\]`

## 3\.6 opensnoop

**核心功能**：实时监控系统所有文件打开操作，记录进程、文件、打开结果，排查文件访问异常。

**Hook 点位**：open/openat 系统调用（tracepoint）

**使用语法**：`opensnoop \[\-h\] \[\-T\] \[\-U\] \[\-x\] \[\-P\] \[\-p PID\] \[\-t TID\] \[\-u UID\] \[\-d DURATION\] \[\-n NAME\] \[\-e\]`

## 3\.7 statsnoop

**核心功能**：跟踪 stat 系列系统调用，监控文件状态查询操作，分析文件元数据访问性能。

**Hook 点位**：statfs/newstat/statx 等系统调用（tracepoint）

**使用语法**：`statsnoop \[OPTION\.\.\.\]`

## 3\.8 syncsnoop

**核心功能**：追踪 sync 系列缓冲区刷新系统调用，分析文件系统刷盘频率与性能波动。

**Hook 点位**：sync/syncfs/fsync 等系统调用（tracepoint）

**使用语法**：`syncsnoop \[\-v\]`

## 3\.9 capable

**核心功能**：监控内核权限校验函数调用，追踪进程权限检查、特权操作，用于安全审计与权限异常排查。

**Hook 点位**：cap\_capable（kprobe/kretprobe）

**使用语法**：`capable \[\-\-help\] \[\-p PID \| \-c CG \| \-K \| \-U \| \-x\] \[\-u TYPE\]`

## 3\.10 setuids

**核心功能**：跟踪 setuid 系列权限变更系统调用，监控进程提权、用户身份切换行为。

**Hook 点位**：setuid/setfsuid/setresuid 系统调用（tracepoint）

**使用语法**：`setuids \[OPTION\.\.\.\]`

# 四、VFS 文件系统工具

## 4\.1 filetop

**核心功能**：Top 风格实时展示系统文件读写 I/O 排行，识别高频读写文件与进程。

**Hook 点位**：vfs\_read、vfs\_write（kprobe）

**使用语法**：`filetop \[\-h\] \[\-p PID\] \[interval\] \[count\]`

## 4\.2 filelife

**核心功能**：追踪短生命周期文件，监控文件快速创建、删除行为，排查临时文件频繁操作导致的性能问题。

**Hook 点位**：vfs\_create、vfs\_open、vfs\_unlink 等（kprobe）

**使用语法**：`filelife \[\-\-help\] \[\-p PID\]`

## 4\.3 funccount / vfscount

**核心功能**：统计指定内核函数、探针的调用频次，常用于统计 VFS 系列函数调用频率，分析内核函数热点。

**Hook 点位**：自定义函数探针（kprobe\.multi、tracepoint）

**使用语法**：`funccount \[\-v\] \[\-i INTERVAL\] \[\-p PID\] \[\-d DURATION\] \[\-T\] funcname`

## 4\.4 vfsstat

**核心功能**：统计系统 VFS 虚拟文件系统调用总量，整体评估文件系统负载。

**Hook 点位**：tty\_write（kprobe）

**使用语法**：`vfsstat \[OPTION\.\.\.\] \[interval \[count\]\]`

## 4\.5 cachestat

**核心功能**：统计系统 PageCache 缓存命中/未命中次数，计算缓存命中率，评估文件系统缓存效率。

**Hook 点位**：add\_to\_page\_cache\_lru、mark\_page\_accessed 等（fentry/kprobe/tracepoint）

**使用语法**：`cachestat \[\-\-help\] \[\-T\] \[interval\] \[count\]`

## 4\.6 cachetop

**核心功能**：Top 风格按进程展示 PageCache 缓存使用、命中情况，定位缓存利用率低的进程。

**Hook 点位**：页面缓存读写、脏页标记系列函数（kprobe/tracepoint）

**使用语法**：`cachetop \[OPTION\.\.\.\]`

## 4\.7 dcstat

**核心功能**：统计目录项缓存（dcache）查找命中/未命中数据，评估目录缓存性能。

**Hook 点位**：lookup\_fast、d\_lookup（fentry/kprobe）

**使用语法**：`dcstat \[OPTION\.\.\.\] \[interval \[count\]\]`

## 4\.8 dcsnoop

**核心功能**：追踪 dcache 目录缓存查找事件，重点监控缓存未命中场景，定位目录访问卡顿。

**Hook 点位**：lookup\_fast、d\_lookup（fentry/kprobe）

**使用语法**：`dcsnoop \[\-a\] \[\-T\] \[\-d DURATION\] \[\-v\] \[\-t TID\] \[\-p PID\]`

## 4\.9 mountsnoop

**核心功能**：跟踪系统 mount/umount 挂载卸载事件，记录进程、挂载命名空间，排查文件系统挂载异常。

**Hook 点位**：mount/umount 系统调用（tracepoint）

**使用语法**：`mountsnoop \[\-h\] \[\-T\] \[\-p PID\] \[\-v\]`

## 4\.10 filesnoop

**核心功能**：全量跟踪文件读写、打开、关闭、重命名、删除等操作，记录进程、文件名、操作类型。

**关联工具**：closesnoop、readsnoop

**Hook 点位**：文件操作全系系统调用（tracepoint）

**使用语法**：`filesnoop \[\-v\] \[\-T\] \[\-P\] \[\-f filename\] \[\-o OPEN\]`

## 4\.11 filegone

**核心功能**：追踪文件消失原因（删除/重命名/移动），定位文件丢失、被篡改场景。

**Hook 点位**：unlink/rmdir/rename 系列系统调用（tracepoint）

**使用语法**：`filegone \[\-h\] \[\-p PID\] \[\-v\]`

## 4\.12 icstat

**核心功能**：统计 inode 缓存命中情况，分析文件元数据缓存性能。

**Hook 点位**：find\_inode\_fast（kretprobe）

**使用语法**：`icstat \[\-h\] \[\-v\]`

## 4\.13 writeback

**核心功能**：跟踪文件系统脏页回写事件，监控内核刷盘行为，分析 IO 抖动原因。

**Hook 点位**：writeback\_start、writeback\_written（tracepoint）

**使用语法**：`writeback \[\-v\]`

## 4\.14 readahead

**核心功能**：监控文件系统预读缓存性能，统计未使用预读页面、页面缓存停留时长，排查预读失效问题。

**Hook 点位**：do\_page\_cache\_ra、mark\_page\_accessed 等（fentry/kprobe）

**使用语法**：`readahead \[\-\-help\] \[\-d DURATION\]`

## 4\.15 adaptive\-readahead

**核心功能**：监控系统自适应 IO 预读机制，追踪预读大小动态调整行为，优化磁盘预读策略。

**Hook 点位**：page\_cache\_ra\_unbounded、\_\_do\_page\_cache\_readahead（kprobe）

**使用语法**：`adaptive\-readahead \[\-d disk\]`

# 五、Sockets 套接字工具

## 5\.1 sofdsnoop

**核心功能**：追踪 Unix 套接字传递的文件描述符（FD），记录进程、收发操作、FD 对应文件信息。

**Hook 点位**：\_\_scm\_send、scm\_detach\_fds、sendmsg、recvmsg（kprobe/kretprobe）

**使用语法**：`sofdsnoop \[OPTION\.\.\.\]`

# 六、调度器工具

## 6\.1 cpudist

**核心功能**：直方图统计任务 CPU 运行/离线时间分布，分析 CPU 调度负载特征。

**Hook 点位**：sched\_switch（tp\_btf、raw\_tp）

**使用语法**：`cpudist \[\-\-help\] \[\-O\] \[\-T\] \[\-m\] \[\-P\] \[\-L\] \[\-p PID\] \[interval\] \[count\] \[\-c CG\]`

## 6\.2 cpuwalk

**核心功能**：采样 CPU 运行状态，统计各 CPU 核心负载分布，排查 CPU 负载不均衡问题。

**Hook 点位**：sec\(perf\_event\)

**使用语法**：`cpuwalk \[\-v\] \[\-f FREQUENCY\]`

## 6\.3 runqueue\-latency

**核心功能**：直方图统计进程运行队列等待延迟，定位调度延迟过高、进程卡顿问题。

**Hook 点位**：sched\_wakeup、sched\_switch（tp\_btf、raw\_tp）

**使用语法**：`runqlat \[\-\-help\] \[\-T\] \[\-m\]`

*其余调度器工具（runqlen、runqslower、offcputime、wakeuptime、offwaketime、softirqs）功能一致，均为调度队列、CPU 离线、唤醒延迟、软中断统计，用法与同类工具对齐*

# 七、文件系统专项工具

## 7\.1 fsdist

**核心功能**：直方图统计 btrfs/ext4/nfs/xfs/zfs/bcachefs 各类文件系统操作延迟分布。

**子工具**：btrfsdist、ext4dist、nfsdist、xfsdist、zfsdist、bcachefsdist

## 7\.2 fsslower

**核心功能**：筛选各类文件系统的慢操作，自定义延迟阈值，定位文件系统卡顿。

**子工具**：btrfsslower、ext4slower、nfsslower、xfsslower、bcachefs

# 八、网络协议栈工具

*核心覆盖：TCP 连接、流量、延迟、丢包、重传、状态变更、端口监听、套接字绑定全场景排查*

## 8\.1 tcpstates

**核心功能**：监控 TCP 连接全状态变更，统计各状态停留时长，排查连接异常断开、僵死连接问题。

**Hook 点位**：inet\_sock\_set\_state（tp\_btf、raw\_tp）

## 8\.2 tcprtt

**核心功能**：直方图统计 TCP 往返延迟（RTT），区分进程延迟与物理网络延迟，定位网络卡顿根因。

**Hook 点位**：tcp\_rcv\_established（fentry、kprobe）

## 8\.3 tcprst

**核心功能**：监控内核 TCP RST 重置事件，抓取调用栈，快速定位连接强制断开原因。

**Hook 点位**：tcp\_send\_active\_reset、tcp\_v4\_send\_reset、tcp\_reset（kprobe）

## 8\.4 tcpsynbl

**核心功能**：统计 TCP SYN 队列积压大小，监控队列饱和度，预防 SYN 溢出、连接丢弃问题。

**Hook 点位**：tcp\_v4\_syn\_recv\_sock、tcp\_v6\_sync\_recv\_sock（kprobe、fentry）

## 8\.5 bindsnoop

**核心功能**：追踪 IPv4/IPv6 端口绑定系统调用，记录进程、端口、套接字选项，排查端口占用、绑定失败问题。

**Hook 点位**：inet\_bind、inet6\_bind（kprobe、kretprobe）

*其余网络工具（tcptop、tcplife、tcpconnect、tcpdrop、tcppktlat 等）分别实现网络流量排行、连接生命周期、丢包、包延迟等专项监控*

# 九、Volume Manager 工具

## 9\.1 mdflush

**核心功能**：追踪 Linux MD 软阵列刷盘事件，监控阵列数据同步、刷盘性能。

**Hook 点位**：md\_flush\_request（fentry、kprobe）

# 十、虚拟内存工具

## 10\.1 slabratetop

**核心功能**：Top 风格展示内核 SLAB/SLUB 内存分配速率、占用大小，排查内核内存泄漏、高频分配问题。

**Hook 点位**：kmem\_cache\_alloc（kprobe）

## 10\.2 oomkill

**核心功能**：实时监控系统 OOM 内存溢出杀死进程事件，记录被杀进程信息，定位内存过载问题。

> （注：文档部分内容可能由 AI 生成）
