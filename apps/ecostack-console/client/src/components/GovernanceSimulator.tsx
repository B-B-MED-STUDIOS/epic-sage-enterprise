import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery } from "@tanstack/react-query";
import { apiRequest, queryClient } from "@/lib/queryClient";
import { decisionRequestSchema } from "@shared/schema";
import type { DecisionRequest, Decision } from "@shared/schema";
import { EVENT_TYPE_LABELS } from "@/lib/ecostack";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { motion } from "framer-motion";
import { ArrowRight, CheckCircle2, Loader2, XCircle } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

const STEP_DELAY_MS = 450;

export default function GovernanceSimulator() {
  const { toast } = useToast();
  const [trace, setTrace] = useState<Decision | null>(null);
  const [visibleSteps, setVisibleSteps] = useState(0);

  const form = useForm<DecisionRequest>({
    resolver: zodResolver(decisionRequestSchema),
    defaultValues: { eventType: "operational", description: "" },
  });

  const { data: decisions, isLoading: logLoading } = useQuery<Decision[]>({
    queryKey: ["/api/decisions"],
  });

  const mutation = useMutation({
    mutationFn: async (data: DecisionRequest) => {
      const res = await apiRequest("POST", "/api/decisions", data);
      return (await res.json()) as Decision;
    },
    onSuccess: (decision) => {
      setTrace(decision);
      setVisibleSteps(0);
      let i = 0;
      const interval = setInterval(() => {
        i += 1;
        setVisibleSteps(i);
        if (i >= 5) {
          clearInterval(interval);
          queryClient.invalidateQueries({ queryKey: ["/api/decisions"] });
        }
      }, STEP_DELAY_MS);
    },
    onError: () => {
      toast({ variant: "destructive", title: "Simulation failed", description: "Could not reach the governance engine." });
    },
  });

  const onSubmit = (data: DecisionRequest) => mutation.mutate(data);

  const steps = trace
    ? [
        { label: "Entry Point", value: trace.entryPoint },
        { label: "Routed By", value: trace.routedBy },
        { label: "Executed By", value: trace.executedBy },
        { label: "Final Authority", value: trace.finalAuthority },
        { label: "Outcome", value: trace.outcome === "approved" ? "Approved" : "Blocked", isOutcome: true },
      ]
    : [];

  return (
    <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Submit an event</CardTitle>
          <CardDescription>
            Simulates the governance command chain: SCROSS routing → EPIC.OS ruleset → execution → final authority.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4" data-testid="form-decision">
              <FormField
                control={form.control}
                name="eventType"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Event type</FormLabel>
                    <Select onValueChange={field.onChange} defaultValue={field.value}>
                      <FormControl>
                        <SelectTrigger data-testid="select-event-type">
                          <SelectValue placeholder="Select event type" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        {Object.entries(EVENT_TYPE_LABELS).map(([value, label]) => (
                          <SelectItem key={value} value={value} data-testid={`option-event-${value}`}>
                            {label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="description"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Event description</FormLabel>
                    <FormControl>
                      <Textarea
                        placeholder="e.g. issue building permit for 12 Smith St"
                        className="resize-none font-mono text-sm"
                        rows={3}
                        data-testid="textarea-description"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <Button type="submit" className="w-full" disabled={mutation.isPending} data-testid="button-submit-decision">
                {mutation.isPending ? <Loader2 className="animate-spin" /> : null}
                Route through the stack
              </Button>
              <p className="text-xs text-muted-foreground">
                Try including a term like "override" or "bypass" to see EPIC.OS block the request.
              </p>
            </form>
          </Form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Command trace</CardTitle>
          <CardDescription>Live routing path for the most recent submitted event.</CardDescription>
        </CardHeader>
        <CardContent>
          {!trace ? (
            <div className="flex h-32 items-center justify-center text-sm text-muted-foreground" data-testid="text-no-trace">
              Submit an event to see it routed through EPIC.OS.
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center gap-2" data-testid="trace-steps">
                {steps.map((s, idx) => (
                  <div key={s.label} className="flex items-center gap-2">
                    <motion.div
                      initial={{ opacity: 0, y: 6 }}
                      animate={visibleSteps > idx ? { opacity: 1, y: 0 } : { opacity: 0.2, y: 6 }}
                      transition={{ duration: 0.3 }}
                      className={`rounded-md border px-3 py-2 text-sm ${
                        s.isOutcome
                          ? visibleSteps > idx
                            ? trace.outcome === "approved"
                              ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                              : "border-rose-500/40 bg-rose-500/10 text-rose-600 dark:text-rose-400"
                            : "border-border bg-muted/40"
                          : "border-border bg-muted/40"
                      }`}
                      data-testid={`step-${s.label.toLowerCase().replace(/\s/g, "-")}`}
                    >
                      <div className="text-xs text-muted-foreground">{s.label}</div>
                      <div className="flex items-center gap-1 font-mono text-sm font-medium">
                        {s.isOutcome && visibleSteps > idx ? (
                          trace.outcome === "approved" ? (
                            <CheckCircle2 className="size-4" />
                          ) : (
                            <XCircle className="size-4" />
                          )
                        ) : null}
                        {s.value}
                      </div>
                    </motion.div>
                    {idx < steps.length - 1 && <ArrowRight className="size-4 text-muted-foreground" />}
                  </div>
                ))}
              </div>
              {visibleSteps >= steps.length && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="rounded-md border border-border bg-muted/30 p-3 text-sm"
                  data-testid="text-decision-reason"
                >
                  <span className="text-muted-foreground">Reasoning: </span>
                  {trace.reason}
                  <span className="ml-2 text-xs text-muted-foreground">({trace.latencyMs}ms simulated latency)</span>
                </motion.div>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      <Card className="lg:col-span-2">
        <CardHeader>
          <CardTitle className="text-lg">Decision log</CardTitle>
          <CardDescription>Persisted history of every simulated governance event.</CardDescription>
        </CardHeader>
        <CardContent>
          {logLoading ? (
            <div className="text-sm text-muted-foreground">Loading log…</div>
          ) : !decisions?.length ? (
            <div className="text-sm text-muted-foreground" data-testid="text-empty-log">
              No decisions logged yet.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Description</TableHead>
                  <TableHead>Final authority</TableHead>
                  <TableHead>Outcome</TableHead>
                  <TableHead className="text-right">Latency</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {decisions.map((d) => (
                  <TableRow key={d.id} data-testid={`row-decision-${d.id}`}>
                    <TableCell className="whitespace-nowrap font-mono text-xs text-muted-foreground">
                      {new Date(d.createdAt).toLocaleTimeString()}
                    </TableCell>
                    <TableCell className="text-sm">{EVENT_TYPE_LABELS[d.eventType] ?? d.eventType}</TableCell>
                    <TableCell className="max-w-64 truncate text-sm" title={d.description}>
                      {d.description}
                    </TableCell>
                    <TableCell className="font-mono text-xs">{d.finalAuthority}</TableCell>
                    <TableCell>
                      <Badge
                        variant={d.outcome === "approved" ? "default" : "destructive"}
                        data-testid={`badge-outcome-${d.id}`}
                      >
                        {d.outcome}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right font-mono text-xs text-muted-foreground">
                      {d.latencyMs}ms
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
