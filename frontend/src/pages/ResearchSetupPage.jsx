import { CheckCircle2, Database, Layers, Settings2, ShieldCheck } from "lucide-react";
import PageTitle from "../components/PageTitle";
import {
  datasetFacts,
  featureGroups,
  leakageControls,
  modelConfigItems,
  runArtifacts,
} from "../content";

function ResearchSetupPage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Experiment Setup"
        title="数据与模型配置"
        desc="这一页专门回答评委最关心的实验严谨性问题：数据从哪里来、特征怎么构造、模型怎么设定、如何避免数据泄漏。"
      />

      <div className="summary-grid">
        {datasetFacts.map((item) => (
          <article className="metric-card" key={item.label}>
            <span>{item.label}</span>
            <strong>{item.value}</strong>
            <p>{item.desc}</p>
          </article>
        ))}
      </div>

      <div className="setup-grid">
        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Features</p>
              <h2>特征构造</h2>
            </div>
            <Layers size={20} aria-hidden="true" />
          </div>
          <div className="feature-list">
            {featureGroups.map((group) => (
              <div className="feature-group" key={group.title}>
                <h3>{group.title}</h3>
                <ul>
                  {group.items.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </article>

        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Model Config</p>
              <h2>模型参数</h2>
            </div>
            <Settings2 size={20} aria-hidden="true" />
          </div>
          <div className="config-list">
            {modelConfigItems.map((item) => (
              <div className="config-row" key={item.label}>
                <span>{item.label}</span>
                <strong>{item.value}</strong>
              </div>
            ))}
          </div>
        </article>
      </div>

      <div className="setup-grid">
        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">No Leakage</p>
              <h2>无数据泄漏设计</h2>
            </div>
            <ShieldCheck size={20} aria-hidden="true" />
          </div>
          <div className="check-list">
            {leakageControls.map((item) => (
              <div className="check-row" key={item}>
                <CheckCircle2 size={17} aria-hidden="true" />
                <p>{item}</p>
              </div>
            ))}
          </div>
        </article>

        <article className="table-panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Artifacts</p>
              <h2>运行产物</h2>
            </div>
            <Database size={20} aria-hidden="true" />
          </div>
          <div className="artifact-list compact">
            {runArtifacts.map((item) => (
              <div className="artifact-row" key={item.name}>
                <strong>{item.name}</strong>
                <p>{item.desc}</p>
              </div>
            ))}
          </div>
        </article>
      </div>
    </section>
  );
}

export default ResearchSetupPage;
