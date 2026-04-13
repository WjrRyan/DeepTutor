<div align="center">

<img src="assets/logo-ver2.png" alt="DeepTutor" width="140" style="border-radius: 15px;">

# DeepTutor x OpenMAIC

### 面向教学场景的对话式智能备课与互动课堂生成系统

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js&logoColor=white)](https://nextjs.org/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=flat-square)](LICENSE)

</div>

---

## 项目简介

这个项目基于 [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) 做了面向教学场景的二次开发，把 `DeepTutor` 的对话能力、知识库能力、学习记忆能力，与 `OpenMAIC` 的互动课堂生成能力整合到了一条自然的工作流里。

目标不是再做一个独立的“课堂管理后台”，而是把老师最自然的工作入口放回到聊天本身：

1. 老师先用 DeepTutor 讨论教学目标
2. 系统基于对话上下文自动整理课堂意图
3. 老师确认和修改课堂参数
4. 一键调用 OpenMAIC 生成互动课堂
5. 课堂结果、摘要、链接、薄弱点与下一步建议再回写到 DeepTutor

换句话说，这一版把 “聊天式备课” 和 “互动课堂生成” 真正连成了闭环。

---

## 我的创新点

这部分是这次改造最核心的价值。

### 1. 对话式建课，而不是表单式建课

传统课堂生成工具通常要求用户先填一堆字段，再点击生成。  
这一版改成了：

- 先聊天
- 再从聊天里抽取课堂意图
- 最后做一次轻量确认

这样老师的输入成本更低，也更符合真实备课习惯。

### 2. 新增“课堂意图确认层”

我没有让系统在用户每次聊天后都直接生成课堂，而是在 `DeepTutor -> OpenMAIC` 中间加了一层 **Classroom Intent Dialog**：

- 自动预填 `topic`
- 自动预填 `goal`
- 自动带入 `language`
- 自动带入 `knowledge base context`
- 自动建议 `learner level / duration / teaching style / scenes`

这层设计的意义是：

- 保留 AI 自动整理上下文的效率
- 保留老师最终确认和修改的控制权
- 避免“自动生成过头”的误触发

### 3. Chat-native，而不是新开一套后台

这次改造最大的产品策略之一是：

> 不新做一个老师后台，不做一个新入口，而是把 OpenMAIC 的课堂生成变成 DeepTutor 聊天流的一部分。

所以课堂状态被直接嵌回聊天区：

- 生成中
- 已完成
- 已同步
- 可打开课堂链接
- 可查看课堂摘要
- 可查看薄弱概念
- 可查看建议下一步

这让整个系统显得更像一个“持续协作的 AI 教学助手”，而不是多个工具的拼接。

### 4. 课堂结果反向沉淀到学习系统

OpenMAIC 不再只是一个“生成了就结束”的外部服务。  
在这一版里，课堂生成结果会继续写回 DeepTutor：

- 写回当前 session
- 写入 Notebook
- 作为后续教学追问的上下文

这意味着课堂生成结果不仅能被打开查看，还能继续参与后续教学流程，比如：

- 基于课堂结果继续出题
- 根据薄弱点安排下一课
- 继续生成作业或复习计划

### 5. 尽量少改动架构，却把能力串起来

这次实现没有推翻 DeepTutor 原有架构，而是走了“低侵入整合”路线：

- 复用现有聊天工作区
- 新增最小课堂 API 与 service 层
- 复用 SQLite session / notebook / memory 体系
- 复用现有前端消息流
- 在聊天响应下追加 `Build classroom` 动作

所以这次改造的一个重要工程创新点是：

> 用最小的系统侵入，做出最明显的产品形态变化。

---

## 主要改动点

### 后端

新增或强化了以下能力：

- 新增 `classrooms` API 路由
- 新增 OpenMAIC 适配服务层
- 新增课堂任务创建 / 查询 / 结果回写逻辑
- 扩展 SQLite 持久化，支持 `classroom_sessions`
- 课堂结果可同步回 Notebook 与会话消息

### 前端

前端主改动集中在聊天工作区：

- 为助手消息增加 `Build classroom` 动作
- 新增课堂意图确认对话框
- 新增课堂状态卡片组件
- 增加课堂任务轮询刷新逻辑
- 支持将当前聊天、知识库和讲解内容整理成建课请求

### 文档

README 被重写为更适合这个分支/项目形态的中文说明，重点突出：

- 项目价值
- 产品创新
- 核心改动
- 运行方法
- OpenMAIC 配置方式
- 演示截图

---

## 功能截图

### 1. 聊天工作区中的课堂卡片

![DeepTutor OpenMAIC workspace](assets/README/screenshots/chat-workspace.png)

你可以看到课堂结果已经不再是“跳出去的外部链接”，而是成为聊天流的一部分。

### 2. 课堂意图确认对话框

![DeepTutor OpenMAIC intent dialog](assets/README/screenshots/classroom-intent-dialog.png)

这个确认层是这次产品体验上的关键改动之一：  
AI 负责预填和整理，老师负责确认和微调。

---

## 核心使用流程

### 标准流程

1. 老师在 DeepTutor 中输入教学需求
2. DeepTutor 生成讲解 / 备课建议
3. 点击 **Build classroom**
4. 系统弹出课堂意图确认框
5. 修改并确认：
   - Topic
   - Teaching Goal
   - Learner Level
   - Duration
   - Teaching Style
   - Preferred Scenes
6. DeepTutor 调用 OpenMAIC 创建课堂
7. 前端轮询任务状态并展示课堂卡片
8. 课堂完成后结果回写到 DeepTutor

### 推荐演示 Prompt

```text
I need to teach vector dot product to high school students tomorrow.
Help me prepare a 20-minute interactive lesson with clear visuals and a quick quiz.
```

---

## 系统结构

### 高层结构

```text
Teacher Chat
   ↓
DeepTutor Workspace
   ↓
Classroom Intent Draft
   ↓
OpenMAIC Job Creation
   ↓
Job Polling + Classroom Cards
   ↓
Notebook / Chat / Memory Sync
```

### 责任划分

#### DeepTutor 负责

- 聊天与教学意图理解
- 课堂意图整理与确认
- 课堂任务状态管理
- 会话与 notebook 持久化
- 后续追问上下文承接

#### OpenMAIC 负责

- 互动课堂生成
- 课堂内容产物输出
- 课堂链接与生成结果返回

---

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/HKUDS/DeepTutor.git
cd DeepTutor
```

### 2. 创建 Python 环境

```bash
conda create -n deeptutor python=3.11
conda activate deeptutor
```

或者：

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements/server.txt
pip install -e .

cd web
npm install
cd ..
```

### 4. 配置环境变量

复制模板：

```bash
cp .env.example .env
```

最少需要配置：

```dotenv
# LLM
LLM_BINDING=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-xxx
LLM_HOST=https://api.openai.com/v1

# Embedding（知识库需要）
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_API_KEY=sk-xxx
EMBEDDING_HOST=https://api.openai.com/v1
EMBEDDING_DIMENSION=3072
```

如果你要启用 OpenMAIC 集成，还需要：

```dotenv
OPENMAIC_BASE_URL=http://localhost:3000
OPENMAIC_API_KEY=
OPENMAIC_GENERATE_PATH=/api/generate-classroom
OPENMAIC_JOB_PATH_TEMPLATE=/api/generate-classroom/{job_id}
```

其中：

- `OPENMAIC_BASE_URL` 是必须的
- `OPENMAIC_API_KEY` 视你的 OpenMAIC 服务是否需要鉴权而定
- 其余路径参数通常可以保持默认

### 5. 启动服务

后端：

```bash
python -m deeptutor.api.run_server
```

前端：

```bash
cd web
npm run dev -- -p 3782
```

启动后访问：

```text
http://localhost:3782
```

---

## OpenMAIC 集成说明

### 当前 MVP 已支持

- 聊天触发建课
- 课堂意图确认
- OpenMAIC job 创建
- 课堂状态卡片展示
- 课堂完成后结果回写
- Notebook 同步

### 当前版本暂未重点解决

- 自动判断“何时应该强提醒建课”
- 多课堂批量管理后台
- 完整的教师分析面板
- 基于课堂结果自动生成作业 / 下一课（可作为下一阶段）

---

## 适合谁用

这个版本尤其适合以下场景：

- 老师快速备课
- 教学设计原型验证
- AI 教学助手产品探索
- 把“问答式 AI”升级成“任务型教学工作流”

---

## 我这版的定位

相比上游 DeepTutor，这个分支更强调：

> 把 AI 从“回答问题”推进到“参与教学流程”

也就是说，这不是单纯把 OpenMAIC 接进来，而是让 DeepTutor 开始具备一种新的产品能力：

- 能理解教学目标
- 能整理课堂生成意图
- 能协同外部课堂引擎
- 能把生成结果继续纳入学习系统

这才是这次改动真正有意思的地方。

---

## 后续可继续扩展的方向

如果继续做下去，我建议优先扩这几个方向：

1. **课堂结果一键转作业**
2. **课堂结果一键生成下节课计划**
3. **根据学生薄弱点自动推荐补充材料**
4. **把知识库章节直接转为课程序列**
5. **加入教师工作台与课堂历史管理**

---

## 致谢

- 上游项目：[HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor)
- 互动课堂生成能力来源：OpenMAIC

---

如果你在做 AI 教学、互动课堂、对话式备课或教学工作流产品，这个版本会比原始的“单点问答系统”更接近一个真正可演示、可扩展的产品原型。
