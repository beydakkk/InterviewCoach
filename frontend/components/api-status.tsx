"use client";

import { useQuery } from "@tanstack/react-query";

import { Badge } from "@/components/ui/badge";
import { getHealth } from "@/lib/api";
import { cn } from "@/lib/utils";

export function ApiStatus() {
  const { data, isPending, isError } = useQuery({
    queryKey: ["health"],
    queryFn: getHealth,
    refetchInterval: 15_000,
  });

  const label = isPending
    ? "Checking API…"
    : isError
      ? "API offline"
      : `API online · ${data.environment}`;

  return (
    <Badge variant="outline" data-testid="api-status" aria-live="polite" className="gap-2">
      <span
        className={cn(
          "size-2 rounded-full",
          isPending && "bg-muted-foreground animate-pulse",
          isError && "bg-destructive",
          data && "bg-emerald-500",
        )}
      />
      {label}
    </Badge>
  );
}
