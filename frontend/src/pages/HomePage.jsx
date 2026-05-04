import { ArrowRight, BarChart3, CheckCircle2, Image } from "lucide-react";
import PageTitle from "../components/PageTitle";
import { experienceFindings, summaryMetrics } from "../content";

function HomePage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Dashboard"
        title="黄金价格预测与量化交易毕设展示"
        desc="面向答辩场景的企业简洁风展示系统，重点呈现项目状态、核心结论、图表和结果文件。"
        actions={
          <>
            <a className="primary-button" href="#/results">
              <BarChart3 size={16} aria-hidden="true" />
              查看结果
            </a>
            <a className="secondary-button" href="#/gallery">
              <Image size={16} aria-hidden="true" />
              打开图表
            </a>
          </>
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

      <div className="dashboard-grid">
        <article className="feature-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Main Conclusion</p>
              <h2>主策略口径建议采用 Close-to-Close</h2>
            </div>
            <CheckCircle2 size={22} aria-hidden="true" />
          </div>
          <p>
            当前模型预测的是下一交易日收盘相对前收盘的变化，因此 Close-to-Close 回测口径更贴合预测目标。
            该口径下 Prophet-LSTM 策略累计收益率为 38.95%，夏普比率为 1.57。
          </p>
          <a className="text-link" href="#/results">
            查看策略比较
            <ArrowRight size={15} aria-hidden="true" />
          </a>
        </article>

        <article className="visual-preview">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Preview</p>
              <h2>测试集预测曲线</h2>
            </div>
          </div>
          <img src="/artifacts/plots/test_predictions.png" alt="测试集预测曲线预览" />
        </article>
      </div>

      <div className="insight-grid">
        {experienceFindings.map((item) => (
          <article className="surface-card" key={item}>
            <h3>体验优化</h3>
            <p>{item}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

export default HomePage;
