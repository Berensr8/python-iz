import rawIndex from "@/content/resources/index.json";
import type { ResourceSummary, StudyResource } from "./learning-types";

// Course resources (content/resources/*.json) are loaded only when their page is opened.
export const resourceIndex = rawIndex as ResourceSummary[];
const loaders = import.meta.glob("../content/resources/*.json", { import: "default" }) as unknown as Record<string, () => Promise<StudyResource>>;

export async function loadResource(id: string): Promise<StudyResource> {
  const loader = loaders[`../content/resources/${id}.json`];
  if (!loader) throw new Error(`Kaynak bulunamadı: ${id}`);
  return loader();
}
