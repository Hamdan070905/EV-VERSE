import { Activity } from "lucide-react";

export default function MetricCard({
  title,
  value,
  unit,
  icon: Icon = Activity,
  color = "#00e5ff",
  subtitle = "",
  trend = null,
  status = "normal" // 'normal' | 'warning' | 'critical'
}) {
  const statusColorClass =
    status === "critical" ? "metric-status-critical" :
    status === "warning" ? "metric-status-warning" : "metric-status-normal";

  return (
    <div className={`metric-card ${statusColorClass}`}>
      <div className="metric-heading">
        <span className="metric-title">{title}</span>
        <div className="metric-icon-wrap" style={{ color: color }}>
          <Icon size={18} />
        </div>
      </div>

      <div className="metric-value">
        <span className="value-digits">{value ?? "--"}</span>
        {unit && <span className="value-unit">{unit}</span>}
      </div>

      <div className="metric-footer">
        {subtitle && <span className="metric-subtitle">{subtitle}</span>}
        {trend && <span className={`metric-trend ${trend.type}`}>{trend.text}</span>}
      </div>
    </div>
  );
}
