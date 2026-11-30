import { AudioLines, BrainCircuit, ChartNoAxesCombined, Mic } from "lucide-react";

import { ApiStatus } from "@/components/api-status";
import { Button } from "@/components/ui/button";
import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const CATEGORIES = [
  "Behavioral",
  "OOP",
  "Data Structures & Algorithms",
  "System Design",
  "Machine Learning",
  "Deep Learning & LLMs",
  "AI Agents",
  "Databases & SQL",
] as const;

const STEPS = [
  {
    icon: Mic,
    title: "Answer out loud",
    body: "Pick a question, record your spoken answer in the browser, re-record until you're happy.",
  },
  {
    icon: AudioLines,
    title: "Measured delivery",
    body: "Whisper transcribes with word timestamps; pace, filler words and pauses are computed, not guessed.",
  },
  {
    icon: BrainCircuit,
    title: "Rubric-based grading",
    body: "An LLM scores accuracy, completeness, structure and relevance against expected key points.",
  },
  {
    icon: ChartNoAxesCombined,
    title: "Track progress",
    body: "See score trends over time and which categories need the most work.",
  },
] as const;

export default function HomePage() {
  return (
    <main className="mx-auto flex max-w-5xl flex-col gap-20 px-6 py-16 sm:py-24">
      <section className="flex flex-col items-start gap-6">
        <ApiStatus />
        <h1 className="max-w-3xl text-4xl font-semibold tracking-tight text-balance sm:text-6xl">
          Practice tech interviews <span className="text-primary">out loud</span>. Get graded like
          it&apos;s the real thing.
        </h1>
        <p className="text-muted-foreground max-w-2xl text-lg text-pretty">
          InterviewCoach records your spoken answers to IT and AI interview questions and returns a
          scored report: technical accuracy, coverage of key points, structure and delivery.
        </p>
        <div className="flex flex-wrap gap-3">
          <Button size="lg" asChild>
            <a href="#categories">Explore categories</a>
          </Button>
          <Button size="lg" variant="outline" asChild>
            <a href="#how-it-works">How it works</a>
          </Button>
        </div>
      </section>

      <section id="how-it-works" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {STEPS.map(({ icon: Icon, title, body }) => (
          <Card key={title} className="gap-3">
            <CardHeader>
              <Icon className="text-primary mb-2 size-6" aria-hidden />
              <CardTitle>{title}</CardTitle>
              <CardDescription>{body}</CardDescription>
            </CardHeader>
          </Card>
        ))}
      </section>

      <section id="categories" className="flex flex-col gap-6">
        <h2 className="text-2xl font-semibold tracking-tight">Question categories</h2>
        <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {CATEGORIES.map((c) => (
            <li
              key={c}
              className="bg-card rounded-lg border px-4 py-3 text-sm font-medium shadow-xs"
            >
              {c}
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
