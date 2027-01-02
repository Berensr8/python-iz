"use client";
import { useEffect, useState } from "react";
import { BookOpen, Check, CircleAlert, GraduationCap, Lightbulb, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { CodeRunner } from "@/components/code-runner";
import { WritingExercise } from "@/components/writing-lab";
import { loadResource, resourceIndex } from "@/lib/resources";
import type { LearningProgress, ResourceCard, ResourceCheck, StudyResource } from "@/lib/learning-types";

type UpdateProgress = (fn: (p: LearningProgress) => LearningProgress) => void;

// The last opened card is a per-viewer convenience; storage may be unavailable (private mode).
const CARD_KEY = "python-iz-resource-card";
function readSaved(): Record<string, string> {
  try { return JSON.parse(window.localStorage.getItem(CARD_KEY) ?? "{}") as Record<string, string>; } catch { return {}; }
}
function saveCard(resourceId: string, cardId: string) {
  try { window.localStorage.setItem(CARD_KEY, JSON.stringify({ ...readSaved(), [resourceId]: cardId })); } catch { /* yok say */ }
}

function ReadOnlyCode({ code, label }: { code: string; label: string }) {
  return <div className="code-shell overflow-hidden">
    <div className="border-b border-white/10 px-4 py-3 font-mono text-xs text-slate-400">{label} / SALT OKUNUR</div>
    <pre className="overflow-x-auto p-5 font-mono text-[14px] leading-7 text-slate-200"><code>{code}</code></pre>
  </div>;
}

function CheckQuestion({ check, label = "Kendini dene" }: { check: ResourceCheck; label?: string }) {
  const [choice, setChoice] = useState<string | null>(null);
  const [reveal, setReveal] = useState(false);
  const correct = choice === check.answer;
  return <section className="lesson-card mt-5 p-5">
    <p className="text-xs font-black uppercase tracking-[0.12em] text-primary">{label}</p>
    <p className="mt-2 font-bold leading-7">{check.prompt}</p>
    {check.code && <div className="mt-3"><ReadOnlyCode code={check.code} label="soru.py" /></div>}
    <div className="mt-3 grid gap-2 sm:grid-cols-2">
      {check.options.map(option => <button key={option} type="button" onClick={() => setChoice(option)} aria-pressed={choice === option}
        className={`whitespace-pre-wrap border p-3 text-left font-mono text-sm transition ${choice === option ? (correct ? "border-emerald-500 bg-emerald-500/10" : "border-rose-500 bg-rose-500/10") : "border-border hover:border-primary"}`}>{option}</button>)}
    </div>
    {choice && <p role="status" className={`mt-3 flex gap-2 text-sm leading-6 ${correct ? "text-emerald-600 dark:text-emerald-300" : "text-rose-600 dark:text-rose-300"}`}>
      {correct ? <Check className="mt-0.5 size-4 shrink-0" /> : <XCircle className="mt-0.5 size-4 shrink-0" />}
      <span>{correct ? `Doğru. ${check.explanation}` : "Henüz değil. Kodu satır satır, değişkenlerin değerini yazarak izle ve tekrar dene."}</span>
    </p>}
    {check.steps && (correct || reveal
      ? <ol className="mt-3 space-y-1 border-t border-border pt-3 font-mono text-sm">{check.steps.map((step, index) => <li key={index} className="flex gap-2"><span className="text-primary">{index + 1}.</span><span>{step}</span></li>)}</ol>
      : choice && <Button className="mt-3" variant="ghost" size="sm" onClick={() => setReveal(true)}>Adım adım çözümü göster</Button>)}
  </section>;
}

function CardView({ card, sourceLabel, progress, updateProgress }: { card: ResourceCard; sourceLabel: string; progress: LearningProgress; updateProgress: UpdateProgress }) {
  return <article>
    {/* Tags mix English terms and Turkish words, so they are not upper-cased (Turkish casing would turn "invariant" into "İNVARİANT"). */}
    <p className="flex flex-wrap items-center gap-2"><span className="rail-kicker text-primary">{sourceLabel ? `${sourceLabel} ${card.slides}` : card.slides}</span>{card.tag && <span className="border border-primary/40 px-2 py-0.5 text-xs font-bold text-primary">{card.tag}</span>}</p>
    <h2 className="mt-2 text-2xl font-black tracking-tight sm:text-3xl">{card.title}</h2>
    {card.requirement && <section className="mt-5 border-l-2 border-primary bg-muted/50 p-4"><p className="text-xs font-black uppercase tracking-[0.12em] text-muted-foreground">Gereksinim</p><p className="mt-1 leading-7">{card.requirement}</p></section>}
    {card.summary && <p className="mt-4 text-[17px] leading-8 text-muted-foreground">{card.summary}</p>}
    {card.table && <div className="mt-5 overflow-x-auto"><table className="w-full border-collapse text-left text-sm">
      <thead><tr>{card.table.head.map(cell => <th key={cell} className="border-b-2 border-border p-2 font-black">{cell}</th>)}</tr></thead>
      <tbody>{card.table.rows.map(row => <tr key={row.join("|")}>{row.map((cell, index) => <td key={index} className={`border-b border-border p-2 align-top leading-6 ${index === 0 ? "font-bold" : "text-muted-foreground"}`}>{cell}</td>)}</tr>)}</tbody>
    </table></div>}
    {card.bullets && <ul className="mt-5 space-y-2">{card.bullets.map(item => <li key={item} className="flex gap-2 leading-7 text-muted-foreground"><span className="text-primary">•</span>{item}</li>)}</ul>}
    {card.code && <section className="mt-6"><p className="mb-2 text-xs font-black uppercase tracking-[0.12em] text-rose-500">{"Kaynaktaki kod · çalıştır ve counterexample'ı gör"}</p><CodeRunner key={`${card.id}:code`} initialCode={card.code} expectedOutput={card.output} /></section>}
    {card.questions && <section className="mt-6">
      <p className="flex items-center gap-2 text-xs font-black uppercase tracking-[0.12em] text-violet-500"><GraduationCap className="size-4" /> Hocanın soruları · önce kendin düşün, sonra aç</p>
      <div className="mt-3 space-y-2">{card.questions.map(item => <details key={item.q} className="lesson-card p-4">
        <summary className="cursor-pointer font-bold leading-7">{item.q}</summary>
        <p className="mt-3 border-t border-border pt-3 leading-7 text-muted-foreground">{item.a}</p>
      </details>)}</div>
    </section>}
    {card.caution && <aside role="note" className="mt-5 flex gap-3 border border-amber-500 p-4 text-sm leading-6"><CircleAlert className="mt-0.5 size-4 shrink-0 text-amber-500" /><span><strong>Slaytla çalıştırma sonucu farklı: </strong>{card.caution}</span></aside>}
    {card.fixCode && <section className="mt-6"><p className="mb-2 text-xs font-black uppercase tracking-[0.12em] text-emerald-500">Düzeltilmiş kod ve testler</p><CodeRunner key={`${card.id}:fix`} initialCode={card.fixCode} expectedOutput={card.fixOutput} /></section>}
    {card.localCode && <section className="mt-6"><p className="mb-2 text-xs font-black uppercase tracking-[0.12em] text-muted-foreground">{"Yerel Python'da (tarayıcıda çalışmaz)"}</p><ReadOnlyCode code={card.localCode} label="yerel.py" /></section>}
    {card.check && <CheckQuestion key={card.id} check={card.check} />}
    {card.checks?.map((check, index) => <CheckQuestion key={`${card.id}:${index}`} check={check} label={`Soru ${index + 1} / ${card.checks!.length}`} />)}
    {card.task && <section className="mt-6"><WritingExercise key={card.task.id} task={card.task} progress={progress} updateProgress={updateProgress} /></section>}
    {card.takeaway && <section className="mt-5 border-l-2 border-amber-400 bg-amber-400/[0.06] p-4"><p className="flex items-center gap-2 text-xs font-black uppercase tracking-[0.12em] text-amber-500"><Lightbulb className="size-4" /> Akılda kalsın</p><p className="mt-1 leading-7">{card.takeaway}</p></section>}
  </article>;
}

function ResourcePage({ resource, onBack, progress, updateProgress }: { resource: StudyResource; onBack: () => void; progress: LearningProgress; updateProgress: UpdateProgress }) {
  const cards = resource.parts.flatMap(part => part.cards.map(card => ({ card, part })));
  const [index, setIndex] = useState(() => Math.max(0, cards.findIndex(item => item.card.id === readSaved()[resource.id])));
  const current = cards[index];
  function go(next: number) {
    setIndex(next);
    saveCard(resource.id, cards[next].card.id);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  return <div className="mx-auto max-w-3xl">
    <Button variant="ghost" size="sm" onClick={onBack}>← Bütün kaynaklar</Button>
    <header className="mt-3">
      <p className="rail-kicker text-primary">Ders kaynağı</p>
      <h1 className="mt-2 text-3xl font-black tracking-tight sm:text-4xl">{resource.title}</h1>
      <p className="mt-1 text-muted-foreground">{resource.subtitle}</p>
      <p className="mt-4 leading-7">{resource.intro}</p>
      <p className="mt-2 text-xs text-muted-foreground">{resource.source}</p>
    </header>
    <nav aria-label="Kaynak bölümleri" className="mt-6 space-y-4">
      {resource.parts.map(part => <div key={part.id}>
        <p className="text-sm font-black text-muted-foreground">{part.title}</p>
        <div className="mt-2 flex flex-wrap gap-2">{part.cards.map(card => {
          const position = cards.findIndex(item => item.card.id === card.id);
          return <button key={card.id} type="button" onClick={() => go(position)} aria-current={position === index}
            className={`border px-2.5 py-1 text-xs font-bold ${position === index ? "border-primary bg-primary text-primary-foreground" : "border-border hover:border-primary"}`}>{card.title.split(" · ")[0]}</button>;
        })}</div>
      </div>)}
    </nav>
    <section className="lesson-card mt-6 p-5 text-sm leading-6 text-muted-foreground"><strong className="text-foreground">{current.part.title}: </strong>{current.part.summary}</section>
    <div className="mt-6"><CardView key={current.card.id} card={current.card} sourceLabel={resource.sourceLabel ?? "Slayt"} progress={progress} updateProgress={updateProgress} /></div>
    <div className="mt-8 flex flex-col-reverse justify-between gap-3 border-t border-border pt-6 sm:flex-row">
      <Button variant="outline" disabled={index === 0} onClick={() => go(index - 1)}>Önceki kart</Button>
      <span className="self-center text-sm text-muted-foreground">{index + 1} / {cards.length}</span>
      <Button disabled={index === cards.length - 1} onClick={() => go(index + 1)}>Sonraki kart</Button>
    </div>
  </div>;
}

export function Resources({ progress, updateProgress }: { progress: LearningProgress; updateProgress: UpdateProgress }) {
  const [openId, setOpenId] = useState<string | null>(null);
  const [resource, setResource] = useState<StudyResource | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    if (!openId) return;
    let alive = true;
    loadResource(openId).then(loaded => { if (alive) { setResource(loaded); setError(""); } }).catch(() => { if (alive) setError("Kaynak yüklenemedi. Sayfayı yenileyip tekrar dene."); });
    return () => { alive = false; };
  }, [openId]);
  if (openId && resource?.id === openId) return <ResourcePage resource={resource} progress={progress} updateProgress={updateProgress} onBack={() => { setOpenId(null); setResource(null); }} />;
  if (openId) return <p className="mx-auto max-w-3xl text-muted-foreground">{error || "Kaynak yükleniyor…"}</p>;
  return <div className="mx-auto max-w-3xl">
    <p className="rail-kicker text-primary">Ders kaynakları</p>
    <h1 className="mt-2 text-3xl font-black tracking-tight">Derste verilen kaynaklar</h1>
    <p className="mt-3 leading-7 text-muted-foreground">Hocanın paylaştığı çalışma kaynakları: her örneğin kodu çalıştırılabilir, sorularının cevapları ve düzeltilmiş hâlleri burada.</p>
    {resourceIndex.map(item => <section key={item.id} className="lesson-card mt-4 p-5">
      <h2 className="flex items-center gap-2 text-xl font-black"><BookOpen className="size-5 text-primary" /> {item.title}</h2>
      <p className="mt-1 text-muted-foreground">{item.subtitle}</p>
      <p className="mt-2 text-sm">{item.cards} kart</p>
      <Button className="mt-4" onClick={() => setOpenId(item.id)}>Aç</Button>
    </section>)}
  </div>;
}
