import { ChevronLeft, ChevronRight, Download, Eye, Maximize2, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import PageTitle from "../components/PageTitle";
import { galleryItems } from "../content";

const categories = ["全部", ...Array.from(new Set(galleryItems.map((item) => item.category)))];

function GalleryPage() {
  const [category, setCategory] = useState("全部");
  const [selected, setSelected] = useState(galleryItems[0]);
  const [isLightboxOpen, setIsLightboxOpen] = useState(false);

  const visibleItems = useMemo(() => {
    if (category === "全部") {
      return galleryItems;
    }
    return galleryItems.filter((item) => item.category === category);
  }, [category]);

  const selectedIndex = Math.max(
    visibleItems.findIndex((item) => item.title === selected.title),
    0,
  );

  function selectCategory(nextCategory) {
    const nextItems =
      nextCategory === "全部"
        ? galleryItems
        : galleryItems.filter((chart) => chart.category === nextCategory);
    setCategory(nextCategory);
    setSelected(nextItems[0] ?? galleryItems[0]);
  }

  function showPrevious() {
    const nextIndex = selectedIndex === 0 ? visibleItems.length - 1 : selectedIndex - 1;
    setSelected(visibleItems[nextIndex]);
  }

  function showNext() {
    const nextIndex = selectedIndex === visibleItems.length - 1 ? 0 : selectedIndex + 1;
    setSelected(visibleItems[nextIndex]);
  }

  useEffect(() => {
    if (!isLightboxOpen) {
      return undefined;
    }

    function handleKeyDown(event) {
      if (event.key === "Escape") {
        setIsLightboxOpen(false);
      }
      if (event.key === "ArrowLeft") {
        showPrevious();
      }
      if (event.key === "ArrowRight") {
        showNext();
      }
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isLightboxOpen, selectedIndex, visibleItems]);

  return (
    <section className="page-section">
      <PageTitle
        eyebrow="Visualization"
        title="可视化图表"
        desc="图表接入真实训练产物，支持分类筛选、点击放大、键盘切换和直接打开原图，适合答辩现场投屏展示。"
        actions={
          <a className="secondary-button" href={selected.src}>
            <Download size={16} aria-hidden="true" />
            打开当前图
          </a>
        }
      />

      <div className="segmented-control" role="tablist" aria-label="图表分类">
        {categories.map((item) => (
          <button
            className={item === category ? "segment active" : "segment"}
            key={item}
            type="button"
            onClick={() => selectCategory(item)}
          >
            {item}
          </button>
        ))}
      </div>

      <div className="visual-layout">
        <article className="visual-viewer">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">{selected.category}</p>
              <h2>{selected.title}</h2>
            </div>
            <button
              className="icon-button"
              type="button"
              onClick={() => setIsLightboxOpen(true)}
              aria-label="放大查看当前图表"
              title="放大查看"
            >
              <Maximize2 size={18} aria-hidden="true" />
            </button>
          </div>
          <button
            className="image-open-button"
            type="button"
            onClick={() => setIsLightboxOpen(true)}
            aria-label={`放大查看${selected.title}`}
          >
            <img src={selected.src} alt={selected.alt} />
          </button>
          <p>{selected.text}</p>
        </article>

        <div className="gallery-list">
          {visibleItems.map((item) => (
            <button
              className={selected.title === item.title ? "gallery-option active" : "gallery-option"}
              key={item.title}
              type="button"
              onClick={() => setSelected(item)}
            >
              <img src={item.src} alt="" aria-hidden="true" />
              <span>
                <strong>{item.title}</strong>
                <small>{item.category}</small>
              </span>
            </button>
          ))}
        </div>
      </div>

      {isLightboxOpen ? (
        <div className="lightbox" role="dialog" aria-modal="true" aria-label="图表放大预览">
          <button
            className="lightbox-backdrop"
            type="button"
            aria-label="关闭放大预览"
            onClick={() => setIsLightboxOpen(false)}
          />
          <div className="lightbox-panel">
            <div className="lightbox-header">
              <div>
                <p className="eyebrow">{selected.category}</p>
                <h2>{selected.title}</h2>
              </div>
              <button
                className="icon-button"
                type="button"
                onClick={() => setIsLightboxOpen(false)}
                aria-label="关闭"
              >
                <X size={18} aria-hidden="true" />
              </button>
            </div>

            <div className="lightbox-body">
              <button className="icon-button lightbox-arrow" type="button" onClick={showPrevious} aria-label="上一张">
                <ChevronLeft size={20} aria-hidden="true" />
              </button>
              <img src={selected.src} alt={selected.alt} />
              <button className="icon-button lightbox-arrow" type="button" onClick={showNext} aria-label="下一张">
                <ChevronRight size={20} aria-hidden="true" />
              </button>
            </div>

            <div className="lightbox-footer">
              <p>{selected.text}</p>
              <a className="secondary-button" href={selected.src}>
                <Eye size={16} aria-hidden="true" />
                打开原图
              </a>
            </div>
          </div>
        </div>
      ) : null}
    </section>
  );
}

export default GalleryPage;
