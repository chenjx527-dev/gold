import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  CalendarDays,
  Cpu,
  RefreshCw,
  Server,
  Target,
  WifiOff,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import PageTitle from "../components/PageTitle";

const MODEL_API_BASE_URL = (import.meta.env.VITE_MODEL_API_BASE_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

const numberFields = [
  "open",
  "close",
  "prev_close",
  "naive_pred",
  "prophet_pred",
  "lstm_pred",
  "hybrid_pred",
  "hybrid_no_exog_pred",
  "prophet_log_return_pred",
  "lstm_log_return_pred",
  "hybrid_log_return_pred",
  "hybrid_no_exog_log_return_pred",
];

function parseCsv(text) {
  const [headerLine, ...lines] = text.trim().split(/\r?\n/);
  const headers = headerLine.split(",");
  return lines
    .map((line) => {
      const values = line.split(",");
      return headers.reduce((row, header, index) => {
        const raw = values[index] ?? "";
        row[header] = numberFields.includes(header) ? Number(raw) : raw;
        return row;
      }, {});
    })
    .filter((row) => Number.isFinite(row.hybrid_pred) && Number.isFinite(row.close) && Number.isFinite(row.prev_close));
}

async function loadPredictions() {
  try {
    const apiResponse = await fetch("/api/predictions");
    if (apiResponse.ok) {
      const payload = await apiResponse.json();
      if (Array.isArray(payload.rows)) {
        return payload.rows;
      }
    }
  } catch {
    // Vite dev server does not run Vercel functions; static CSV keeps local preview working.
  }

  const csvResponse = await fetch("/artifacts/files/predictions.csv");
  if (!csvResponse.ok) {
    throw new Error("无法加载 predictions.csv，请确认前端 public/artifacts/files 中存在预测结果文件。");
  }
  return parseCsv(await csvResponse.text());
}

function formatPrice(value) {
  if (!Number.isFinite(value)) {
    return "--";
  }
  return value.toFixed(2);
}

function formatPercent(value) {
  if (!Number.isFinite(value)) {
    return "--";
  }
  return `${(value * 100).toFixed(2)}%`;
}

function directionLabel(value) {
  if (value > 0) {
    return "看涨";
  }
  if (value < 0) {
    return "看跌";
  }
  return "中性";
}

function signalLabel(signal) {
  if (signal === "long" || signal === "做多") {
    return "做多";
  }
  if (signal === "short" || signal === "做空") {
    return "做空";
  }
  return "空仓";
}

function signalClass(signal) {
  if (signal === "long" || signal === "做多") {
    return "success";
  }
  if (signal === "short" || signal === "做空") {
    return "danger";
  }
  return "neutral";
}

function ModelDemoPage() {
  const [rows, setRows] = useState([]);
  const [index, setIndex] = useState(0);
  const [loadError, setLoadError] = useState("");
  const [livePrediction, setLivePrediction] = useState(null);
  const [liveStatus, setLiveStatus] = useState("idle");
  const [liveError, setLiveError] = useState("");

  useEffect(() => {
    loadPredictions()
      .then((parsed) => {
        setRows(parsed);
        setIndex(Math.max(parsed.length - 1, 0));
      })
      .catch((error) => setLoadError(error.message));
  }, []);

  async function requestLivePrediction() {
    setLiveStatus("loading");
    setLiveError("");
    try {
      const response = await fetch(`${MODEL_API_BASE_URL}/predict/latest`);
      if (!response.ok) {
        throw new Error(`模型服务返回 ${response.status}`);
      }
      const payload = await response.json();
      setLivePrediction(payload);
      setLiveStatus("success");
    } catch (error) {
      setLivePrediction(null);
      setLiveStatus("error");
      setLiveError(
        `${error.message}。请先启动 Python 模型服务：.\\.venv\\Scripts\\python.exe .\\scripts\\serve_model_api.py --model-dir .\\artifacts_model --port 8000`,
      );
    }
  }

  const current = rows[index];

  const demo = useMemo(() => {
    if (!current) {
      return null;
    }

    const actualReturn = (current.close - current.prev_close) / current.prev_close;
    const predictedReturn = (current.hybrid_pred - current.prev_close) / current.prev_close;
    const error = current.hybrid_pred - current.close;
    const absError = Math.abs(error);
    const directionMatched = Math.sign(actualReturn) === Math.sign(predictedReturn);
    const threshold = 0.003;
    const signal = predictedReturn > threshold ? "做多" : predictedReturn < -threshold ? "做空" : "空仓";

    return {
      actualReturn,
      predictedReturn,
      error,
      absError,
      directionMatched,
      signal,
    };
  }, [current]);

  const liveSignal = livePrediction ? signalLabel(livePrediction.signal) : "--";
  const liveSignalStyle = livePrediction ? signalClass(livePrediction.signal) : "neutral";

  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Model Demo"
        title="模型能力演示"
        desc="该页面分为两部分：上方是真实 Python 模型服务调用，下方是历史测试集样本复盘。答辩时可以先点击实时推理，再用历史样本解释误差、方向判断和策略信号。"
      />

      <div className="demo-intro-grid">
        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Live Inference</p>
              <h2>调用 Prophet-LSTM 模型服务</h2>
            </div>
            <Server size={20} aria-hidden="true" />
          </div>
          <p className="section-desc">
            前端会请求 <code>{MODEL_API_BASE_URL}/predict/latest</code>，后端加载已导出的 Prophet 模型、LSTM 权重、标准化器和最近 60
            日特征窗口，输出下一交易日预测收盘价、预测收益率和交易信号。
          </p>
          <div className="model-service-actions">
            <button className="primary-button" type="button" onClick={requestLivePrediction} disabled={liveStatus === "loading"}>
              <RefreshCw size={16} aria-hidden="true" />
              {liveStatus === "loading" ? "模型推理中..." : "调用模型预测"}
            </button>
            <span className={`service-status ${liveStatus}`}>
              {liveStatus === "success" ? "已连接模型服务" : liveStatus === "error" ? "模型服务未连接" : "等待调用"}
            </span>
          </div>
          {liveError ? (
            <div className="service-error">
              <WifiOff size={18} aria-hidden="true" />
              <span>{liveError}</span>
            </div>
          ) : null}
        </article>

        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">How To Run</p>
              <h2>答辩前启动顺序</h2>
            </div>
            <Cpu size={20} aria-hidden="true" />
          </div>
          <div className="command-list">
            <code>.\.venv\Scripts\python.exe .\scripts\export_inference_model.py --epochs 50</code>
            <code>.\.venv\Scripts\python.exe .\scripts\serve_model_api.py --model-dir .\artifacts_model --port 8000</code>
            <code>cd /d E:\BiShe\frontend && npm run dev</code>
          </div>
        </article>
      </div>

      <div className="summary-grid">
        <article className="metric-card">
          <span>模型服务状态</span>
          <strong>{liveStatus === "success" ? "在线" : liveStatus === "error" ? "离线" : "待调用"}</strong>
          <p>由 FastAPI 提供真实模型推理接口。</p>
        </article>
        <article className="metric-card">
          <span>下一交易日</span>
          <strong>{livePrediction?.next_date ?? "--"}</strong>
          <p>基于最近窗口预测的目标日期。</p>
        </article>
        <article className="metric-card">
          <span>预测收盘价</span>
          <strong>{formatPrice(livePrediction?.predicted_close)}</strong>
          <p>Prophet 趋势项 + LSTM 残差修正。</p>
        </article>
        <article className="metric-card">
          <span>交易信号</span>
          <strong>{liveSignal}</strong>
          <p>阈值规则：超过正负 0.3% 才开仓。</p>
        </article>
      </div>

      {livePrediction ? (
        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Live Result</p>
              <h2>本次模型推理结果</h2>
            </div>
            <Target size={20} aria-hidden="true" />
          </div>
          <div className="live-result-grid">
            <div>
              <span>最近交易日</span>
              <strong>{livePrediction.last_date}</strong>
            </div>
            <div>
              <span>最近收盘价</span>
              <strong>{formatPrice(livePrediction.last_close)}</strong>
            </div>
            <div>
              <span>预测收益率</span>
              <strong>{formatPercent(livePrediction.predicted_return)}</strong>
            </div>
            <div className={`status-pill ${liveSignalStyle}`}>
              <span>模型信号</span>
              <strong>{liveSignal}</strong>
            </div>
          </div>
          <div className="config-list">
            <div className="config-row">
              <span>Prophet 预测对数收益</span>
              <strong>{formatPercent(livePrediction.prophet_log_return_pred)}</strong>
            </div>
            <div className="config-row">
              <span>LSTM 残差修正</span>
              <strong>{formatPercent(livePrediction.residual_return_pred)}</strong>
            </div>
            <div className="config-row">
              <span>推理设备</span>
              <strong>{livePrediction.device}</strong>
            </div>
            <div className="config-row">
              <span>接口来源</span>
              <strong>{livePrediction.source}</strong>
            </div>
          </div>
        </article>
      ) : null}

      <article className="table-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Backtest Replay</p>
            <h2>历史测试样本复盘</h2>
          </div>
          <CalendarDays size={20} aria-hidden="true" />
        </div>
        <p className="section-desc">
          这一部分读取已完成实验的 predictions.csv，用来说明模型在测试集中的实际表现。它不是现场训练，而是论文实验结果的可交互复盘。
        </p>
      </article>

      {loadError ? (
        <article className="table-panel">
          <h2>加载失败</h2>
          <p>{loadError}</p>
        </article>
      ) : null}

      {!current || !demo ? (
        <article className="table-panel">
          <h2>正在加载预测样本</h2>
          <p>正在读取前端内置的预测结果文件。</p>
        </article>
      ) : (
        <>
          <div className="demo-toolbar">
            <label className="range-field">
              <span>测试样本</span>
              <input
                type="range"
                min="0"
                max={rows.length - 1}
                value={index}
                onChange={(event) => setIndex(Number(event.target.value))}
              />
            </label>
            <label className="select-field">
              <span>选择日期</span>
              <select value={index} onChange={(event) => setIndex(Number(event.target.value))}>
                {rows.map((row, rowIndex) => (
                  <option key={row.date} value={rowIndex}>
                    {row.date}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="summary-grid">
            <article className="metric-card">
              <span>交易日</span>
              <strong>{current.date}</strong>
              <p>当前选择的测试样本日期。</p>
            </article>
            <article className="metric-card">
              <span>预测收盘价</span>
              <strong>{formatPrice(current.hybrid_pred)}</strong>
              <p>Prophet-LSTM 输出。</p>
            </article>
            <article className="metric-card">
              <span>真实收盘价</span>
              <strong>{formatPrice(current.close)}</strong>
              <p>当天真实市场结果。</p>
            </article>
            <article className="metric-card">
              <span>绝对误差</span>
              <strong>{formatPrice(demo.absError)}</strong>
              <p>预测值与真实值的距离。</p>
            </article>
          </div>

          <div className="demo-grid">
            <article className="table-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">Prediction</p>
                  <h2>单日预测解释</h2>
                </div>
                <Target size={20} aria-hidden="true" />
              </div>
              <div className="comparison-bars">
                <div>
                  <span>前收盘价</span>
                  <strong>{formatPrice(current.prev_close)}</strong>
                </div>
                <div>
                  <span>真实收盘价</span>
                  <strong>{formatPrice(current.close)}</strong>
                </div>
                <div>
                  <span>模型预测价</span>
                  <strong>{formatPrice(current.hybrid_pred)}</strong>
                </div>
              </div>
              <div className="signal-panel">
                <div>
                  <span>预测方向</span>
                  <strong>{directionLabel(demo.predictedReturn)}</strong>
                </div>
                <div>
                  <span>真实方向</span>
                  <strong>{directionLabel(demo.actualReturn)}</strong>
                </div>
                <div className={demo.directionMatched ? "status-pill success" : "status-pill danger"}>
                  {demo.directionMatched ? "方向判断正确" : "方向判断错误"}
                </div>
              </div>
            </article>

            <article className="table-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">Trading Signal</p>
                  <h2>策略信号模拟</h2>
                </div>
                <Activity size={20} aria-hidden="true" />
              </div>
              <div className="signal-card">
                {demo.predictedReturn >= 0 ? (
                  <ArrowUpRight size={34} aria-hidden="true" />
                ) : (
                  <ArrowDownRight size={34} aria-hidden="true" />
                )}
                <div>
                  <span>基于预测收益率的信号</span>
                  <strong>{demo.signal}</strong>
                  <p>阈值使用主策略 close-to-close 的 0.3%。</p>
                </div>
              </div>
              <div className="config-list">
                <div className="config-row">
                  <span>预测收益率</span>
                  <strong>{formatPercent(demo.predictedReturn)}</strong>
                </div>
                <div className="config-row">
                  <span>真实收益率</span>
                  <strong>{formatPercent(demo.actualReturn)}</strong>
                </div>
                <div className="config-row">
                  <span>预测误差</span>
                  <strong>{formatPrice(demo.error)}</strong>
                </div>
              </div>
            </article>
          </div>

          <article className="table-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Model Compare</p>
                <h2>同一交易日的模型预测对比</h2>
              </div>
              <CalendarDays size={20} aria-hidden="true" />
            </div>
            <div className="table-scroll">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>模型</th>
                    <th>预测收盘价</th>
                    <th>误差</th>
                    <th>绝对误差</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    ["Naive", current.naive_pred],
                    ["Prophet", current.prophet_pred],
                    ["LSTM", current.lstm_pred],
                    ["Prophet-LSTM", current.hybrid_pred],
                    ["Hybrid No Exog", current.hybrid_no_exog_pred],
                  ]
                    .filter(([, value]) => Number.isFinite(value))
                    .map(([model, value]) => {
                      const error = value - current.close;
                      return (
                        <tr key={model}>
                          <td>{model}</td>
                          <td>{formatPrice(value)}</td>
                          <td>{formatPrice(error)}</td>
                          <td>{formatPrice(Math.abs(error))}</td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </div>
          </article>
        </>
      )}
    </section>
  );
}

export default ModelDemoPage;
