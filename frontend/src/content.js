export const navItems = [
  { to: "/", label: "总览", short: "01", desc: "项目状态与关键结论" },
  { to: "/overview", label: "项目概览", short: "02", desc: "研究对象与系统能力" },
  { to: "/setup", label: "数据与配置", short: "03", desc: "数据边界与实验设置" },
  { to: "/workflow", label: "技术路线", short: "04", desc: "数据、模型、回测流程" },
  { to: "/demo", label: "预测演示", short: "05", desc: "单日预测与交易信号" },
  { to: "/results", label: "实验结果", short: "06", desc: "模型指标与策略比较" },
  { to: "/gallery", label: "可视化图表", short: "07", desc: "论文主图与回测图" },
  { to: "/files", label: "结果文件", short: "08", desc: "CSV 与运行产物" },
  { to: "/defense", label: "答辩提要", short: "09", desc: "创新点、局限与问答" },
];

export const summaryMetrics = [
  {
    label: "测试集 RMSE",
    value: "62.33",
    helper: "Prophet-LSTM",
    detail: "低于 naive 基线 63.35，预测精度达到论文主结果可用状态。",
  },
  {
    label: "测试集 R²",
    value: "0.993889",
    helper: "拟合优度",
    detail: "收益率预测版本保持了较强拟合能力。",
  },
  {
    label: "主策略总收益",
    value: "38.95%",
    helper: "Close-to-Close",
    detail: "当前更适合作为论文和答辩的主策略口径。",
  },
  {
    label: "最大回撤",
    value: "5.84%",
    helper: "风险控制",
    detail: "主策略回撤相对收敛，风险收益表现更稳。",
  },
];

export const overviewCards = [
  {
    title: "研究对象",
    text: "以 COMEX 黄金期货 GC=F 为主标的，结合美元指数、VIX、白银、原油等市场变量构建日频数据集。",
  },
  {
    title: "核心模型",
    text: "使用 Prophet 提取长期趋势，再用 LSTM 学习收益率与残差收益率，形成 Prophet-LSTM 混合预测模型。",
  },
  {
    title: "系统能力",
    text: "系统已接入数据清洗、模型训练、预测评估、量化回测、图表输出和结果文件展示。",
  },
  {
    title: "展示目标",
    text: "前端用于毕业设计答辩展示，重点呈现模型流程、实验结果、可视化图表和最终结论。",
  },
];

export const workflowSteps = [
  {
    index: "01",
    title: "数据采集与清洗",
    text: "自动获取 GC=F、DX-Y.NYB、^VIX、SI=F、CL=F 等历史行情，并按交易日对齐。",
  },
  {
    index: "02",
    title: "特征工程",
    text: "构造收益率、滚动均值、滚动波动率、外生变量收益率和 Prophet 残差相关特征。",
  },
  {
    index: "03",
    title: "Prophet 趋势分解",
    text: "对 log_close 进行趋势和季节性建模，得到基准预测与可解释分解结果。",
  },
  {
    index: "04",
    title: "LSTM 残差修正",
    text: "使用双层 LSTM 学习 log_return 与 residual_return，提升短期非线性变化捕捉能力。",
  },
  {
    index: "05",
    title: "模型评估",
    text: "输出 MAE、RMSE、MAPE、R²，并与 naive、Prophet、LSTM 等模型进行对比。",
  },
  {
    index: "06",
    title: "策略回测",
    text: "分别评估 intraday 与 close-to-close 两种执行口径，输出收益、回撤、夏普和交易次数。",
  },
];

export const moduleCards = [
  {
    title: "数据层",
    file: "src/gold_forecasting/data.py",
    text: "负责行情下载、日期对齐、缺失处理、收益率字段与滚动统计特征构造。",
  },
  {
    title: "模型层",
    file: "src/gold_forecasting/models.py",
    text: "负责 Prophet、LSTM、残差窗口构造、多随机种子训练与预测输出。",
  },
  {
    title: "评估层",
    file: "src/gold_forecasting/evaluate.py",
    text: "负责模型指标计算、预测结果汇总和论文图表生成。",
  },
  {
    title: "回测层",
    file: "src/gold_forecasting/backtest.py",
    text: "负责阈值搜索、双口径回测、净值曲线、回撤曲线和敏感性分析。",
  },
];

export const modelMetricRows = [
  { model: "Naive", mae: "38.87", rmse: "63.35", mape: "1.05%", r2: "0.993688" },
  { model: "Prophet", mae: "874.54", rmse: "1067.82", mape: "22.69%", r2: "-0.793397" },
  { model: "LSTM", mae: "39.83", rmse: "62.80", mape: "1.07%", r2: "0.993798" },
  { model: "Prophet-LSTM", mae: "38.75", rmse: "62.33", mape: "1.04%", r2: "0.993889" },
];

export const strategyRows = [
  {
    mode: "Intraday",
    total: "-6.30%",
    annual: "-3.82%",
    sharpe: "-0.43",
    drawdown: "22.69%",
    trades: "143",
    note: "与当前预测目标不完全匹配，更适合作为对照实验。",
  },
  {
    mode: "Close-to-Close",
    total: "38.95%",
    annual: "21.76%",
    sharpe: "1.57",
    drawdown: "5.84%",
    trades: "64",
    note: "与收益率预测目标更一致，适合作为论文主策略口径。",
  },
];

export const galleryItems = [
  {
    src: "/artifacts/plots/test_predictions.png",
    alt: "测试集预测结果图",
    category: "预测结果",
    title: "测试集预测曲线",
    text: "展示真实价格与各模型预测结果的对比。",
  },
  {
    src: "/artifacts/plots/model_metrics_test.png",
    alt: "测试集指标对比图",
    category: "模型评估",
    title: "模型指标对比",
    text: "展示测试集 MAE、RMSE、MAPE、R² 的模型对比。",
  },
  {
    src: "/artifacts/plots/prophet_components.png",
    alt: "Prophet 分解图",
    category: "模型解释",
    title: "Prophet 趋势分解",
    text: "展示 Prophet 对趋势与季节性结构的分解结果。",
  },
  {
    src: "/artifacts/plots/residual_histogram.png",
    alt: "残差分布图",
    category: "模型解释",
    title: "残差分布",
    text: "用于观察模型误差分布是否集中、是否存在明显偏移。",
  },
  {
    src: "/artifacts/plots/equity_curves_close_to_close.png",
    alt: "收盘到收盘净值曲线图",
    category: "回测结果",
    title: "主策略净值曲线",
    text: "Close-to-Close 口径下的净值轨迹。",
  },
  {
    src: "/artifacts/plots/drawdown_curves_close_to_close.png",
    alt: "收盘到收盘回撤曲线图",
    category: "回测结果",
    title: "主策略回撤曲线",
    text: "展示主策略的风险暴露与回撤控制能力。",
  },
  {
    src: "/artifacts/plots/equity_curves_intraday.png",
    alt: "日内净值曲线图",
    category: "回测结果",
    title: "日内策略净值曲线",
    text: "Intraday 口径下的策略表现，用作对照实验。",
  },
  {
    src: "/artifacts/plots/drawdown_curves_intraday.png",
    alt: "日内回撤曲线图",
    category: "回测结果",
    title: "日内策略回撤曲线",
    text: "Intraday 口径下的回撤表现。",
  },
];

export const fileLinks = [
  ["模型指标", "/artifacts/files/model_metrics.csv", "各模型 MAE、RMSE、MAPE、R² 汇总"],
  ["回测结果", "/artifacts/files/backtest_metrics.csv", "收益率、回撤、夏普、胜率、交易次数"],
  ["预测结果", "/artifacts/files/predictions.csv", "测试集预测值与真实值明细"],
  ["阈值搜索", "/artifacts/files/threshold_search.csv", "验证集策略阈值搜索结果"],
  ["敏感性分析", "/artifacts/files/sensitivity_analysis.csv", "手续费、滑点、阈值变化影响"],
  ["主策略交易明细", "/artifacts/files/hybrid_backtest_close_to_close.csv", "Close-to-Close 策略明细"],
  ["主策略净值数据", "/artifacts/files/equity_curves_close_to_close.csv", "主策略净值曲线源数据"],
  ["清洗后数据集", "/artifacts/files/clean_dataset.csv", "训练使用的完整清洗数据"],
];

export const defenseNotes = [
  {
    title: "创新点",
    text: "将 Prophet 的趋势分解与 LSTM 的非线性时序学习结合，并通过回测完成从预测到策略的闭环验证。",
  },
  {
    title: "主结论",
    text: "Prophet-LSTM 已达到论文主版本可用状态，但更适合 close-to-close 口径，并非所有执行方式都有效。",
  },
  {
    title: "局限性",
    text: "当前仍以单标的、日频数据和固定交易成本为主，后续可扩展到更多资产与更精细的成本模型。",
  },
];

export const quickAnswers = [
  "为什么不是单一 LSTM：单模型可解释性较弱，对长期趋势把握不稳定。",
  "为什么选择 close-to-close：它与收益率预测目标更一致，回测结果也更优。",
  "为什么保留 intraday：它能说明预测力和交易执行方式并不天然等价。",
];

export const experienceFindings = [
  "多页面结构降低滚动成本，用户可以直接进入目标模块。",
  "侧边栏可收缩，答辩投屏时可以把更多空间留给图表和表格。",
  "图表与 CSV 文件从 public 资源目录读取，开发版和构建版都更稳定。",
  "首页优先展示状态和关键结论，避免老师先读大量背景文字。",
];

export const datasetFacts = [
  { label: "主标的", value: "GC=F", desc: "COMEX 黄金期货日频行情" },
  { label: "外生变量", value: "4 类", desc: "美元指数、VIX、白银期货、原油期货" },
  { label: "默认起始日", value: "2015-01-01", desc: "正式实验建议使用长周期日频数据" },
  { label: "数据切分", value: "70/15/15", desc: "训练集、验证集、测试集按时间顺序划分" },
];

export const featureGroups = [
  {
    title: "价格与收益率",
    items: ["open / high / low / close / volume", "log_close", "log_return", "gold_return"],
  },
  {
    title: "外生市场变量",
    items: ["dxy / dxy_return", "vix / vix_return", "silver / silver_return", "oil / oil_return"],
  },
  {
    title: "滚动统计特征",
    items: ["7/14/30 日滚动均值", "7/14/30 日滚动波动率", "滚动收益率均值"],
  },
  {
    title: "Prophet 特征",
    items: ["prophet_log_yhat", "prophet_log_return", "residual_return"],
  },
];

export const modelConfigItems = [
  { label: "预测目标", value: "log_return / residual_return" },
  { label: "窗口长度", value: "60 个交易日" },
  { label: "LSTM 结构", value: "64 单元 + 32 单元，双层结构" },
  { label: "Dropout", value: "0.2" },
  { label: "损失函数", value: "MSE" },
  { label: "优化器", value: "Adam，学习率 1e-3" },
  { label: "Early Stopping", value: "patience = 10" },
  { label: "随机种子", value: "7 / 21 / 42" },
];

export const leakageControls = [
  "训练集、验证集、测试集严格按照时间顺序划分，不打乱样本。",
  "标准化器只在训练集拟合，再应用到验证集和测试集。",
  "回测只使用预测日前已经可获得的信息，避免未来函数。",
  "阈值搜索在验证集完成，测试集只用于最终评估。",
  "测试阶段使用 train + val 重新训练后再评估，减少长区间外推偏差。",
];

export const runArtifacts = [
  { name: "clean_dataset.csv", desc: "清洗并构造特征后的完整数据集" },
  { name: "model_metrics.csv", desc: "模型预测指标汇总" },
  { name: "predictions.csv", desc: "真实值与预测值明细" },
  { name: "backtest_metrics.csv", desc: "策略回测指标汇总" },
  { name: "threshold_search.csv", desc: "验证集阈值搜索结果" },
  { name: "plots/*.png", desc: "论文和答辩使用的可视化图表" },
];

export const presentationFlow = [
  {
    title: "先讲研究问题",
    text: "黄金价格受宏观与市场变量共同影响，单一模型很难同时解释长期趋势和短期非线性波动。",
  },
  {
    title: "再讲模型设计",
    text: "Prophet 负责趋势分解和可解释基准，LSTM 负责学习收益率残差，二者组合形成 Prophet-LSTM。",
  },
  {
    title: "接着展示证据",
    text: "用测试集指标、预测曲线、残差分布和 Prophet 分解图说明模型预测是否可靠。",
  },
  {
    title: "最后落到策略",
    text: "用 close-to-close 回测说明预测结果如何转化为交易信号，同时保留 intraday 作为反例对照。",
  },
];

export const recommendedTechInfo = [
  {
    title: "数据边界",
    text: "建议在答辩中明确数据来源、起止时间、标的代码、外生变量和训练/验证/测试划分比例。",
  },
  {
    title: "无泄漏说明",
    text: "需要强调按时间顺序切分，缩放器只在训练集拟合，回测只使用预测日前可获得的信息。",
  },
  {
    title: "模型结构",
    text: "建议补充 LSTM 窗口长度、层数、隐藏单元、损失函数、优化器、早停策略和随机种子。",
  },
  {
    title: "对比基线",
    text: "需要说明为什么选择 naive、Prophet、LSTM 作为对比模型，以及 Prophet-LSTM 的提升幅度。",
  },
  {
    title: "回测假设",
    text: "建议展示手续费、滑点、阈值搜索、交易次数、最大回撤和夏普比率，避免只讲收益率。",
  },
  {
    title: "局限与改进",
    text: "可以主动说明当前仍是日频单标的研究，后续可扩展到更多资产、更多宏观变量和 walk-forward 重训。",
  },
];
