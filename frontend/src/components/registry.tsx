import { defineRegistry } from "@json-render/react";
import { catalog } from "../lib/catalog";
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

export const { registry } = defineRegistry(catalog, {
  components: {
    Section: ({ props, children }) => <Section {...props}>{children}</Section>,
    Row: ({ props, children }) => <Row {...props}>{children}</Row>,
    Column: ({ props, children }) => <Column {...props}>{children}</Column>,
    MetricGroup: ({ props, children }) => <MetricGroup {...props}>{children}</MetricGroup>,
    Metric: ({ props }) => <Metric {...props} />,
    StatCard: ({ props }) => <StatCard {...props} />,
    BarChart: ({ props }) => <BarChartComp {...props} />,
    LineChart: ({ props }) => <LineChartComp {...props} />,
    PieChart: ({ props }) => <PieChartComp {...props} />,
    DataTable: ({ props }) => <DataTable {...props} />,
    KPICompare: ({ props }) => <KPICompare {...props} />,
    ProgressBar: ({ props }) => <ProgressBar {...props} />,
    AlertCard: ({ props }) => <AlertCard {...props} />,
  },
});
