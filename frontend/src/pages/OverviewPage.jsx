import { Database, LineChart, MonitorUp, Target } from "lucide-react";
import PageTitle from "../components/PageTitle";
import { overviewCards } from "../content";

const icons = [Target, LineChart, Database, MonitorUp];

function OverviewPage() {
  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Overview"
        title="项目概览"
        desc="这一页只保留项目基本信息，帮助用户快速理解系统做什么、为什么做、做到什么程度。"
      />

      <div className="card-grid two-up">
        {overviewCards.map((card, index) => {
          const Icon = icons[index] ?? Target;
          return (
            <article className="surface-card" key={card.title}>
              <div className="card-icon">
                <Icon size={20} aria-hidden="true" />
              </div>
              <h3>{card.title}</h3>
              <p>{card.text}</p>
            </article>
          );
        })}
      </div>
    </section>
  );
}

export default OverviewPage;
