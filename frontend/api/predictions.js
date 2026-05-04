import fs from "node:fs";
import path from "node:path";

const numericFields = new Set([
  "open",
  "close",
  "prev_close",
  "naive_pred",
  "prophet_pred",
  "lstm_pred",
  "hybrid_pred",
  "hybrid_no_exog_pred",
  "prophet_log_return_pred",
  "lstm_log_return_pred",
  "hybrid_log_return_pred",
  "hybrid_no_exog_log_return_pred",
  "residual",
  "residual_return",
]);

function parseCsv(text) {
  const [headerLine, ...lines] = text.trim().split(/\r?\n/);
  const headers = headerLine.split(",");

  return lines
    .map((line) => {
      const values = line.split(",");
      return headers.reduce((row, header, index) => {
        const raw = values[index] ?? "";
        row[header] = numericFields.has(header) ? Number(raw) : raw;
        return row;
      }, {});
    })
    .filter(
      (row) =>
        Number.isFinite(row.close) &&
        Number.isFinite(row.prev_close) &&
        Number.isFinite(row.hybrid_pred),
    );
}

export default function handler(request, response) {
  const csvPath = path.join(process.cwd(), "public", "artifacts", "files", "predictions.csv");
  const csv = fs.readFileSync(csvPath, "utf8");
  const rows = parseCsv(csv);
  const { date, limit } = request.query;

  if (date) {
    const row = rows.find((item) => item.date === date);
    if (!row) {
      response.status(404).json({ error: "Prediction date not found" });
      return;
    }
    response.status(200).json({ source: "vercel-api", row });
    return;
  }

  const parsedLimit = Number(limit);
  const data = Number.isFinite(parsedLimit) && parsedLimit > 0 ? rows.slice(-parsedLimit) : rows;
  response.status(200).json({ source: "vercel-api", rows: data });
}
