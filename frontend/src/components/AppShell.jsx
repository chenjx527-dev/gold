import {
  BarChart3,
  ChevronLeft,
  ChevronRight,
  Database,
  FileText,
  FlaskConical,
  Home,
  Image,
  LineChart,
  Map,
  Presentation,
  Sparkles,
} from "lucide-react";
import { useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { navItems } from "../content";

const iconMap = {
  "/": Home,
  "/overview": Database,
  "/setup": FlaskConical,
  "/workflow": Map,
  "/demo": Sparkles,
  "/results": BarChart3,
  "/gallery": Image,
  "/files": FileText,
  "/defense": Presentation,
};

function AppShell() {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();
  const current = navItems.find((item) => item.to === location.pathname) ?? navItems[0];

  return (
    <div className={`page-shell ${collapsed ? "sidebar-collapsed" : ""}`}>
      <div className="app-layout">
        <aside className="sidebar">
          <div className="sidebar-inner">
            <div className="sidebar-top">
              <div className="brand-row">
                <div className="brand-icon">
                  <LineChart size={22} aria-hidden="true" />
                </div>
                {!collapsed ? (
                  <div>
                    <p className="brand-kicker">Gold Forecast</p>
                    <h1>毕设展示系统</h1>
                  </div>
                ) : null}
              </div>

              <button
                className="icon-button sidebar-toggle"
                type="button"
                onClick={() => setCollapsed((value) => !value)}
                aria-label={collapsed ? "展开侧边栏" : "收起侧边栏"}
                title={collapsed ? "展开侧边栏" : "收起侧边栏"}
              >
                {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
                {!collapsed ? <span>收起</span> : null}
              </button>
            </div>

            <nav className="sidebar-nav" aria-label="页面导航">
              {navItems.map((item) => {
                const Icon = iconMap[item.to] ?? FileText;
                return (
                  <NavLink
                    className={({ isActive }) =>
                      `sidebar-link${isActive ? " active" : ""}${collapsed ? " compact" : ""}`
                    }
                    key={item.to}
                    to={item.to}
                    title={item.label}
                  >
                    <Icon size={18} aria-hidden="true" />
                    {!collapsed ? (
                      <span>
                        <strong>{item.label}</strong>
                        <small>{item.desc}</small>
                      </span>
                    ) : null}
                  </NavLink>
                );
              })}
            </nav>
          </div>
        </aside>

        <div className="content-shell">
          <header className="topbar">
            <div>
              <p className="eyebrow">当前页面</p>
              <h2>{current.label}</h2>
            </div>
            <div className="topbar-actions">
              <a className="secondary-button" href="/artifacts/files/model_metrics.csv">
                <FileText size={16} aria-hidden="true" />
                指标文件
              </a>
              <a className="primary-button" href="#/gallery">
                <Image size={16} aria-hidden="true" />
                查看图表
              </a>
            </div>
          </header>

          <main className="content-panel">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  );
}

export default AppShell;
