# EmoCEG Showcase

面向社交聊天场景的情感增强对话系统展示仓库，包含两部分：

- 主项目：人格化回复、长期记忆、联网搜索、CEG 场景修正、微信接入
- 微调实验：基于 ChatGLM 的 P-Tuning 参数高效微调探索

本仓库是从原始毕业设计工作区中提取出的展示版副本，保留核心代码、实验脚本和结果图，去掉了打印材料、第三方大仓库副本、私密数据和超大训练文件。

## 项目亮点

- 将对话任务拆分为 `提示词生成 -> 搜索增强 -> 初次回复 -> CEG 修正 -> 记忆回写`
- 支持命令行聊天和微信自动回复两种使用方式
- 从聊天记录中抽取长期记忆与日程安排，提升后续回复的场景感知
- 保留了 P-Tuning 数据构建与训练参数组织，用于展示参数高效微调能力

## 仓库结构

```text
src/
  chatbot_core/     对话核心链路
  wechat/           微信自动回复接入脚本
  demo_data/        脱敏后的示例记忆文件
  cli_main.py       命令行入口
finetune/
  generate_data.py          聊天记录转训练集
  normalize_douban_text.py  原始语料清洗
  build_dialog_dataset.py   对话数据构建
  run_ptuning.py            P-Tuning 训练命令封装
  configs/ptuning_v2.yaml   P-Tuning 配置
  data_samples/             脱敏训练样例
assets/
  模型对比图
docs/
  系统设计与实验说明
```

## 主项目能力

### 1. 人格化聊天

- 通过 `src/chatbot_core/build_prompt.py` 构建聊天 persona
- 回复风格偏真实社交，而不是传统助手式表达

### 2. 联网搜索增强

- `src/chatbot_core/internet.py` 先判断问题是否需要联网
- 如果需要，再构建搜索词、抓取网页、提炼参考资料

### 3. CEG 场景修正

- `src/chatbot_core/ceg.py` 会结合当前时间、记忆和日程，对模型初始回复做二次审核
- 目标是减少不合时宜、突兀或不符合对方偏好的回复

### 4. 长期记忆

- `src/chatbot_core/memory.py` 会在对话后抽取个人信息和日程安排
- 结果写入 `src/demo_data/` 下的记忆文件，供后续回复使用

### 5. 微信接入

- `src/wechat/demo.py` 基于 `wxauto` 做消息监听与自动回复
- 用于展示该系统在真实社交软件中的落地形态

## P-Tuning 展示

P-Tuning 部分位于 `finetune/`，主要展示：

- 聊天数据清洗与格式转换
- 多轮对话训练样本构建
- `pre_seq_len` 等关键超参数组织方式
- 基于 `ptuning_v2.yaml` 的参数高效微调配置

更详细说明见 [docs/experiment.md](/E:/biye/biye_showcase_repo/docs/experiment.md)。

## 运行方式

### 环境变量

复制 `.env.example`，并设置：

- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`（可选）
- `EMOCEG_PROXY_URL`（可选，联网搜索代理）

### 命令行聊天

```bash
python src/cli_main.py
```

### 微信自动回复

```bash
python src/wechat/demo.py
```

需要本机先安装并登录 PC 微信，同时安装 `wxauto`。

## 展示素材

- 架构草图：[framework_overview.drawio](/E:/biye/biye_showcase_repo/docs/framework_overview.drawio)
- 模型对比图：[model_comparison.png](/E:/biye/biye_showcase_repo/assets/model_comparison.png)
- 雷达图：[model_radar_normalized_comparison.png](/E:/biye/biye_showcase_repo/assets/model_radar_normalized_comparison.png)
- ROC-AUC 对比图：[model_roc_auc_comparison.png](/E:/biye/biye_showcase_repo/assets/model_roc_auc_comparison.png)
