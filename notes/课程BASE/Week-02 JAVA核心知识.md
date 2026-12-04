---
title: Week-02 JAVA 核心知识
date: 2026-08-12
category: 笔记
tags:
  - 课程
  - java
mastered:
---
> **整理说明**：本版将“类型系统与内存模型”置于首位，作为所有面向对象概念的基础；访问控制独立成章；三大特征与抽象/接口分层递进；常用类与容器按实用性排列。每节采用“知识点→伪代码→示例→底层”四段式，辅以口诀，便于手写练习与面试突击。
---
## 模块一：Java 类型系统与内存模型

### 1.1 知识点
- **强类型语言**：所有变量必须声明类型，编译期检查。
- **类型分类**：
  - **基本类型（8种）**：`byte, short, int, long, float, double, char, boolean`，值直接存储在栈（局部变量）或堆（实例变量）。
  - **引用类型**：类、接口、数组、枚举，栈存地址（引用），堆存对象实体。
- **JVM 内存结构（重点）**：

#### ![[Java基础-知识-BASE#JVM 内存区域]]

> **核心**：方法代码（静态&动态）全部在元空间（非堆），**不在堆里**。堆里的对象只存字段数据和对象头。

- **对象在堆中的内存布局（HotSpot 64 位）**：
  - **对象头**（Mark Word 8B + Klass Pointer 4B 压缩）→ 哈希码、GC年龄、锁状态。
  - **实例数据**（成员变量）。
  - **对齐填充**（Padding）→ 保证 8 字节倍数。
  - 空 `Object` 实例大小：**16 字节**（8 + 4 + 对齐 4）。

### 1.2 伪代码（对象创建流程）
```
1. 类加载检查（类是否已加载）
2. 堆中分配内存（指针碰撞或空闲列表）
3. 内存初始化为零值
4. 设置对象头（哈希码、GC年龄、类元数据指针）
5. 执行构造方法（<init>）
6. 返回引用地址给栈变量
```

### 1.3 代码示例
```java
int age = 18;                 // 基本类型：值在栈中
String name = "张三";          // 引用类型：栈存地址，堆存字符串对象
int[] arr = new int[3];       // 数组对象在堆，arr存首地址
Student s = new Student();    // s存Student对象的地址
```

### 1.4 底层机制
- HotSpot 对象创建：`InstanceKlass` 描述类元信息，`CollectedHeap` 分配内存。
- 栈帧结构：局部变量表（索引0为this），操作数栈，动态链接，返回地址。
- 垃圾回收可达性分析：从 GC Roots（栈引用、静态变量等）出发。

> **口诀**：基本栈中放，引用堆中藏，对象头里有文章，GC Roots 定存亡。

### 1.5 四种引用类型（笔试深挖）

#### ![[Java基础-知识-BASE#四种引用类型速查]]

### 1.6 深拷贝 vs 浅拷贝（笔试深挖）

#### ![[Java基础-知识-BASE#比较视角：深拷贝 vs 浅拷贝]]

---

## 模块二：类与对象

### 2.1 知识点
- **类**：模具/蓝图，包含属性（成员变量）和行为（方法）。
- **对象**：类的实例，在堆中独立存在。
- **成员变量 vs 局部变量**：
  - 成员变量有默认值（0/false/null），作用域全类。
  - 局部变量无默认值，必须显式赋值，作用域在方法内。
- **构造方法**：与类同名，无返回值，用于初始化对象，可重载。
- **`this`**：当前对象的引用，用于区分成员与形参，也可调用其他构造器（`this(...)`）。

### 2.4 底层机制
- 构造方法编译后为 `<init>`，通过 `invokespecial` 调用。
- `this` 是隐式参数，在局部变量表索引0。
- 成员变量在堆中分配，局部变量在栈帧中。

> **口诀**：类是模具对象实，构造初始化，this 指自己。

### 2.5 static 与代码块执行顺序（笔试深挖）

```text
静态代码块（类加载，只执行一次）
  → 构造代码块（每次实例化前）
  → 构造方法
```

> 静态方法不能调用非静态成员：静态方法属类，不依赖实例；非静态成员需实例化后才存在。

### 2.2 伪代码
```
定义类：
  属性（成员变量）
  构造方法（可重载，默认无参）
  普通方法（行为）

创建对象：
  类名 引用 = new 构造方法(参数);
```

### 2.3 代码示例
```java
public class Phone {
    private String brand;      // 成员变量
    private int price;

    // 无参构造
    public Phone() {}
    // 有参构造
    public Phone(String brand, int price) {
        this.brand = brand;
        this.price = price;
    }

    public void call(String number) {
        System.out.println(brand + " 呼叫 " + number);
    }
}

// 使用
Phone p = new Phone("华为", 5999);
p.call("10086");
```



---

## 模块三：访问控制

### 3.1 知识点
- 四种修饰符权限（从小到大）：

#### ![[Java基础-知识-BASE#访问控制权限速查]]

- **设计原则**：属性 `private`，方法 `public`，子类扩展用 `protected`。
- **重写规则**：子类重写方法，访问权限**不能降低**（如父类 `protected`，子类只能 `protected` 或 `public`）。

### 3.2 伪代码
```
属性 → private（隐藏数据）
对外服务 → public
内部工具 → private
供子类定制 → protected
```

### 3.3 代码示例
```java
package p1;
public class Animal {
    private int age;
    String name;         // default
    protected int weight;
    public String type;
    protected void eat() {}
}

package p2;
import p1.Animal;
public class Dog extends Animal {
    public void test() {
        // age;          // 不可见
        // name;         // 不可见（跨包）
        weight = 10;     // ✅
        type = "犬科";    // ✅
        eat();           // ✅
    }
}
```

### 3.4 底层机制
- 编译期检查访问标志（ACC_PRIVATE 等）。
- `protected` 跨包访问时，JVM 验证调用者是否为子类。
- `private` 方法在字节码中不继承，子类可定义同名但非重写。

> **口诀**：private 自家，default 同包，protected 子类可跨，public 天下。

---

## 模块四：封装 · 继承 · 多态（三大特征）

### 4.1 封装（Encapsulation）

#### 知识点
- 属性私有，通过公共 getter/setter 访问，可加入校验逻辑。
- 目的是隐藏实现细节，保护数据合法性。
#### 底层机制
- 编译后 getter/setter 为普通方法，无特殊字节码。
- `private` 字段通过访问标志控制，JVM 在编译期和运行时校验访问权限。
-
> **口诀**：私有属性，公开方法，校验保安全。
#### 伪代码
```
private int age;
public void setAge(int age) {
    if (age < 0) throw new IllegalArgumentException("年龄不能为负");
    this.age = age;
}
public int getAge() { return age; }
```

### 4.2 继承（Inheritance）

#### 知识点
- 单继承（`extends`），子类继承父类非 `private` 成员。
- 构造方法不继承，子类必须通过 `super()` 调用父类构造（第一行）。
- 方法重写（`@Override`）：方法签名相同，返回类型可协变，权限≥父类，异常≤父类。

#### 底层机制
- 子类对象堆中包含父类子对象；重写方法通过虚方法表（vtable）动态分派。

> **口诀**：子承父业，单继承，构造先叫爹，重写看注解。
#### 伪代码
```
class Child extends Parent {
    Child(参数) { super(父类参数); }
    @Override 重写方法() { ... }
}
```

### 4.3 多态（Polymorphism）

#### 知识点
- 父类引用指向子类对象，调用重写方法执行子类版本（动态绑定）。
- 必要条件：继承 + 重写 + 父类引用指向子类对象。
- 编译看左边（类型），运行看右边（实际对象）。
- 向下转型需 `instanceof` 检查。

#### 伪代码
```
父类引用 = new 子类();
引用.方法() → 执行子类重写方法；
if (引用 instanceof 子类) { 子类 变量 = (子类)引用; }
```

#### 代码示例
```java
Animal a = new Dog("旺财");
a.eat(); // 旺财啃骨头
if (a instanceof Dog) {
    Dog d = (Dog) a;
    d.bark();
}
```

#### 底层机制
- 通过 vtable 查找实际方法地址，`instanceof` 检查继承链。

> **口诀**：父引用子对象，方法看子类，转型先判断。

---

## 模块五：抽象类与接口

### 5.1 知识点对比

#### ![[Java基础-知识-BASE#比较视角：抽象类 vs 接口（JDK 8+）]]

### 5.2 伪代码
```
抽象类：定义公共逻辑（具体方法） + 未完成逻辑（抽象方法）
接口：声明能力（抽象方法） + 可选默认实现（default）
```

### 5.3 代码示例
```java
// 抽象类
abstract class DatabaseTemplate {
    protected String url;
    public void connect() { System.out.println("连接 " + url); }
    public abstract void executeQuery();
}

// 接口
interface Backupable {
    void backup();   // public abstract
    default void log() { System.out.println("备份日志"); }
}

// 实现类
class MysqlDB extends DatabaseTemplate implements Backupable {
    @Override public void executeQuery() { /* MySQL查询 */ }
    @Override public void backup() { /* MySQL备份 */ }
}
```

### 5.4 底层机制
- 抽象类构造方法用于初始化父类部分，子类通过 `super` 调用。
- 接口中 `default` 方法通过 `invokeinterface` 调用，解决多实现冲突时需显式重写。
- 接口变量默认 `public static final`，编译期常量。

> **口诀**：抽象有状态，接口多能力；抽象 is-a，接口 like-a。

### 5.5 笔试深挖：接口 vs 抽象类

#### ![[Java基础-知识-BASE#比较视角：抽象类 vs 接口（JDK 8+）]]

---

## 模块六：常用类

### 6.1 字符串设计空间（String / StringBuilder / StringBuffer）

Java 字符串类由两个核心维度决定：**可变性** 与 **线程安全**。`String` 选择“不可变”换取天然线程安全与常量池复用；`StringBuilder` 与 `StringBuffer` 选择“可变”以避免频繁创建对象，再用是否加锁区分线程场景。

#### ![[Java基础-知识-BASE#比较视角：String vs StringBuilder vs StringBuffer]]
#### ![[Week02-Java 字符串继承体系.canvas]]

> 看图记忆：`CharSequence` 是统一接口；`String` 走“不可变”分支，天然线程安全且可入常量池；`AbstractStringBuilder` 走“可变”分支，下分“单线程无锁”和“多线程同步”两个实现。

#### 伪代码
```
String s = "hello";                  // 常量池
String s2 = new String("hello");     // 堆中新对象
StringBuilder sb = new StringBuilder("hello");
sb.append("world");                  // 原地修改
```

#### 代码示例
```java
String s = "hello";
s.concat("world"); // 原串不变，返回新串

StringBuilder sb = new StringBuilder("hello");
sb.append("world");

String s1 = "hi", s2 = "hi";
System.out.println(s1 == s2); // true（常量池复用）
```

#### 底层机制
- `String` 容量为 `length`；`StringBuilder`/`StringBuffer` 扩容为 `oldCapacity * 2 + 2`。
- `String.intern()` 将字符串放入常量池，后续相同字面量复用。

#### AbstractStringBuilder 常用方法

#### ![[Java基础-知识-BASE#StringBuilder / StringBuffer 常用方法速查]]

> **口诀**：String 是档案馆（改就复印），Builder 是单人工位（飞快），Buffer 是会议室（排队加锁）。
> **方法口诀**：追加 insert、删除 delete、替换 reverse、长度 capacity。

#### String 深度考点（笔试深挖）

#### ![[Java基础-知识-BASE#String 深度考点速查]]

### 6.2 日期与时间（Date / Calendar / SimpleDateFormat）

#### 知识点
- **Date**：毫秒值时间戳。
- **Calendar**：抽象类，字段操作。
- **SimpleDateFormat**：格式化/解析，**线程不安全**，需同步或使用 ThreadLocal。

#### 伪代码
```
Date now = new Date();
SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
String str = sdf.format(now);
Calendar cal = Calendar.getInstance();
cal.add(Calendar.DAY_OF_MONTH, 5);
```

#### 代码示例
```java
Date now = new Date();
SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
String str = sdf.format(now);

Calendar cal = Calendar.getInstance();
cal.add(Calendar.DAY_OF_MONTH, 5);
Date future = cal.getTime();
```

#### 底层机制
- `Date` 存 long，`Calendar` 拆分字段，`SimpleDateFormat` 依赖 `Calendar` 和 `NumberFormat`。

> **口诀**：Date 存毫秒，Calendar 拆字段，SimpleDateFormat 线程不安全。

### 6.3 Math 与 Random

#### 知识点
- **Math**：静态方法（`abs, ceil, floor, random` 等）。
- **Random**：伪随机（可设种子），`SecureRandom` 安全随机。

#### 伪代码
```
int abs = Math.abs(-10);
double rand = Math.random();        // [0.0, 1.0)
int dice = new Random().nextInt(6) + 1;
```

#### 代码示例
```java
System.out.println(Math.abs(-10));          // 10
System.out.println(Math.ceil(3.2));         // 4.0
System.out.println(Math.floor(3.9));        // 3.0
int dice = new Random().nextInt(6) + 1;     // 1~6
```

#### 底层机制
- `Math.random()` 内部使用 `Random` 实例。
- `Random` 使用线性同余法生成伪随机数；`SecureRandom` 使用更安全的熵源。

> **口诀**：Math 静态直接用，Random 伪随机可种子，安全随机选 Secure。

### 6.4 包装类与自动装箱/拆箱

#### 知识点
- 8 种基本类型对应的引用类型（`Integer`、`Double` 等）。
- **自动装箱**：`Integer i = 100;` → `Integer.valueOf(100)`（缓存 -128~127）。
- **自动拆箱**：`int j = i;` → `i.intValue()`。
- 常用方法：`Integer.parseInt("123")`，`Integer.toBinaryString(10)`，位操作等。

#### 伪代码
```
Integer i = 100;        // 自动装箱
int j = i;              // 自动拆箱
int n = Integer.parseInt("123");
```

#### 代码示例
```java
Integer i1 = 100;
Integer i2 = 100;
System.out.println(i1 == i2); // true（缓存 -128~127）

Integer i3 = 200;
Integer i4 = 200;
System.out.println(i3 == i4); // false（超出缓存，新建对象）

int n = Integer.parseInt("123");
String bin = Integer.toBinaryString(10); // "1010"
```

#### 底层机制
- 自动装箱编译为 `Integer.valueOf()`，自动拆箱编译为 `intValue()`。
- `IntegerCache` 缓存 -128~127，可通过 `-XX:AutoBoxCacheMax` 调整上限。

> **口诀**：基本变对象叫装箱，对象变基本叫拆箱，缓存记住 -128 到 127。

#### 包装类缓存深挖（笔试深挖）

```java
Integer a = 100, b = 100;  // true：-128~127 在缓存池内
Integer c = 200, d = 200;  // false：超出缓存池，== 比较地址
```

> **IntegerCache 默认范围：-128 ~ 127**，可通过 `-XX:AutoBoxCacheMax` 调整上限。

### 6.5 大数（BigInteger / BigDecimal）

#### 知识点
- 不可变，用于任意精度运算。
- `BigDecimal` 构造用 `String` 避免浮点精度；除法需指定 `RoundingMode`。

#### 伪代码
```
BigDecimal bd1 = new BigDecimal("0.1");
BigDecimal bd2 = new BigDecimal("0.2");
BigDecimal sum = bd1.add(bd2);                    // 0.3
BigDecimal div = bd1.divide(bd2, RoundingMode.HALF_UP);
```

#### 代码示例
```java
BigDecimal bd1 = new BigDecimal("0.1");
BigDecimal bd2 = new BigDecimal("0.2");
System.out.println(bd1.add(bd2)); // 0.3

BigDecimal result = bd1.divide(bd2, 2, RoundingMode.HALF_UP);
```

#### 底层机制
- `BigDecimal` 内部使用 `int[]` 存储无标度值（unscaled value），`scale` 表示小数位数。
- 用 `String` 构造可精确表示十进制小数；用 `double` 构造会引入二进制浮点误差。

> **口诀**：金额用 String 构造，除法指定舍入模式。

---

## 模块七：Lambda 表达式与 Stream API

### 7.1 知识点
- Lambda 是匿名函数，必须匹配函数式接口。
- 语法：`(参数) -> { 方法体 }`，参数类型可省略，单参数可省略括号，单表达式可省略大括号和 return。
- 方法引用是 Lambda 简写：`类名::静态方法`、`实例::方法`、`类名::实例方法`、`类名::new`。
- Stream 是元素序列，支持过滤、映射、排序、聚合等操作。

### 7.2 常用函数式接口

#### ![[Java基础-知识-BASE#常用函数式接口速查]]

### 7.3 方法引用速查

#### ![[Java基础-知识-BASE#方法引用速查]]

### 7.4 Stream 核心操作：非常重要

#### ![[Java基础-知识-BASE#Stream 核心操作速查]]

### 7.5 代码示例

```java
import java.util.*;
import java.util.stream.*;

public class LambdaDemo {
    public static void main(String[] args) {
        List<String> names = Arrays.asList("alice", "bob", "charlie", "david");

        // 过滤长度 > 3，转大写，按长度排序，收集到 List
        List<String> result = names.stream()
            .filter(s -> s.length() > 3)
            .map(String::toUpperCase)
            .sorted(Comparator.comparingInt(String::length))
            .collect(Collectors.toList());

        // 求名字总长度
        int totalLen = names.stream()
            .mapToInt(String::length)
            .reduce(0, (a, b) -> a + b);

        result.forEach(System.out::println);
        System.out.println("总长度: " + totalLen);
    }
}
```

### 7.6 注意点
- Lambda 中使用的局部变量必须是 effectively final。
- Lambda 内 `this` 指向外部对象（与匿名内部类不同）。
- 优先用 `def`/命名函数处理复杂逻辑（Python 习惯），Java 中复杂逻辑也建议用命名方法 + 方法引用。

---

## 考前速查：Week-02 核心结论

#### ![[Java基础-知识-BASE#比较视角与速查总表（Java 基础）]]

---

## Lambda 表达式与 Stream API

### 知识点

- **Lambda** 是 Java 8 引入的函数式编程特性，允许把**行为（一段代码）当作参数传递**，或简化匿名内部类。
- **函数式接口**：只有一个抽象方法的接口，可用 `@FunctionalInterface` 标注。
- **Stream**：对集合进行链式流水线操作的工具，不改变源集合，支持中间操作（懒执行）和终端操作。

### 基本语法

```java
(参数列表) -> { 实现体 }
```

- 参数类型可省略（编译器推断）。
- 只有一个参数时，括号可省。
- 实现体只有一条语句时，花括号和 `return` 可省。

**对比示例（排序）：**

```java
// 传统匿名内部类
Collections.sort(list, new Comparator<String>() {
    @Override
    public int compare(String a, String b) {
        return a.length() - b.length();
    }
});

// Lambda
Collections.sort(list, (a, b) -> a.length() - b.length());
```

### 常用函数式接口

#### ![[Java基础-知识-BASE#常用函数式接口速查]]

### Stream 流水线

```java
list.stream()
    .filter(s -> s.length() > 3)   // 中间操作：过滤
    .map(String::toUpperCase)      // 中间操作：映射
    .sorted()                      // 中间操作：排序
    .forEach(System.out::println); // 终端操作：遍历
```

**核心方法速查**

#### ![[Java基础-知识-BASE#Stream 核心操作速查]]

### 方法引用

#### ![[Java基础-知识-BASE#方法引用速查]]

### Optional 结合 Lambda

```java
String result = Optional.ofNullable(someObject)
    .map(Object::toString)
    .orElse("默认值");
```

### 常见面试题

1. **Lambda 实现 Runnable**
   ```java
   new Thread(() -> System.out.println("Running...")).start();
   ```

2. **`peek` 和 `forEach` 的区别？**
   - `peek` 是**中间操作**（调试用），执行后流继续。
   - `forEach` 是**终端操作**，执行后流消费完毕。

3. **Lambda 能否修改外部局部变量？**
   - 不能。被 Lambda 引用的局部变量必须是**事实最终变量**（effectively final）。

### 典型练习

```java
List<Integer> numbers = Arrays.asList(5, 12, 3, 8, 15, 7, 10);
List<Integer> result = numbers.stream()
    .filter(n -> n > 8)
    .map(n -> n * 2)
    .sorted((a, b) -> b - a)
    .collect(Collectors.toList());
System.out.println(result); // [30, 24, 20, 14]
```

> **口诀**：Lambda 传行为，Stream 做流水；filter 筛，map 变，sorted 排，collect 收。

---

## 易混淆概念辨析

#### ![[Java基础-知识-BASE#易混淆概念辨析]]

### equals() 与 hashCode() 契约（笔试深挖）

- `equals()` 相等 → `hashCode()` **必须相等**。
- `hashCode()` 相等 → `equals()` **不一定相等**。
- **重写 equals 必须重写 hashCode**，否则 `HashMap` / `HashSet` 中相同对象会重复存储。

---

## 附录：快速记忆对比表

#### ![[Java基础-知识-BASE#快速记忆对比表]]

---

---

## 综合练习：五子棋（面向对象设计）

### 设计思路

1. **抽象成类**：把棋盘、棋子、玩家抽象为类。
2. **属性与行为**：
   - 棋盘：大小、当前落子情况、展示方法。
   - 棋子：颜色/阵营、落子位置。
   - 游戏：下棋、悔棋、判断胜负、存档、读档。
3. **核心方法**：
   - 判断输赢：横向、纵向、斜向连续 5 子。
   - 悔棋一步：参照读档逻辑，回退到上一步状态。

### 涉及技术栈

- 面向对象三大特征（封装、继承、多态）
- `BufferedReader` / `Scanner` 做输入
- 后续可扩展：网络对战、多线程、JVM 调优

> **整理完毕**：本笔记按认知路径重组，每个模块均提供“知识点→伪代码→示例→底层”完整链条，并在关键处加入口诀；文末新增“易混淆概念辨析”表，便于快速区分近似概念。适合系统性复习与面试准备。建议配合 IDE 手写代码，加深理解。祝学习顺利！

## 比较视角与速查总表（Java 基础）

#### ![[Java基础-知识-BASE#比较视角与速查总表（Java 基础）]]

---

## 补充：Gray 2026-08-24 问答索引

| 主题 | 入口 |
| :--- | :--- |
| 泛型深入 | [[2026-08-24 问答主题索引\|Q2 泛型]] |
| 类加载器 | [[2026-08-24 问答主题索引\|Q7 类加载器]] |
| 反射 | [[2026-08-24 问答主题索引\|Q8/Q9 反射]] |
| 序列化 | [[2026-08-24 问答主题索引\|Q13 序列化]] |

---
