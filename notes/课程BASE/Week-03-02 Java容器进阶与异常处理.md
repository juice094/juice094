---
title: Week-03-02 Java容器进阶与异常处理
date: 2026-08-12
category: 笔记
tags:
  - 课程
  - java/集合
mastered:
---
> **学习主线**：Queue/Deque/Stack → Iterator → 泛型 → 比较器 → 工具类 → 迭代与并发容器 → Java 异常处理 → 考前速查。每节遵循 **知识点 → 伪代码 → 代码示例 → 源码层面** 四层结构。
---

## 一、Queue、Deque 与 Stack

### 1.1 Queue(队列)

#### 知识点

- **先进先出(FIFO)**，队尾进、队首出。
- **两组方法**：失败时抛出异常(`add/remove/element`)或返回特殊值(`offer/poll/peek`)。推荐后者。

#### ![[Java容器-知识-BASE#Queue / Deque 方法全景速查]]

#### 代码示例

```java
import java.util.*;

public class QueueDemo {
    public static void main(String[] args) {
        Queue<String> queue = new ArrayDeque<>();
        queue.offer("First");
        queue.offer("Second");
        queue.offer("Third");
        System.out.println("队头: " + queue.peek()); // First
        System.out.println("出队: " + queue.poll()); // First
        System.out.println("剩余: " + queue);

        // 优先级队列(小顶堆)
        Queue<Integer> pq = new PriorityQueue<>();
        pq.offer(5); pq.offer(1); pq.offer(3);
        System.out.print("优先级出队: ");
        while (!pq.isEmpty()) {
            System.out.print(pq.poll() + " "); // 1 3 5
        }
        System.out.println();
    }
}
```

### 1.2 Deque(双端队列)

#### 知识点

- 支持在头尾两端插入、删除、访问。
- **栈操作**：`push/pop/peek` 等价于头部操作。
- **推荐实现**：`ArrayDeque`(高性能，不允许 null)；`LinkedList` 作为备选(允许 null)。

#### 代码示例

```java
Deque<String> deque = new ArrayDeque<>();
deque.offerFirst("Left");
deque.offerLast("Right");
deque.offerFirst("New Left");
System.out.println("Deque: " + deque); // [New Left, Left, Right]

// 作为栈
Deque<Integer> stack = new ArrayDeque<>();
stack.push(10);
stack.push(20);
stack.push(30);
System.out.println("栈顶弹出: " + stack.pop()); // 30
System.out.println("栈顶窥视: " + stack.peek()); // 20

// 反向遍历
Iterator<Integer> desc = stack.descendingIterator();
while (desc.hasNext()) {
    System.out.print(desc.next() + " "); // 20 10
}
```

### 1.3 Stack(遗留)

- `java.util.Stack` 继承自 `Vector`，线程同步，性能差，已过时。
- **现代替代**：使用 `Deque` 接口(如 `ArrayDeque`)实现 LIFO。

```java
// ❌ 不推荐
Stack<String> s = new Stack<>();
// ✅ 推荐
Deque<String> stack = new ArrayDeque<>();
stack.push("first");
stack.pop();
```

---

## 二、Iterator 与 Iterable

### 知识点

- **Iterator**：统一遍历接口，支持 `hasNext()`、`next()`、`remove()`(可选)。
- **增强 for 循环**：语法糖，底层使用 Iterator。
- **ListIterator**：`List` 专用，支持双向遍历、添加、替换。
- **并发修改**：迭代时直接修改集合会抛 `ConcurrentModificationException`，应使用迭代器的 `remove()`。

### 伪代码

```text
1. 获取迭代器：Iterator<E> it = collection.iterator();
2. 循环 while (it.hasNext()) { E e = it.next(); ... }
3. 安全删除：it.remove();
```

### 代码示例

```java
import java.util.*;

public class IteratorDemo {
    public static void main(String[] args) {
        List<String> list = new ArrayList<>(Arrays.asList("A", "B", "C", "D"));

        // 普通 Iterator 删除
        Iterator<String> it = list.iterator();
        while (it.hasNext()) {
            String s = it.next();
            if (s.equals("B")) it.remove();
        }
        System.out.println("删除 B 后: " + list); // [A, C, D]

        // ListIterator 双向
        ListIterator<String> lit = list.listIterator();
        System.out.print("正向: ");
        while (lit.hasNext()) System.out.print(lit.next() + " ");
        System.out.print("\n反向: ");
        while (lit.hasPrevious()) System.out.print(lit.previous() + " ");
        System.out.println();

        // forEachRemaining
        list.iterator().forEachRemaining(e -> System.out.print(e + " "));
    }
}
```

---

## 三、泛型(Generics)

### 知识点

- **泛型**：编译时类型安全检查，消除强制类型转换，提高代码复用性。
- **泛型类**：`class Box<T> { private T item; ... }`
- **泛型方法**：在返回类型前声明类型参数，如 `public static <E> void print(E[] arr)`
- **有界类型参数**：`<T extends Comparable<T>>` 限定上界。
- **类型擦除**：编译后泛型信息被擦除，运行时无泛型类型。
- **限制**：不能使用基本类型(需包装类)，不能创建泛型数组。
- **通配符**：`?`、`? extends T`、`? super T`。

### 代码示例

```java
import java.util.*;

public class GenericsDemo {
    public static <E> void printArray(E[] arr) {
        for (E e : arr) System.out.print(e + " ");
        System.out.println();
    }

    public static <T extends Comparable<T>> T maximum(T x, T y, T z) {
        T max = x;
        if (y.compareTo(max) > 0) max = y;
        if (z.compareTo(max) > 0) max = z;
        return max;
    }

    public static void main(String[] args) {
        Box<Integer> intBox = new Box<>();
        intBox.set(123);
        System.out.println("Box 内容: " + intBox.get());

        printArray(new Integer[]{1, 2, 3});
        System.out.println("最大值: " + maximum(3, 5, 4));

        List<Integer> numList = Arrays.asList(10, 20, 30);
        printList(numList);
    }

    public static void printList(List<?> list) {
        for (Object o : list) System.out.print(o + " ");
        System.out.println();
    }
}

class Box<T> {
    private T content;
    public void set(T content) { this.content = content; }
    public T get() { return content; }
}
```

---

## 四、Comparable / Comparator

> 排序容器（TreeSet / TreeMap）和 `Collections.sort` 都需要比较逻辑。Comparable 是内部自然序，Comparator 是外部策略。

#### ![[Java容器-知识-BASE#比较视角：Comparable vs Comparator]]

## 五、集合工具类

#### ![[Java容器-知识-BASE#Collections 工具方法速查]]

#### ![[Java容器-知识-BASE#Arrays 工具方法速查]]

## 六、迭代与并发

#### ![[Java容器-知识-BASE#集合遍历方式速查]]

#### ![[Java容器-知识-BASE#比较视角：fail-fast vs fail-safe]]

#### ![[Java容器-知识-BASE#并发容器选型速查]]

> **Week-03 容器口诀**：List 可重复 Array 查快 Linked 改快；Set 去重 Hash 快 Linked 保序 Tree 排序；Map 键值对同理；并发别用 Hashtable，ConcurrentHashMap 是首选；Stack 已死 ArrayDeque 替代。

---

## 七、Java 异常处理

> 异常处理与容器工具类共同构成 Java SE 进阶主题。掌握“概念 → 机制 → 实践 → 原理”四层结构。

#### ![[Java容器-知识-BASE#异常设计空间速查]]

![[assets/canvas/Week04-异常体系.canvas]]

>本指南综合了多份权威教程及实际项目代码，以 **概念 → 机制 → 实践 → 原理** 的脉络，系统梳理 Java 异常处理的核心知识，并融合自定义异常、资源管理、异常链、最佳实践等关键内容，形成一份可直接用于开发与学习的参考文档。

---
### 一、异常概述

#### 1.1 什么是异常
异常（Exception）是程序在编译或运行阶段出现的非预期事件，它会中断当前线程的正常执行。若不处理，程序将提前终止。因此，对可预见的异常必须提供处理方案，以保证业务主流程的连续性，并为审计和运维提供日志信息。

##### ![[Java容器-知识-BASE#异常设计空间速查]]

### 二、异常处理机制

##### ![[Java容器-知识-BASE#异常处理关键字与结构速查]]

#### 2.2 try-catch-finally 基本结构
```java
try {
    // 可能抛出异常的代码
} catch (IOException | SQLException e) {      // 多重捕获（Java 7+）
    // 处理同类异常（变量 e 为隐式 final）
} catch (Exception e) {                       // 兜底捕获（放在最后）
    // 处理其他异常
} finally {
    // 总是执行（可选）
}
```
**规则**：
- `try` 后必须至少有 1 个 `catch` 或 1 个 `finally`。
- `catch` 顺序 **子类在前，父类在后**，否则子类永远无法执行。
- `finally` 在 `try` 或 `catch` 中有 `return` 时，也会在 `return` 前执行（除非 `System.exit()`）。

##### 笔试真题：try-finally 返回值

```java
static int test() {
    int x = 1;
    try {
        return x;  // 返回值已确定为 1
    } finally {
        x = 2;
        System.out.print("f");
    }
}
// 输出：f1
// 原因：finally 修改 x 不影响 try 中已缓存的返回值
```

> 口诀：**return 先缓存，finally 后执行；基本类型值已定格，引用类型地址不变内容可变**。

#### 2.3 示例：基础捕获与处理
```java
public class TryCatchDemo {
    public static void main(String[] args) {
        String str = null;
        int[] arr = new int[3];

        try {
            System.out.println(str.hashCode());  // 可能 NullPointerException
            arr[5] = 3;                          // 若上一行抛异常，本行不执行
        } catch (NullPointerException | ArithmeticException e) {
            System.err.println("捕获运行时异常: " + e.getClass().getSimpleName());
            str = "";   // 修复对象，供后续使用
        } catch (ArrayIndexOutOfBoundsException e) {
            System.err.println("数组越界: " + e.getMessage());
        } catch (Exception e) {
            System.err.println("其他异常: ");
            e.printStackTrace();   // 调试输出
        } finally {
            System.out.println("finally 块执行");
        }

        System.out.println("str 是否为空? " + (str == null));
    }
}
```

---

### 三、声明与抛出异常（throws / throw）

#### 3.1 throws：声明异常
若方法内可能抛出受检异常但不想处理，可使用 `throws` 将异常交给调用者。
```java
public void readFile(String path) throws IOException {
    // 可能抛出 IOException
}
```

#### 3.2 throw：主动抛出
在方法内部使用 `throw` 手动抛出异常对象（受检或非受检）。
```java
public void validateAge(int age) {
    if (age < 0) {
        throw new IllegalArgumentException("年龄不能为负");
    }
}
```

#### 3.3 代码示例（结合用户代码）
```java
// 自定义受检异常
class MyException extends Exception {
    public MyException(String message) {
        super(message);
    }
    // 其余构造器省略...
}

// 自定义运行时异常
class MyRuntimeException extends RuntimeException {
    public MyRuntimeException(String message) {
        super(message);
    }
}

// 业务类
public class Person {
    // throws 声明可能抛出 MyException
    public void eat(String food) throws MyException {
        if ("螺纹钢".equals(food)) {
            throw new MyException("哪个傻福给我一盘螺纹钢");
        }
        System.out.println("我准备吃：" + food);
    }

    // 运行时异常不需声明（自动向上传播）
    public void run(int km) {
        if (km > 90) {
            throw new MyRuntimeException("跑 " + km + " 公里？你跑一个试试");
        }
        System.out.println("好！锻炼身体");
    }
}

// 调用方处理
public class Test {
    public static void main(String[] args) {
        Person p = new Person();
        try {
            p.eat("螺纹钢");
        } catch (MyException e) {
            e.printStackTrace();      // 生产环境建议使用日志框架
        }

        p.run(800);   // 抛出运行时异常，若不处理，程序中断
    }
}
```

---

### 四、自定义异常

#### 4.1 设计要点
- 继承 `Exception`（受检）或 `RuntimeException`（非受检）。
- 提供多个构造器，便于携带消息、原因（`cause`）。
- 可添加业务字段（如错误码）。
- 避免过度设计，按业务领域划分异常类型。

#### 4.2 完整示例（含错误码）
```java
public class BusinessException extends RuntimeException {
    private final String errorCode;

    public BusinessException(String errorCode, String message) {
        super(message);
        this.errorCode = errorCode;
    }

    public BusinessException(String errorCode, String message, Throwable cause) {
        super(message, cause);
        this.errorCode = errorCode;
    }

    public String getErrorCode() {
        return errorCode;
    }
}
```

#### 4.3 用户代码分析
用户定义的 `MyException` 直接继承 `Throwable`，虽可行，但标准做法是继承 `Exception`（受检）或 `RuntimeException`（非受检）。`MyRuntimeException` 继承 `RuntimeException` 正确。  
**优化建议**：
- `MyException` 改为 `extends Exception`。
- 增加包含错误码的构造器。
- 使用 `Objects.requireNonNull` 或 `String.equals` 避免 NPE。

---

### 五、异常链（Exception Chaining）

在捕获底层异常后，包装成上层异常并保留原始原因，便于追踪根因。
```java
try {
    // 底层操作
} catch (SQLException e) {
    throw new BusinessException("查询失败", e);   // 保留 cause
}
```
通过 `getCause()` 可获取原始异常。

---

### 六、try-with-resources（Java 7+）

自动关闭实现了 `AutoCloseable` 的资源（流、连接等），代码简洁安全。
```java
try (BufferedReader reader = new BufferedReader(new FileReader("data.txt"))) {
    System.out.println(reader.readLine());
} catch (IOException e) {
    // 处理异常
}
// 无需 finally，自动关闭
```
**注意**：
- 多个资源用分号分隔，关闭顺序为声明逆序。
- 可单独使用（不带 `catch` 或 `finally`），但异常需由调用方处理。

---

### 七、finally 与资源释放（传统方式）

若使用旧式 `finally`，需注意在关闭资源时捕获可能抛出的异常，避免掩盖主异常。
```java
BufferedReader reader = null;
try {
    reader = new BufferedReader(new FileReader("data.txt"));
    // ...
} catch (IOException e) {
    // 处理
} finally {
    if (reader != null) {
        try {
            reader.close();
        } catch (IOException e) {
            // 记录日志，不抛出（避免覆盖主异常）
        }
    }
}
```

---

### 八、深入源码与底层原理

#### 8.1 Throwable 核心结构
```java
public class Throwable implements Serializable {
    private String detailMessage;
    private Throwable cause = this;
    private transient Object backtrace;   // JVM 填充

    public synchronized Throwable fillInStackTrace() {
        // native 方法，记录调用栈
        return this;
    }

    public StackTraceElement[] getStackTrace() { /* ... */ }
}
```
- `fillInStackTrace()` 是性能开销点，异常创建时自动调用。
- 若不需要栈轨迹（极少场景），可重写此方法（不推荐）。

#### 8.2 JVM 异常表（Exception Table）
编译后 `.class` 文件包含异常表，结构如下：
```
Exception table:
from  to  target  type
0     10  15      java/lang/NullPointerException
0     10  25      java/lang/ArrayIndexOutOfBoundsException
15    20  25      any
```
- `from~to` 表示 try 块字节码范围。
- `target` 是 catch 块入口偏移。
- `type` 指定异常类，`any` 表示 finally。
发生异常时，JVM 遍历异常表匹配类型，跳转到对应 `target`。

#### 8.3 finally 的实现机制
`finally` 块在编译后会被复制到：
- try 块正常结束处
- 每个 catch 块结束处
- 异常被重新抛出之前

因此绝大多数情况下 `finally` 会执行（`System.exit()` 或 JVM 崩溃除外）。

---

> **异常处理口诀**：Error 严重不用抓，受检异常必须抓；throw 抛 throws 声明，try-with 自动关；finally 不放 return，子类异常放前面。

---

### 十二、总结

- 异常分为 **Error**（不可恢复）、**受检异常**（强制处理）、**运行时异常**（可选处理）。
- 处理方式：`try-catch-finally`、`throws`、`throw`，以及 `try-with-resources`。
- 自定义异常应继承 `Exception` 或 `RuntimeException`，并提供丰富构造器。
- 异常链、资源管理和日志记录是健壮性的关键。
- JVM 通过异常表实现跳转，`finally` 通过代码复制实现“总是执行”。
- 核心原则：**捕获可处理的异常，传递不可处理的，记录一切可诊断信息**。

> 异常处理是 Java 程序健壮性的基石。合理设计异常策略，结合日志与监控，能显著提升系统的稳定性和可维护性。

---

*本指南整合自多份权威教程及实际项目经验，所有示例均可直接运行，适用于日常开发与面试复习。*

## 补充：Gray 2026-08-24 问答索引

| 主题 | 入口 |
| :--- | :--- |
| 红黑树 | [[2026-08-24 问答主题索引\|Q14 红黑树]] |

---

## 八、考前速查与口诀

> 考前 10 分钟集中回顾容器高频考点与异常处理核心口诀。

#### ![[Java容器-知识-BASE#容器考前 10 分钟速记卡]]

#### ![[Java容器-知识-BASE#容器高频面试题速答]]

#### ![[Java容器-知识-BASE#容器算法典型应用速查]]

#### ![[Java容器-知识-BASE#异常处理关键字与结构速查]]

#### ![[Java容器-知识-BASE#常见异常与类别速查]]

#### ![[Java容器-知识-BASE#异常处理最佳实践速查]]

#### ![[Java容器-知识-BASE#比较视角与速查总表（Java 容器）]]

#### ![[Java容器-知识-BASE#比较视角与速查总表（Java 异常）]]

#### ![[Java容器-知识-BASE#容器总复习口诀]]

> **异常处理口诀**：Error 严重不用抓，受检异常必须抓；throw 抛 throws 声明，try-with 自动关；finally 不放 return，子类异常放前面。

> **Week-03 容器口诀**：List 可重复 Array 查快 Linked 改快；Set 去重 Hash 快 Linked 保序 Tree 排序；Map 键值对同理；并发别用 Hashtable，ConcurrentHashMap 是首选；Stack 已死 ArrayDeque 替代。
