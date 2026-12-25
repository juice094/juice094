---
title: "Java 核心知识（模块化复习）"
date: 2026-08-24
tags:
  - 复习
  - 速查
  - java
  - 微服务
---

> 从 `.archive/` 恢复（2026-09-14）。JVM/类加载/反射深挖见模块一~三，微服务与变异测试见模块五~六（库内暂无对应 BASE 表）。
> B+树、MVCC、字符串对比等与 BASE 表重叠的考点，以 SQL数据库知识-BASE、Java基础-知识-BASE 为准，此处不再同步维护。总入口：[Java后端面试总复习](<Java后端面试总复习.md>)。

好的，我已将你提供的所有笔记按“模块化记忆”的逻辑重新整理，每个模块内按 **知识点 → 伪代码（工作原理）→ 实际代码示例 → 源码/底层分析** 的顺序组织，并保留面试高频问答和记忆口诀。以下为整合后的完整复习资料。

---

# Java 核心知识模块化复习笔记

> **使用说明**：每个模块独立，可单独记忆。内部结构统一：先讲概念，再给伪代码（理解运作），后给实际代码（落地用法），最后拆解源码或底层原理。

---

## 模块一：Java 运行时内存与类加载机制

### 1.1 JVM 内存布局（堆、非堆、元空间）

| 区域 | 存储内容 | 是否堆 | 回收条件 |
|------|---------|--------|----------|
| **堆（Heap）** | 对象实例、数组、`Class` 对象、类加载器实例（除 Bootstrap） | 是 | GC 正常回收 |
| **方法区（元空间 Metaspace）** | 类的元数据（字段/方法信息、字节码、常量池）、虚表、静态变量 | 否（本地内存） | 当加载该类的 **类加载器对象** 在堆中被回收时，批量卸载 |
| **虚拟机栈/本地方法栈** | 栈帧（局部变量、操作数栈） | 否 | 线程结束释放 |
| **程序计数器** | 字节码行号 | 否 | 线程结束 |

> **核心**：方法代码（静态&动态）全部在元空间（非堆），**不在堆里**。堆里的对象只存字段数据和对象头。

---

### 1.2 对象头（Object Header）—— HotSpot 64位

每个对象在堆中的内存布局：

```
|  Mark Word (8B)  |  Klass Pointer (4B 压缩)  |  实例数据  |  对齐填充  |
```

- **Mark Word**：存储 `hashCode`、GC分代年龄、锁状态（偏向/轻量/重量级锁标志）。
- **Klass Pointer**：指向方法区中的 `Class` 对象（类的元数据）。
- 空 `Object` 实例大小：16 字节（8+4+对齐4）。

**锁升级**（无锁 → 偏向锁 → 轻量锁 → 重量锁）即通过改写 Mark Word 实现。

**伪代码（对象头结构）**：

```
// 简化版对象头（64位）
class ObjectHeader {
    uint64_t mark_word;   // 锁、hash、年龄
    uint32_t klass_ptr;   // 指向 Class 对象（压缩）
    // 数组对象另有 length
}
```

**实际查看对象布局（JOL）**：

```xml
<dependency>
    <groupId>org.openjdk.jol</groupId>
    <artifactId>jol-core</artifactId>
    <version>0.17</version>
</dependency>
```

```java
import org.openjdk.jol.info.ClassLayout;
Object obj = new Object();
System.out.println(ClassLayout.parseInstance(obj).toPrintable());
```

---

### 1.3 类加载器（ClassLoader）与双亲委派

**类加载过程**：加载（生成 `Class` 对象）→ 链接（验证、准备、解析）→ 初始化（执行 `<clinit>`）。

**双亲委派模型**：

```
Bootstrap ClassLoader（C++，加载核心库）
        ↑
Extension/Platform ClassLoader（加载 ext）
        ↑
Application ClassLoader（加载 classpath）
        ↑
自定义 ClassLoader
```

- **委派规则**：先往上委托，父加载器加载不了才自己找。
- **好处**：保证核心类（如 `java.lang.Object`）全局唯一，避免安全问题。

**破坏双亲委派的场景**：JDBC 驱动（SPI 利用线程上下文加载器）、Tomcat 热部署（每个 Webapp 有自己的加载器，优先自己）。

**类加载器与内存回收的关系**：

- 除 Bootstrap 外，所有类加载器实例本身存在 **堆** 中。
- 元空间中的类数据被其加载器引用，**只有堆中的加载器对象被 GC 回收**，元空间中对应的所有类数据才会被卸载（批量）。
- 因此 **Metaspace 内存泄漏** 的根本原因往往是堆中残留了 `ClassLoader` 对象（如 Tomcat 热部署后旧加载器未被释放）。

**伪代码（自定义类加载器）**：

```
class MyClassLoader extends ClassLoader {
    String classPath;
    findClass(name):
        byte[] data = readFile(classPath + name + ".class");
        return defineClass(name, data, 0, data.length);
}
```

**实际用法（热加载示例）**：

```java
public class HotSwap {
    public static void main(String[] args) throws Exception {
        String path = "/path/to/classes";
        MyClassLoader loader1 = new MyClassLoader(path);
        Class<?> clazz1 = loader1.loadClass("com.example.MyService");
        // 执行旧版本...

        // 修改 class 文件后，新建加载器重新加载
        MyClassLoader loader2 = new MyClassLoader(path);
        Class<?> clazz2 = loader2.loadClass("com.example.MyService");
        // 现在 clazz2 是新版本的类，与 clazz1 不同（即使全限定名相同）
    }
}
```

**源码层**：`ClassLoader.loadClass()` 先调用 `findLoadedClass()`，再委托父类，最后调 `findClass()`（模板方法模式）。

---

### 1.4 反射（Reflection）—— 基于 Class 对象的运行时操作

**获取 Class 对象的三种方式**：

```java
// 1. 对象实例
Class<?> c1 = obj.getClass();
// 2. 字面量
Class<?> c2 = Person.class;
// 3. 全限定名（最常用，会触发初始化）
Class<?> c3 = Class.forName("com.example.Person");
```

**核心 API**：`Constructor`、`Method`、`Field`。
- `setAccessible(true)`：取消访问权限检查（但若 `SecurityManager` 存在，仍可能被拦）。

**伪代码（反射动态调用）**：

```java
Class clazz = Class.forName("com.example.User");
Constructor ctor = clazz.getDeclaredConstructor(String.class, int.class);
ctor.setAccessible(true);
Object obj = ctor.newInstance("张三", 25);
Method m = clazz.getDeclaredMethod("privateMethod", String.class);
m.setAccessible(true);
m.invoke(obj, "参数");
Field f = clazz.getDeclaredField("name");
f.setAccessible(true);
f.set(obj, "李四");
```

**实际代码（Spring 内部类似做法）**：

```java
// Spring Bean 实例化（简化）
Class<?> clazz = Class.forName(beanClassName);
Constructor<?> ctor = clazz.getDeclaredConstructor();
Object bean = ctor.newInstance();
// 然后通过反射填充属性、调用 setter、应用 AOP 代理...
```

**反射性能差的原因**：
- 参数动态解析，装箱拆箱；
- JIT 无法内联；
- 访问检查开销（`setAccessible` 只是部分缓解）。
**优化**：缓存 `Method`/`Field` 对象，使用 `MethodHandles`，或生成字节码（CGLib）。

---

### 1.5 三者递进关系（完整链路）

```
.class 字节码
    ↓
类加载器（加载、链接、初始化）→ 在堆中生成 Class 对象（元数据在方法区）
    ↓
实例化对象（new / 反射）→ 对象头中的 Klass Pointer 指向该 Class 对象
    ↓
反射（通过 Class 对象获取方法/字段，动态操作）
```

> **一句话串联**：类加载器把 `.class` 变成 `Class` 对象，对象的 Klass Pointer 指回它，反射则借助 `Class` 对象实现运行时动态能力。

---

## 模块二：Java 核心类 —— 字符串体系

### 2.1 继承体系（包含关系）

```
<<interface>> CharSequence
    ↑                ↑
String          AbstractStringBuilder（抽象类）
                    ↑           ↑
               StringBuilder  StringBuffer
```

- `String` 单独实现 `CharSequence`，不可变。
- `AbstractStringBuilder` 提供可变字符序列的基础操作（增删改查反转）。
- `StringBuilder`（非线程安全）和 `StringBuffer`（线程安全，加 `synchronized`）继承自它。

---

### 2.2 String（不可变）

**特性**：任何修改都返回新 `String` 对象（常量池优化）。
**常用方法**（返回新串）：
- `concat()`、`trim()`、`split()`、`toLowerCase()`、`toUpperCase()`
- `intern()`：手动入常量池，返回池中引用
- `toCharArray()`：转为数组便于算法操作

**伪代码（concat 源码逻辑）**：

```
String concat(String str):
    char[] buf = new char[this.length + str.length];
    copy this to buf[0...];
    copy str to buf[this.length...];
    return new String(buf, true);  // 新对象
```

---

### 2.3 AbstractStringBuilder（可变仓库）

**公共方法（子类直接继承）**：

| 方法 | 作用 | 备注 |
|------|------|------|
| `append(各种类型)` | 追加 | 重载十余个，自动扩容 |
| `insert(int offset, ...)` | 插入 | 移动数组 |
| `delete(int start, int end)` | 删除区间 | 左闭右开 |
| `deleteCharAt(int index)` | 删除单字符 | |
| `replace(start, end, str)` | 替换区间 | 先删后插 |
| `reverse()` | 反转序列 | 面试算法高频 |
| `setCharAt(index, ch)` | 修改单字符 | 原地修改 |
| `setLength(newLength)` | 截断或补空 | |
| `capacity()` | 内部数组容量（非长度） | 默认 16 + 字符串长度 |

**扩容机制**：当容量不足时，新容量 = 旧容量 * 2 + 2，并将原数组复制到新数组（`Arrays.copyOf`）。

---

### 2.4 线程安全对比

- `StringBuilder`：**无锁**，单线程优先（更快）。
- `StringBuffer`：所有公开方法加 `synchronized`，多线程安全。

**记忆口诀**：
> String 是档案馆（改就复印），Builder 是单人工位（飞快），Buffer 是会议室（排队加锁）。

---

## 模块三：实体类（JavaBean）上下游体系

### 3.1 上游：从类加载到容器

- 类加载器加载字节码 → 反射创建实例 → Spring 容器管理（Bean 生命周期）。
- Spring 的 `@Component` 扫描底层就是通过类加载器扫描 classpath，反射创建对象。

**伪代码（Spring 启动过程简化）**：

```
ClassLoader loader = ...;
Class<?> clazz = loader.loadClass("com.example.User");
Constructor ctor = clazz.getDeclaredConstructor();
ctor.setAccessible(true);
Object bean = ctor.newInstance();
// 填充属性（依赖注入）、应用 BeanPostProcessor、生成代理...
```

**动态代理增强（AOP）**：

```
Object proxy = Proxy.newProxyInstance(
    clazz.getClassLoader(),
    clazz.getInterfaces(),
    (proxy, method, args) -> {
        tx.begin();       // 前置增强
        Object ret = method.invoke(target, args);
        tx.commit();      // 后置增强
        return ret;
    }
);
```

面试追问：`@Transactional` 即通过此机制实现。

---

### 3.2 自身结构（JavaBean 规范）

**三要素**：
1. 无参构造器（反射创建需要）
2. 私有属性 + `getter`/`setter`（封装）
3. 实现 `Serializable`（分布式传输）

**Lombok vs Record**：

| Lombok `@Data` | Record（Java 14+） |
|----------------|---------------------|
| 可变，有 setter | 不可变，只有 getter（无 setter） |
| 需要插件 | 语言内置 |
| 适合 Entity | 适合 DTO/VO |

**对象头内存（同模块一）**：每个实体类实例都有对象头，包含 Mark Word（锁、GC）和 Klass Pointer。

---

### 3.3 下游：常用框架操作

**ORM 映射**（JPA / MyBatis）：
- JPA：`@Entity` + `@Column` → Hibernate 生成 SQL，底层通过反射读写字段。
- MyBatis：`<resultMap>` 手动映射，同样用反射赋值。

```java
@Entity @Table(name = "t_user")
public class User {
    @Id @GeneratedValue
    private Long id;
    @Column(name = "user_name")
    private String name;
    // getter/setter
}
```

**序列化（Jackson）**：
- `ObjectMapper` 将对象与 JSON 互转，内部使用反射获取所有字段。
- `@JsonIgnore` 可排除敏感字段。

```java
ObjectMapper mapper = new ObjectMapper();
String json = mapper.writeValueAsString(user);
User obj = mapper.readValue(json, User.class);
```

**校验（Bean Validation）**：
- 注解 `@NotNull`、`@Min`、`@Email` 等，由 Spring 拦截 `@Valid` 触发校验，失败抛出异常。

**分层传输（DTO → Entity → VO）**：
- 前端入参用 DTO（校验），业务层用 Entity，返回前端用 VO（脱敏）。
- 使用 `MapStruct` 在编译期生成转换代码（比 BeanUtils 反射快 10 倍）。

**`serialVersionUID`**：
- 显式定义（`private static final long serialVersionUID = 1L;`）确保类结构变化时，只要 UID 不变，反序列化兼容。
- 不显式定义则 JVM 自动生成，类变化则 UID 变，导致 `InvalidClassException`。

---

## 模块四：数据库底层原理

### 4.1 B+树索引（MySQL InnoDB）

**核心特点**：
- 非叶子节点只存索引键和子节点指针，不存数据，一个页（16KB）可存大量键，树高通常 3 层（支持 2000万+ 行）。
- 叶子节点存完整行数据（聚簇索引）或主键值（二级索引）。
- 查询时间复杂度：`O(log_n)`，实际 2~3 次磁盘 IO。

**伪代码（B+树查找）**：

```
find(key):
    node = root
    while node is not leaf:
        child = binary_search(node.keys, key)  // 二分定位
        node = load_from_disk(child.pointer)   // 一次 IO
    return node.get(key)   // 叶子节点直接取数据
```

**实际 SQL 执行计划验证**：

```sql
EXPLAIN SELECT id, price FROM products WHERE price < 100;
-- Extra: Using index（覆盖索引，不回表，最快）

EXPLAIN SELECT * FROM products WHERE price < 100;
-- Extra: Using index condition（需要回表，额外一次主键索引查询）
```

**B+树 vs 二叉树**：二叉树高度可达 20+，造成更多 IO。

---

### 4.2 LSM树（Log-Structured Merge Tree）—— NoSQL 常用

**适用场景**：写多读少，如日志、监控数据。
**写入流程**（RocksDB）：
1. 写 WAL（顺序写磁盘，极快）→ 保证持久化
2. 写内存跳表（MemTable），有序结构
3. MemTable 满（如 64MB）→ 转成不可变 Immutable，后台刷盘成 `.sst` 文件（SSTable）
4. 多个 `.sst` 文件后台合并（Compaction），合并旧数据，删除冗余。

**伪代码**：

```
write(key, value):
    wal.append(key, value)
    memTable.put(key, value)
    if memTable.size > threshold:
        immutable = memTable
        memTable = new MemTable()
        background_flush(immutable)   // 生成 SSTable
```

**选型对比**：

| 场景 | 技术选型 | 原因 |
|------|---------|------|
| 强一致事务（订单、账户） | MySQL (B+树) | 支持 ACID，读快 |
| 海量日志/时序数据 | Elasticsearch / RocksDB | LSM 写吞吐高 |
| 热点缓存 | Redis (内存哈希) | O(1) 读 |

---

### 4.3 事务隔离级别与 MVCC（MySQL InnoDB）

**可重复读（RR）实现原理**：
- 每行数据有一个版本链（通过 undo log 串联）。
- 读操作（快照读）只读取“当前事务开始前已提交”的版本，不阻塞写操作。

**伪代码（可见性判断）**：

```
Version 链表（最新 → 最旧）
select(row, currentTrxId):
    for each version in row.versions (latest to oldest):
        if version.trx_id < currentTrxId && isCommitted(version.trx_id):
            return version.data   // 可见
    return null
```

**实际测试（读不阻塞写）**：

```sql
-- 事务 A：修改未提交
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;

-- 事务 B：读，仍看到旧值（快照读），不阻塞
BEGIN;
SELECT balance FROM accounts WHERE id = 1;  -- 旧值
```

**Spring 事务回滚**：

```java
@Transactional(rollbackFor = Exception.class)
public void transfer(from, to, amount) {
    accountDao.decrease(from, amount);
    // 若抛出异常，所有修改回滚（undo log 恢复）
    accountDao.increase(to, amount);
}
```

---

## 模块五：微服务架构核心

### 5.1 熔断降级（Circuit Breaker）

**三态机**：

```
CLOSED（关闭，正常） → 失败计数达到阈值 → OPEN（打开，直接拒绝）
OPEN → 经过 sleep window → HALF_OPEN（半开，尝试放行一次）
HALF_OPEN → 成功 → CLOSED；失败 → OPEN
```

**伪代码**：

```
callRemote(request):
    if state == OPEN and (now - lastFailureTime) < sleepWindow:
        return fallback()
    try:
        result = doRpc(request, timeout)
        if state == HALF_OPEN: state = CLOSED; failureCount = 0
        return result
    catch Exception:
        failureCount++
        if failureCount >= threshold: state = OPEN; lastFailureTime = now()
        return fallback()
```

**实际使用（Sentinel 注解）**：

```java
@SentinelResource(
    value = "getPrice",
    blockHandler = "handleBlock",   // 限流/熔断兜底
    fallback = "handleFallback"     // 异常兜底
)
public BigDecimal getPrice(Long id) {
    return remoteClient.getPrice(id);
}
public BigDecimal handleBlock(Long id, BlockException ex) {
    return new BigDecimal("99.99");  // 返回默认价格
}
```

配置文件可在 Sentinel 控制台动态配置熔断策略（如 5 秒内异常比例 > 50% 则熔断 10 秒）。

---

### 5.2 分布式事务（最终一致性）

**核心思路**：不搞强一致（2PC 锁表），用异步补偿。
**常用方案**：本地消息表 + 消息队列，或 RocketMQ 事务消息。

**RocketMQ 事务消息流程**：
1. 发送 half 消息（消费者不可见）
2. 执行本地事务（如订单落库）
3. 本地事务提交 → RocketMQ 将 half 消息变为可消费（commit）
   本地事务失败 → 回滚 half 消息
4. 下游消费消息，执行库存扣减等操作，最终一致

**伪代码**：

```
begin local transaction:
    order = insertOrder(status='PENDING')
    sendHalfMessage(topic='STOCK_DEDUCT', data=orderId)
commit

// 若支付失败，则发送补偿消息让库存回滚
```

**实际代码**（Spring + RocketMQ）：

```java
@RocketMQTransactionListener
class TransactionListenerImpl implements RocketMQLocalTransactionListener {
    @Override
    public RocketMQLocalTransactionState executeLocalTransaction(Message msg, Object arg) {
        try {
            orderDao.insert(order);   // 本地 DB 操作
            return RocketMQLocalTransactionState.COMMIT;
        } catch (Exception e) {
            return RocketMQLocalTransactionState.ROLLBACK;
        }
    }
}
```

---

## 模块六：自动化测试（变异测试）

### 6.1 传统覆盖率 vs 变异测试

- 传统覆盖率（行/分支）只能衡量“代码是否被执行”，不能衡量“测试是否能发现错误”。
- **变异测试**：自动注入代码缺陷（变异体），如把 `>` 改成 `>=`，删除 `i++`，然后将现有测试跑一遍，若测试通过，说明该变异体存活（即测试没有覆盖这个边界）。

**伪代码（变异测试闭环）**：

```
mutants = mutationTool.injectBugs(sourceCode)   // 生成多个变异体
for mutant in mutants:
    result = runAllTests(mutant)
    if result.passedAll:
        blindSpot = mutant.location   // 此处测试不足
        newTest = LLM.generateTest(盲点信息)
        addTest(newTest)
// 迭代多轮，覆盖率提升
```

---

### 6.2 实战：PITest + LLM 补测

**Maven 配置 PITest**：

```xml
<plugin>
    <groupId>org.pitest</groupId>
    <artifactId>pitest-maven</artifactId>
    <version>1.15.0</version>
    <configuration>
        <targetClasses>
            <param>com.wzq.*</param>
        </targetClasses>
        <mutators>
            <mutator>CONDITIONALS_BOUNDARY</mutator>  <!-- > 改 >= -->
            <mutator>INCREMENTS</mutator>             <!-- i++ 改 i-- -->
        </mutators>
    </configuration>
</plugin>
```

运行：`mvn test-compile org.pitest:pitest-maven:mutationCoverage`，生成报告 `target/pit-reports`，红色表示存活变异体。

**针对存活变异体，用 LLM 生成补测代码**（示例 Prompt）：

> “PITest 报告显示 `checkWin` 方法第 15 行 `if (count >= 5)` 的变异体存活，即当 count == 5 时未覆盖。请为这个边界生成一个 JUnit 测试用例。”

Agent 自动输出测试代码，人工 review 后加入工程。

**面试话术**：
> 我的下一代测试思路是：先用 AI 生成基础测试，再通过 PITest 定位盲区，再让 AI 补测，形成闭环。这比盲目追求覆盖率数字更有用，因为它精确告诉你“代码被改坏了，测试能否发现”。

---

## 附录：记忆速查卡

| 模块 | 核心关键词 | 记忆钩子 |
|------|-----------|----------|
| **JVM 内存** | 堆（实例）、元空间（代码）、类加载器对象在堆 | 代码在非堆，加载器在堆 |
| **对象头** | Mark Word（锁/年龄）、Klass Pointer（→Class） | 身份证 + 户口本 |
| **类加载器** | 双亲委派、回收依赖加载器对象 | 往上找爹，往下卸载 |
| **反射** | Class.forName、setAccessible、性能差 | 运行时透视，暴力破解 |
| **字符串** | String不可变，Builder/Buffer可变 | 档案馆 vs 草稿本 |
| **实体类** | 无参构造、getter/setter、Serializable | 三要素，贯穿上下游 |
| **B+树** | 高3层、3次IO、覆盖索引不回表 | 矮胖树，磁盘友好 |
| **LSM树** | 写WAL→内存刷盘→后台合并 | 顺序写，高吞吐 |
| **MVCC** | 版本链、快照读、不阻塞写 | undo log 串起历史 |
| **熔断** | 三态机（关→开→半开） | 自动跳闸，试探恢复 |
| **分布式事务** | 事务消息（half + commit） | 最终一致，补偿回滚 |
| **变异测试** | 注入Bug，看测试能否杀死 | 红点盲区，AI补测 |

---

以上即为全部整合内容，你可按模块逐一复习，各模块内部知识点、伪代码、实际代码、源码层依次递进，便于形成体系化记忆。面试前可重点看“记忆速查卡”快速回忆。
