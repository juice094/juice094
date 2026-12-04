---
title: Week-07 Python 语言基础
date: 2026-08-07
category: 笔记
tags:
  - 课程
  - python
mastered:
---
>基于您提供的知识点大纲，我为您重新整理了一套**模块化记忆笔记**。
>按照“**底层机制 -> 逻辑伪代码 -> 代码示例 -> 源码级理解**”的顺序进行重构，将零散知识点串联成4个核心模块，便于形成长期记忆。

| 课程阶段     | 课程内容        | 知识点                                                                                                                                                             |  时间   |
| :------- | :---------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---: |
| **语言基础** | **结构化编程基础** | 1. 变量和数据类型以及运算符和数制转换<br>2. 条件分支和循环语句<br>3. switch/case 语句和三元操作符<br>4. range、break 和 continue                                                                    |   1   |
| **语言基础** | **数据结构基础**  | 1. 列表类型操作符和列表解析、重复、连接、索引与切片<br>2. 元组类型操作函数<br>3. 构建堆栈和队列数据结构<br>4. 字符串和常见操作方法<br>5. 集合和字典<br>6. 工厂函数、内建函数 BIF 和方法<br>7. 切片和索引、迭代和生成式、遍历迭代器、数据处理管道               |   1   |
| **语言基础** | **函数式编程**   | 1. 函数的创建和调用、变量作用域<br>2. 必选参数、默认参数、可变参数和关键字参数<br>3. 闭包和高阶函数<br>4. 装饰器<br>5. 匿名函数与 lambda<br>6. 内建函数如 apply()、filter() 等<br>7. return 和 yield 关键字<br>8. 常见异常和处理方法 |   1   |
| **语言基础** | **面向对象编程**  | 1. 面向对象编程思想<br>2. 类和对象<br>3. 抽象和封装、访问类的实例属性和方法调用<br>4. 熟悉抽象/实现、封装/接口、合成、派生/继承结构<br>5. 魔术方法和特殊属性                                                                 |   1   |
| **合计**   |             |                                                                                                                                                                 | **4** |

---

### 模块一：结构化编程基石（过程控制与内存模型）

**核心知识点**：变量内存指向、数制转换、分支与循环控制流。

**逻辑伪代码 (Pseudo-code)**：
```text
// 变量内存模型：变量名 -> (类型, 值地址, 引用计数)
IF (condition) THEN 执行A ELSE 执行B
SWITCH (expression) MATCH case1 -> 执行C, case2 -> 执行D
FOR i FROM 0 TO N-1:
    IF i == 5 THEN CONTINUE (跳过打印)
    IF i == 8 THEN BREAK (终止循环)
```

**代码示例 (Code Examples)**：
```python
# 1. 数制转换与运算符（整除 // 与浮点除 /）
num = 42
print(bin(num), oct(num), hex(num))  # 进制转换
print(5 // 2, 5 / 2)                 # 输出: 2 2.5

# 2. 三元操作符与 match/case (Python 3.10+)
status = "成人" if age >= 18 else "未成年"

def http_error(code):
    match code:
        case 404: return "Not found"
        case 500 | 502: return "Server Error"
        case _: return "Unknown"

# 3. range 与 break/continue
for i in range(10):
    if i % 2 == 0: continue      # 跳过偶数
    if i > 7: break              # 大于7终止
    print(i)  # 输出: 1, 3, 5, 7
```

- **底层源码与内在机制 (Source & Internals)**：
    - **小整数池**：CPython 预先缓存 `[-5, 256]` 的整数对象。`a=256; b=256` 指向同一地址（`is` 为 `True`），但 `a=257; b=257` 每次运算可能新建对象（`is` 为 `False`）。
    - **字节码跳转**：`break` 和 `continue` 在编译时生成 `JUMP_ABSOLUTE` 指令，直接改变下一条字节码的索引，实现高效循环控制。

---

### 模块二：数据结构内核（容器底层与迭代协议）

Python 核心数据结构可由三个维度区分：**可变性**、**索引方式**、**底层实现**。`list` 和 `tuple` 都是序列，区别在可变与不可变；`dict` 按键索引，基于哈希表；`set` 也基于哈希表，但只存键不存值。选型时先确定“是否需要修改”，再确定“如何定位元素”。

| 数据结构 | 可变性 | 索引方式 | 有序性 | 底层结构 | 典型场景 |
|---------|--------|---------|--------|---------|---------|
| **list** | 可变 | 整数下标 | 有序 | 动态数组 | 序列、栈、队列（配合 deque） |
| **tuple** | 不可变 | 整数下标 | 有序 | 固定数组 | 不可变记录、字典键、函数多返回值 |
| **dict** | 可变 | 键（key） | 插入有序（3.7+） | 开放寻址哈希表 | 映射、缓存、计数 |
| **set** | 可变 | 成员 | 无序 | 哈希表 | 去重、集合运算 |
| **str** | 不可变 | 整数下标 | 有序 | 字符序列 | 文本处理 |

#### Python 数据结构体系图

![[Week07-Python 数据结构.canvas]]

**核心知识点**：列表/元组/字典/集合的底层结构、切片内存操作、推导式与管道迭代。

**逻辑伪代码 (Pseudo-code)**：
```text
// 列表: 动态数组 (连续内存 + 预留空间)
LIST = [1,2,3]; LIST.append(4) -> 检查容量，若不足则扩容(1.125倍)
// 字典: 哈希表 (开放寻址法)
DICT = {key: value} -> 计算Hash -> 定位索引 -> 插入Entry
// 管道思想: 生成器 -> 过滤器 -> 映射 -> 归约
```

**代码示例 (Code Examples)**：
```python
# 1. 列表解析与切片 (实现浅拷贝与反转)
nums = [1,2,3,4,5]
square = [x**2 for x in nums if x > 2]   # [9, 16, 25]
rev = nums[::-1]                         # 翻转 (步长-1步进)
copy = nums[:]                           # 浅拷贝 (重新分配列表头)

# 2. 堆栈(LIFO)与队列(FIFO)的高效实现
from collections import deque
queue = deque([1,2,3])
queue.append(4)      # 入队
queue.popleft()      # 出队 (O(1)，而 list.pop(0) 是 O(n))

# 3. 集合去重与字典合并 (Python 3.9+)
set_a = set("hello")                     # {'h','e','l','o'}
dict_merge = {**dict1, **dict2}          # 使用解包合并

# 4. 数据处理管道 (惰性求值)
import functools
pipeline = (x*2 for x in range(10))      # 生成器表达式 (不立即计算)
result = list(filter(lambda x: x>5, pipeline)) # 管道过滤
```

- **底层源码与内在机制 (Source & Internals)**：
    - **列表扩容 (List Resize)**：`list_resize()` 触发时，容量按 `newsize + (newsize >> 3) + 3` 增长（约 1.125 倍），目的是分摊 `append` 操作的均摊时间复杂度为 **O(1)**。
    - **字典哈希碰撞**：Python 字典采用 **伪随机探测** (perturb 策略) 解决冲突。当负载因子超过 2/3 时触发扩容，重新计算所有键的哈希位置。
    - **切片赋值底层**：`a[1:3] = []` 会触发 `list_ass_slice()`，直接操作底层 `PyObject**` 数组的内存移动（`memmove`），效率极高。

---

### 模块三：函数式编程范式（作用域与执行流控制）

**核心知识点**：变量作用域(LEGB)、参数传递、闭包/装饰器、生成器(yield)与异常捕获。

**逻辑伪代码 (Pseudo-code)**：
```text
// 闭包机制: 函数 + 外部作用域引用单元 (Cell)
FUNCTION outer(x):
    FUNCTION inner(y): RETURN x + y
    RETURN inner  // 携带自由变量 x

// 生成器: 暂停恢复机制
FUNCTION gen():
    YIELD 1      // 保存栈帧 (frame) 状态
    YIELD 2

// 异常处理: TRY -> EXCEPT -> FINALLY (资源释放)
```

**代码示例 (Code Examples)**：
```python
# 1. 可变参数与默认参数 (警惕默认参数可变)
def func(a, b=10, *args, **kwargs):
    return a, b, args, kwargs

# 2. 带参数的装饰器 (高阶函数)
def timer(unit='s'):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 执行前逻辑
            return func(*args, **kwargs)
        return wrapper
    return decorator

@timer(unit='ms')
def heavy_task(): pass

# 3. yield 与 return 的区别 (生成器 vs 普通函数)
def read_large(file):
    for line in file:
        yield line          # 返回迭代器，不一次性加载内存

# 4. 常见异常捕获 (try-except-else-finally)
try:
    result = 10 / int('0')
except (ValueError, ZeroDivisionError) as e:
    print(f"Error: {e}")
else:  # 无异常时执行
    print("Success")
finally: # 强制清理资源
    print("End")
```

- **底层源码与内在机制 (Source & Internals)**：
    - **闭包 Cell 对象**：外部变量 `x` 被内部函数引用时，会被封装进 `cell` 对象。`inner.__closure__` 存储 `cell` 元组，`cell.cell_contents` 访问值。
    - **yield 与帧 (Frame) 状态**：`yield` 将函数栈帧保存在堆内存中（`gi_frame`）。`next()` 恢复时，执行流跳回 `yield` 指令处，实现内存友好的惰性计算。
    - **MRO 与 LEGB**：变量查找顺序 **Local -> Enclosing -> Global -> Builtins**。在函数内对全局变量赋值需先声明 `global`，修改外部闭包变量需用 `nonlocal`。

---

### 模块四：面向对象范式（抽象、继承与元编程）

**核心知识点**：封装/抽象、继承/组合、多态、魔法方法（双下划线方法）、描述符协议。

**逻辑伪代码 (Pseudo-code)**：
```text
// 类本质: 蓝图 + 命名空间 (__dict__)
CLASS Child(AbstractParent):
    __slots__ = (attr1)        // 取消 __dict__，节省内存
    METHOD __init__(self):     // 构造函数
    METHOD __call__(self):     // 使实例可调用
    METHOD __enter__(self):    // 上下文管理器
```

**代码示例 (Code Examples)**：
```python
from abc import ABC, abstractmethod

# 1. 抽象与继承 + 组合模式
class Animal(ABC):
    @abstractmethod
    def speak(self): pass

class Dog(Animal):
    def __init__(self, name):
        self._name = name          # 约定私有 (封装)
    @property
    def name(self):                # getter
        return self._name
    def speak(self):               # 实现抽象方法
        return "Woof!"

class Person:
    def __init__(self, pet):       # 组合 (has-a)
        self.pet = pet

# 2. 魔法方法 (让对象像列表一样)
class CustomList:
    def __init__(self, data):
        self._data = data
    def __len__(self): return len(self._data)
    def __getitem__(self, index): return self._data[index] # 支持切片和索引
    def __add__(self, other): return CustomList(self._data + other._data)

# 3. __slots__ 内存优化
class Point:
    __slots__ = ('x', 'y')       # 阻止动态添加属性，省内存 (省去 __dict__)
    def __init__(self, x, y):
        self.x = x; self.y = y
```

- **底层源码与内在机制 (Source & Internals)**：
    - **C3 线性化算法 (MRO)**：多继承时，Python 使用 C3 算法生成方法解析顺序。`ClassName.__mro__` 存储该元组，确保每个父类仅出现一次，且子类永远在父类之前。
    - **描述符协议 (Descriptor)**：`@property` 底层是描述符（实现了 `__get__`/`__set__`）。当访问 `instance.attr` 时，如果 `attr` 在类中定义了描述符，则优先调用描述符的 `__get__`，实现属性拦截。
    - **实例化过程**：`Dog()` 执行流程：`type.__call__` -> `Dog.__new__` (分配内存) -> `Dog.__init__` (初始化)。魔术方法在 `type` 的槽位（tp_new, tp_init）中定义，优先级高于实例属性。

---

### 模块化记忆思维导图（速记口诀）

| 模块 | 核心关键词 | 源码级记忆点 |
| :--- | :--- | :--- |
| **结构化** | **小整数池、引用计数** | `PyLongObject` 缓存；`JUMP_ABSOLUTE` 指令 |
| **数据结构** | **动态扩容、哈希探测** | `list_resize` 1.125倍；字典 `perturb` 策略 |
| **函数式** | **Cell变量、栈帧冻结** | `closure` 元组；`yield` 保存 `frame` 到堆 |
| **面向对象** | **MRO C3、描述符** | `__mro__` 元组；`tp_descr_get` 协议 |