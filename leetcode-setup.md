# VSCode 刷题插件安装清单（力扣 + 竞赛）

> 适用：Windows + VSCode，主力语言 C++（力扣 Python3 亦可）
> 更新时间：2026-09-20
> 分类：🔄 双向（VSCode↔力扣全同步） / ➡️ 单向或本地（竞赛向）

---

## 一、🔄 双向：力扣中国站刷题提交

### 1. vscode-leetcode（官方主力，必装）
- **扩展市场搜**：`LeetCode`，认准 **作者 Sheng Chen，ID `shengchen.vscode-leetcode`，火焰图标**
- 别装名字相近的第三方（登录/提交流程会坏）
- **安装后必须改两处设置**（否则 90% 概率登录失败 / 题目加载不出）：

```json
{
  "leetcode.endpoint": "https://leetcode.cn",
  "leetcode.country": "cn"
}
```

- **登录方式**：点击火焰图标 → `LeetCode: Sign in` → 选 **Email 或 Google**，走浏览器 OAuth 跳转
  - ⚠️ **不要选 GitHub 账号**（插件不支持）
  - ⚠️ 弹窗白屏 → 临时关掉 uBlock 等广告拦截插件
- **功能**：拉题目（自动带描述+示例用例）→ 写代码 → 一键测试 → 一键提交，成绩同步回力扣账号
- **检查网络**：终端跑 `curl -I https://leetcode.cn/api/problems/all/`，返回 200 才正常

### 2. labuladong.leetcode-helper（附讲解，推荐）
- **扩展市场搜**：`labuladong`，ID `labuladong.leetcode-helper`
- 同时支持 leetcode.cn / leetcode.com
- 题列表带 ✨ = 有讲解，可看思路/跳转详解（solo 自学者的福利）
- **登录方式**（两种任选，推荐 cURL）：
  1. 网页登录力扣 → F12 开发者工具 → Network → 刷新 → 右键第一个请求 → `Copy as cURL (bash)`
  2. 在 VSCode 里 `LeetCode: Sign in` 粘贴这段 cURL 命令
  - cURL 里必须含 `csrftoken=xxx` 和 `LEETCODE_SESSION=xxx` 才算有效

---

## 二、➡️ 单向 / 本地竞赛向（Codeforces、ACM 模式、比赛）

> 这就是打 CF / 百度之星那套本地流程：写 main + stdin/stdout，一键编译运行。

### 3. Code Runner（必装）
- **功能**：一键运行当前单文件（70+ 语言）
- **关键配置**（打比赛保命，C++20 + O2 + Wall）：

```json
{
  "code-runner.executorMap": {
    "cpp": "cd $dir && g++ -std=c++20 -O2 -Wall -Wextra -Wshadow $fileName -o $fileNameWithoutExt && $dir$fileNameWithoutExt"
  },
  "code-runner.saveFileBeforeRun": true,
  "code-runner.runInTerminal": true,
  "code-runner.clearPreviousOutput": true
}
```

- 前提：系统里有 g++/MinGW（或 Dev-C++ 自带的编译器目录加进 PATH）

### 4. 配套插件
| 插件 | 作用 | 必装? |
|------|------|-------|
| **C/C++**（微软官方，ID `ms-vscode.cpptools`） | 补全、跳转、断点调试 | ✅ |
| **Better C++ Syntax** | 语法高亮更清晰 | 推荐 |
| **Competitive Programming Helper** | 测试用例管理、自动抓样例 | 可选 |
| **Error Lens** | 错误/警告直接标在行内 | 推荐 |
| **GitLens** | 看 diff、历史，配合 push 留痕 | 推荐 |

---

## 三、一键装配顺序（2 分钟）

1. VSCode 扩展市场（Ctrl+Shift+X）逐一搜装：`LeetCode`（Sheng Chen）→ `labuladong` → `Code Runner` → `C/C++` → 其余可选
2. 打开设置（Ctrl+,）→ 右上角 `{}` 进入 settings.json → 把上面两段 JSON 合并进去
3. **重启 VSCode**，确认左侧出现火焰图标
4. 火焰图标 → Sign in → 走 OAuth 登录力扣中国站
5. 打开一题试试：出现题目描述 = 成功

---

## 四、踩坑速查

| 症状 | 原因 | 解法 |
|------|------|------|
| 登录没反应 / 白屏 | 装错插件 或 广告拦截 | 确认插件 ID；关广告拦截重试 |
| 题目列表空白 | endpoint 没改 | 设成 `https://leetcode.cn` + country `cn`，重新登录 |
| 提交失败 | 会话过期 | 重新 Sign in / 重新复制 cURL |
| 力扣本地跑不了 | 插件是"类/函数"模式，无 main | 用 Code Runner 自己写 main 行（ACM 模式），或切 Python 快速验证 |
| curl 里没有 LEETCODE_SESSION | 复制的请求不对 | 刷新后复制第一个 document 请求 |

---

## 五、给你的一句话

**刷力扣 → vscode-leetcode（cn 端点）；想看讲解 → 加 labuladong；打比赛/CF → Code Runner + C/C++。**
三套各管一摊，互不冲突，一次装齐。
