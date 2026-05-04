import { ClipboardCheck, Lightbulb, MessageSquareText, ShieldCheck } from "lucide-react";
import PageTitle from "../components/PageTitle";
import { defenseNotes, presentationFlow, quickAnswers, recommendedTechInfo } from "../content";

function DefensePage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Defense"
        title="答辩提要"
        desc="预测模型不适合像普通系统那样现场录入操作，所以展示重点应放在问题定义、模型链路、结果证据和回测验证。"
      />

      <div className="defense-grid">
        <div className="card-grid">
          {defenseNotes.map((item) => (
            <article className="surface-card" key={item.title}>
              <div className="card-icon">
                <ShieldCheck size={18} aria-hidden="true" />
              </div>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </article>
          ))}
        </div>

        <div className="qa-board">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Q&A</p>
              <h2>高频问答</h2>
            </div>
            <MessageSquareText size={20} aria-hidden="true" />
          </div>
          <div className="qa-list">
            {quickAnswers.map((item) => (
              <p key={item}>{item}</p>
            ))}
          </div>
        </div>
      </div>

      <article className="table-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Presentation Flow</p>
            <h2>建议给评委的讲解顺序</h2>
          </div>
          <Lightbulb size={20} aria-hidden="true" />
        </div>
        <div className="presentation-grid">
          {presentationFlow.map((item, index) => (
            <div className="presentation-step" key={item.title}>
              <span>{String(index + 1).padStart(2, "0")}</span>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </div>
          ))}
        </div>
      </article>

      <article className="table-panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Technical Checklist</p>
            <h2>建议补充进展示或论文的技术信息</h2>
          </div>
          <ClipboardCheck size={20} aria-hidden="true" />
        </div>
        <div className="recommendation-list">
          {recommendedTechInfo.map((item) => (
            <div className="recommendation-item" key={item.title}>
              <h3>{item.title}</h3>
              <p>{item.text}</p>
            </div>
          ))}
        </div>
      </article>
    </section>
  );
}

export default DefensePage;
