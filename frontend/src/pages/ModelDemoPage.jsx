import { Activity, ArrowDownRight, ArrowUpRight, CalendarDays, Target } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import PageTitle from "../components/PageTitle";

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
    // Vite dev does not run Vercel functions; the static CSV fallback keeps local preview working.
  }

  const csvResponse = await fetch("/artifacts/files/predictions.csv");
  if (!csvResponse.ok) {
    throw new Error("无法加载 predictions.csv");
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

function ModelDemoPage() {
  const [rows, setRows] = useState([]);
  const [index, setIndex] = useState(0);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    loadPredictions()
      .then((parsed) => {
        setRows(parsed);
        setIndex(Math.max(parsed.length - 1, 0));
      })
      .catch((error) => setLoadError(error.message));
  }, []);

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
    const signal = predictedReturn > threshold ? "做多" : predictedReturn < -threshold ? "做空" : "观望";

    return {
      actualReturn,
      predictedReturn,
      error,
      absError,
      directionMatched,
      signal,
    };
  }, [current]);

  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Model Demo"
        title="模型预测能力演示"
        desc="该页面直接读取 predictions.csv，展示 Prophet-LSTM 对某一个测试交易日的预测、误差、方向判断和策略信号。"
      />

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
              <p>当前选择的测试样本日期</p>
            </article>
            <article className="metric-card">
              <span>预测收盘价</span>
              <strong>{formatPrice(current.hybrid_pred)}</strong>
              <p>Prophet-LSTM 输出</p>
            </article>
            <article className="metric-card">
              <span>真实收盘价</span>
              <strong>{formatPrice(current.close)}</strong>
              <p>当天真实市场结果</p>
            </article>
            <article className="metric-card">
              <span>绝对误差</span>
              <strong>{formatPrice(demo.absError)}</strong>
              <p>预测值与真实值的距离</p>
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
