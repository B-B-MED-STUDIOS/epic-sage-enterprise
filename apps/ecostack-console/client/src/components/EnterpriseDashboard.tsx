import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { Decision, TelecomTrace } from "@shared/schema";
import { API_BASE } from "@/lib/queryClient";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import { Download, ShieldCheck, DollarSign, Activity, FileCheck2 } from "lucide-react";
import { EVENT_TYPE_LABELS } from "@/lib/ecostack";

function auditRef(id: number) {
  return `AUD-${String(id).padStart(6, "0")}`;
}

export default function EnterpriseDashboard() {
  const [revenuePerEvent, setRevenuePerEvent] = useState(7500);

  const { data: decisions } = useQuery<Decision[]>({ queryKey: ["/api/decisions"] });
  const { data: traces } = useQuery<TelecomTrace[]>({ queryKey: ["/api/telecom-traces"] });

  const stats = useMemo(() => {
    const list = decisions ?? [];
    const total = list.length;
    const approved = list.filter((d) => d.outcome === "approved").length;
    const blocked = total - approved;
    const approvalRate = total ? Math.round((approved / total) * 1000) / 10 : 0;
    const avgLatency = total ? Math.round(list.reduce((s, d) => s + d.latencyMs, 0) / total) : 0;
    const revenue = approved * revenuePerEvent;
    return { total, approved, blocked, approvalRate, avgLatency, revenue };
  }, [decisions, revenuePerEvent]);

  const telecomStats = useMemo(() => {
    const list = traces ?? [];
    const oz7 = list.filter((t) => t.protocol === "OZ7");
    const ss7 = list.filter((t) => t.protocol === "SS7");
    const avg = (arr: TelecomTrace[]) =>
      arr.length ? Math.round(arr.reduce((s, t) => s + t.securityScore, 0) / arr.length) : null;
    return { total: list.length, oz7Score: avg(oz7), ss7Score: avg(ss7) };
  }, [traces]);

  const chartData = useMemo(() => {
    const list = [...(decisions ?? [])].sort((a, b) => a.id - b.id);
    let cumulative = 0;
    return list.map((d) => {
      if (d.outcome === "approved") cumulative += revenuePerEvent;
      return { seq: `#${d.id}`, revenue: cumulative };
    });
  }, [decisions, revenuePerEvent]);

  const auditRows = useMemo(
    () => [...(decisions ?? [])].sort((a, b) => b.id - a.id),
    [decisions]
  );

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <Activity className="size-3.5" /> Events processed
            </div>
            <div className="mt-1 text-xl font-semibold" data-testid="stat-total-events">
              {stats.total}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <FileCheck2 className="size-3.5" /> Approval rate
            </div>
            <div className="mt-1 text-xl font-semibold" data-testid="stat-approval-rate">
              {stats.approvalRate}%
            </div>
            <div className="text-xs text-muted-foreground">{stats.approved} approved · {stats.blocked} blocked</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <Activity className="size-3.5" /> Avg latency
            </div>
            <div className="mt-1 text-xl font-semibold" data-testid="stat-avg-latency">
              {stats.avgLatency}ms
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <ShieldCheck className="size-3.5" /> OZ7 vs SS7 security
            </div>
            <div className="mt-1 text-sm font-medium">
              {telecomStats.oz7Score ?? "—"} <span className="text-muted-foreground">vs</span> {telecomStats.ss7Score ?? "—"}
            </div>
            <div className="text-xs text-muted-foreground">avg score, {telecomStats.total} traces</div>
          </CardContent>
        </Card>
        <Card className="border-primary/40">
          <CardContent className="p-4">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <DollarSign className="size-3.5" /> Simulated revenue
            </div>
            <div className="mt-1 text-xl font-semibold text-primary" data-testid="stat-revenue">
              ${stats.revenue.toLocaleString()}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Revenue accrual</CardTitle>
          <CardDescription>
            Illustrative: every approved governance event is treated as one billable unit at the price below.
            Defaults to the $7.5k civic deployment sprint rate from the BBMEDS profitability plan — this is a
            simulation, not live billing data.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-end gap-3">
            <div className="max-w-56 space-y-1.5">
              <Label htmlFor="revenue-per-event" className="text-xs">
                Revenue per approved event (AUD)
              </Label>
              <Input
                id="revenue-per-event"
                type="number"
                min={0}
                step={500}
                value={revenuePerEvent}
                onChange={(e) => setRevenuePerEvent(Number(e.target.value) || 0)}
                data-testid="input-revenue-per-event"
              />
            </div>
          </div>
          <div className="h-56">
            {chartData.length === 0 ? (
              <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
                No events yet — run the governance simulator to populate this chart.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={chartData}>
                  <defs>
                    <linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="hsl(var(--primary))" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="hsl(var(--primary))" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis dataKey="seq" tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" />
                  <YAxis tick={{ fontSize: 11 }} stroke="hsl(var(--muted-foreground))" tickFormatter={(v) => `$${v}`} />
                  <Tooltip
                    formatter={(v: number) => [`$${v.toLocaleString()}`, "Cumulative revenue"]}
                    contentStyle={{
                      background: "hsl(var(--popover))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: 8,
                      fontSize: 12,
                    }}
                  />
                  <Area type="monotone" dataKey="revenue" stroke="hsl(var(--primary))" fill="url(#revenueFill)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex-row items-center justify-between space-y-0">
          <div>
            <CardTitle className="text-lg">Audit trail</CardTitle>
            <CardDescription>Every governance event logged with a stable audit reference.</CardDescription>
          </div>
          <Button variant="outline" size="sm" asChild data-testid="button-export-audit">
            <a href={`${API_BASE}/api/audit/export.csv`} download="bbmeds-audit-trail.csv">
              <Download className="size-4" />
              Export CSV
            </a>
          </Button>
        </CardHeader>
        <CardContent>
          {!auditRows.length ? (
            <div className="text-sm text-muted-foreground" data-testid="text-empty-audit">
              No audit entries yet.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Audit ref</TableHead>
                  <TableHead>Time</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Final authority</TableHead>
                  <TableHead>Outcome</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {auditRows.map((d) => (
                  <TableRow key={d.id} data-testid={`row-audit-${d.id}`}>
                    <TableCell className="font-mono text-xs">{auditRef(d.id)}</TableCell>
                    <TableCell className="whitespace-nowrap font-mono text-xs text-muted-foreground">
                      {new Date(d.createdAt).toLocaleString()}
                    </TableCell>
                    <TableCell className="text-sm">{EVENT_TYPE_LABELS[d.eventType] ?? d.eventType}</TableCell>
                    <TableCell className="font-mono text-xs">{d.finalAuthority}</TableCell>
                    <TableCell>
                      <Badge variant={d.outcome === "approved" ? "default" : "destructive"}>{d.outcome}</Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
