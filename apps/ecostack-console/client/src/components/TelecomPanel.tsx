import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery } from "@tanstack/react-query";
import { apiRequest, queryClient } from "@/lib/queryClient";
import { telecomRequestSchema } from "@shared/schema";
import type { TelecomRequest, TraceHop } from "@shared/schema";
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
import { Progress } from "@/components/ui/progress";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { motion } from "framer-motion";
import { Loader2, ShieldCheck, ShieldAlert } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

type TelecomTraceResult = {
  id: number;
  protocol: string;
  message: string;
  hops: TraceHop[];
  securityScore: number;
  latencyMs: number;
  createdAt: string;
};

const STEP_DELAY_MS = 400;

export default function TelecomPanel() {
  const { toast } = useToast();
  const [trace, setTrace] = useState<TelecomTraceResult | null>(null);
  const [visibleHops, setVisibleHops] = useState(0);

  const form = useForm<TelecomRequest>({
    resolver: zodResolver(telecomRequestSchema),
    defaultValues: { protocol: "OZ7", message: "" },
  });

  const { data: traces, isLoading: logLoading } = useQuery<TelecomTraceResult[]>({
    queryKey: ["/api/telecom-traces"],
  });

  const mutation = useMutation({
    mutationFn: async (data: TelecomRequest) => {
      const res = await apiRequest("POST", "/api/telecom-traces", data);
      return (await res.json()) as TelecomTraceResult;
    },
    onSuccess: (result) => {
      setTrace(result);
      setVisibleHops(0);
      let i = 0;
      const interval = setInterval(() => {
        i += 1;
        setVisibleHops(i);
        if (i >= result.hops.length) {
          clearInterval(interval);
          queryClient.invalidateQueries({ queryKey: ["/api/telecom-traces"] });
        }
      }, STEP_DELAY_MS);
    },
    onError: () => {
      toast({ variant: "destructive", title: "Trace failed", description: "Could not reach the telecom simulator." });
    },
  });

  const onSubmit = (data: TelecomRequest) => mutation.mutate(data);

  return (
    <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Route a message</CardTitle>
          <CardDescription>
            Compares OZ7 (sovereign protocol) against legacy SS7 interconnect routing.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Form {...form}>
            <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4" data-testid="form-telecom">
              <FormField
                control={form.control}
                name="protocol"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Protocol</FormLabel>
                    <Select onValueChange={field.onChange} defaultValue={field.value}>
                      <FormControl>
                        <SelectTrigger data-testid="select-protocol">
                          <SelectValue placeholder="Select protocol" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectItem value="OZ7" data-testid="option-protocol-oz7">OZ7 (sovereign)</SelectItem>
                        <SelectItem value="SS7" data-testid="option-protocol-ss7">Legacy SS7</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="message"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Message / call description</FormLabel>
                    <FormControl>
                      <Textarea
                        placeholder="e.g. voice call from UNI device to council duty officer"
                        className="resize-none font-mono text-sm"
                        rows={3}
                        data-testid="textarea-message"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
              <Button type="submit" className="w-full" disabled={mutation.isPending} data-testid="button-submit-telecom">
                {mutation.isPending ? <Loader2 className="animate-spin" /> : null}
                Run trace
              </Button>
              <p className="text-xs text-muted-foreground">
                This is an illustrative simulation of the documented OZ7/SS7 architecture, not a live carrier connection.
              </p>
            </form>
          </Form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Hop-by-hop trace</CardTitle>
          <CardDescription>Simulated routing path and resulting security posture.</CardDescription>
        </CardHeader>
        <CardContent>
          {!trace ? (
            <div className="flex h-32 items-center justify-center text-sm text-muted-foreground" data-testid="text-no-telecom-trace">
              Run a trace to compare sovereign vs legacy routing.
            </div>
          ) : (
            <div className="space-y-4">
              <div className="space-y-2" data-testid="telecom-hops">
                {trace.hops.map((hop, idx) => (
                  <motion.div
                    key={hop.label}
                    initial={{ opacity: 0, x: -8 }}
                    animate={visibleHops > idx ? { opacity: 1, x: 0 } : { opacity: 0.15, x: -8 }}
                    transition={{ duration: 0.3 }}
                    className={`flex items-start gap-3 rounded-md border p-3 text-sm ${
                      hop.secure
                        ? "border-emerald-500/30 bg-emerald-500/5"
                        : "border-amber-500/30 bg-amber-500/5"
                    }`}
                    data-testid={`hop-${idx}`}
                  >
                    {hop.secure ? (
                      <ShieldCheck className="mt-0.5 size-4 shrink-0 text-emerald-600 dark:text-emerald-400" />
                    ) : (
                      <ShieldAlert className="mt-0.5 size-4 shrink-0 text-amber-600 dark:text-amber-400" />
                    )}
                    <div>
                      <div className="font-mono text-sm font-medium">{hop.label}</div>
                      <div className="text-xs text-muted-foreground">{hop.detail}</div>
                    </div>
                  </motion.div>
                ))}
              </div>
              {visibleHops >= trace.hops.length && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-md border border-border p-3">
                    <div className="mb-2 flex items-center justify-between text-xs text-muted-foreground">
                      <span>Security score</span>
                      <span className="font-mono text-sm font-medium text-foreground" data-testid="text-security-score">
                        {trace.securityScore}/100
                      </span>
                    </div>
                    <Progress value={trace.securityScore} data-testid="progress-security-score" />
                  </div>
                  <div className="flex items-center justify-between rounded-md border border-border p-3">
                    <span className="text-xs text-muted-foreground">Simulated latency</span>
                    <span className="font-mono text-sm font-medium" data-testid="text-telecom-latency">
                      {trace.latencyMs}ms
                    </span>
                  </div>
                </motion.div>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      <Card className="lg:col-span-2">
        <CardHeader>
          <CardTitle className="text-lg">Telecom trace log</CardTitle>
          <CardDescription>Persisted history of every simulated routing trace.</CardDescription>
        </CardHeader>
        <CardContent>
          {logLoading ? (
            <div className="text-sm text-muted-foreground">Loading log…</div>
          ) : !traces?.length ? (
            <div className="text-sm text-muted-foreground" data-testid="text-empty-telecom-log">
              No traces logged yet.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Time</TableHead>
                  <TableHead>Protocol</TableHead>
                  <TableHead>Message</TableHead>
                  <TableHead>Security score</TableHead>
                  <TableHead className="text-right">Latency</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {traces.map((t) => (
                  <TableRow key={t.id} data-testid={`row-telecom-${t.id}`}>
                    <TableCell className="whitespace-nowrap font-mono text-xs text-muted-foreground">
                      {new Date(t.createdAt).toLocaleTimeString()}
                    </TableCell>
                    <TableCell>
                      <Badge variant={t.protocol === "OZ7" ? "default" : "secondary"} data-testid={`badge-protocol-${t.id}`}>
                        {t.protocol}
                      </Badge>
                    </TableCell>
                    <TableCell className="max-w-64 truncate text-sm" title={t.message}>
                      {t.message}
                    </TableCell>
                    <TableCell className="font-mono text-xs">{t.securityScore}/100</TableCell>
                    <TableCell className="text-right font-mono text-xs text-muted-foreground">
                      {t.latencyMs}ms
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
