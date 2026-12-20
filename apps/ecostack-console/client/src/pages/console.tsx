import { useEffect, useState } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import StackMap from "@/components/StackMap";
import GovernanceSimulator from "@/components/GovernanceSimulator";
import TelecomPanel from "@/components/TelecomPanel";
import EnterpriseDashboard from "@/components/EnterpriseDashboard";
import { Moon, Sun } from "lucide-react";

function Logo({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 40 40"
      className={className}
      fill="none"
      aria-label="BBMEDS ecostack mark"
    >
      <path
        d="M20 3 L35 11 V29 L20 37 L5 29 V11 Z"
        stroke="currentColor"
        strokeWidth="2"
        strokeLinejoin="round"
      />
      <circle cx="20" cy="20" r="4" fill="currentColor" />
      <path d="M20 20 L20 9" stroke="currentColor" strokeWidth="1.5" />
      <path d="M20 20 L30.5 14.5" stroke="currentColor" strokeWidth="1.5" />
      <path d="M20 20 L30.5 25.5" stroke="currentColor" strokeWidth="1.5" />
      <path d="M20 20 L20 31" stroke="currentColor" strokeWidth="1.5" />
      <path d="M20 20 L9.5 25.5" stroke="currentColor" strokeWidth="1.5" />
      <path d="M20 20 L9.5 14.5" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  );
}

function useTheme() {
  const [theme, setTheme] = useState<"light" | "dark">(() =>
    typeof window !== "undefined" && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light"
  );

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
  }, [theme]);

  return { theme, toggle: () => setTheme((t) => (t === "dark" ? "light" : "dark")) };
}

export default function Console() {
  const { theme, toggle } = useTheme();

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4 sm:px-6">
          <div className="flex items-center gap-3">
            <Logo className="size-8 text-primary" />
            <div>
              <h1 className="text-xl font-semibold leading-tight" data-testid="text-title">
                BBMEDS Ecostack — Command Console
              </h1>
              <p className="text-xs text-muted-foreground">Built By M.E.D Studios · Sovereign systems base model</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="outline" className="hidden sm:inline-flex" data-testid="badge-demo">
              Base model — demo build
            </Badge>
            <Button
              variant="ghost"
              size="icon"
              onClick={toggle}
              aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
              data-testid="button-theme-toggle"
            >
              {theme === "dark" ? <Sun className="size-4" /> : <Moon className="size-4" />}
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6">
        <section>
          <div className="mb-4">
            <h2 className="text-xl font-semibold">Ecostack map</h2>
            <p className="text-sm text-muted-foreground">
              Click any plane to see its role in the governance command chain.
            </p>
          </div>
          <StackMap />
        </section>

        <section>
          <Tabs defaultValue="governance">
            <TabsList data-testid="tabs-console">
              <TabsTrigger value="governance" data-testid="tab-governance">
                Governance simulator
              </TabsTrigger>
              <TabsTrigger value="telecom" data-testid="tab-telecom">
                Telecom (OZ7 vs SS7)
              </TabsTrigger>
              <TabsTrigger value="enterprise" data-testid="tab-enterprise">
                Enterprise dashboard
              </TabsTrigger>
            </TabsList>
            <TabsContent value="governance" className="pt-4">
              <GovernanceSimulator />
            </TabsContent>
            <TabsContent value="telecom" className="pt-4">
              <TelecomPanel />
            </TabsContent>
            <TabsContent value="enterprise" className="pt-4">
              <EnterpriseDashboard />
            </TabsContent>
          </Tabs>
        </section>

        <footer className="border-t border-border pt-6 text-xs text-muted-foreground">
          This console is a condensed, functional base model of the BBMEDS ecostack for demo purposes. Governance
          outcomes and telecom traces are rule-based simulations of the documented architecture, not live production
          systems.
        </footer>
      </main>
    </div>
  );
}
