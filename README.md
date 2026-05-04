# 黄金价格预测与量化交易闭环毕设项目

本项目围绕 `GC=F` 日频黄金期货，构建一条完整的毕业设计证据链：

- 数据采集与特征工程
- Prophet 基准趋势分解
- LSTM 残差修正预测
- 预测误差评估与消融实验
- 向量化策略回测
- React 答辩展示前端
- FastAPI 模型推理接口

## 项目结构

```text
E:\BiShe
├─ src\gold_forecasting\        # 训练、评估、推理核心代码
├─ scripts\                     # 运行脚本
├─ frontend\                    # React + Vite 答辩展示前端
├─ artifacts_run_preview\       # 已完成实验结果与图表
└─ artifacts_model\             # 已导出的在线推理模型包
```

## 训练主流程

```powershell
.\.venv\Scripts\python.exe .\scripts\run_pipeline.py --start-date 2015-01-01 --output-dir .\artifacts --epochs 100 --batch-size 32
```

训练完成后会输出：

- `clean_dataset.csv`
- `predictions.csv`
- `model_metrics.csv`
- `backtest_metrics.csv`
- `threshold_search.csv`
- `sensitivity_analysis.csv`
- `plots/` 下的论文图表

## 在线推理服务

前端的“预测演示”页面不是只读静态结果，它可以调用本地 Python 模型服务完成一次真实推理。

先导出模型包：

```powershell
.\.venv\Scripts\python.exe .\scripts\export_inference_model.py --epochs 50
```

再启动模型 API：

```powershell
.\.venv\Scripts\python.exe .\scripts\serve_model_api.py --model-dir .\artifacts_model --port 8000
```

接口示例：

```text
GET http://127.0.0.1:8000/predict/latest
```

该接口会加载 Prophet 模型、LSTM 权重、标准化器和最近 60 日特征窗口，返回下一交易日预测收盘价、预测收益率、交易信号和推理设备。

## 前端展示

```powershell
cd /d E:\BiShe\frontend
npm install
npm run dev
```

访问：

```text
http://127.0.0.1:5173/#/demo
```

如果模型 API 部署在其他地址，可在前端配置：

```text
VITE_MODEL_API_BASE_URL=https://your-model-api.example.com
```

## 部署说明

前端可以部署到 Vercel，因为它本质上是 React 静态站点，并且内置了已完成实验结果的图表与 CSV。

但完整的模型在线推理不能只靠 Vercel 静态前端完成，因为 Prophet、PyTorch LSTM 和模型文件需要 Python 运行环境。推荐部署方式是：

- Vercel 部署 `frontend`
- Python/FastAPI 模型服务部署到 Render、Railway、云服务器或本机
- 前端通过 `VITE_MODEL_API_BASE_URL` 调用模型 API

## 当前验证结果

- `npm run build` 已通过
- `python -m compileall src scripts` 已通过
- 本地 `FastAPI /predict/latest` 已返回真实模型推理结果
- 本地前端 `/#/demo` 已验证可以点击按钮调用模型 API
