---
title: "2026-09-22 RBAC 与 Spring Security 授权 课堂笔记整理"
date: 2026-09-22
tags:
  - 课程
  - spring
  - 服务端
---

# 权限不挂人挂角色：RBAC 五表到 GrantedAuthority 装配

![[2026-09-22 RBAC 与 Spring Security 课堂笔记.canvas]]

> 原始材料：`2026-09-22 手写笔记`（Week-10 课堂流水草稿，已归档 `.archive/手写笔记/`，仅原始原料不作复习材料；20 张截图已逐张转写为下文文字 / 代码，转写不可辨处标 `[?]`，未作编造）。
> 本日 20 张课堂截图转写后即冗余，原图已移入回收站，不必再翻阅。
> 表格知识上游：`[[Java服务端-知识-BASE]]`（授权流程 / RBAC 五表设计两表以 BASE 为唯一权威，见文末嵌入）。
> 前情：`[[2026-09-20 Spring Security 课堂笔记整理]]` 解决了"登录认证"（三委托：查库 / 比密码 / 失败出口），本日解决认证之后的"授权"——你是谁（角色）决定你能干啥。
> 本日主线：**RBAC 五表数据模型 → 登录时装配角色 → getAuthorities() 演进（含课堂真实 bug）→ @PreAuthorize 方法级鉴权**。

## 〇、面试入口：给后台系统加角色权限，你怎么设计？

**Q：用户分超级管理员 / 讲师 / 主管，接口要按角色限制访问，表怎么建、代码怎么接？**

低分答：用户表加 `role` 字段，Controller 里 `if (user.getRole().equals("ADMIN"))`。（角色一多就嵌套 if，权限改动要改代码。）

高分答：

1. **RBAC 五表**——用户表、角色表、权限点表 + 两张中间表（用户-角色、角色-权限）；权限不挂人、挂角色，加人加角色绑定即可。
2. **登录时装配**——自定义 `UserDetailsService` 查用户 + 角色 + 权限，实体实现 `UserDetails.getAuthorities()` 把角色 key 转成 `GrantedAuthority`，一次性交给 Security 上下文。
3. **方法级声明规则**——`@PreAuthorize("hasRole('ADMIN')")` 标在方法上，规则集中、业务代码不动，延续 09-20 的非侵入式路线。

草稿原文碎片（保留口径）："RBAC 权限的管理，添加用户是否要指定角色和权限"；"SpringSecurity 对角色的管理：RuoYi 在登录时，先立即查询角色与角色权限"；"GrantedAuthority 鉴权 Granted 授权"；"两个表：角色权限表，一个就查角色，一个就查权限"。

## 一、RBAC 数据模型：db_exam 五表

Workbench 实拍（截图 103941 / 105536）：`db_exam` 库下的五张表及课堂种子数据——

```text
db_exam
├── tb_user        用户主表（uname / pwd(BCrypt) / rname / email / active）
├── tb_role        角色表（role=显示名, role_key=ROLE_ADMIN / ROLE_JAVA_TEACHER / ROLE_JAVA_MANAGER）
├── tb_perm        权限点表（pname / pkey=user:add / ui_component / url）
├── r_user_role    用户-角色中间表（uid / rid）
└── r_role_perm    角色-权限中间表（rid / pid）
```

`tb_perm` 示例行：`1 | 添加用户 | user:add | (NULL) | /api/user`——pkey 是权限字符串，ui_component 预留给前端按钮级显隐。

SQLyog 验证联查（截图 111119）：

```sql
SELECT * FROM tb_role tbr, r_user_role r
WHERE tbr.id = r.rid AND r.uid = 1;
-- 结果：1 | 超级管理员 | ROLE_ADMIN | 1 | 1
```

权威表结构速查（含每表坑点）以 BASE 为唯一权威：`![[Java服务端-知识-BASE#RBAC 五表设计速查]]`。

## 二、登录装配链路：从查库到 SecurityContext

**实体层**（截图 105541 / 105738 / 105841）：角色、权限各一个实体，字段与表一一对应；`User` 实现 `UserDetails` 并新增两个集合属性——

```java
public class User implements UserDetails {
    private Integer id;
    private String uname;
    private String pwd;
    private String realName;
    private String email;
    private Integer active;

    private List<UserRole> userRoles;
    private List<UserPermission> userPermissions;
    // getAuthorities() 见第三节——本日的主战场
}
```

**数据层**（截图 110601 / 110817 / 111130）：Mapper 四个方法 + XML 联查——

```java
@Repository
public interface UserMapper {
    User selectByUsername(@Param("uname") String username);
    int insertUser(@Param("u") User user);
    List<UserRole> selectUserRoles(@Param("u") User user);
    List<UserPermission> selectUserPermissions(@Param("u") User user);
}
```

```xml
<select id="selectUserRoles">
    select tbr.* from tb_role tbr, r_user_role r
    where tbr.id = r.rid and r.uid = #{u.id}
</select>
```

**服务层**（截图 111533 / 111542）：认证通过后补查角色、写回上下文——

```java
public ResultObject login(User user, HttpServletRequest req /* , HttpServletResponse resp */) {
    Authentication authentication = authenticationManager.au[thenticate ...];
    User u = (User) authentication.getPrincipal();
    u.setUserRoles(mapper.selectUserRoles(u));          // 登录时装配角色
    SecurityContextHolder.getContext().setAuthentication(aut[hentication ...]);
    repository.saveContext(SecurityContextHolder.getContext( /* , req, resp */ ));
    return ResultObject.OK();
}
```

控制台验证（截图 111533）：`...role=JAVA讲师, roleKey=ROLE_JAVA_TEACHER ... 管理员, roleKey=ROLE_ADMIN`——角色确实查出来塞进了 User。

授权各环节速查（含装配坑点）以 BASE 为唯一权威：`![[Java服务端-知识-BASE#Spring Security 授权流程速查]]`。

## 三、getAuthorities() 四步演进（课堂真实 bug 现场）

草稿原文："角色权限查出来之后在："——在 `getAuthorities()` 里。截图 111811 → 112216 完整记录了四步演化：

```java
// 第 1 步：骨架先行，返回空（111811 / 111827）
@Override
public Collection<? extends GrantedAuthority> getAuthorities() {
    return List.of();
}

// 第 2 步：开始遍历（112121）
List<GrantedAuthority> list = new ArrayList<>();
for (UserRole userRole : userRoles) {
}

// 第 3 步：角色 key → SimpleGrantedAuthority（112153）
GrantedAuthority grantedAuthority = new SimpleGrantedAuthority(userRole.getRoleKey());

// 第 4 步：装入 list——但 return 还是写死的（112206）
list.add(grantedAuthority);
return List.of();

// 终版：返回装好的 list（112216）
return list;
```

**第 3 步是本日知识点核心**：`GrantedAuthority` 是 Spring Security 的权限令牌接口，`SimpleGrantedAuthority` 是它的字符串实现，构造参数就是角色 key（`ROLE_ADMIN` 等）；`hasRole('ADMIN')` 比对时会自动拼 `ROLE_` 前缀。鉴权（Authentication，你是谁）发生在登录，授权（Authorization，你能干啥）发生在每次方法调用前——两个词别再混。

## 四、方法级鉴权：@PreAuthorize

截图 105012：`addUser` 方法上的角色限制——

```java
@RequestMapping(value = "/addUser")
@PreAuthorize("hasRole('ADMIN')")
public ResultObject addUser(User user) {
    return service.addUser(user);
}
```

- 前提：`SecurityConfig` 上已开 `@EnableMethodSecurity`（09-20 已落，见 BASE `Spring Security 关键组件速查`）。
- 前缀规则：`hasRole('ADMIN')` 自动拼成 `ROLE_ADMIN` 再比对——所以 `role_key` 入库必须带 `ROLE_` 前缀；不想拼前缀就用 `hasAuthority('user:add')` 直接比权限字符串。
- 不通过不抛业务异常，抛 `AccessDeniedException` 走统一异常出口。

## 五、⚠️ 真实踩坑（课堂实录）

1. **`getAuthorities()` 装好了却返回 `List.of()`**（截图 112206）：list 装满了角色，return 还是第 1 步的写死空 list——`hasRole` 全部静默 false。这是最隐蔽的一类 bug：**不报错、只失效**。排查口诀：规则没生效先查装配，再查前缀。
2. **`role_key` 缺 `ROLE_` 前缀**：`hasRole()` 自动拼前缀，你造 `SimpleGrantedAuthority("ADMIN")` 就永远匹配不上 `hasRole('ADMIN')`；要么 key 带前缀，要么改用 `hasAuthority`。
3. **权限查出来还没装配**：Mapper 已声明 `selectUserPermissions`，控制台 `userPermissions=null`——本日到角色为止，权限点装配留待后续（接 09-23 `PreAuthorize` 表达式与按钮级权限）。
4. **登录查询必须带 `active = 1`**：冻结用户要能立刻失效，`where uname = #{uname} and active = 1`，别查出来再判。
5. **断言校验链复用**：`addUser` 的 notNull + hasText 与 `login` 重复（草稿原文"关于模板的封装"）——重复性代码抽方法复用，与 09-20 踩坑 4 同主题。

## 六、课堂作业

- 把考试系统的 `getAuthorities()` 终版落进自己项目，并用 Apifox 验证：`ROLE_ADMIN` 用户能调 `/addUser`、普通用户 403。
- 思考题：权限点（`tb_perm.pkey`）如何也装配进 `getAuthorities()`？`@PreAuthorize("hasAuthority('question:create')")` 该怎么写？（09-23 课堂继续。）

## 附：截图转写清单（20/20）

| 截图 | 转写要点（一句） |
| :--- | :--- |
| 103941 | Workbench：db_exam 五表树 + `tb_perm` 数据行（user:add / /api/user） |
| 105012 | `UserController`：`/addUser` 标 `@PreAuthorize("hasRole('ADMIN')")` |
| 105536 | Workbench：`tb_role` 三行角色（ROLE_ADMIN / ROLE_JAVA_TEACHER / ROLE_JAVA_MANAGER） |
| 105541 | `UserRole` 实体：id / role / roleKey |
| 105738 | 项目树全景 + `UserPermission` 实体（id/pname/pkey/uiComponent/url） |
| 105841 | `User implements UserDetails`：新增 userRoles / userPermissions 集合 |
| 110344 | `SecurityUserDetailServiceImpl`：`loadUserByUsername` + Assert 判空 |
| 110601 | `UserMapper` 四方法：selectByUsername / insertUser / selectUserRoles / selectUserPermissions |
| 110817 | usermapper.xml：`insertUser` 插入 + `selectUserRoles` 联表起手 |
| 111119 | SQLyog：`r_user_role` 联查 uid=1 → 超级管理员 ROLE_ADMIN |
| 111130 | XML 终版：`select tbr.* from tb_role tbr, r_user_role r where tbr.id = r.rid and r.uid = #{u.id}` |
| 111145 | `UserRole` 实体（3 usages 版） |
| 111533 | `UserService`：`setUserRoles` + 控制台打印 ROLE_JAVA_TEACHER / ROLE_ADMIN |
| 111542 | `login` 终版：getPrincipal → selectUserRoles → setAuthentication → saveContext |
| 111811 | `getAuthorities()` 第 1 步：return List.of() |
| 111827 | `User`：getPassword 返回 pwd（UserDetails 方法补全视角） |
| 112121 | `getAuthorities()` 第 2 步：for 循环起手 |
| 112153 | `getAuthorities()` 第 3 步：`new SimpleGrantedAuthority(userRole.getRoleKey())` |
| 112206 | `getAuthorities()` 第 4 步：list.add 完成但 return 仍写死（bug 现场） |
| 112216 | `getAuthorities()` 终版：return list |
