export type QuestionType = "output" | "bug" | "fill" | "order" | "code" | "traceback";

export type CodeTest = { label: string; stdin: string; expectedOutput: string };
export type WritingTask = {
  id: string; moduleId: number; sectionId: string; title: string;
  level: "Tamamla" | "Düzelt" | "Sıfırdan yaz";
  objective: string; prompt: string; starterCode: string;
  exampleInput: string; exampleOutput: string;
  hints: string[]; solution: string; tests: CodeTest[];
};

export type TeacherNote = { title: string; source: string; text: string; code: string; expectedOutput: string; stdin?: string };

export type LessonSection = {
  id: string;
  title: string;
  eyebrow: string;
  objectives: string[];
  /** Section ids (same module) or "m<id>:<sectionId>" for earlier modules. */
  prerequisites: string[];
  sources?: { title: string; url: string }[];
  runtime?: "browser" | "mixed";
  runtimeNote?: string;
  /** Code that cannot run in the browser (threads, processes); verified with CPython by `npm run verify:local`. */
  localExample?: { code: string; output: string; note: string };
  /** Extras from the student's own class (the teacher's in-class programs), shown as runnable cards. */
  teacherNotes?: TeacherNote[];
  depth?: "temel" | "okuma";
  summary: string;
  explanation: string;
  code: string;
  expectedOutput: string;
  why: string;
  alternatives: string[];
  traps: string[];
  realCode: string;
  realOutput: string;
  lineByLine: string[];
};

export type Question = {
  id: string;
  type: QuestionType;
  topic: string;
  /** Lesson section this question assesses; wrong answers link back to it. */
  sectionId: string;
  difficulty: 1 | 2 | 3;
  prompt: string;
  code?: string;
  starterCode?: string;
  options?: string[];
  lines?: string[];
  answer: string;
  /** Fill questions: every accepted spelling, including `answer`. */
  acceptedAnswers?: string[];
  /** Why each wrong option is wrong, keyed by option text. */
  optionFeedback?: Record<string, string>;
  expectedOutput?: string;
  expectedError?: string;
  solutionCode?: string;
  tests?: CodeTest[];
  exampleInput?: string;
  hints: string[];
  explanation: string;
  /** Set on questions built from the teacher's in-class programs: the file it comes from, e.g. "ders4.py". */
  teacher?: string;
};

export type LearningModule = {
  id: number;
  slug: string;
  title: string;
  description: string;
  contentVersion: number;
  estimatedMinutes: number;
  practiceIds: string[];
  sections: LessonSection[];
  questions: Question[];
};

/** Structure of a module without its text; built from the module files (see build/content-index.mjs). */
export type ModuleSummary = Pick<LearningModule, "id" | "slug" | "title" | "description" | "contentVersion" | "estimatedMinutes" | "practiceIds"> & {
  sections: { id: string; title: string }[];
  questions: Pick<Question, "id" | "type" | "sectionId" | "difficulty">[];
};

export type TestAttempt = {
  kind?: "module" | "midterm";
  sessionId?: string;
  reason?: "submitted" | "timeout";
  moduleId: number;
  score: number;
  date: string;
  weakTopics: string[];
};

export type LearningProgress = {
  version: 3;
  xp: number;
  streak: number;
  lastStudyDate: string | null;
  unlockedModule: number;
  completedSections: Record<string, boolean>;
  lessonRuns: Record<string, boolean>;
  workshopRead: Record<string, boolean>;
  completedPractice: Record<string, boolean>;
  hintUsage: Record<string, number>;
  questionResults: Record<string, { correct: number; wrong: number }>;
  attempts: TestAttempt[];
  theme: "light" | "dark";
  sound: boolean;
  writingDrafts: Record<string, string>;
  writingHelp: Record<string, boolean>;
  writingResults: Record<string, { passed: boolean; independent: boolean; attempts: number }>;
  activeQuiz: QuizSession | null;
  creditedQuizIds: string[];
  // When the student last downloaded a backup or made a transfer code; drives the "back up" reminder.
  lastBackupAt: string | null;
};

export type QuizDraft = { choice: string; fill: string; ordered: string[]; code: string; hints: number; stdin: string };
export type QuizSession = {
  id: string; moduleId: number; mode: "practice" | "test" | "midterm"; weakOnly: boolean;
  questions: Question[]; startedAt: number; deadline: number | null;
  index: number; drafts: Record<string, QuizDraft>;
  answers: Record<string, { correct: boolean; hints: number; submittedAt: number }>;
  completedAt: number | null; finishReason: "submitted" | "timeout" | null;
};


export type ResourceCheck = { prompt: string; code?: string; options: string[]; answer: string; explanation: string; steps?: string[] };

/** A study area for one of the student's course resources (content/resources/<id>.json). */
export type ResourceCard = {
  id: string; slides: string; title: string; tag?: string;
  summary?: string; requirement?: string; bullets?: string[];
  table?: { head: string[]; rows: string[][] };
  /** The code as given in the source, runnable, with its output. */
  code?: string; output?: string;
  questions?: { q: string; a: string }[];
  /** A repaired version with its tests, runnable. */
  fixCode?: string; fixOutput?: string;
  /** Read-only code for local Python (e.g. a library the browser lacks). */
  localCode?: string;
  check?: ResourceCheck;
  /** Several short questions, e.g. output prediction, each with its own code and a step-by-step answer. */
  checks?: ResourceCheck[];
  /** A write-it-yourself task, assessed with the same tests as the module writing tasks. */
  task?: WritingTask;
  /** Where running the code disagrees with the source. */
  caution?: string;
  takeaway?: string;
};
export type StudyResource = {
  id: string; title: string; subtitle: string; source: string; intro: string;
  /** Word put before each card's source reference ("Slayt 5–6"); empty when the reference names its file. */
  sourceLabel?: string;
  parts: { id: string; title: string; summary: string; cards: ResourceCard[] }[];
};
export type ResourceSummary = { id: string; title: string; subtitle: string; cards: number };
