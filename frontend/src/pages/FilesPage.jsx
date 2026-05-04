import { Download, Search } from "lucide-react";
import { useMemo, useState } from "react";
import PageTitle from "../components/PageTitle";
import { fileLinks } from "../content";

function FilesPage() {
  const [query, setQuery] = useState("");
  const filteredFiles = useMemo(() => {
    const normalized = query.trim().toLowerCase();
    if (!normalized) {
      return fileLinks;
    }
    return fileLinks.filter(([label, href, desc]) =>
      `${label} ${href} ${desc}`.toLowerCase().includes(normalized),
    );
  }, [query]);

  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Artifacts"
        title="结果文件"
        desc="这里集中展示项目真实输出的 CSV 文件，支持搜索和直接下载。"
      />

      <label className="search-field">
        <Search size={16} aria-hidden="true" />
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="搜索文件，例如 model、backtest、predictions"
        />
      </label>

      <div className="artifact-grid">
        {filteredFiles.map(([label, href, desc]) => (
          <a className="artifact-link" href={href} key={href}>
            <span>{label}</span>
            <strong>{href.split("/").pop()}</strong>
            <p>{desc}</p>
            <em>
              <Download size={15} aria-hidden="true" />
              下载 / 打开
            </em>
          </a>
        ))}
      </div>
    </section>
  );
}

export default FilesPage;
