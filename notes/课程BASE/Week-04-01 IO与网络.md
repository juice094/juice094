---
title: 05-1 Week-04 IO与网络
date: 2026-08-12
category: 笔记
tags:
  - 课程
  - java/网络
mastered: false
---
## 模块一：Java I/O 操作

### 1.1 I/O 设计空间

Java I/O 不是“`File` + `Stream`”的继承树，而是一个**三维正交设计空间**：

1. **方向**：输入 / 输出
2. **数据单位**：字节 / 字符
3. **角色**：节点流（数据源） / 处理流（装饰器） / 桥接器

`方向 × 数据单位` 先得到 4 个抽象基类：`InputStream`（字节输入）、`OutputStream`（字节输出）、`Reader`（字符输入）、`Writer`（字符输出）。所有具体类都是在这四个基类之上，按“数据源”或“装饰器”角色派生出来的。

#### ![[IO网络-知识-BASE#I/O 设计空间（方向 × 数据单位）]]

- **字节流（Byte Stream）**：处理原始字节（8 bit），适合二进制数据（图片、视频、网络包），不解释编码。
- **字符流（Char Stream）**：处理 Unicode 字符（16 bit），适合文本。字符流底层仍然要读字节，只是通过 `StreamDecoder` / `StreamEncoder` 按指定字符集（UTF-8、GBK 等）做编解码。
- **字节流与字符流的关系**：二者是**互斥的数据单位维度**，一个类要么是字节流（后缀 `Stream`），要么是字符流（后缀 `Reader/Writer`），不会同时既是 `Stream` 又是 `Reader/Writer`。它们通过桥接器 `InputStreamReader` / `OutputStreamWriter` 转换。
- **节点流**：直接连接数据源，如文件、数组、字符串、管道。
- **处理流 / 装饰器**：包装节点流，增强缓冲、数据类型、序列化等功能。`FilterInputStream` / `FilterOutputStream` 是所有字节装饰器的公共基类。
- **桥接器**：`InputStreamReader` / `OutputStreamWriter` 把字节流桥接到字符流，是“字节 ↔ 字符”的转换层。
- **阻塞模式**：所有 `read()` / `write()` 均为同步阻塞，直到数据就绪或抛出异常。

#### 1.1.1 类名组合规则

Java I/O 类名不是单词任意拼接，而是按固定位置组合：

```text
[装饰/数据源] + [方向] + [数据单位后缀]

方向 + 数据单位后缀 只能是以下 4 种：
  InputStream  = 输入 + 字节
  OutputStream = 输出 + 字节
  Reader       = 输入 + 字符
  Writer       = 输出 + 字符
```

#### ![[IO网络-知识-BASE#I/O 类名拆解速查]]

![[Week04-1-Java IO 设计空间.canvas]]

> 看图记忆：先分清 **方向** 和 **数据单位**，得到 4 个基类；再叠加 **数据源**、**装饰增强**、**桥接转换** 三个角色，就能推导出 `java.io` 中绝大多数类的位置和命名规律。`FilterXxx` 是装饰器基类，`BufferedXxx` 负责缓冲，`DataXxx` 负责基本类型读写，`ObjectXxx` 负责对象序列化，`InputStreamReader` / `OutputStreamWriter` 是字节流与字符流之间的桥梁。

**操作三步**：**打开流 → 循环读/写 → 关闭流**（推荐 `try-with-resources` 自动关闭）。

**代码示例**
```java
// 字节流拷贝文件
try (FileInputStream fis = new FileInputStream("src.txt");
     FileOutputStream fos = new FileOutputStream("dst.txt")) {
    byte[] buffer = new byte[1024];
    int len;
    while ((len = fis.read(buffer)) != -1) {
        fos.write(buffer, 0, len);
    }
}

// 字符流读取文本（带缓冲）
try (BufferedReader br = new BufferedReader(new FileReader("data.txt"))) {
    String line;
    while ((line = br.readLine()) != null) {
        System.out.println(line);
    }
}
```

**源码层面**
- `FileInputStream.read(byte[])` → 本地方法 `readBytes` → OS 文件系统 API（`read` 系统调用）。
- `InputStreamReader` 使用 `StreamDecoder` 进行字符集解码。
- `BufferedReader` 内部维护 `char[] cb`（默认 8192），减少底层 `read` 调用。

---

### 1.2 文件读写操作（多版本对比）

Java 提供了多种将文件内容读入字符串的方式：

#### ![[IO网络-知识-BASE#文件读写方式对比]]

**完整代码示例**
```java
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.io.*;
import java.util.stream.Collectors;
import java.util.stream.Stream;

public class FileReadWriteDemo {

    // 方式1：Java 11+ 最简洁
    public static String readStringJava11(String filePath) throws IOException {
        Path path = Path.of(filePath);
        return Files.readString(path, StandardCharsets.UTF_8);
    }

    // 方式2：Java 8 流式处理，适合大文件
    public static String readLinesJava8(String filePath) throws IOException {
        Path path = Path.of(filePath);
        try (Stream<String> lines = Files.lines(path, StandardCharsets.UTF_8)) {
            return lines.collect(Collectors.joining(System.lineSeparator()));
        }
    }

    // 方式3：Java 7 全量字节数组
    public static String readAllBytesJava7(String filePath) throws IOException {
        Path path = Paths.get(filePath);
        byte[] bytes = Files.readAllBytes(path);
        return new String(bytes, StandardCharsets.UTF_8);
    }

    // 方式4：经典 BufferedReader
    public static String readBufferedReader(String filePath) throws IOException {
        StringBuilder sb = new StringBuilder();
        try (BufferedReader br = new BufferedReader(new FileReader(filePath))) {
            String line;
            while ((line = br.readLine()) != null) {
                sb.append(line).append(System.lineSeparator());
            }
        }
        return sb.toString();
    }

    // 写入示例
    public static void writeString(String filePath, String content) throws IOException {
        Path path = Path.of(filePath);
        Files.writeString(path, content,
                StandardOpenOption.CREATE,
                StandardOpenOption.TRUNCATE_EXISTING); // 覆盖；如需追加用 APPEND
    }
}
```

---

### 1.3 字符编码与乱码处理

#### ![[IO网络-知识-BASE#常见字符编码速查]]

**最佳实践**：始终显式指定字符集，使用 `StandardCharsets`。

```java
// 显式指定编码写入
Files.writeString(path, "你好", StandardCharsets.UTF_8);
// 显式指定编码读取
String text = Files.readString(path, StandardCharsets.UTF_8);

// 字节流手动转码
byte[] raw = Files.readAllBytes(path);
String decoded = new String(raw, StandardCharsets.UTF_8);
Files.write(path, decoded.getBytes(StandardCharsets.UTF_8));
```

**源码分析**：`InputStreamReader` 和 `OutputStreamWriter` 内部使用 `StreamDecoder`/`StreamEncoder`，委托给 `CharsetDecoder`/`CharsetEncoder`，利用堆外缓冲区提高性能，并处理非法字符替换策略。

---

### 1.4 NIO.2 文件操作（Path / Files）

Java 7 引入 NIO.2（JSR 203），提供现代化文件 API：

#### ![[IO网络-知识-BASE#NIO.2 核心 API 速查]]

**常用操作伪代码**
```java
// 路径构建
Path p = Path.of("根", "子目录", "文件.txt");          // Java 11+
Path p = Paths.get("根", "子目录", "文件.txt");        // Java 7+

// 拼接与规范化
Path full = base.resolve("child/../file.txt");
Path norm = full.normalize();   // 去除 . 和 ..

// 检查存在
boolean exists = Files.exists(path);

// 创建目录（含父目录）
Files.createDirectories(path);

// 复制文件
Files.copy(source, target, StandardCopyOption.REPLACE_EXISTING);

// 移动/重命名
Files.move(source, target, StandardCopyOption.REPLACE_EXISTING);

// 删除（非空目录需递归）
Files.delete(path);
// 递归删除目录树
try (Stream<Path> walk = Files.walk(dir)) {
    walk.sorted(Comparator.reverseOrder())  // 先删子文件
        .forEach(p -> Files.delete(p));
}

// 列出目录内容（浅层）
try (Stream<Path> list = Files.list(dir)) { ... }
// 使用 DirectoryStream 过滤
try (DirectoryStream<Path> ds = Files.newDirectoryStream(dir, "*.txt")) { ... }

// 递归遍历
try (Stream<Path> walk = Files.walk(dir, maxDepth)) { ... }
```

**完整代码示例**（含 WatchService）
```java
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.io.IOException;
import java.util.Comparator;
import java.util.stream.Stream;

public class PathOperations {

    // 创建多级目录
    public static void createDirectories(String dirPath) throws IOException {
        Path dir = Path.of(dirPath);
        Files.createDirectories(dir);
    }

    // 复制文件并保留属性
    public static void copyFile(Path source, Path target) throws IOException {
        Files.copy(source, target,
                StandardCopyOption.REPLACE_EXISTING,
                StandardCopyOption.COPY_ATTRIBUTES);
    }

    // 删除非空目录（递归）
    public static void deleteDirectoryRecursively(Path dir) throws IOException {
        if (!Files.exists(dir)) return;
        try (Stream<Path> walk = Files.walk(dir)) {
            walk.sorted(Comparator.reverseOrder())
                .forEach(p -> {
                    try {
                        Files.delete(p);
                    } catch (IOException e) {
                        throw new RuntimeException("Failed to delete " + p, e);
                    }
                });
        }
    }

    // 获取文件最后修改时间
    public static long getLastModified(Path path) throws IOException {
        return Files.getLastModifiedTime(path).toMillis();
    }

    // 遍历目录，打印所有 .java 文件
    public static void listJavaFiles(Path dir) throws IOException {
        try (Stream<Path> walk = Files.walk(dir)) {
            walk.filter(p -> p.toString().endsWith(".java"))
                .forEach(System.out::println);
        }
    }

    // 使用 WatchService 监控目录
    public static void watchDirectory(Path dir) throws IOException, InterruptedException {
        WatchService watcher = FileSystems.getDefault().newWatchService();
        dir.register(watcher,
                     StandardWatchEventKinds.ENTRY_CREATE,
                     StandardWatchEventKinds.ENTRY_MODIFY,
                     StandardWatchEventKinds.ENTRY_DELETE);
        System.out.println("Watching " + dir + " ...");
        while (true) {
            WatchKey key = watcher.take();  // 阻塞
            for (WatchEvent<?> event : key.pollEvents()) {
                Path changed = (Path) event.context();
                System.out.println(event.kind() + ": " + changed);
            }
            boolean valid = key.reset();
            if (!valid) break;
        }
    }
}
```

**内存文件系统（测试用）**
使用 Google JimFS（需依赖 `com.google.jimfs:jimfs:1.3.0`）可在内存中模拟文件系统：

```java
import com.google.common.jimfs.Configuration;
import com.google.common.jimfs.Jimfs;
import java.nio.file.FileSystem;
import java.nio.file.Files;
import java.nio.file.Path;

public class InMemoryFileSystemDemo {
    public static void main(String[] args) throws Exception {
        try (FileSystem fs = Jimfs.newFileSystem(Configuration.unix())) {
            Path temp = fs.getPath("/tmp/hello.txt");
            Files.writeString(temp, "Hello, memory!");
            String content = Files.readString(temp);
            System.out.println(content);
        }
    }
}
```
> 注意：内存文件系统内必须使用 `fileSystem.getPath()`，不可使用 `Path.of()`。

---

### 1.5 源码分析：`Files.readString` 与 `Files.walk`

#### ![[IO网络-知识-BASE#比较视角：Files.readString vs Files.walk]]

---

## 模块二：网络操作

> **图表记忆法**：网络协议状态多、时序复杂，建议把几张核心图当成“记忆锚点”。复习时先闭上眼睛回想图的形状，再补文字细节，比纯背诵效率高。详见 [[Map-11 网络协议图表记忆法]]。

### 2.1 传输层协议设计空间（TCP / UDP）

传输层协议选型由两个核心维度决定：**可靠性需求** 与 **延迟敏感度**。
TCP 用连接、确认重传、滑动窗口、拥塞控制换取可靠有序；
UDP 放弃这些，换取低延迟和高并发。

#### ![[IO网络-知识-BASE#比较视角：TCP vs UDP]]
> 现代协议往往不进行二选一，通常在 UDP 之上用应用层逻辑（QUIC、KCP、FEC）补偿可靠性。

![[Week04-1-传输层协议选型.canvas]]

**资深视角**：
- TCP 的**队头阻塞（HOL Blocking）**是原生代价：一个包丢失会阻塞后续所有包。HTTP/2 多路复用、HTTP/3 QUIC 都是解药。
- UDP 并非“完全不可靠”。在应用层配合 FEC（前向纠错）或 KCP，可换取低延迟下的可靠性。

---

### 2.2 TCP 状态机与连接生命周期

**三句话记忆**：
1. **握手**：SYN → SYN+ACK → ACK，交换初始序列号；服务端要防 SYN Flood 和 Accept 队列溢出。
2. **传输**：序列号 + 确认号 + 滑动窗口 + 拥塞窗口，构成“可靠且自适应”的字节流管道。
3. **挥手**：FIN → ACK → FIN → ACK；主动关闭方进 TIME_WAIT，被动关闭方漏调 `close()` 会堆积 CLOSE_WAIT。

#### 2.2.1 三次握手

![[assets/network/tcp-three-way-handshake.png]]

> **看图记忆**：客户端先发 SYN（我要连），服务端回 SYN+ACK（我也能连，收到没），客户端再回 ACK（收到，开始传数据）。

#### 2.2.2 四次挥手

![[assets/network/tcp-four-way-wavehand.png]]

> **看图记忆**：主动关闭方说 FIN（我不发了），对方回 ACK（知道了）；对方也说 FIN（我也不发了），主动方回 ACK（知道了），然后等 2MSL 才彻底关闭。

#### 2.2.3 完整状态机

![[assets/network/tcp-state-machine-v2.png]]

> **看图记忆**：从 CLOSED 出发，客户端走 `SYN_SENT → ESTABLISHED`，服务端走 `LISTEN → SYN_RECEIVED → ESTABLISHED`；关闭时分主动/被动两条路径，重点盯 `CLOSE_WAIT` 和 `TIME_WAIT`。

**状态机关键风险**：

#### ![[IO网络-知识-BASE#TCP 状态机关键风险]]

**源码/工具层面**：
- `ss -antp` 查看各状态连接数与进程。
- `tcpdump` + Wireshark 分析重传、零窗口、乱序。

#### 笔试高频：第三次握手 ACK 丢失怎么办？

**服务端行为**：未收到第三次 ACK 时，服务端处于 `SYN_RECEIVED` 状态，会**超时重传 SYN-ACK**；客户端收到重传的 SYN-ACK 后再次发送 ACK，最终连接正常建立。

> 关键结论：**不是直接 CLOSED，也不是 RST，而是超时重传 SYN-ACK**。

---

### 2.3 TCP 拥塞控制

拥塞控制 = 基于 ACK 的闭环速率控制系统，目标是在共享网络中“利用率最高、排队最少、丢包最少”。

**核心机制**：

#### ![[IO网络-知识-BASE#TCP 拥塞控制阶段速查]]

#### 2.3.1 慢启动与拥塞避免

![[assets/network/tcp-congestion-slow-start.png]]

> **看图记忆**：`cwnd` 从 1 开始指数爬升，到 `ssthresh` 后改线性增长。形状像“先陡坡后缓坡”。

#### 2.3.2 超时重传

![[assets/network/tcp-congestion-timeout-retransmit.png]]

> **看图记忆**：RTO 超时说明网络真的拥塞了，`ssthresh` 砍半，`cwnd` 直接掉到 1，重新慢启动。

#### 2.3.3 快速重传与快速恢复

![[assets/network/tcp-congestion-fast-recovery.png]]

> **看图记忆**：收到 3 个重复 ACK 说明只是个别包丢了，没必要等 RTO。立刻重传丢失包，`cwnd` 砍半后继续线性增长，避免窗口崩塌。

**算法演进**：

#### ![[IO网络-知识-BASE#TCP 拥塞控制算法演进]]

**生产注意**：
- 高 BDP 网络（如 10Gbps × 100ms）必须开启 TCP Window Scale、Timestamps、SACK。
- Linux 切换算法：`sysctl -w net.ipv4.tcp_congestion_control=bbr`。

---

### 2.4 Java TCP 编程

TCP 编程本质上是**服务端被动等待连接**与**客户端主动发起连接**的协同。理解二者在类、流程、线程模型上的差异，比背诵一段回示例代码更重要。

#### 2.4.1 服务端 vs 客户端对比

#### ![[IO网络-知识-BASE#比较视角：TCP 服务端 vs 客户端]]

#### 2.4.2 伪代码

```text
服务端: bind(port) → accept() 阻塞 → 获取 Socket → 读线程/写线程处理 → close
客户端: connect(ip, port) → 获取 Socket → 写请求 → 读响应 → close
```

#### 2.4.3 代码示例（TCP 回显）

```java
// 服务端：accept 后一个连接一个线程处理读写
ServerSocket server = new ServerSocket(9999);
Socket socket = server.accept();
try (BufferedReader reader = new BufferedReader(new InputStreamReader(socket.getInputStream()));
     PrintWriter writer = new PrintWriter(socket.getOutputStream(), true)) {
    String msg;
    while ((msg = reader.readLine()) != null) {
        writer.println("Echo: " + msg);
    }
}

// 客户端：一个 Socket 上先写后读
Socket socket = new Socket("127.0.0.1", 9999);
PrintWriter out = new PrintWriter(socket.getOutputStream(), true);
BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
out.println("Hello");
System.out.println(in.readLine());
```

#### 2.4.4 读线程 / 写线程协同模型

一个 TCP 连接建立后，数据是双向流动的。常见协同模式：

#### ![[IO网络-知识-BASE#TCP 读/写线程协同模型]]

#### ![[IO网络-知识-BASE#比较视角：BIO vs NIO vs AIO]]

**生产注意**：
- 必须显式设置 `connectTimeout` 和 `soTimeout`，防止慢客户端拖死线程。
- 高并发场景避免“每连接每线程”，优先使用 NIO/Selector 或虚拟线程（JDK 21+）。
- 显式设置 `ServerSocket` 的 `backlog`，默认值在高并发突发流量下容易溢出。

**源码层面**
- `ServerSocket.accept()` → `PlainSocketImpl.accept()` → 本地方法 `socketAccept` 阻塞等待。
- `Socket` 读写通过 `FileDescriptor` 操作 OS Socket 描述符。

#### 2.4.5 day-4-4 TCP 读/写线程拆分代码映射

`week4/day-4-4` 把 TCP 连接的读、写拆成两个独立 `Runnable`，避免一问一答阻塞。

#### ![[IO网络-知识-BASE#TCP 回显练习代码映射]]

> 注意：类名拼写为 `ReadThead` / `WriterThead`（源码笔误），实际语义是 Thread。生产上建议用 `try-with-resources` 关闭 `Scanner` / `PrintWriter`，并处理连接断开异常。

---

### 2.5 Java UDP 编程

UDP 没有服务端/客户端的严格区分，只有**接收端**（绑定端口等待数据）和**发送端**（向指定地址端口发送数据）。二者共用 `DatagramSocket` 和 `DatagramPacket`，但角色和流程相反。

#### 2.5.1 接收端 vs 发送端对比

#### ![[IO网络-知识-BASE#比较视角：UDP 接收端 vs 发送端]]

#### 2.5.2 代码示例

```java
// 接收端
DatagramSocket socket = new DatagramSocket(8888);
byte[] buffer = new byte[1024];
DatagramPacket packet = new DatagramPacket(buffer, buffer.length);
socket.receive(packet); // 阻塞等待
String msg = new String(packet.getData(), 0, packet.getLength());

// 发送端
DatagramSocket socket = new DatagramSocket();
byte[] data = "hello".getBytes();
DatagramPacket packet = new DatagramPacket(data, data.length, InetAddress.getByName("127.0.0.1"), 8888);
socket.send(packet);
```

**源码层面**
- `DatagramSocket.receive()` → `PlainDatagramSocketImpl.receive()` → 本地方法 `socketReceive`。
- UDP 无连接、无流量控制，应用层如需可靠传输需自己实现确认重传或引入 KCP/QUIC。

---

### 2.6 粘包/拆包问题及解决方案

- **粘包**：TCP 流式传输，多个小包被合并成一个包发送。
- **拆包**：一个大数据包被拆成多个小包发送。

#### ![[IO网络-知识-BASE#粘包/拆包解决方案]]

**生产建议**：无论使用 JSON 还是 Protobuf，消息头都应包含长度字段和版本号，为协议升级留余地。

---

## 考前速查：I/O 与网络

#### ![[IO网络-知识-BASE#I/O 与网络考前速查]]

> **考前口诀**：字节字符看后缀，节点处理分角色；三次握手四次挥，TIME_WAIT 等 2MSL；粘包拆包长度头，UDP 无连最省事。

---

## 比较视角与速查总表（Week-04 I/O 与网络）

#### ![[IO网络-知识-BASE#比较视角与速查总表（I/O 与网络）]]

> **Week-04 口诀**：字节二进制字符文，BIO 阻塞 NIO 复用 AIO 异步；HTTP 明文 HTTPS 加密；URI 标识 URL 定位。
