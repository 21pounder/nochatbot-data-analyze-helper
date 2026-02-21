import { Section } from "./Section";
import { MetricGroup } from "./MetricGroup";
import { Metric } from "./Metric";
import { AlertCard } from "./AlertCard";
import { BarChartComp } from "./BarChartComp";
import { LineChartComp } from "./LineChartComp";
import { PieChartComp } from "./PieChartComp";
import { DataTable } from "./DataTable";
import { KPICompare } from "./KPICompare";
import { ProgressBar } from "./ProgressBar";
import { StatCard } from "./StatCard";
import { Row, Column } from "./Row";

export const registry: Record<string, React.ComponentType<any>> = {
  Section,
  MetricGroup,
  Metric,
  AlertCard,
  BarChart: BarChartComp,
  LineChart: LineChartComp,
  PieChart: PieChartComp,
  DataTable,
  KPICompare,
  ProgressBar,
  StatCard,
  Row,
  Column,
};
