import { Download, TrendingUp } from "lucide-react";
import PageTitle from "../components/PageTitle";
import { modelMetricRows, strategyRows, summaryMetrics } from "../content";

function ResultsPage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Results"
        title="实验结果"
        desc="集中展示模型预测指标和量化回测结果，减少答辩时来回打开 CSV 的负担。"
        actions={
          <a className="primary-button" href="/artifacts/files/model_metrics.csv">
            <Download size={16} aria-hidden="true" />
            下载指标
          </a>
        }
      />

      <div className="summary-grid">
        {summaryMetrics.map((item) => (
          <article className="metric-card" key={item.label}>
            <span>{item.helper}</span>
            <strong>{item.value}</strong>
            <p>{item.label}</p>
          </article>
        ))}
      </div>

      <div className="result-grid">
        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Model Metrics</p>
              <h2>测试集模型指标</h2>
            </div>
            <TrendingUp size={20} aria-hidden="true" />
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>模型</th>
                  <th>MAE</th>
                  <th>RMSE</th>
                  <th>MAPE</th>
                  <th>R²</th>
                </tr>
              </thead>
              <tbody>
                {modelMetricRows.map((row) => (
                  <tr key={row.model}>
                    <td>{row.model}</td>
                    <td>{row.mae}</td>
                    <td>{row.rmse}</td>
                    <td>{row.mape}</td>
                    <td>{row.r2}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>

        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Backtest</p>
              <h2>策略回测比较</h2>
            </div>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>口径</th>
                  <th>累计收益</th>
                  <th>年化收益</th>
                  <th>夏普</th>
                  <th>最大回撤</th>
                  <th>交易数</th>
                </tr>
              </thead>
              <tbody>
                {strategyRows.map((row) => (
                  <tr key={row.mode}>
                    <td>{row.mode}</td>
                    <td>{row.total}</td>
                    <td>{row.annual}</td>
                    <td>{row.sharpe}</td>
                    <td>{row.drawdown}</td>
                    <td>{row.trades}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      </div>

      <article className="feature-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Conclusion</p>
            <h2>预测有效性需要匹配交易执行口径</h2>
          </div>
        </div>
        <p>
          Prophet-LSTM 在测试集 RMSE 上略优于 naive，说明模型具备预测改进；但 intraday 回测表现较弱，
          close-to-close 口径更符合收益率预测目标，因此应作为论文主策略结果展示。
        </p>
      </article>
    </section>
  );
}

export default ResultsPage;
