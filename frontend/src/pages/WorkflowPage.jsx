import { Code2, GitBranch, Play } from "lucide-react";
import PageTitle from "../components/PageTitle";
import { moduleCards, workflowSteps } from "../content";

function WorkflowPage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Workflow"
        title="技术路线"
        desc="技术路线单独成页，方便答辩时按“数据、模型、评估、回测”的顺序讲清楚。"
        actions={
          <a className="secondary-button" href="/artifacts/files/model_metrics.csv">
            <Play size={16} aria-hidden="true" />
            查看实验输出
          </a>
        }
      />

      <div className="workflow-layout">
        <div className="timeline-panel">
          {workflowSteps.map((item) => (
            <article className="timeline-item" key={item.index}>
              <span className="timeline-index">{item.index}</span>
              <div>
                <h3>{item.title}</h3>
                <p>{item.text}</p>
              </div>
            </article>
          ))}
        </div>

        <div className="module-grid">
          {moduleCards.map((item) => (
            <article className="surface-card compact" key={item.title}>
              <div className="card-icon">
                <Code2 size={18} aria-hidden="true" />
              </div>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
              <span className="file-pill">
                <GitBranch size={14} aria-hidden="true" />
                {item.file}
              </span>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

export default WorkflowPage;
