import { Section } from "./Section";
import { MetricGroup } from "./MetricGroup";
import { Metric } from "./Metric";
import { AlertCard } from "./AlertCard";
import { BarChartComp } from "./BarChartComp";
import { DataTable } from "./DataTable";

export const registry: Record<string, React.ComponentType<any>> = {
  Section,
  MetricGroup,
  Metric,
  AlertCard,
  BarChart: BarChartComp,
  DataTable,
};
