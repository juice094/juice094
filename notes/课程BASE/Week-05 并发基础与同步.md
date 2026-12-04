---
title: 05-2 Week-04 并发基础与同步
date: 2026-08-12
category: 笔记
tags:
  - 课程
  - java/并发
mastered: false
---

## 模块三：多任务基础

### 0.0 单词记忆：线程的一生（打开先看这里）

> 记忆主线：**生就阻等时死**（New → Runnable → Blocked → Waiting → Timed_Waiting → Terminated）

| 阶段 | 英文 | 中文 | 触发动作 | 一句话场景 |
|:---|:---|:---|:---|:---|
| 生 | New | 新建 | `new Thread()` | 线程对象造好了，还没活 |
| 就 | Runnable | 就绪/运行 | `start()` | 排队等 CPU，抢到就跑（就绪和运行是一个状态） |
| 阻 | Blocked | 阻塞 | `synchronized` 抢锁失败 | 被堵在锁门外，等锁释放 |
| 等 | Waiting | 无限等待 | `wait()` / `join()` / `park()` | 等别人来叫醒 |
| 时 | Timed_Waiting | 限时等待 | `sleep(ms)` / `wait(timeout)` | 睡一觉，到点自己醒 |
| 死 | Terminated | 终止 | `run()` 跑完 / 异常 | 线程的一生结束 |

**关联单词（创建与控制）**：
- `Thread` 线程 / `start` 启动 / `run` 跑（任务体）/ `sleep` 睡 / `join` 加入（等别人跑完）/ `yield` 让位 / `interrupt` 打断 / `park` 停车（阻塞）/ `unpark` 发车（唤醒）
- 锁相关：`synchronized` 同步 / `lock` 锁 / `monitor` 监视器（管锁的）/ `deadlock` 死锁 / `reentrant` 可重入

> 记忆法：六状态 = 六个字"生就阻等时死"，像"增删改查"一样成组记；每个状态配一个动作（start/sleep/wait/park），动作记住状态就记住了。

> **学习建议**：本模块到模块五的内容，建议先看总览地图 [[Map-03 Java 并发核心知识体系]]，建立分层框架后再读细节。

### 3.0 Java 并发体系架构图

![[Week05-3-Java 并发体系.canvas]]

> **分层记忆口诀**：先会创线程，再会锁同步；JUC 工具做协调，并发容器管数据，线程池里复用线程。

### 3.1 进程与线程概念

#### ![[Java并发知识-BASE#比较视角：进程 vs 线程]]

> **关系**：进程包含多个线程，线程是进程内的执行流。

- 一个启动的应用程序通常对应一个进程；一个复杂应用可能包含多个进程（多个 PID）。
- 堆内存和方法区对所有线程共享；**每个线程拥有独立的栈内存和程序计数器**。
- `System.exit(code);` 终止整个 JVM 进程（所有线程），`0` 表示正常退出；非零退出码可用于标识异常场景。

**源码层面**  
- `java.lang.Process`（`ProcessBuilder` 创建本地进程）和 `java.lang.Thread` 分别代表进程和线程。  
- `Thread.start()` → `native start0()` → JVM 映射到 OS 内核线程（1:1 模型）。

---

### 3.2 Java 中创建线程的方式

#### ![[Java并发知识-BASE#比较视角：线程创建方式]]

**代码示例**  
```java
// 1. 继承 Thread
class MyThread extends Thread {
    public void run() { System.out.println("继承Thread"); }
}
new MyThread().start();

// 2. Runnable（推荐）
Runnable task = () -> System.out.println("Runnable");
new Thread(task).start();

// 3. Callable + FutureTask
FutureTask<Integer> ft = new FutureTask<>(() -> {
    Thread.sleep(1000);
    return 42;
});
new Thread(ft).start();
System.out.println(ft.get()); // 阻塞获取结果

// 4. 虚拟线程（JDK 21+）
Thread vt = Thread.startVirtualThread(() -> System.out.println("虚拟线程"));
Thread.ofVirtual().name("vt-1").start(() -> {});
```

#### Thread + lambda 显式对比（Gray 补充）

```java
// 老写法（匿名内部类）
new Thread(new Runnable() {
    @Override
    public void run() {
        System.out.println("hi");
    }
}).start();

// lambda 写法（等价，少写样板代码）
new Thread(() -> {
    System.out.println("hi");
}).start();
```

- `() -> {}` 就是 Runnable 的 `run()` 方法体
- 拼写注意：是 `Thread` 不是 `Tread`

#### 3.2.1 join() 的作用与实现

`t.join()` 表示当前线程等待线程 `t` 终止；`join(0)` 中的 `0` 表示无限期等待。如果目标线程尚未调用 `start()`，该方法会立即返回，不会等待。

```java
/**
 * 等待该线程终止。
 * 调用此方法的行为与以下调用完全相同：
 * <blockquote>
 * {@linkplain #join(long) join}{@code (0)}
 * </blockquote>
 * @throws InterruptedException
 *          如果任何线程中断了当前线程。抛出此异常时，当前线程的<i>中断状态</i>会被清除。
 */
public final void join() throws InterruptedException { join(0); }
```

> 实现提示：对于平台线程，`join(long)` 内部以 `this.isAlive()` 为条件循环调用 `this.wait()`；线程终止时会触发 `this.notifyAll()`。因此，**不要在 `Thread` 实例上自行使用 `wait/notify/notifyAll`**，以免与 JDK 内部机制冲突。

**源码层面**  
- `Thread.start()` → `start0()` JNI → 调用 OS 线程创建函数（`pthread_create` / `CreateThread`）。  
- 虚拟线程（`jdk.internal.vm.VirtualThread`）由 JVM 调度，载体线程来自 `ForkJoinPool`，阻塞时自动卸载。

---

### 3.3 线程状态迁移大表

#### ![[Java并发知识-BASE#线程 6 态迁移总表]]

**状态流转图（Mermaid）**

![[java线程生命周期图.png]]

> **核心区分**：BLOCKED 是**被动**抢锁失败；WAITING/TIMED_WAITING 是**主动**放弃 CPU 等条件。

**代码示例（状态观察）**

```java
public class StateDemo {
    public static void main(String[] args) throws Exception {
        Object lock = new Object();
        Thread t = new Thread(() -> {
            synchronized (lock) {
                try { lock.wait(); } catch (InterruptedException e) {}
            }
        });
        t.start();

        Thread t2 = new Thread(() -> {
            synchronized (lock) { /* do nothing */ }
        });
        synchronized (lock) {
            t2.start();
            Thread.sleep(100);
            System.out.println(t2.getState()); // BLOCKED
        }
    }
}
```

**源码层面**  
- `Thread.getState()` 通过 JVM 内部 `osthread` 状态映射。  
- `synchronized` 阻塞时，JVM 使用 `ObjectMonitor`，线程进入 `_EntryList`，状态为 `BLOCKED`。  
- `wait()` 进入 `_WaitSet`，状态为 `WAITING`。

> **助记口诀（Gray 补充）**：建启等睡，锁等叫停
> - 建(start) → 启 → 等(join) → 睡(sleep) → 锁(wait/notify) → 停(interrupt)
> - 与"生就阻等时死"互补：一个记状态，一个记动作

#### 3.3.1 面试高频坑点

#### ![[Java并发知识-BASE#比较视角：sleep vs wait vs yield vs join]]

---

#### 场景补充：TCP 聊天收到 bye 后写线程不退出（Gray 补充）

**问题**：TCP 聊天中，A 发 "bye" 给 B，B 收到了，但 B 的**写线程还在阻塞**（等用户输入），进程不退出。

**方案对比**：

| 方案 | 做法 | 评价 |
|:---|:---|:---|
| ① 标志位 | `volatile boolean running`，写线程每轮检查 | 简单，但**正在阻塞的 IO 不会立刻响应**，要等阻塞结束 |
| ② interrupt() | `thread.interrupt()` 发中断信号 | 对 `sleep/wait` 有效；对**阻塞的 read/write 不一定有效** |
| ③ 关 Socket（推荐） | `socket.close()` | **最可靠**：阻塞的 read/write 会立刻抛 `SocketException`，线程自然退出 |
| ④ 超时 | `socket.setSoTimeout(ms)` | 阻塞超过时间抛 `SocketTimeoutException`，定期醒来看标志位 |

**推荐组合**：
```java
// 收线程收到 bye：
running = false;        // ① 通知写线程
socket.close();         // ③ 打断阻塞的读写（关键一步）
// 读写线程 catch (SocketException e) { /* 正常退出 */ }
```

> 记忆锚点：关聊天窗口（socket.close()）比喊话（interrupt/标志位）管用——人走了，阻塞的读写自然全醒。

---

### 3.4 虚拟线程（Virtual Thread，JDK 21+）

- **轻量级用户态线程**，由 JVM 管理，不直接绑定 OS 内核线程。  
- 创建成本极低（堆栈小），可支持百万级并发。  
- **适用场景**：IO 密集型任务（阻塞时自动让出载体线程）；CPU 密集型仍推荐平台线程池。

**代码示例**  
```java
// 方式1
Thread vt = Thread.startVirtualThread(() -> System.out.println("虚拟线程"));
// 方式2
Thread vt2 = Thread.ofVirtual().name("vt-2").start(() -> System.out.println("带名称"));
// 方式3：虚拟线程池
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    executor.submit(() -> System.out.println("虚拟线程任务"));
}
```

**源码层面**  
- 虚拟线程类位于 `jdk.internal.vm.VirtualThread`，调度器为 `ForkJoinPool`（默认并行数 = CPU 核心数）。  
- 阻塞操作时自动 `yield`，从载体线程卸载，载体线程可执行其他虚拟线程。

### 3.5 线程、虚拟线程与协程的对比

#### ![[Java并发知识-BASE#比较视角：线程 vs 虚拟线程 vs 协程]]

- **CPU 轮转**：操作系统通过时钟中断分时复用，线程按时间片轮流执行，表现为“静默心跳”。
- **同步线程 vs 异步线程**：多个线程若需要协调共享资源，称为**同步**（实现难度高）；相互之间不干扰的线程称为**异步**。

### 3.6 day-4-4 线程创建与中断代码映射

`week4/day-4-4/src/main/java/com/lanou/` 下的代码演示了线程创建、优先级、`interrupt`、守护线程、`join` 等基础 API。

| 类 | 职责 | 关键概念 |
|---|---|---|
| `com.lanou.Main` | 入口类 | `new Thread(new MyTread()).start()`、`setPriority(1)`、`interrupt()`、`isDaemon()`、`join()` |
| `com.lanou.MyTask` | 实现 `Runnable` | 在 `run()` 中调用 `Thread.currentThread().interrupt()` 示例 |
| `com.lanou.MyTread` | 继承 `Thread` | 演示通过继承 `Thread` 创建线程（类名拼写为 Tread） |

> 注意：`MyTread` 内部代码存在逻辑问题（在 `run()` 里不断 `new Thread(new MyTread().currentThread().getName())` 会递归创建线程），作为学习样本应关注“继承 Thread 的方式”，而不要直接复用该实现。

### 3.7 线程“干扰”的常见误区

判断两个线程是否互相干扰，关键看它们是否**共享可变状态**，而不是看输出是否交错或时间戳是否相同。

#### ![[Java并发知识-BASE#常见并发问题速查]]

> **一句话**：输出乱 ≠ 干扰；时间戳相同 ≠ 干扰；**共享可变状态 + 无同步 = 干扰**。

---
## 模块四：多任务同步机制

### 4.1 同步/异步、并发/并行

#### ![[Java并发知识-BASE#比较视角：同步 vs 异步 vs 并发 vs 并行]]

---

### 4.2 同步机制对比大表

#### ![[Java并发知识-BASE#比较视角：synchronized vs ReentrantLock]]

> **选型口诀**：简单同步用 synchronized，高级需求用 ReentrantLock，协作等待用 wait/notify，单纯延时用 sleep。

#### 4.2.1 `synchronized` 关键字

- 悲观锁，基于 JVM 内置监视器（Monitor）。  
- **作用范围**：实例方法（锁 `this`）、静态方法（锁 `Class` 对象）、代码块（锁指定对象）。  
- **锁升级**（JDK 1.6+）：无锁 → 偏向锁 → 轻量级锁（CAS 自旋） → 重量级锁（OS 互斥量）。

**代码示例**  
```java
public class Counter {
    private int count = 0;
    public synchronized void increment() { count++; }      // 锁 this
    public void dec() {
        synchronized (this) { count--; }                   // 代码块
    }
}
```

**源码层面**  
- 字节码：同步方法有 `ACC_SYNCHRONIZED` 标志；同步代码块有 `monitorenter` / `monitorexit`。  
- 每个对象关联 `ObjectMonitor`（C++ 实现），包含 `_owner`、`_EntryList`、`_WaitSet`。  
- 锁升级：偏向锁 CAS 将对象头 Mark Word 设为线程 ID；轻量级锁 CAS 复制 Mark Word 到锁记录；重量级锁借助 OS 互斥量。

---

#### 4.2.2 `ReentrantLock` 显式锁

- `java.util.concurrent.locks.Lock`（常用 `ReentrantLock`）：显式锁，支持公平/非公平、可中断、超时尝试。  
- 需手动 `lock()` / `unlock()`（`unlock()` 必须在 `finally` 中释放）。  
- 支持多个 `Condition`，实现更灵活的等待/通知。

**代码示例**  
```java
ReentrantLock lock = new ReentrantLock(true); // 公平锁
lock.lock();
try {
    // 共享资源操作
} finally {
    lock.unlock();
}

// 尝试加锁（超时）
if (lock.tryLock(1, TimeUnit.SECONDS)) {
    try { ... } finally { lock.unlock(); }
}
```

**源码层面**  
- `ReentrantLock` 内部持有 `Sync`（继承 `AbstractQueuedSynchronizer`）。  
- `lock()` → `sync.acquire(1)`，基于 AQS 的 `state` 表示重入次数。  
- 非公平锁：`compareAndSetState(0, 1)` 直接抢锁；公平锁：检查 `hasQueuedPredecessors()`。  
- `unlock()` → `sync.release(1)`，`state` 减至 0 时释放锁并唤醒后继节点。

---

#### 4.2.3 `wait/notify` 与 `sleep` 的核心区别

#### ![[Java并发知识-BASE#比较视角：sleep vs wait vs yield vs join]]

> 注意：`wait()` / `notify()` 必须在同步块内调用，否则抛出 `IllegalMonitorStateException`。

#### 笔试深挖：wait / notify / sleep / yield / join 对比

#### ![[Java并发知识-BASE#比较视角：sleep vs wait vs yield vs join]]

> `wait/notify` 必须在 `synchronized` 块/方法内调用，否则抛 `IllegalMonitorStateException`。

### 4.3 并发核心概念速查大表

#### ![[Java并发知识-BASE#高频比较视角面试题速查]]

> **速背口诀**：进程管资源，线程管调度；并发交替跑，并行同时跑；sleep 抱锁睡，wait 放锁等；BLOCKED 门外等，WAITING 门内等。

### 4.4 生产中的常见并发问题

#### ![[Java并发知识-BASE#常见并发问题速查]]


### 4.5 day-4-4 `synchronized` 锁对象代码映射

`week4/day-4-4/src/main/java/com/lanou/sync/` 与 `com/lanou/sync/method/` 演示了**代码块锁**与**方法锁**两种用法。

| 类 | 所在包 | 锁目标 | 说明 |
|---|---|---|---|
| `com.lanou.sync.SyncFirst` | `sync` | 外部传入的 `Object mutex` | `synchronized (mutex)` 代码块锁，同一 `mutex` 对象互斥 |
| `com.lanou.sync.SyncSecond` | `sync` | 外部传入的 `Object mutex` | 在循环结束后调用 `mutex.notifyAll()` 唤醒等待线程 |
| `com.lanou.sync.method.Person` | `sync.method` | `this`（实例方法锁） | `synchronized void foo()` / `synchronized void test()` 锁的是当前 `Person` 实例 |
| `com.lanou.sync.method.FirstTestTread` | `sync.method` | 调用 `p.foo()` | 多个线程共享同一个 `Person p`，方法调用串行执行 |
| `com.lanou.sync.method.SecondTestTread` | `sync.method` | 调用 `p.test()` | 同上，与 `foo()` 互斥 |

> 核心记忆：**锁的是对象，不是代码**。`synchronized` 代码块显式指定对象；`synchronized` 实例方法隐式锁 `this`；`synchronized` 静态方法锁 `Class` 对象。

### 4.6 笔试深挖：死锁四条件与避免

#### ![[Java并发知识-BASE#死锁四条件与破坏]]

### 4.7 笔试深挖：ThreadLocal 内存泄漏

#### ![[Java并发知识-BASE#ThreadLocal 内存泄漏]]

### 4.8 笔试深挖：volatile 能保证什么？不能保证什么？

#### ![[Java并发知识-BASE#比较视角：volatile vs synchronized]]

---

## 模块五：线程池

### 5.1 线程池核心参数与拒绝策略

#### ![[Java并发知识-BASE#考前速查主表]]

> 线程池核心参数：corePoolSize / maximumPoolSize / keepAliveTime / workQueue / threadFactory / handler
> 拒绝策略：AbortPolicy（抛异常）、DiscardPolicy（静默丢弃）、DiscardOldestPolicy（丢弃最老）、CallerRunsPolicy（提交线程自己执行）

---

## 考前速查：并发基础

#### ![[Java并发知识-BASE#考前速查主表]]

#### ![[Java并发知识-BASE#高频比较视角面试题速查]]

> **考前口诀**：创建线程 Runnable，状态六态要分清；sleep 抱锁 wait 放锁，synchronized 锁对象；简单同步关键字，高级需求 ReentrantLock；死锁按序加锁，volatile 不保原子，ThreadLocal 用完 remove。

---

## 补充：Gray 2026-08-14 助学笔记

### 并发 vs 并行（一句话）

- **并发**：一个 CPU 快速切换，看起来同时做（宏观同时，微观轮流）
- **并行**：多个 CPU 真正同时做

> 复习锚点：读多不改的数据，加 `synchronized` 是一刀切，读写锁 / 乐观锁更合适。

### synchronized vs ReentrantLock（背诵表）

#### ![[Java并发知识-BASE#比较视角：synchronized vs ReentrantLock]]

> 口诀：**字节自动可重入，代码手动可公平**。

### 锁的分类全景

#### ![[Java并发知识-BASE#锁的分类全景]]

> 口诀：**公平防饿低吞吐，非公平高吞吐可能饿**。

### CAS 与 ABA

`compareAndSetState`：比较 + 交换，**原子性**（底层 native / C 实现，Unsafe 提供）。

- 先比较（C：当前值 == 期望值？）→ 再交换（S：是就替换）
- 没改效率高，改了效率最低

#### ABA 问题

线程 A 读到值是 X，处理期间被 B 改成 Y 又改回 X——A 回来一看"还是 X"，以为没人动过。

**解决：版本号**。`modCount++` / version 单调递增，A 检查版本号就知道被改过。

> 乐观锁的出口检查 = 版本号对比。线程安全容器底层也是 CAS。

### AQS 与 park/unpark（面试话术）

- **AQS**："XXX 用 AQS 实现，AQS 用 CAS 实现"
- 内部一定有个队列（prev / next / waiter），存等待线程
- `acquire`：尝试拿锁，拿不到就入队阻塞
- `park`：把线程阻塞（进入 WAITING / TIMED_WAITING）
- `unpark`：唤醒

> 面试答法：**"ReentrantLock 内部基于 AQS，AQS 用 CAS 维护同步状态，拿不到锁的线程 park 进队列，释放时 unpark 唤醒"**。

### JUC 工具速查

#### ![[Java并发知识-BASE#JUC 工具选型总表]]

### 待确认点

- "可重录锁" → 应为**可重入锁**
- "CuclicBarrier" → 应为 `CyclicBarrier`
- async/await 是 JavaScript 语法，与 Java 锁无关，疑似顺手粘贴

### Gray 2026-08-24 问答索引

| 主题 | 入口 |
| :--- | :--- |
| 死锁条件与解决 | [[2026-08-24 问答主题索引\|Q5/Q6 死锁]] |

---
