---
title: Week-01 JAVA 语言基础
date: 2026-08-01
category: 笔记
tags:
  - 课程
  - java
mastered:
---
> 本笔记按 **知识点 → 伪代码 → 代码示例 → 完整源码** 结构整理，每个模块独立连贯，便于模块化记忆与复习。覆盖范围：计算机原理 → Java 工作原理 → 语法基础 → 数组/字符串 → 方法 → 输入输出 → 综合案例 → 常见面试题与易错点。
---
## 模块一：计算机组成与 Java 工作原理

### 1.1 计算机核心组成

#### ![[Java基础-知识-BASE#计算机核心组成]]

**字节单位换算**
```
1 Byte = 8 bit
1 KB = 1024 Byte
1 MB = 1024 KB
1 GB = 1024 MB
1 TB = 1024 GB
```
> 💡 为什么 1KB = 1024 而非 1000？—— 计算机使用二进制，2^10 = 1024。

---

### 1.2 JDK / JRE / JVM 关系

```
┌─────────────────────────────────────┐
│               JDK                   │
│  ┌─────────────────────────────┐    │
│  │            JRE              │    │
│  │  ┌───────────────────────┐  │    │
│  │  │         JVM           │  │    │
│  │  │ (Java Virtual Machine)│  │    │
│  │  └───────────────────────┘  │    │
│  │   核心类库 (rt.jar etc.)     │    │
│  └─────────────────────────────┘    │
│  开发工具 (javac, java, jar, ...)    │
└─────────────────────────────────────┘

JDK = JRE + 开发工具
JRE = JVM + 核心类库
```

#### ![[Java基础-知识-BASE#比较视角：JDK vs JRE vs JVM]]

---

### 1.3 Java 程序执行流程

```
.java 源文件 → [javac 编译] → .class 字节码 → [JVM 解释/JIT 编译] → 机器码
```

**伪代码**（Java 程序生命周期）
```
编写源代码（.java）
    ↓
编译成字节码（.class）        // 一次编译
    ↓
类加载 → 字节码校验
    ↓
解释执行（或JIT编译热点代码）  // 到处运行（跨平台）
    ↓
机器码执行
```

**核心要点**
- **编译型**（C/C++）：源码→机器码，快但不可跨平台。
- **解释型**（Python/JS）：逐行翻译执行，慢但跨平台。
- **Java**：先编译成字节码（平台无关），再由 JVM 解释/JIT 编译 —— “一次编译，到处运行”。

#### ![[Java基础-知识-BASE#JVM 内存区域]]

---

### 1.4 面试常见问题（计算机与JVM）

**Q: Java 为什么能跨平台？**
> Java 源码编译成与平台无关的字节码（.class），各平台有对应的 JVM 实现，JVM 负责将字节码转换为当前平台的机器码。

**Q: JDK、JRE、JVM 的区别？**
> JDK 包含 JRE，JRE 包含 JVM。开发用 JDK，运行用 JRE。

**Q: Java 是编译型还是解释型？**
> 两者皆是。先编译为字节码，再由 JVM 解释执行；现代 JVM 使用 JIT 将热点代码编译为本地机器码，兼顾跨平台与性能。

**易错点 ⚠️**
- JVM 本身**不是**跨平台的——不同操作系统需要不同 JVM 实现。
- `.class` 字节码是给 JVM 看的，不是直接给 CPU 执行的。

---

## 模块二：关键字与标识符

### 知识点

- **关键字**：Java 预留的具有特殊含义的单词（如 `public`、`class`、`static`、`void` 等），**不能**用作标识符。
- **标识符命名规则（法律）**：
  - 不能是关键字
  - 不能包含空格
  - 不能以数字开头
  - 不能包含特殊字符（`$` 和 `_` 除外）
- **命名规范（道德）**：
  - 类名：大驼峰（如 `HelloWorld`）
  - 方法名、变量名：小驼峰（如 `main`、`userName`）
  - 常量：全大写 + 下划线（如 `MAX_VALUE`）
  - 尽量望文知义

### 伪代码（标识符合法性检查）
```
如果 标识符 包含空格 或 数字开头 或 是关键字 或 含非法字符 → 编译错误
否则 通过
```

### 代码示例（合法 vs 非法）
```java
// 合法
int age = 18;
double salary_2025 = 5000.0;
String _name = "Tom";
final int MAX_COUNT = 100;

// 非法（编译报错）
// int 1st = 10;        // 数字开头
// int class = 5;       // 关键字
// String my name = ""; // 包含空格
// String @name = "";   // 非法字符 @
```

### 完整源码（标识符演示）
```java
public class IdentifierDemo {
    public static void main(String[] args) {
        int studentAge = 20;          // 小驼峰
        String className = "Math";    // 变量名小驼峰（注意：类名通常大驼峰，这里仅是示例）
        final double PI = 3.14159;    // 常量全大写
        System.out.println("年龄：" + studentAge);
    }
}
```

---

## 模块三：基本数据类型与类型转换

### 3.1 基本数据类型设计空间（4类8种）

Java 基本数据类型按**数据类别**可划分为 4 类：整数型、浮点型、字符型、布尔型。每类内部再按**占用字节数**和**表示范围**分层。选型时核心维度是：**取值范围** 和 **内存占用**——在满足范围的前提下选最小类型，节省内存；涉及小数时优先 `double`（默认），需要精度控制时用 `BigDecimal`。

#### ![[Java基础-知识-BASE#基本数据类型速查]]

#### 基本数据类型体系图
![[Week01-Java 基本数据类型.canvas]]

> 💡 记忆口诀：**byte-short-int-long，float-double-char-boolean**（4整2浮1字1布）

**要点**
- 局部变量必须**初始化**后才能使用。
- `long` 字面量需加 `L` 或 `l`（推荐 `L`）。
- `float` 字面量需加 `F` 或 `f`，否则默认 `double`。

### 伪代码（变量声明）
```
声明变量: 类型 标识符 = 字面量;
```

### 代码示例（各类型声明）
```java
byte b = 100;
short s = 20000;
int i = 777710;
long l = 877989878978977789L;
float f = 3.5f;
double d = 3.6;
char c = 'A';
boolean bool = true;
```

### 完整源码（打印所有基本类型）
```java
public class DataTypesDemo {
    public static void main(String[] args) {
        byte b = 100;
        short s = 20000;
        int i = 777710;
        long l = 877989878978977789L;
        float f = 3.5f;
        double d = 3.6;
        char c = 'A';
        boolean bool = true;

        System.out.println("byte: " + b);
        System.out.println("short: " + s);
        System.out.println("int: " + i);
        System.out.println("long: " + l);
        System.out.println("float: " + f);
        System.out.println("double: " + d);
        System.out.println("char: " + c + ", ASCII: " + (int)c);
        System.out.println("boolean: " + bool);
    }
}
```

---

### 3.2 类型转换

**知识点**
- **自动转换（隐式）**：小范围类型自动转大范围类型（方向：`byte → short(char) → int → long → float → double`），安全不丢数据。
- **强制转换（显式）**：大范围转小范围需强制，可能丢失精度或溢出。

**伪代码**（类型转换）
```
小转大: 大类型 变量 = 小类型值;   // 自动
大转小: 小类型 变量 = (小类型)大类型值;  // 强制，需谨慎
```

**代码示例**
```java
byte b = 100;
short s = b;          // 自动转换
int i = 123456;
short s2 = (short) i; // 强制，可能溢出（123456 > short范围，结果溢出）
double pi = 3.14;
int piInt = (int) pi; // 强制，小数被截断，结果为 3
```

**完整源码**（转换演示）
```java
public class TypeCastDemo {
    public static void main(String[] args) {
        // 自动转换
        int a = 100;
        long b = a;
        float c = b;    // long → float 自动，可能精度损失（但语法允许）
        System.out.println("b = " + b + ", c = " + c);

        // 强制转换
        double d = 3.14159;
        int e = (int) d;
        System.out.println("d = " + d + ", e = " + e); // e = 3

        // 强制转换溢出
        int big = 300;
        byte small = (byte) big;
        System.out.println("big = " + big + ", small = " + small); // small = 44（溢出截断）
    }
}
```

**面试常考**
- `float f = 3.4;` ❌ 错误（3.4 是 double），需 `3.4f`。
- `short s = 1; s = s + 1;` ❌ 编译错误（`s+1` 自动提升为 int，不能直接赋给 short），应改为 `s = (short)(s + 1);` 或 `s += 1;`（`+=` 隐含强制转换）。

---

## 模块四：运算符

### 4.1 算术运算符

#### ![[Java基础-知识-BASE#运算符速查]]

**伪代码**（整数除法与取余）
```
整数 a = 10, b = 3
输出 a / b   // 3
输出 a % b   // 1
```

**代码示例**
```java
int a = 10, b = 3;
System.out.println(a / b);   // 3
System.out.println(a % b);   // 1
System.out.println(5 / 2.0); // 2.5（有浮点数参与）
```

---

### 4.2 位运算符（高频面试）

#### ![[Java基础-知识-BASE#运算符速查]]

**伪代码**（位运算演示）
```
byte c = 3, d = 5   // 0000 0011, 0000 0101
输出 c & d   // 1
输出 c | d   // 7
输出 c ^ d   // 6
输出 ~c      // -4
输出 c << 2  // 12
```

**代码示例**
```java
byte c = 3, d = 5;
System.out.println(c & d);   // 1
System.out.println(c | d);   // 7
System.out.println(c ^ d);   // 6
System.out.println(~c);      // -4
System.out.println(c << 2);  // 12
System.out.println(-8 >> 2); // -2
System.out.println(-8 >>> 2); // 1073741822
```

> 💡 位运算常用于判断奇偶：`(n & 1) == 1` 为奇数，`(n & 1) == 0` 为偶数。

---

### 4.3 关系运算符与逻辑运算符

#### ![[Java基础-知识-BASE#运算符速查]]

**伪代码**（逻辑短路）
```
条件1 && 条件2：若条件1为false，不计算条件2
条件1 || 条件2：若条件1为true，不计算条件2
```

**代码示例**
```java
int a = 10, b = 3;
System.out.println(a > b);   // true
boolean x = true, y = false;
System.out.println(x && y);  // false
System.out.println(x || y);  // true

// 短路演示
int i = 0;
if (false && ++i > 0) { }   // i 仍为 0，右侧未执行
System.out.println(i);      // 0
```

---

### 4.4 特殊运算符

#### ![[Java基础-知识-BASE#运算符速查]]

**代码示例**
```java
int a = 10;
int result = (a > 5) ? 100 : 200;  // result = 100
int max = (a > 20) ? a : 20;       // max = 20
```

---

### 完整源码（运算符综合演示）
```java
public class OperatorsDemo {
    public static void main(String[] args) {
        // 算术
        int a = 10, b = 3;
        System.out.println("a + b = " + (a + b));
        System.out.println("a / b = " + (a / b));
        System.out.println("a % b = " + (a % b));

        // 位运算
        byte c = 3, d = 5;
        System.out.println("c & d = " + (c & d));  // 1
        System.out.println("c | d = " + (c | d));  // 7
        System.out.println("c ^ d = " + (c ^ d));  // 6
        System.out.println("~c = " + (~c));        // -4
        System.out.println("c << 2 = " + (c << 2)); // 12

        // 关系与逻辑
        System.out.println("a > b ? " + (a > b));
        boolean p = true, q = false;
        System.out.println("p && q = " + (p && q));
        System.out.println("p || q = " + (p || q));

        // 三目
        int max = (a > b) ? a : b;
        System.out.println("max = " + max);
    }
}
```

---

## 模块五：流程控制（分支与循环）

### 5.1 顺序结构
代码自上而下依次执行。

---

### 5.2 选择结构（if-else / switch）

**if-else 知识点**
- 条件为布尔表达式。
- `else if` 可有多个，`else` 可选。

**switch 知识点**
- 支持类型：`byte`、`short`、`char`、`int`、`String`（Java 7+）、枚举。
- 每个 `case` 需 `break` 跳出，否则会**穿透**到下一个 `case`。
- `default` 可选，建议总是添加。

**伪代码**（选择结构）
```
如果 条件1 为真 → 执行块1
否则如果 条件2 为真 → 执行块2
否则 → 执行块3

匹配 表达式 的值：
    值1 → 执行语句1; break;
    值2 → 执行语句2; break;
    默认 → 执行默认语句;
```

**代码示例**
```java
// if-else
int score = 85;
if (score >= 90) {
    System.out.println("优秀");
} else if (score >= 60) {
    System.out.println("及格");
} else {
    System.out.println("不及格");
}

// switch
int day = 3;
switch (day) {
    case 1: System.out.println("周一"); break;
    case 2: System.out.println("周二"); break;
    case 3: System.out.println("周三"); break;
    default: System.out.println("未知");
}
```

---

### 5.3 循环结构（for / while / do-while）

#### ![[Java基础-知识-BASE#流程控制结构速查]]

**伪代码**（打印1~10的奇数）
```
for i = 1 到 10:
    如果 i 是偶数 → continue
    输出 i
```

**代码示例**（三种循环对比）
```java
// for 循环：1~5 求和
int sum = 0;
for (int i = 1; i <= 5; i++) {
    sum += i;
}
System.out.println("1~5 和 = " + sum);

// while：模拟猜数字
int target = 7, guess = 0;
while (guess != target) {
    guess++; // 模拟递增猜测
}
System.out.println("猜中了！");

// do-while：至少执行一次
int n = 10;
do {
    System.out.println("do-while 执行，n = " + n);
} while (n < 5);  // 条件为 false，但仍执行一次
```

---

### 5.4 跳转关键字（break / continue / label）

#### ![[Java基础-知识-BASE#流程控制结构速查]]

**代码示例**（break & continue）
```java
for (int i = 1; i <= 10; i++) {
    if (i == 5) continue;      // 跳过5
    if (i == 8) break;         // 到8停止
    System.out.print(i + " ");
}
// 输出：1 2 3 4 6 7

// 带标签的 break
outer:
for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 3; j++) {
        if (i == 1 && j == 1) break outer;
        System.out.print(i + "," + j + " ");
    }
}
// 输出：0,0 0,1 0,2 1,0
```

---

## 模块六：数组

### 6.1 一维数组

**知识点**
- 定义：`类型[] 数组名 = new 类型[长度];` 或 `{元素1, 元素2, ...}`。
- 特性：长度固定，索引从0开始，内存连续。
- 长度属性：`arr.length`（属性，不是方法）。
- 遍历：普通 `for` 或增强 `for`（for-each）。

**伪代码**（数组遍历与查找）
```
声明数组 a = {2, 14, 5, 51, 23, 45, 1, 23}
输出 第3个元素（索引3） -> a[3]
遍历数组，查找值为2的索引
```

**代码示例**
```java
int[] a = {2, 14, 5, 51, 23, 45, 1, 23};
System.out.println("第3个元素：" + a[3]);      // 51
System.out.println("数组长度：" + a.length);    // 8
for (int i = 0; i < a.length; i++) {
    if (a[i] == 2) System.out.println("2的索引：" + i);
}

// 增强 for
for (int x : a) {
    System.out.print(x + " ");
}
```

---

### 6.2 二维数组

**知识点**
- 本质是“数组的数组”，定义：`类型[][] 数组名 = new 类型[行][列];`
- 每行长度可以不同（锯齿数组）。
- 访问：`arr[行][列]`。

**代码示例**（二维数组遍历）
```java
int[][] arr2d = {
    {1, 2, 3},
    {4, 5, 6},
    {7, 8, 9}
};
for (int i = 0; i < arr2d.length; i++) {
    for (int j = 0; j < arr2d[i].length; j++) {
        System.out.print(arr2d[i][j] + " ");
    }
    System.out.println();
}
```

---

### 6.3 常用算法（冒泡排序）

**伪代码**（冒泡排序升序）
```
对于 i 从 0 到 数组长度-1:
    对于 j 从 0 到 数组长度-1-i:
        如果 arr[j] > arr[j+1] → 交换
```

**完整源码**（一维数组操作 + 冒泡排序）
```java
import java.util.Arrays;

public class ArrayDemo {
    public static void main(String[] args) {
        int[] a = {2, 14, 5, 51, 23, 45, 1, 23};
        // 冒泡排序
        for (int i = 0; i < a.length - 1; i++) {
            for (int j = 0; j < a.length - 1 - i; j++) {
                if (a[j] > a[j+1]) {
                    int tmp = a[j];
                    a[j] = a[j+1];
                    a[j+1] = tmp;
                }
            }
        }
        System.out.println("排序后：" + Arrays.toString(a));
    }
}
```

**面试常问**
- 数组 `length` 是属性还是方法？—— 属性，无括号。
- 数组越界异常：`ArrayIndexOutOfBoundsException`。

---

## 模块七：字符串

### 7.1 String 基础

**知识点**
- 创建方式：
  - 字面量：`String s = "hello";` → 存放在字符串常量池（可复用）。
  - `new`：`String s = new String("hello");` → 在堆上创建新对象。
- 不可变性：String 底层是 `final char[]`（Java 9+ 改为 `final byte[]`），任何修改都会创建新对象。
- 比较：
  - `==`：比较引用地址。
  - `equals()`：比较内容（需重写，String 已重写）。

**伪代码**（字符串比较）
```
s1 = "hello"  (常量池)
s2 = new String("hello") (堆)
s3 = "hello"  (常量池，复用)

s1 == s2 → false
s1 == s3 → true
s1.equals(s2) → true
```

**代码示例**
```java
String s1 = "hello";
String s2 = new String("hello");
String s3 = "hello";
System.out.println(s1 == s2);   // false
System.out.println(s1 == s3);   // true
System.out.println(s1.equals(s2)); // true
```

---

### 7.2 String 常用方法

#### ![[Java基础-知识-BASE#String 常用方法速查]]

**代码示例**
```java
String s = "  Hello World!  ";
System.out.println(s.length());             // 15
System.out.println(s.trim());               // "Hello World!"
System.out.println(s.substring(2, 7));      // "Hello"
System.out.println(s.indexOf("World"));     // 9
System.out.println(s.toLowerCase());        // "  hello world!  "
System.out.println(String.valueOf(3.14));   // "3.14"
```

---

### 7.3 StringBuilder 与 StringBuffer

#### ![[Java基础-知识-BASE#比较视角：String vs StringBuilder vs StringBuffer]]

**伪代码**（使用 StringBuilder 拼接）
```
创建 StringBuilder 对象
循环 1000 次:
    append("a")
最终调用 toString()
```

**代码示例**
```java
StringBuilder sb = new StringBuilder();
for (int i = 0; i < 100; i++) {
    sb.append(i).append(", ");
}
String result = sb.toString();
System.out.println(result);
```

**面试高频**
- `String s = "a" + "b" + "c";` 编译优化为 `"abc"`，只创建一个对象。
- 变量拼接（如 `s1 + s2`）底层使用 `StringBuilder`，但每次循环会创建新对象，因此循环拼接应显式使用 `StringBuilder`。

---

## 模块八：方法

### 8.1 方法定义与调用

**知识点**
- 格式：`修饰符 返回值类型 方法名(参数列表) { 方法体 }`
- 方法定义在类中，用于封装特定功能。
- `void` 表示无返回值。
- 方法调用：通过 `方法名(实参)` 或 `对象.方法名()`（静态方法可直接调用）。

**伪代码**（定义方法求两个数最大值）
```
方法 max(整数 a, 整数 b):
    如果 a > b 返回 a 否则返回 b
```

**代码示例**
```java
public static int max(int a, int b) {
    return a > b ? a : b;
}
```

**完整源码**（静态方法调用）
```java
public class MethodDemo {
    public static void main(String[] args) {
        int result = max(10, 20);
        System.out.println("最大值：" + result);
    }

    public static int max(int a, int b) {
        return a > b ? a : b;
    }
}
```

---

### 8.2 方法重载（Overload）

**知识点**
- 同一类中，方法名相同，参数列表不同（个数、类型、顺序）。
- 与返回值类型无关。
- 与访问修饰符无关。

**代码示例**
```java
public static int add(int a, int b) {
    return a + b;
}
public static double add(double a, double b) {
    return a + b;
}
public static int add(int a, int b, int c) {
    return a + b + c;
}
// 调用时根据参数匹配
```

---

### 8.3 参数传递

**知识点**
- **基本类型**：传值（形参改变不影响实参）。
- **引用类型**：传引用（形参改变影响实参，因为指向同一对象）。

**代码示例**
```java
public class ParamPassDemo {
    public static void main(String[] args) {
        int a = 10, b = 20;
        swap(a, b);
        System.out.println("a=" + a + ", b=" + b); // a=10, b=20（未变）

        int[] arr = {1, 2};
        swap(arr);
        System.out.println(arr[0] + ", " + arr[1]); // 20, 1（变了）
    }

    // 基本类型传递
    public static void swap(int a, int b) {
        int tmp = a;
        a = b;
        b = tmp;
    }

    // 引用类型传递
    public static void swap(int[] arr) {
        int tmp = arr[0];
        arr[0] = arr[1];
        arr[1] = tmp;
    }
}
```

---

## 模块九：输入输出（Scanner）

### 9.1 输出

- `System.out.print()`：不换行。
- `System.out.println()`：换行。
- `System.out.printf()`：格式化输出（类似 C 的 printf）。

### 9.2 输入（Scanner）

**知识点**
- 创建：`Scanner scan = new Scanner(System.in);`
- 常用方法：
  - `nextInt()`：读取整数。
  - `nextDouble()`：读取浮点数。
  - `nextLine()`：读取整行（包括空格）。
  - `next()`：读取下一个单词（以空白分隔）。
  - `next().charAt(0)`：读取一个字符。
- 类型不匹配会抛出 `InputMismatchException`。
- 需关闭：`scan.close()`。

**伪代码**（读取两个整数并求和）
```
创建 Scanner 对象
输出提示信息
读取整数 a
读取整数 b
输出 a + b
关闭 Scanner
```

**完整源码**（简单计算器）
```java
import java.util.Scanner;

public class ScannerDemo {
    public static void main(String[] args) {
        Scanner scan = new Scanner(System.in);
        System.out.print("请输入第一个整数：");
        int a = scan.nextInt();
        System.out.print("请输入第二个整数：");
        int b = scan.nextInt();
        System.out.println("和 = " + (a + b));
        scan.close();
    }
}
```

**注意事项**
- 混用 `nextLine()` 和 `nextInt()` 时，`nextLine()` 会读取前一次输入后的换行符，导致跳过输入。解决方法：在 `nextInt()` 后额外调用一次 `nextLine()` 吸收换行。

---

## 模块十：综合案例

### 10.1 鸡兔同笼

**知识点**
已知头数和脚数，求鸡和兔各多少。
公式：`兔 = (脚数 - 2 * 头数) / 2`，`鸡 = 头数 - 兔`。

**伪代码**
```
输入 head, feet
兔 = (feet - 2 * head) / 2
鸡 = head - 兔
输出 鸡、兔
```

**完整源码**（利用位运算优化）
```java
public class ChickenRabbit {
    public static void main(String[] args) {
        int head = 24, feet = 68;
        int rabbit = (feet - (head << 1)) >> 1; // 脚数 - 2*头数，再除以2（右移1位）
        int chicken = head - rabbit;
        System.out.println("鸡：" + chicken + "，兔：" + rabbit);
    }
}
```

---

### 10.2 斐波那契数列（青蛙跳台阶）

**知识点**
青蛙每次跳1或2级，求跳到第n级有多少种跳法（动态规划）。
递推：`dp[0]=1, dp[1]=1, dp[n]=dp[n-1]+dp[n-2]`。

**伪代码**
```
如果 n <= 1 返回 1
dp[0]=1, dp[1]=1
从 i=2 到 n:
    dp[i] = dp[i-1] + dp[i-2]
返回 dp[n]
```

**完整源码**
```java
public class FrogJump {
    public static void main(String[] args) {
        int n = 10;
        int[] dp = new int[n + 1];
        for (int i = 0; i <= n; i++) {
            if (i <= 1) dp[i] = 1;
            else dp[i] = dp[i-1] + dp[i-2];
        }
        System.out.println("跳 " + n + " 级有 " + dp[n] + " 种跳法");
    }
}
```

---

### 10.3 打印圣诞树（循环嵌套）

**伪代码**
```
输入高度 height
对于 i 从 0 到 height-1:
    打印 (height - i - 1) 个空格
    打印 (2*i + 1) 个 "& "
    换行
```

**完整源码**
```java
public class ChristmasTree {
    public static void main(String[] args) {
        int height = 5;
        for (int i = 0; i < height; i++) {
            for (int j = 0; j < height - i - 1; j++) {
                System.out.print("  ");
            }
            for (int j = 0; j < 2 * i + 1; j++) {
                System.out.print("& ");
            }
            System.out.println();
        }
    }
}
```

---

### 10.4 简易五子棋（控制台版）

**知识点**
15×15 棋盘，玩家交替落子，判断五子连珠（水平、垂直、对角线）。

**核心伪代码**（检查胜利）
```
检查四个方向（水平、垂直、主对角线、副对角线）：
    对于每个方向，沿正反方向统计相同棋子连续个数
    如果总数 >= 5 则胜利
```

**完整源码**
```java
import java.util.Scanner;

public class Wuziqi {
    private static final int SIZE = 15;
    private static int[][] board = new int[SIZE][SIZE];

    public static void main(String[] args) {
        Scanner scan = new Scanner(System.in);
        int player = 1; // 1: 黑子, 2: 白子
        int total = 0;
        while (true) {
            printBoard();
            System.out.print("玩家" + player + "，请输入行列（如 7 8）：");
            int r = scan.nextInt();
            int c = scan.nextInt();
            if (r < 0 || r >= SIZE || c < 0 || c >= SIZE || board[r][c] != 0) {
                System.out.println("无效位置，重新输入");
                continue;
            }
            board[r][c] = player;
            total++;
            if (checkWin(r, c, player)) {
                printBoard();
                System.out.println("恭喜玩家" + player + "获胜！");
                break;
            }
            if (total == SIZE * SIZE) {
                System.out.println("平局！");
                break;
            }
            player = (player == 1) ? 2 : 1;
        }
        scan.close();
    }

    private static void printBoard() {
        System.out.println("   0 1 2 3 4 5 6 7 8 9 0 1 2 3 4");
        for (int i = 0; i < SIZE; i++) {
            System.out.printf("%2d ", i);
            for (int j = 0; j < SIZE; j++) {
                System.out.print(board[i][j] + " ");
            }
            System.out.println();
        }
    }

    private static boolean checkWin(int row, int col, int player) {
        int[][] dirs = {{0,1}, {1,0}, {1,1}, {1,-1}};
        for (int[] d : dirs) {
            int count = 1;
            count += countDir(row, col, d[0], d[1], player);
            count += countDir(row, col, -d[0], -d[1], player);
            if (count >= 5) return true;
        }
        return false;
    }

    private static int countDir(int row, int col, int dr, int dc, int player) {
        int cnt = 0;
        int r = row + dr, c = col + dc;
        while (r >= 0 && r < SIZE && c >= 0 && c < SIZE && board[r][c] == player) {
            cnt++;
            r += dr;
            c += dc;
        }
        return cnt;
    }
}
```

---

## 考前 10 分钟速记卡

### 1. 基本数据类型（4 类 8 种）

#### ![[Java基础-知识-BASE#基本数据类型速查]]

### 2. 自动类型转换方向

```text
byte / short / char → int → long → float → double
```

- **从小到大**可自动转；**从大到小**需强制转换，可能溢出或精度丢失。
- `byte`、`short`、`char` 参与运算时会先提升为 `int`。

### 3. switch 支持类型

`byte`、`short`、`char`、`int`、`String`（Java 7+）、**枚举**。

> 不支持 `long`、`float`、`double`、`boolean`。

### 4. String 创建方式对比

#### ![[Java基础-知识-BASE#String 深度考点速查]]

### 5. 重载（Overload）判定标准

- **同一类**中，**方法名相同，参数列表不同**（类型、个数、顺序）。
- 返回值不同**不能**构成重载。

### 6. 常见编译错误 vs 运行异常

#### ![[Java基础-知识-BASE#常见异常与错误速查]]

### 7. 面试高频一句话

- `i = i++;` 结果不变（先返回原值，再赋值覆盖）。
- `&` 两边都执行；`&&` 短路，左边 false 右边不执行。
- `String` 不可变，`StringBuilder` 快但非线程安全，`StringBuffer` 线程安全但慢。
- 方法参数传递：**基本类型传值，引用类型传地址**。

---

### 8. 数组与字符串的算法应用（速查）

#### ![[Java基础-知识-BASE#数组与字符串算法速查]]

---

## 附录：常见错误与面试题精讲

### 常见错误列表

1. **数组索引越界** → `ArrayIndexOutOfBoundsException`
2. **整数除零** → `ArithmeticException`
3. **类型转换溢出**（如 `(byte)300` 得到 44）
4. **switch 忘记 break 导致穿透**
5. **Scanner 未关闭**（虽程序结束自动释放，但建议显式关闭）
6. **变量未初始化使用** → 编译错误
7. **`==` 与 `equals()` 混用**（引用类型比较内容应使用 `equals`）
8. **浮点数精度问题**（`0.1+0.2 != 0.3`，应使用 `BigDecimal` 或误差范围比较）

---

### 面试高频题与答案

**Q1: `short s = 1; s = s + 1;` 会报错吗？为什么？**
> 会。`s + 1` 时 `s` 自动提升为 `int`，结果为 `int` 不能直接赋给 `short`。正确写法：`s = (short)(s + 1);` 或 `s += 1;`（`+=` 隐含强制转换）。

**Q2: `i = i++;` 输出什么？**
> 输出 0。`i++` 先返回原值再自增，然后赋值给 `i`，相当于 `int temp = i; i = i+1; i = temp;`，最终 i 为原值。

**Q3: `String s = new String("abc");` 创建了几个对象？**
> 2个（若常量池已存在 "abc" 则只创建 1 个）。常量池中一个，堆上一个。

**Q4: `&` 和 `&&` 的区别？**
> `&` 是非短路逻辑/位与，两边都执行；`&&` 是短路与，左边 false 时右边不执行。

**Q5: `switch` 能用于哪些类型？**
> `byte`、`short`、`char`、`int`、`String`（Java 7+）、枚举。

**Q6: 数组的 `length` 是属性还是方法？**
> 属性，无括号。字符串的 `length()` 是方法。

**Q7: `String`、`StringBuilder`、`StringBuffer` 区别？**
> String 不可变（线程安全）；StringBuilder 可变（线程不安全，最快）；StringBuffer 可变（线程安全，synchronized，较慢）。

**Q8: Java 的基本数据类型有哪些？各占多少字节？**
> 见模块三表格。常考：int(4), long(8), float(4), double(8), char(2), boolean(JVM决定)。

**Q9: 浮点数比较应该怎么处理？**
> 不要用 `==`，应使用误差范围：`Math.abs(a - b) < 1e-6`。

**Q10: 方法重载（Overload）和重写（Override）区别？**
> 重载发生在同一类中，方法名相同，参数列表不同；重写发生在子类中，方法签名完全相同（用于覆盖父类方法）。本笔记只涉及重载，重写在面向对象阶段学习。

---

## 比较视角与速查总表（Java 基础）

#### ![[Java基础-知识-BASE#比较视角与速查总表（Java 基础）]]

---

> **复习建议**：按模块顺序学习，先看知识点，理解伪代码，动手写代码示例，最后运行完整源码。每个模块的面试题和易错点可辅助自测。祝学习顺利！