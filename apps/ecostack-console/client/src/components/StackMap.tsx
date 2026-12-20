import { useState } from "react";
import { STACK_NODES } from "@/lib/ecostack";
import type { StackNode } from "@/lib/ecostack";
import { Card, CardContent } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Layers } from "lucide-react";

export default function StackMap() {
  const [active, setActive] = useState<StackNode | null>(null);

  return (
    <>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4" data-testid="grid-stack-map">
        {STACK_NODES.map((node) => (
          <button
            key={node.id}
            onClick={() => setActive(node)}
            className="text-left"
            data-testid={`button-stack-node-${node.id}`}
          >
            <Card className="h-full transition-colors hover-elevate active-elevate-2 cursor-pointer">
              <CardContent className="flex h-full flex-col gap-2 p-4">
                <Layers className="size-4 text-primary" />
                <div className="text-xs text-muted-foreground">{node.plane}</div>
                <div className="text-sm font-semibold leading-snug">{node.name}</div>
                <div className="text-xs text-muted-foreground">{node.role}</div>
              </CardContent>
            </Card>
          </button>
        ))}
      </div>

      <Dialog open={!!active} onOpenChange={(open) => !open && setActive(null)}>
        <DialogContent data-testid="dialog-stack-node">
          <DialogHeader>
            <DialogTitle>{active?.name}</DialogTitle>
            <DialogDescription className="text-xs uppercase tracking-wide text-muted-foreground">
              {active?.plane} · {active?.role}
            </DialogDescription>
          </DialogHeader>
          <p className="text-sm text-foreground" data-testid="text-stack-node-description">
            {active?.description}
          </p>
        </DialogContent>
      </Dialog>
    </>
  );
}
