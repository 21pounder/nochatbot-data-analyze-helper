import { defineCatalog } from "@json-render/core";
import { schema } from "@json-render/react";
import { z } from "zod";

const datasetSchema = z.object({ name: z.string(), data: z.array(z.number()) });

export const catalog = defineCatalog(schema, {
  components: {
    Section: {
      props: z.object({ title: z.string() }),
      slots: ["default"],
      description: "Top-level container section with a title",
    },
    Row: {
      props: z.object({ gap: z.number().optional() }),
      slots: ["default"],
      description: "Horizontal flex layout",
    },
    Column: {
      props: z.object({ flex: z.number().optional() }),
      slots: ["default"],
      description: "Vertical column inside a Row",
    },
    MetricGroup: {
      props: z.object({}),
      slots: ["default"],
      description: "Horizontal group of Metric/StatCard children",
    },
    Metric: {
      props: z.object({
        label: z.string(),
        value: z.string(),
        trend: z.string().optional(),
      }),
      description: "Simple metric display card",
    },
    StatCard: {
      props: z.object({
        label: z.string(),
        value: z.string(),
        trend: z.string().optional(),
        sparkline: z.array(z.number()).optional(),
      }),
      description: "Enhanced metric card with mini sparkline chart",
    },
    BarChart: {
      props: z.object({
        labels: z.array(z.string()),
        datasets: z.array(datasetSchema),
        title: z.string().optional(),
        summary: z.string().optional(),
      }),
      description: "Bar chart for categorical comparisons only",
    },
    LineChart: {
      props: z.object({
        labels: z.array(z.string()),
        datasets: z.array(datasetSchema),
        title: z.string().optional(),
        summary: z.string().optional(),
      }),
      description: "Line chart for time-series and sequential trends",
    },
    PieChart: {
      props: z.object({
        data: z.array(z.object({ name: z.string(), value: z.number() })),
        title: z.string().optional(),
        summary: z.string().optional(),
      }),
      description: "Pie chart for proportions and distributions",
    },
    DataTable: {
      props: z.object({
        columns: z.array(z.string()),
        rows: z.array(z.array(z.union([z.string(), z.number()]))),
      }),
      description: "Generic data table with columns and rows",
    },
    KPICompare: {
      props: z.object({
        items: z.array(z.object({
          label: z.string(),
          current: z.string(),
          previous: z.string(),
          change: z.number(),
        })),
      }),
      description: "KPI comparison table showing current vs previous values",
    },
    ProgressBar: {
      props: z.object({
        label: z.string(),
        value: z.number(),
        max: z.number().optional(),
        color: z.string().optional(),
        summary: z.string().optional(),
      }),
      description: "Progress bar for ratio/percentage values (0-100)",
    },
    AlertCard: {
      props: z.object({
        level: z.enum(["warning", "success"]),
        findings: z.array(z.string()),
      }),
      description: "Alert card showing warnings or success findings",
    },
  },
  actions: {},
});
