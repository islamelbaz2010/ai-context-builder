# Important Files — eunoia-ai-os-platform

_Generated: 2026-07-16 23:13 UTC_

## `package.json`

- **Size:** 1.7 KB
- **Lines:** 63

```json
{
  "name": "eunoia-ai-os-platform",
  "version": "0.1.0",
  "private": true,
  "engines": {
    "node": ">=20.0.0"
  },
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "eslint",
    "typecheck": "tsc --noEmit",
    "test": "vitest run",
    "test:watch": "vitest",
    "test:coverage": "vitest run --coverage",
    "doctor": "node scripts/doctor.js",
    "doctor:build": "node scripts/doctor.js --build",
    "doctor:offline": "node scripts/doctor.js --skip-ext",
    "verify-migrations": "node scripts/verify-migrations.js",
    "verify-crm": "node scripts/verify-crm.js",
    "bootstrap": "tsx tools/bootstrap/index.ts",
    "bootstrap:dry-run": "tsx tools/bootstrap/index.ts --dry-run"
  },
  "dependencies": {
    "@sentry/nextjs": "^10.62.0",
    "@supabase/ssr": "^0.12.0",
    "@supabase/supabase-js": "^2.108.2",
    "chokidar": "^5.0.0",
    "fast-glob": "^3.3.3",
    "file-type": "^22.0.1",
    "gray-matter": "^4.0.3",
    "lucide-react": "^1.21.0",
    "mammoth": "^1.12.0",
    "mime-types": "^3.0.2",
    "natural": "^8.1.1",
    "next": "16.2.9",
    "openai": "^6.44.0",
    "pdf-parse": "^2.4.5",
    "react": "19.2.4",
    "react-dom": "19.2.4",
    "recharts": "^3.8.1",
    "resend": "^6.16.0",
    "sonner": "^2.0.7",
    "stripe": "^22.3.0",
    "zod": "^4.4.3"
  },
  "devDependencies": {
    "@tailwindcss/postcss": "^4",
    "@types/node": "^20",
    "@types/react": "^19",
    "@types/react-dom": "^19",
    "@vitest/coverage-v8": "^4.1.9",
    "eslint": "^9",
    "eslint-config-next": "16.2.9",
    "tailwindcss": "^4",
    "tsx": "^4.23.0",
    "typescript": "^5",
    "vitest": "^4.1.9",
    "xlsx": "^0.18.5"
  }
}

```

## `Dockerfile`

- **Size:** 3.3 KB
- **Lines:** 91

```
# ── Eunoia AI OS — Production Dockerfile (multi-stage) ───────────────────────
#
# Build:
#   docker build --build-arg BUILD_VERSION=$(git rev-parse --short HEAD) \
#                -t eunoia-ai-os:latest .
#
# Run:
#   docker run -p 3000:3000 --env-file .env.local eunoia-ai-os:latest
#
# Notes:
#   - Uses Node.js 20 Alpine for minimal image size
#   - Multi-stage build: deps → builder → runner
#   - Runs as non-root user (nextjs:nodejs)
#   - Next.js standalone output mode for minimal runtime dependencies
#   - Health check wired to /api/live

# ── Stage 1: Dependencies ─────────────────────────────────────────────────────

FROM node:20-alpine AS deps

RUN apk add --no-cache libc6-compat

WORKDIR /app

# Install dependencies based on lock file for deterministic builds
COPY package.json package-lock.json ./
RUN npm ci --only=production --prefer-offline

# ── Stage 2: Builder ──────────────────────────────────────────────────────────

FROM node:20-alpine AS builder

WORKDIR /app

# Copy all deps (including devDeps needed for build)
COPY package.json package-lock.json ./
RUN npm ci --prefer-offline

COPY . .

# Inject build version from git SHA (passed as --build-arg)
ARG BUILD_VERSION=unknown
ENV BUILD_VERSION=${BUILD_VERSION}
ENV NEXT_TELEMETRY_DISABLED=1

# Enable standalone output for minimal runtime bundle
# Add to next.config.ts: output: "standalone"
# (see ops/docs/deployment-guide.md for instructions)
RUN npm run build

# ── Stage 3: Runner ───────────────────────────────────────────────────────────

FROM node:20-alpine AS runner

WORKDIR /app

ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

# Security: run as non-root user
RUN addgroup --system --gid 1001 nodejs && \
    adduser  --system --uid 1001 nextjs

# Copy standalone build (if output: "standalone" is set in next.config.ts)
# If not using standalone, copy full .next directory instead.
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static     ./.next/static
COPY --from=builder --chown=nextjs:nodejs /app/public           ./public

# Fallback: if not using standalone, use this instead of the COPY above:
# COPY --from=builder --chown=nextjs:nodejs /app/.next        ./.next
# COPY --from=deps    --chown=nextjs:nodejs /app/node_modules ./node_modules
# COPY --from=builder --chown=nextjs:nodejs /app/public       ./public
# COPY --from=builder --chown=nextjs:nodejs /app/package.json ./package.json

USER nextjs

EXPOSE 3000

# Health check: uses /api/live — liveness probe, no external deps
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
  CMD wget -qO- http://localhost:3000/api/live | grep -q '"status":"live"' || exit 1

# Standalone mode entry point
CMD ["node", "server.js"]

# Non-standalone mode entry point (uncomment if not using standalone):
# CMD ["./node_modules/.bin/next", "start"]

```

## `src/lib/health/providers/index.ts`

- **Size:** 2.9 KB
- **Lines:** 53

```ts
import "server-only";

import type { HealthProvider } from "../types";
import { environmentProvider } from "./environment";
import { databaseProvider } from "./database";
import { authProvider } from "./auth";
import { storageProvider } from "./storage";
import { openAIProvider } from "./openai";
import { emailProvider } from "./email";
import { cacheProvider } from "./cache";
import { queueProvider } from "./queue";

/**
 * Canonical provider registry — the single place where providers are registered.
 * Both /api/health (readiness) and /api/admin/system (diagnostics) import this.
 *
 * ── Adding a new provider ───────────────────────────────────────────────────
 *
 *   1. Create  src/lib/health/providers/my-service.ts
 *      Implement HealthProvider<TMetadata> (or HealthProvider if no typed metadata).
 *      Export as `myServiceProvider`.
 *
 *   2. Add a feature flag guard inside check() if the service is optional:
 *        if (!isEnabled("ENABLE_MY_SERVICE_HEALTH")) return { status: "disabled", ... }
 *      Import isEnabled from "../utils".
 *
 *   3. Import the provider here and add it to HEALTH_PROVIDERS below.
 *      That's it — no changes needed in manager.ts or the route handlers.
 *
 * ── Provider array contract ─────────────────────────────────────────────────
 *
 *   - critical: true  → failure sets the system to "not_ready" / "degraded"
 *   - critical: false → failure is recorded but does not affect overall health
 *   - Order determines the order in diagnostic output; execution is always parallel
 *
 * ── Adding an alerting channel ──────────────────────────────────────────────
 *
 *   Implement AlertProvider (src/lib/health/alert-provider.ts) in a new file
 *   under src/lib/health/alerts/<channel>.ts, then register it in a separate
 *   ALERT_PROVIDERS array and pass it to a future dispatchAlerts() call from
 *   the route handlers after runHealthCheck() returns.
 */
export const HEALTH_PROVIDERS: HealthProvider[] = [
  environmentProvider,  // critical — required env vars
  databaseProvider,     // critical — PostgreSQL + PostgREST via public.healthcheck()
  authProvider,         // critical — GoTrue Auth service
  storageProvider,      // non-critical — degrades file upload/download only   (ENABLE_STORAGE_HEALTH)
  openAIProvider,       // non-critical — degrades RAG assistant only           (ENABLE_OPENAI_HEALTH)
  emailProvider,        // non-critical — degrades invite emails only           (ENABLE_EMAIL_HEALTH)
  cacheProvider,        // non-critical — disabled until REDIS_URL set          (ENABLE_CACHE_HEALTH)
  queueProvider,        // non-critical — disabled until QUEUE_REDIS_URL set    (ENABLE_QUEUE_HEALTH)
];

```

## `src/lib/knowledge/extractors/rules/index.ts`

- **Size:** 1.5 KB
- **Lines:** 45

```ts
import type { KnowledgeEntity } from "../../types";

// ─── Rule engine ──────────────────────────────────────────────────────────────

export type ExtractionRuleType = "pattern" | "dictionary" | "heuristic";

export interface ExtractionRule {
  readonly name: string;
  readonly ruleType: ExtractionRuleType;
  /** Lower value = higher priority (runs first). Deduplication favours the first seen. */
  readonly priority: number;
  apply(text: string): KnowledgeEntity[];
}

/**
 * Runs a set of ExtractionRules against text in priority order.
 * Entities with the same (type, normalized) key are merged: the first rule's
 * confidence wins; occurrence counts are summed across all rules.
 */
export function runRules(
  text: string,
  rules: readonly ExtractionRule[]
): KnowledgeEntity[] {
  const accumulated = new Map<string, KnowledgeEntity>();

  for (const rule of [...rules].sort((a, b) => a.priority - b.priority)) {
    for (const entity of rule.apply(text)) {
      const key = `${entity.type}::${entity.normalized}`;
      const existing = accumulated.get(key);
      if (existing) {
        accumulated.set(key, {
          ...existing,
          occurrences: existing.occurrences + entity.occurrences,
        });
      } else {
        accumulated.set(key, entity);
      }
    }
  }

  return Array.from(accumulated.values()).sort(
    (a, b) => b.confidence - a.confidence || b.occurrences - a.occurrences
  );
}

```

## `src/lib/knowledge/importer/classifier/index.ts`

- **Size:** 8.1 KB
- **Lines:** 269

```ts
// ─── Classifier Module ────────────────────────────────────────────────────────────

import type { KnowledgeCategory } from "../../types";
import type { FileMetadata, ClassifiedAsset, ClassifierOptions } from "../types";

export { AssetClassifier };

/**
 * Classifier for automatically categorizing assets into knowledge categories.
 */
class AssetClassifier {
  private readonly categoryKeywords: Map<KnowledgeCategory, readonly string[]>;
  private readonly defaultOptions: ClassifierOptions;

  constructor(options: ClassifierOptions = {}) {
    this.defaultOptions = {
      threshold: 0.3,
      useKeywords: true,
      usePathHints: true,
      ...options,
    };

    this.categoryKeywords = this.initializeCategoryKeywords();
  }

  /**
   * Classify an asset based on its content and metadata.
   */
  classify(
    metadata: FileMetadata,
    content: string,
    options: ClassifierOptions = {}
  ): ClassifiedAsset {
    const opts = { ...this.defaultOptions, ...options };
    const scores = this.calculateScores(metadata, content, opts);
    const topCategory = this.getTopCategory(scores);
    const confidence = scores.get(topCategory) || 0;

    return {
      metadata,
      content,
      category: topCategory,
      confidence,
      error: null,
    };
  }

  /**
   * Calculate category scores based on content and metadata.
   */
  private calculateScores(
    metadata: FileMetadata,
    content: string,
    options: ClassifierOptions
  ): Map<KnowledgeCategory, number> {
    const scores = new Map<KnowledgeCategory, number>();
    const contentLower = content.toLowerCase();
    const pathLower = metadata.path.toLowerCase();
    const nameLower = metadata.name.toLowerCase();

    // Initialize all categories with base score
    const categories: KnowledgeCategory[] = [
      "Company",
      "Services",
      "Clients",
      "Projects",
      "Marketing",
      "Sales",
      "Branding",
      "Legal",
      "Finance",
      "HR",
      "Technology",
      "Processes",
      "Events",
      "Case Studies",
      "Invoices",
      "Meetings",
      "Knowledge Base",
      "General",
    ];

    for (const category of categories) {
      scores.set(category, 0);
    }

    // Score based on keywords in content
    if (options.useKeywords) {
      for (const [category, keywords] of this.categoryKeywords.entries()) {
        let keywordScore = 0;
        for (const keyword of keywords) {
          const regex = new RegExp(`\\b${keyword}\\b`, "gi");
          const matches = contentLower.match(regex);
          if (matches) {
            keywordScore += matches.length * 0.1;
          }
        }
        scores.set(category, (scores.get(category) || 0) + keywordScore);
      }
    }

    // Score based on path hints
    if (options.usePathHints) {
      const pathHints = this.getPathHints();
      for (const [category, hints] of pathHints.entries()) {
        let pathScore = 0;
        for (const hint of hints) {
          if (pathLower.includes(hint) || nameLower.includes(hint)) {
            pathScore += 0.5;
          }
        }
        scores.set(category, (scores.get(category) || 0) + pathScore);
      }
    }

    // Normalize scores
    const maxScore = Math.max(...scores.values());
    if (maxScore > 0) {
      for (const [category, score] of scores.entries()) {
        scores.set(category, score / maxScore);
      }
    }

    return scores;
  }

  /**
   * Get the top-scoring category.
   */
  private getTopCategory(scores: Map<KnowledgeCategory, number>): KnowledgeCategory {
    let topCategory: KnowledgeCategory = "General";
    let topScore = 0;

    for (const [category, score] of scores.entries()) {
      if (score > topScore) {
        topScore = score;
        topCategory = category;
      }
    }

    return topCategory;
  }

  /**
   * Initialize category keyword mappings.
   */
  private initializeCategoryKeywords(): Map<KnowledgeCategory, readonly string[]> {
    const map = new Map<KnowledgeCategory, 

… [truncated — full file is 269 lines]
```

## `src/lib/knowledge/importer/filesystem/index.ts`

- **Size:** 4.9 KB
- **Lines:** 206

```ts
// ─── Filesystem Module ───────────────────────────────────────────────────────────

import { promises as fs } from "fs";
import { join, relative, normalize, sep } from "path";
import { createHash } from "crypto";

export { FileSystem };

/**
 * Cross-platform filesystem operations.
 * Provides abstraction over Node.js fs module with consistent path handling.
 */
class FileSystem {
  private readonly basePath: string;

  constructor(basePath: string) {
    this.basePath = normalize(basePath);
  }

  /**
   * Check if a path exists.
   */
  async exists(path: string): Promise<boolean> {
    try {
      await fs.access(this.resolve(path));
      return true;
    } catch {
      return false;
    }
  }

  /**
   * Get file statistics.
   */
  async getStats(path: string): Promise<Stats> {
    const resolvedPath = this.resolve(path);
    const stats = await fs.stat(resolvedPath);
    return {
      size: stats.size,
      isFile: stats.isFile(),
      isDirectory: stats.isDirectory(),
      isSymbolicLink: stats.isSymbolicLink(),
      createdAt: stats.birthtime.toISOString(),
      modifiedAt: stats.mtime.toISOString(),
    };
  }

  /**
   * Read file content as buffer.
   */
  async readFile(path: string): Promise<Buffer> {
    const resolvedPath = this.resolve(path);
    return await fs.readFile(resolvedPath);
  }

  /**
   * Read file content as string.
   */
  async readText(path: string, encoding: BufferEncoding = "utf-8"): Promise<string> {
    const resolvedPath = this.resolve(path);
    return await fs.readFile(resolvedPath, encoding);
  }

  /**
   * Write file content.
   */
  async writeFile(path: string, content: string | Buffer): Promise<void> {
    const resolvedPath = this.resolve(path);
    const dir = this.dirname(resolvedPath);
    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(resolvedPath, content);
  }

  /**
   * Delete a file.
   */
  async deleteFile(path: string): Promise<void> {
    const resolvedPath = this.resolve(path);
    await fs.unlink(resolvedPath);
  }

  /**
   * Create a directory.
   */
  async createDirectory(path: string): Promise<void> {
    const resolvedPath = this.resolve(path);
    await fs.mkdir(resolvedPath, { recursive: true });
  }

  /**
   * List directory contents.
   */
  async listDirectory(path: string): Promise<string[]> {
    const resolvedPath = this.resolve(path);
    return await fs.readdir(resolvedPath);
  }

  /**
   * Recursively list all files in a directory.
   */
  async listFiles(path: string, recursive: boolean = true): Promise<string[]> {
    const files: string[] = [];
    const resolvedPath = this.resolve(path);

    async function traverse(currentPath: string): Promise<void> {
      const entries = await fs.readdir(currentPath, { withFileTypes: true });

      for (const entry of entries) {
        const fullPath = join(currentPath, entry.name);

        if (entry.isDirectory()) {
          if (recursive) {
            await traverse(fullPath);
          }
        } else if (entry.isFile()) {
          files.push(fullPath);
        }
      }
    }

    await traverse(resolvedPath);
    return files.map((f) => this.getRelativePath(f));
  }

  /**
   * Compute SHA-256 checksum of a file.
   */
  async checksum(path: string): Promise<string> {
    const content = await this.readFile(path);
    return createHash("sha256").update(content).digest("hex");
  }

  /**
   * Get relative path from base path.
   */
  getRelativePath(path: string): string {
    const resolvedPath = this.resolve(path);
    return relative(this.basePath, resolvedPath);
  }

  /**
   * Resolve path relative to base path.
   */
  resolve(path: string): string {
    const normalizedPath = normalize(path);
    if (isAbsolute(normalizedPath)) {
      return normalizedPath;
    }
    return join(this.basePath, normalizedPath);
  }

  /**
   * Get directory name of a path.
   */
  private dirname(path: string): string {
    const parts = path.split(sep);
    parts.pop();
    re

… [truncated — full file is 206 lines]
```

## `src/lib/knowledge/importer/parser/index.ts`

- **Size:** 4.5 KB
- **Lines:** 174

```ts
// ─── Parser Module ───────────────────────────────────────────────────────────────

import type { FileMetadata, ParsedAsset, ParserOptions } from "../types";
import { FileSystem } from "../filesystem";
import mammoth from "mammoth";
// eslint-disable-next-line @typescript-eslint/no-require-imports
const pdfParse = require("pdf-parse");

export { AssetParser };

/**
 * Parser for extracting text content from supported file formats.
 */
class AssetParser {
  private readonly fs: FileSystem;
  private readonly defaultOptions: ParserOptions;

  constructor(fs: FileSystem, options: ParserOptions = {}) {
    this.fs = fs;
    this.defaultOptions = {
      encoding: "utf-8",
      maxFileSize: 50 * 1024 * 1024, // 50MB
      preserveFormatting: false,
      ...options,
    };
  }

  /**
   * Parse a file and extract its text content.
   */
  async parse(
    metadata: FileMetadata,
    options: ParserOptions = {}
  ): Promise<ParsedAsset> {
    const opts = { ...this.defaultOptions, ...options };

    // Check file size limit
    if (opts.maxFileSize && metadata.size > opts.maxFileSize) {
      return {
        metadata,
        content: "",
        error: `File size (${metadata.size} bytes) exceeds maximum (${opts.maxFileSize} bytes)`,
      };
    }

    try {
      const content = await this.extractContent(metadata, opts);
      return {
        metadata,
        content,
        error: null,
      };
    } catch (error) {
      return {
        metadata,
        content: "",
        error: error instanceof Error ? error.message : String(error),
      };
    }
  }

  /**
   * Extract content based on file extension.
   */
  private async extractContent(
    metadata: FileMetadata,
    options: ParserOptions
  ): Promise<string> {
    const { extension } = metadata;

    switch (extension) {
      case "md":
      case "markdown":
        return await this.parseMarkdown(metadata, options);
      case "txt":
        return await this.parseText(metadata, options);
      case "json":
        return await this.parseJson(metadata, options);
      case "csv":
        return await this.parseCsv(metadata, options);
      case "pdf":
        return await this.parsePdf(metadata, options);
      case "docx":
        return await this.parseDocx(metadata, options);
      default:
        throw new Error(`Unsupported file extension: ${extension}`);
    }
  }

  /**
   * Parse Markdown file.
   */
  private async parseMarkdown(
    metadata: FileMetadata,
    options: ParserOptions
  ): Promise<string> {
    const encoding = options.encoding || "utf-8";
    return await this.fs.readText(metadata.path, encoding);
  }

  /**
   * Parse plain text file.
   */
  private async parseText(
    metadata: FileMetadata,
    options: ParserOptions
  ): Promise<string> {
    const encoding = options.encoding || "utf-8";
    return await this.fs.readText(metadata.path, encoding);
  }

  /**
   * Parse JSON file.
   */
  private async parseJson(
    metadata: FileMetadata,
    options: ParserOptions
  ): Promise<string> {
    const encoding = options.encoding || "utf-8";
    const content = await this.fs.readText(metadata.path, encoding);
    
    try {
      const parsed = JSON.parse(content);
      return JSON.stringify(parsed, null, 2);
    } catch {
      // If JSON parsing fails, return raw content
      return content;
    }
  }

  /**
   * Parse CSV file.
   */
  private async parseCsv(
    metadata: FileMetadata,
    options: ParserOptions
  ): Promise<string> {
    const encoding = options.encoding || "utf-8";
    return await this.fs.readText(metadata.path, encoding);
  }

  /**
   * Parse PDF file.
   */
  private async parsePdf(
    metadata: FileMetadata,
    _options: ParserOptions
  ): Promise<string> {
    const buffer = await this.fs.readFile(metadata.path);
    const data = await pdfParse(buffer);
    return data.text;
  }

  /**
   * Parse DOCX file.
   */
  private async parseDocx(
    metadata: FileMetadata,
    _options: ParserOptions
 

… [truncated — full file is 174 lines]
```

## `src/lib/knowledge/importer/registry/index.ts`

- **Size:** 4.8 KB
- **Lines:** 199

```ts
// ─── Registry Module ─────────────────────────────────────────────────────────────

import type { RegistryEntry, RegistryState, FileMetadata } from "../types";
import type { KnowledgeCategory } from "../../types";
import { FileSystem } from "../filesystem";

export { AssetRegistry };

/**
 * Registry for tracking processed assets and their state.
 */
class AssetRegistry {
  private readonly fs: FileSystem;
  private readonly registryPath: string;
  private state: RegistryState;

  constructor(fs: FileSystem, registryPath: string) {
    this.fs = fs;
    this.registryPath = registryPath;
    this.state = {
      entries: [],
      lastUpdated: new Date().toISOString(),
      version: "1.0.0",
    };
  }

  /**
   * Load the registry from disk.
   */
  async load(): Promise<void> {
    if (await this.fs.exists(this.registryPath)) {
      try {
        const content = await this.fs.readText(this.registryPath);
        this.state = JSON.parse(content);
      } catch {
        // If loading fails, start with empty state
        this.state = {
          entries: [],
          lastUpdated: new Date().toISOString(),
          version: "1.0.0",
        };
      }
    }
  }

  /**
   * Save the registry to disk.
   */
  async save(): Promise<void> {
    this.state.lastUpdated = new Date().toISOString();
    const content = JSON.stringify(this.state, null, 2);
    await this.fs.writeFile(this.registryPath, content);
  }

  /**
   * Register a processed asset.
   */
  async register(
    metadata: FileMetadata,
    category: KnowledgeCategory
  ): Promise<RegistryEntry> {
    const existingEntry = this.getEntryByPath(metadata.path);

    if (existingEntry) {
      // Update existing entry
      const updatedEntry: RegistryEntry = {
        ...existingEntry,
        checksum: metadata.checksum,
        category,
        lastModified: metadata.modifiedAt,
        version: existingEntry.version + 1,
      };

      this.state.entries = this.state.entries.map((entry) =>
        entry.path === metadata.path ? updatedEntry : entry
      );

      await this.save();
      return updatedEntry;
    }

    // Create new entry
    const newEntry: RegistryEntry = {
      path: metadata.path,
      checksum: metadata.checksum,
      category,
      processedAt: new Date().toISOString(),
      lastModified: metadata.modifiedAt,
      version: 1,
    };

    this.state.entries = [...this.state.entries, newEntry];
    await this.save();
    return newEntry;
  }

  /**
   * Unregister an asset.
   */
  async unregister(path: string): Promise<boolean> {
    const exists = this.getEntryByPath(path) !== undefined;

    if (exists) {
      this.state.entries = this.state.entries.filter((entry) => entry.path !== path);
      await this.save();
    }

    return exists;
  }

  /**
   * Get an entry by path.
   */
  getEntryByPath(path: string): RegistryEntry | undefined {
    return this.state.entries.find((entry) => entry.path === path);
  }

  /**
   * Get an entry by checksum.
   */
  getEntryByChecksum(checksum: string): RegistryEntry | undefined {
    return this.state.entries.find((entry) => entry.checksum === checksum);
  }

  /**
   * Get all entries.
   */
  getAllEntries(): readonly RegistryEntry[] {
    return this.state.entries;
  }

  /**
   * Get entries by category.
   */
  getEntriesByCategory(category: KnowledgeCategory): readonly RegistryEntry[] {
    return this.state.entries.filter((entry) => entry.category === category);
  }

  /**
   * Check if an asset has been processed.
   */
  isProcessed(path: string): boolean {
    return this.getEntryByPath(path) !== undefined;
  }

  /**
   * Check if an asset has changed since last processing.
   */
  hasChanged(path: string, currentChecksum: string): boolean {
    const entry = this.getEntryByPath(path);
    if (!entry) {
      return true; // New asset
    }
    return entry.checksum !== currentChecksum;
  }

  /**
   * Get the registry state.
   */
  getState(): RegistryState {
    return { .

… [truncated — full file is 199 lines]
```

## `src/lib/knowledge/importer/reporter/index.ts`

- **Size:** 5.4 KB
- **Lines:** 183

```ts
// ─── Reporter Module ─────────────────────────────────────────────────────────────

import type { QualityReport } from "../types";
import { FileSystem } from "../filesystem";

export { QualityReporter };

/**
 * Reporter for generating quality reports and statistics.
 */
class QualityReporter {
  private readonly fs: FileSystem;

  constructor(fs: FileSystem) {
    this.fs = fs;
  }

  /**
   * Generate a quality report and save it to disk.
   */
  async generateReport(
    report: QualityReport,
    outputPath: string
  ): Promise<void> {
    const jsonReport = JSON.stringify(report, null, 2);
    await this.fs.writeFile(outputPath, jsonReport);
  }

  /**
   * Generate a markdown summary of the quality report.
   */
  generateMarkdownReport(report: QualityReport): string {
    const lines: string[] = [];

    lines.push("# Knowledge Asset Quality Report");
    lines.push("");
    lines.push(`Generated: ${new Date().toISOString()}`);
    lines.push("");

    // Summary
    lines.push("## Summary");
    lines.push("");
    lines.push(`- Total Assets: ${report.totalAssets}`);
    lines.push(`- Passed: ${report.passedAssets}`);
    lines.push(`- Failed: ${report.failedAssets}`);
    lines.push(`- Warnings: ${report.warningCount}`);
    lines.push(`- Errors: ${report.errorCount}`);
    lines.push("");

    // Coverage Statistics
    lines.push("## Coverage Statistics");
    lines.push("");
    lines.push("### By Category");
    for (const [category, count] of Object.entries(
      report.coverageStatistics.byCategory
    )) {
      lines.push(`- ${category}: ${count}`);
    }
    lines.push("");

    lines.push("### By Extension");
    for (const [extension, count] of Object.entries(
      report.coverageStatistics.byExtension
    )) {
      lines.push(`- ${extension}: ${count}`);
    }
    lines.push("");

    lines.push("### By Language");
    for (const [language, count] of Object.entries(
      report.coverageStatistics.byLanguage
    )) {
      lines.push(`- ${language}: ${count}`);
    }
    lines.push("");

    lines.push("### File Size Statistics");
    lines.push(`- Total Size: ${this.formatBytes(report.coverageStatistics.totalSize)}`);
    lines.push(`- Average Size: ${this.formatBytes(report.coverageStatistics.averageFileSize)}`);
    lines.push("");

    // Issues
    lines.push("## Issues");
    lines.push("");

    if (report.missingMetadata.length > 0) {
      lines.push("### Missing Metadata");
      for (const path of report.missingMetadata) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.duplicateFiles.length > 0) {
      lines.push("### Duplicate Files");
      for (const path of report.duplicateFiles) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.brokenFiles.length > 0) {
      lines.push("### Broken Files");
      for (const path of report.brokenFiles) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.unreadableFiles.length > 0) {
      lines.push("### Unreadable Files");
      for (const path of report.unreadableFiles) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.unsupportedExtensions.length > 0) {
      lines.push("### Unsupported Extensions");
      for (const path of report.unsupportedExtensions) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.duplicateHashes.length > 0) {
      lines.push("### Duplicate Hashes");
      for (const path of report.duplicateHashes) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    if (report.oversizedFiles.length > 0) {
      lines.push("### Oversized Files");
      for (const path of report.oversizedFiles) {
        lines.push(`- ${path}`);
      }
      lines.push("");
    }

    return lines.join("\n");
  }

  /**
   * Generate a CSV summary of the quality report.
   */
  generateCsvReport(report: QualityReport): string {
    const lines: string[] = 

… [truncated — full file is 183 lines]
```

## `src/lib/knowledge/importer/scanner/index.ts`

- **Size:** 5.4 KB
- **Lines:** 216

```ts
// ─── Scanner Module ──────────────────────────────────────────────────────────────

import type { FileMetadata, ScannedAsset, ScanOptions } from "../types";
import { FileSystem } from "../filesystem";
import { createHash } from "crypto";
import { fileTypeFromBuffer } from "file-type";
import { detectLanguage } from "../../normalizers/text";

export { AssetScanner };

/**
 * Scanner for discovering and collecting metadata from files.
 */
class AssetScanner {
  private readonly fs: FileSystem;
  private readonly supportedExtensions: ReadonlySet<string>;

  constructor(fs: FileSystem) {
    this.fs = fs;
    this.supportedExtensions = new Set([
      "md",
      "markdown",
      "pdf",
      "docx",
      "txt",
      "json",
      "csv",
    ]);
  }

  /**
   * Scan a directory and collect metadata for all files.
   */
  async scan(
    path: string,
    options: ScanOptions = {}
  ): Promise<readonly ScannedAsset[]> {
    const {
      recursive = true,
      includePatterns = [],
      excludePatterns = [],
    } = options;

    const files = await this.fs.listFiles(path, recursive);
    const assets: ScannedAsset[] = [];

    for (const file of files) {
      try {
        const metadata = await this.collectMetadata(file);
        
        if (this.matchesPatterns(file, includePatterns, excludePatterns)) {
          assets.push({
            metadata,
            error: null,
          });
        }
      } catch (error) {
        assets.push({
          metadata: this.createErrorMetadata(file),
          error: error instanceof Error ? error.message : String(error),
        });
      }
    }

    return assets;
  }

  /**
   * Collect metadata for a single file.
   */
  async collectMetadata(path: string): Promise<FileMetadata> {
    const stats = await this.fs.getStats(path);
    const extension = this.fs.getExtension(path);
    const name = this.fs.basename(path);
    const relativePath = this.fs.getRelativePath(path);

    const buffer = await this.fs.readFile(path);
    const checksum = createHash("sha256").update(buffer).digest("hex");
    const mimeType = await this.detectMimeType(buffer, extension);

    const language = await this.detectFileLanguage(buffer, extension);

    return {
      path: this.fs.resolve(path),
      relativePath,
      name,
      extension,
      mimeType,
      size: stats.size,
      checksum,
      modifiedAt: stats.modifiedAt,
      createdAt: stats.createdAt,
      language,
      category: null,
      isSupported: this.supportedExtensions.has(extension),
    };
  }

  /**
   * Detect MIME type from buffer and extension.
   */
  private async detectMimeType(
    buffer: Buffer,
    extension: string
  ): Promise<string | null> {
    try {
      const fileType = await fileTypeFromBuffer(buffer);
      if (fileType) {
        return fileType.mime;
      }
    } catch {
      // Fall back to extension-based detection
    }

    const mimeMap: Record<string, string> = {
      md: "text/markdown",
      markdown: "text/markdown",
      pdf: "application/pdf",
      docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      txt: "text/plain",
      json: "application/json",
      csv: "text/csv",
    };

    return mimeMap[extension] || null;
  }

  /**
   * Detect language from file content.
   */
  private async detectFileLanguage(
    buffer: Buffer,
    extension: string
  ): Promise<"en" | "ar" | "mixed" | "unknown"> {
    // For text-based files, attempt language detection
    if (["md", "markdown", "txt", "json", "csv"].includes(extension)) {
      try {
        const text = buffer.toString("utf-8", 0, Math.min(buffer.length, 10000));
        return detectLanguage(text);
      } catch {
        return "unknown";
      }
    }

    return "unknown";
  }

  /**
   * Check if file matches include/exclude patterns.
   */
  private matchesPatterns(
    path: string,
    includePatterns: readonly string[],
    excludePatterns: readonly string[]
  ): boolean {
  

… [truncated — full file is 216 lines]
```

## `src/lib/knowledge/importer/validator/index.ts`

- **Size:** 6.8 KB
- **Lines:** 240

```ts
// ─── Validator Module ────────────────────────────────────────────────────────────

import type { FileMetadata, ValidationResult, ValidatorOptions, QualityReport, CoverageStatistics } from "../types";
import { FileSystem } from "../filesystem";

export { AssetValidator };

/**
 * Validator for quality checks on knowledge assets.
 */
class AssetValidator {
  private readonly fs: FileSystem;
  private readonly defaultOptions: ValidatorOptions;

  constructor(fs: FileSystem, options: ValidatorOptions = {}) {
    this.fs = fs;
    this.defaultOptions = {
      maxFileSize: 50 * 1024 * 1024, // 50MB
      requiredFields: [],
      checkDuplicates: true,
      checkEncoding: true,
      ...options,
    };
  }

  /**
   * Validate a single asset.
   */
  async validate(
    metadata: FileMetadata,
    content: string,
    options: ValidatorOptions = {}
  ): Promise<ValidationResult> {
    const opts = { ...this.defaultOptions, ...options };
    const errors: string[] = [];
    const warnings: string[] = [];

    // Check file size
    if (opts.maxFileSize && metadata.size > opts.maxFileSize) {
      errors.push(`File size (${metadata.size} bytes) exceeds maximum (${opts.maxFileSize} bytes)`);
    }

    // Check for empty content
    if (!content || content.trim().length === 0) {
      errors.push("File content is empty");
    }

    // Check for minimum content length
    if (content.length < 10) {
      warnings.push("File content is very short (< 10 characters)");
    }

    // Check for missing metadata
    if (!metadata.category) {
      warnings.push("Asset has no category assigned");
    }

    if (!metadata.mimeType) {
      warnings.push("Asset has no MIME type detected");
    }

    if (metadata.language === "unknown") {
      warnings.push("Asset language could not be detected");
    }

    // Check encoding
    if (opts.checkEncoding) {
      try {
        Buffer.from(content, "utf-8");
      } catch {
        errors.push("File content is not valid UTF-8");
      }
    }

    // Check for required fields
    if (opts.requiredFields) {
      const metadataRecord: Record<string, unknown> = { ...metadata };
      for (const field of opts.requiredFields) {
        if (metadataRecord[field] === null || metadataRecord[field] === undefined) {
          errors.push(`Required field '${field}' is missing`);
        }
      }
    }

    return {
      assetPath: metadata.path,
      passed: errors.length === 0,
      errors,
      warnings,
    };
  }

  /**
   * Validate multiple assets and generate a quality report.
   */
  async validateBatch(
    assets: readonly { metadata: FileMetadata; content: string }[],
    options: ValidatorOptions = {}
  ): Promise<QualityReport> {
    const results = await Promise.all(
      assets.map((asset) => this.validate(asset.metadata, asset.content, options))
    );

    return this.generateReport(results, assets);
  }

  /**
   * Generate a quality report from validation results.
   */
  private generateReport(
    results: readonly ValidationResult[],
    assets: readonly { metadata: FileMetadata; content: string }[]
  ): QualityReport {
    const totalAssets = results.length;
    const passedAssets = results.filter((r) => r.passed).length;
    const failedAssets = totalAssets - passedAssets;

    const missingMetadata: string[] = [];
    const duplicateFiles: string[] = [];
    const brokenFiles: string[] = [];
    const unreadableFiles: string[] = [];
    const unsupportedExtensions: string[] = [];
    const duplicateHashes: string[] = [];
    const oversizedFiles: string[] = [];

    const hashMap = new Map<string, string[]>();
    const pathMap = new Map<string, string[]>();

    for (let i = 0; i < results.length; i++) {
      const result = results[i];
      const asset = assets[i];

      // Collect errors and warnings
      for (const error of result.errors) {
        if (error.includes("size") && error.includes("exceeds")) {
          oversizedFiles.push(asset.metadata.path);
      

… [truncated — full file is 240 lines]
```

## `src/lib/knowledge/repository/index.ts`

- **Size:** 0.7 KB
- **Lines:** 37

```ts
export { KnowledgeRepository } from "./service";
export { validateAsset } from "./validation";
export { ImportManifestBuilder } from "./manifest";
export { makeJob, summariseQueue } from "./queue";
export { sha256, makeEtag } from "./checksum";

export type {
  SourceRecord,
  SourceType,
  SourceStatus,
  KnowledgeObject,
  KnowledgeObjectType,
  AssetVersion,
  ValidationReport,
  ProcessingReport,
  ImportManifest,
  ImportError,
  ImportStatistics,
  KnowledgeJob,
  KnowledgeQueue,
  KnowledgeJobType,
  KnowledgeJobStatus,
  AssetIndex,
  EntityIndex,
  RelationshipIndex,
  SourceIndex,
  CategoryIndex,
  DepartmentIndex,
  IndustryIndex,
  AssetFilter,
  AssetPatch,
  SaveOptions,
  UpdateOptions,
  SaveResult,
  UpdateResult,
} from "./types";

```

## `src/lib/knowledge/search/index.ts`

- **Size:** 6.1 KB
- **Lines:** 202

```ts
import type {
  KnowledgeAsset,
  KnowledgeSearchResult,
  KnowledgeCategory,
  AssetType,
  Department,
  KnowledgeLanguage,
  AssetLifecycleStatus,
  AssetVisibility,
} from "../types";
import { normalizeForComparison } from "../normalizers/text";
import { extractKeywords } from "../extractors/keywords";

export interface AssetSearchOptions {
  readonly maxResults?: number;
  readonly minRelevance?: number;
  // pre-filter by metadata (applied before scoring)
  readonly category?: KnowledgeCategory;
  readonly assetType?: AssetType;
  readonly department?: Department;
  readonly language?: KnowledgeLanguage;
  readonly processingStatus?: AssetLifecycleStatus;
  readonly visibility?: AssetVisibility;
  readonly dateAfter?: string;       // metadata.modified >= dateAfter (ISO 8601)
  readonly dateBefore?: string;      // metadata.modified <= dateBefore (ISO 8601)
  readonly minConfidence?: number;   // scores.confidence >= minConfidence
}

// ─── Helpers ──────────────────────────────────────────────────────────────────

function tokenSet(text: string): Set<string> {
  return new Set(
    normalizeForComparison(text)
      .split(/\s+/)
      .filter((w) => w.length > 2)
  );
}

function overlap(a: Set<string>, b: Set<string>): number {
  let count = 0;
  for (const item of a) {
    if (b.has(item)) count++;
  }
  return count;
}

/**
 * Scores how relevant an asset is to a query token set.
 *
 * Matching in the title earns 3× weight.
 * Matching a primary keyword earns 2× weight.
 * Matching a secondary keyword earns 1.5× weight.
 * Matching body content earns 1× weight.
 *
 * The raw match score is normalised by query length, then blended with
 * the asset's own importance score (20% weight).
 */
function relevanceScore(
  asset: KnowledgeAsset,
  queryTokens: Set<string>
): { score: number; matched: string[] } {
  if (queryTokens.size === 0) return { score: 0, matched: [] };

  const matched = new Set<string>();
  const titleTokens = tokenSet(asset.title);
  const primarySet = new Set(asset.keywords.primary);
  const secondarySet = new Set(asset.keywords.secondary);
  const contentTokens = tokenSet(asset.content);

  let raw = 0;

  for (const qt of queryTokens) {
    if (titleTokens.has(qt)) {
      raw += 3;
      matched.add(qt);
    } else if (primarySet.has(qt)) {
      raw += 2;
      matched.add(qt);
    } else if (secondarySet.has(qt)) {
      raw += 1.5;
      matched.add(qt);
    } else if (contentTokens.has(qt)) {
      raw += 1;
      matched.add(qt);
    }
  }

  const normalised = raw / (queryTokens.size * 3);
  const blended = normalised * 0.8 + asset.scores.importance * 0.2;

  return { score: Math.min(blended, 1), matched: Array.from(matched) };
}

// ─── Public API ───────────────────────────────────────────────────────────────

/**
 * Keyword-based full-text search across a collection of KnowledgeAssets.
 *
 * Returns results sorted by relevance descending, filtered to score > 0.
 * Category filter narrows results before scoring.
 *
 * No embedding or external service is used.
 */
export function searchAssets(
  assets: readonly KnowledgeAsset[],
  query: string,
  options: AssetSearchOptions = {}
): KnowledgeSearchResult[] {
  const {
    maxResults = 10,
    minRelevance = 0.05,
    category,
    assetType,
    department,
    language,
    processingStatus,
    visibility,
    dateAfter,
    dateBefore,
    minConfidence,
  } = options;

  if (!query.trim()) return [];

  const queryKeywords = extractKeywords(query, "", 20, 0);
  const queryTokens = new Set([
    ...tokenSet(query),
    ...queryKeywords.primary,
  ]);

  for (const syn of queryKeywords.synonyms) {
    queryTokens.add(syn);
  }

  const candidates = assets.filter((a) => {
    if (category !== undefined && a.category !== category) return false;
    if (assetType !== undefined && a.assetType !== assetType) return false;
    if (department !== undefined && a.metadata.department !== department)
      return false;
    if (language !== undef

… [truncated — full file is 202 lines]
```

## `tools/bootstrap/index.ts`

- **Size:** 7.0 KB
- **Lines:** 147

```ts
#!/usr/bin/env tsx
import { resolve } from "path";
import { existsSync } from "fs";
import { parseExcel } from "./excel.js";
import { buildEnvVars, writeEnvFile } from "./env.js";
import { syncToVercel } from "./vercel.js";
import { writeReport } from "./report.js";
import { runScript, log, header } from "./utils.js";
import type { BootstrapResult } from "./types.js";

const ROOT = resolve(import.meta.dirname, "../..");

const PATHS = {
  excel: resolve(ROOT, "secrets/eunoia-ai-os.xlsx"),
  envMaster: resolve(ROOT, ".env.production.master"),
  lockFile: resolve(ROOT, "tools/bootstrap/.bootstrap.lock.json"),
  report: resolve(ROOT, "tools/bootstrap/BOOTSTRAP_REPORT.md"),
  verifyEnvScript: resolve(ROOT, "scripts/launch/verify_vercel_env.sh"),
  validateWebhookScript: resolve(ROOT, "scripts/launch/validate_webhook.sh"),
  smokeTestScript: resolve(ROOT, "scripts/launch/smoke_test.sh"),
};

const DRY_RUN = process.argv.includes("--dry-run");

async function main(): Promise<void> {
  const startedAt = new Date();
  const errors: string[] = [];

  console.log("╔══════════════════════════════════════════════════╗");
  console.log("║  Eunoia AI OS — Production Bootstrap System      ║");
  console.log("╚══════════════════════════════════════════════════╝");
  if (DRY_RUN) console.log("\n⚠️  DRY RUN — no changes will be made to Vercel\n");

  // ── Step 1: Read Excel ────────────────────────────────────────────────────
  header("Step 1: Reading Excel source");
  if (!existsSync(PATHS.excel)) {
    console.error(`ERROR: Excel file not found at ${PATHS.excel}`);
    process.exit(1);
  }
  const parsed = parseExcel(PATHS.excel);
  log("success", `Read ${parsed.records.length} raw records from ${PATHS.excel}`);
  for (const w of parsed.warnings) {
    log("warn", w);
    errors.push(w);
  }

  // ── Step 2: Build env vars ────────────────────────────────────────────────
  header("Step 2: Building environment variables");
  const vars = buildEnvVars(parsed);
  const allowed = vars.filter((v) => !v.forbidden);
  const forbidden = vars.filter((v) => v.forbidden);
  const generated = vars.filter((v) => v.generated);
  log("success", `${vars.length} total vars (${allowed.length} uploadable, ${forbidden.length} forbidden, ${generated.length} auto-generated)`);

  // ── Step 3: Write .env.production.master ──────────────────────────────────
  header("Step 3: Writing .env.production.master");
  writeEnvFile(vars, PATHS.envMaster);
  log("success", `Written to ${PATHS.envMaster}`);

  // ── Step 4–10: Sync to Vercel ─────────────────────────────────────────────
  header(`Step 4–10: Syncing to Vercel (Production + Preview + Development)`);
  const syncResults = syncToVercel(vars, PATHS.lockFile, DRY_RUN);

  const added = syncResults.filter((r) => r.action === "added").length;
  const updated = syncResults.filter((r) => r.action === "updated").length;
  const skipped = syncResults.filter((r) => r.action === "skipped").length;
  const errorCount = syncResults.filter((r) => r.action === "error").length;

  log("success", `Added: ${added}  Updated: ${updated}  Skipped: ${skipped}  Errors: ${errorCount}`);

  for (const r of syncResults.filter((x) => x.action === "error")) {
    log("error", `${r.key}/${r.environment}: ${r.reason}`);
    errors.push(`Sync error: ${r.key}/${r.environment} — ${r.reason}`);
  }

  // ── Step 11: verify_vercel_env.sh ─────────────────────────────────────────
  header("Step 11: Running verify_vercel_env.sh");
  const verifyVercelEnv = existsSync(PATHS.verifyEnvScript)
    ? runScript(PATHS.verifyEnvScript)
    : undefined;
  if (verifyVercelEnv) {
    const status = verifyVercelEnv.exitCode === 0 ? "success" : "error";
    log(status, `verify_vercel_env.sh exited ${verifyVercelEnv.exitCode}`);
    if (verifyVercelEnv.exitCode !== 0) errors.push("verify_vercel_env.sh failed");
  } else {
    log("warn", "verify_vercel_env.sh not found — skipped");
  }

  // ── Step 12: validate_webhook.sh ──────────────────────────────────────

… [truncated — full file is 147 lines]
```

## `next.config.ts`

- **Size:** 3.2 KB
- **Lines:** 94

```ts
import type { NextConfig } from "next";
import { readFileSync } from "fs";
import { withSentryConfig } from "@sentry/nextjs";

const isDev = process.env.NODE_ENV !== "production";

// Read version once at build time — baked into the artifact, zero runtime I/O.
// Override by setting BUILD_VERSION in the CI/CD environment (e.g. git SHA or
// release tag). Falls back to package.json version for local dev.
function resolveBuildVersion(): string {
  if (process.env.BUILD_VERSION) return process.env.BUILD_VERSION;
  try {
    const pkg = JSON.parse(readFileSync("./package.json", "utf8")) as { version?: string };
    return pkg.version ?? "0.0.0";
  } catch {
    return "0.0.0";
  }
}

const securityHeaders = [
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
  {
    key: "Strict-Transport-Security",
    value: "max-age=63072000; includeSubDomains; preload",
  },
  {
    key: "Content-Security-Policy",
    value: [
      "default-src 'self'",
      // unsafe-eval removed in production; Next.js compiled bundles do not need it.
      // It is retained in development for Turbopack's HMR runtime.
      `script-src 'self' 'unsafe-inline'${isDev ? " 'unsafe-eval'" : ""}`,
      "style-src 'self' 'unsafe-inline'",
      "img-src 'self' data: blob:",
      "font-src 'self' data:",
      "connect-src 'self' https://*.supabase.co wss://*.supabase.co https://api.openai.com",
      "frame-ancestors 'none'",
      "base-uri 'self'",
      "form-action 'self'",
    ].join("; "),
  },
];

const nextConfig: NextConfig = {
  env: {
    // Available as process.env.BUILD_VERSION in all server and client code.
    // Value is frozen at `next build` time — changing the env var after the
    // build has no effect until the next build.
    BUILD_VERSION: resolveBuildVersion(),
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: securityHeaders,
      },
    ];
  },
};

// Sentry webpack plugin — source map upload and release tracking.
// Only active when SENTRY_AUTH_TOKEN + SENTRY_ORG + SENTRY_PROJECT are set.
// Safe to leave unconfigured in local dev; the build proceeds without errors.
export default withSentryConfig(nextConfig, {
  org: process.env.SENTRY_ORG,
  project: process.env.SENTRY_PROJECT,
  authToken: process.env.SENTRY_AUTH_TOKEN,

  // Suppress upload logs unless explicitly running a CI release build.
  silent: !process.env.SENTRY_AUTH_TOKEN,

  // Upload source maps for production error deobfuscation.
  widenClientFileUpload: true,

  // Delete source maps from .next/ after uploading to Sentry.
  // Source map comments are still injected by the compiler — only the files are removed.
  sourcemaps: {
    deleteSourcemapsAfterUpload: true,
  },

  // Suppress Sentry's internal logger in Next.js server output.
  disableLogger: true,

  // Route Sentry events through the same origin (/monitoring-tunnel) to avoid
  // CSP issues and ad-blockers. 'self' in connect-src already covers this route.
  tunnelRoute: "/monitoring-tunnel",

  // Auto-instrument Vercel Cron Monitors is not needed yet.
  automaticVercelMonitors: false,
});

```

## `tsconfig.json`

- **Size:** 0.7 KB
- **Lines:** 35

```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "react-jsx",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": [
    "next-env.d.ts",
    "**/*.ts",
    "**/*.tsx",
    ".next/types/**/*.ts",
    ".next/dev/types/**/*.ts",
    "**/*.mts"
  ],
  "exclude": ["node_modules"]
}

```

## `vitest.config.ts`

- **Size:** 0.5 KB
- **Lines:** 21

```ts
import { defineConfig } from "vitest/config";
import { resolve } from "path";

export default defineConfig({
  test: {
    environment: "node",
    include: ["src/**/*.test.ts", "src/**/*.test.tsx", "tools/**/*.test.ts"],
    coverage: {
      provider: "v8",
      reporter: ["text", "json-summary"],
      include: ["src/lib/**/*.ts"],
      exclude: ["src/lib/**/*.test.ts"],
    },
  },
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
});

```

## `INVESTOR_READINESS.md`

- **Size:** 13.9 KB
- **Lines:** 269

```md
# INVESTOR READINESS
**Eunoia AI OS — Pre-Seed Investment Technical Due Diligence**

**Generated**: 2026-07-07 — CTO Forensic Review  
**Branch**: `eunoia-ai-os-platform` — Git SHA: acaa6be  
**Frame**: What would a technical investor ask, and what does the evidence support?

---

## INVESTOR READINESS SCORE: 58/100

| Dimension | Score | Notes |
|-----------|-------|-------|
| Working product (demo-ready) | 18/20 | Live URL, working features, no paying users |
| Market clarity & target customer | 12/20 | Clear beachhead, but Arabic UI missing for target market |
| Technical moat & defensibility | 10/20 | Architecture is sound; key moat (Knowledge Cloud) not yet built |
| Business model & monetization | 6/20 | Tier pricing defined; no Stripe, no revenue |
| Team execution evidence | 10/15 | 13 sessions, consistent delivery, enterprise-grade code quality |
| Risk disclosure & honesty | 2/5 | Honest gaps clearly documented |
| **TOTAL** | **58/100** | |

---

## 1. WHAT IS THE PRODUCT VALUE?

**In one sentence**: Eunoia gives MENA hospitality businesses a private AI assistant that answers from their own knowledge — not general internet knowledge — plus a CRM pipeline with AI-generated lead insights, all in one multi-tenant platform.

**Why this matters for the market**:
- Egyptian diving centers, hotels, and regional chains have knowledge locked in PDFs, SOPs, WhatsApp threads, and employee heads
- Staff turnover is high in hospitality — institutional knowledge walks out the door constantly
- Existing tools are either too generic (ChatGPT) or too expensive and complex (Salesforce + SharePoint)
- Eunoia is the first B2B SaaS purpose-built for MENA hospitality knowledge management + AI

**What a customer gets on day 1** (verified from source code):
- AI assistant trained on their documents, with cited sources
- CRM with AI-powered lead scoring and suggested outreach (email + WhatsApp)
- Team management with 9-level role system
- Full audit trail (who changed what, when)
- Usage analytics and operational dashboard

---

## 2. MARKET POSITIONING

**Stated target market** (from `.claude/PROJECT.md`):
- Beachhead: Egyptian diving centers (Hurghada, Sharm El-Sheikh)
- Expansion: Boutique hotels → hotel groups → MENA regional chains

**Competitive landscape** (not verified by market research — stated in documentation):
| Competitor | Weakness vs Eunoia |
|-----------|-------------------|
| ChatGPT / Claude | No private knowledge base, no CRM, no multi-tenant |
| Notion AI | No multi-tenant, no hospitality-specific features, no CRM |
| Salesforce | Too expensive ($150+/seat), no Arabic-first, no AI knowledge assistant |
| HubSpot | No private AI knowledge assistant, no MENA focus |
| Opera PMS | No AI, no knowledge base, no modern UX |

**Eunoia's position**: The only tool purpose-built for MENA hospitality AI knowledge management + CRM.

**Critical gap**: The UI is English-only. The target market speaks Arabic. This is visible in the codebase — language detection is supported in document storage (`z.enum(["en", "ar", "ru", "it"])`), but there is no Arabic RTL interface, no Arabic translations, and the system prompt is English-only.

---

## 3. TECHNICAL MOAT ANALYSIS

### Current moat (operational today):
| Moat | Strength | Evidence |
|------|----------|---------|
| Multi-tenant RLS security | Strong | Every table has row-level security; cross-tenant isolation enforced at DB layer |
| Domain-specific knowledge pipeline | Medium | KB-1, KB-1.1, KB-2, Importer subsystem — proprietary processing chain |
| HNSW vector search (pgvector) | Medium | Self-hosted in Supabase; no external vector DB costs |
| Enterprise RBAC (9 roles, 22 permissions) | Medium | Few competitors have this level of granularity at this price point |
| Hospitality-specific CRM schema | Medium | Pipeline stages, AI insights, WhatsApp suggestions — hospitality-native |

### Future moat (approved architecture — not yet built):
The real technical moat is the **Knowledge C

… [truncated — full file is 269 lines]
```

## `docs/04_ARCHITECTURE.md`

- **Size:** 11.9 KB
- **Lines:** 243

```md
# 04 — Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          BROWSER                                  │
│  Client Components (React 19): chat.tsx, contact-form.tsx,       │
│  document-form.tsx, invite-form.tsx, member-row.tsx,             │
│  invite-row.tsx, nav-link.tsx, usage-chart.tsx, status-chart.tsx │
└──────────────────────┬──────────────────────────────────────────┘
                        │  HTTPS
┌──────────────────────▼──────────────────────────────────────────┐
│                     VERCEL EDGE                                   │
│  proxy.ts (Next.js 16 Proxy / formerly Middleware)               │
│  ─ Session refresh (updateSession)                               │
│  ─ Route protection: redirect unauthenticated → /login           │
│  ─ Redirect authenticated from /login,/signup → /dashboard       │
└──────────────────────┬──────────────────────────────────────────┘
                        │
┌──────────────────────▼──────────────────────────────────────────┐
│              NEXT.JS APP ROUTER (Vercel Functions)               │
│                                                                   │
│  Server Components    │   Server Actions      │   Route Handlers  │
│  ─ pages (RSC)        │   ─ login/signup      │   ─ /api/health   │
│  ─ layouts            │   ─ createContact     │   ─ /auth/callback│
│  ─ DAL calls          │   ─ createDocument    │                   │
│                        │   ─ askAssistant      │                   │
│                        │   ─ createInvite      │                   │
│                        │   ─ updateMemberRole  │                   │
│                        │   ─ removeMember      │                   │
│                        │   ─ createOrganization│                   │
└───────────┬────────────────────────┬──────────────────────────────┘
            │                        │
   ┌────────▼────────┐     ┌────────▼────────────┐
   │    SUPABASE      │     │      OPENAI API       │
   │  ─ PostgreSQL    │     │  ─ text-embedding-   │
   │  ─ Auth          │     │    3-small (1536d)   │
   │  ─ pgvector      │     │  ─ gpt-4o-mini       │
   │  ─ RLS           │     │  Timeout: 30s        │
   │  ─ RPCs          │     │  Max retries: 2      │
   └─────────────────┘     └─────────────────────┘
```

## Component Diagram

```
src/
├── app/                          # Next.js App Router
│   ├── layout.tsx                # Root layout (fonts, metadata, dark mode)
│   ├── page.tsx                  # Landing page [PUBLIC]
│   ├── globals.css               # Tailwind v4, CSS vars, glass-panel, kpi-card
│   ├── error.tsx                 # Global error boundary [CLIENT]
│   ├── manifest.ts               # PWA manifest
│   ├── sitemap.ts                # XML sitemap generator
│   ├── favicon.ico               # Favicon (default Next.js icon)
│   │
│   ├── login/page.tsx            # Login form [PUBLIC, CLIENT]
│   ├── signup/page.tsx           # Signup form [PUBLIC, CLIENT]
│   ├── onboarding/               # Org creation [PROTECTED]
│   │   ├── page.tsx              # Form [CLIENT]
│   │   └── actions.ts            # createOrganization() [SERVER]
│   ├── invite/page.tsx           # Invite acceptance [PROTECTED, SERVER]
│   │
│   ├── auth/callback/route.ts    # PKCE exchange [PUBLIC, ROUTE HANDLER]
│   │
│   ├── api/
│   │   └── health/route.ts       # Health check [PUBLIC, ROUTE HANDLER]
│   │
│   └── dashboard/                # All protected routes
│       ├── layout.tsx            # Dashboard shell, sidebar, auth guard [SERVER]
│       ├── page.tsx              # Overview KPIs + charts [SERVER]
│       ├── loading.tsx           # Loading state
│       ├── nav-link.tsx          # Sidebar nav item [CLIENT]
│       ├── usage-chart.tsx       # Recharts AreaChart [CLIENT]
│       ├── status-chart.tsx      # Recharts PieChart [CLIENT]
│       │
│       ├── crm/
│       │   ├── page.tsx          # 

… [truncated — full file is 243 lines]
```

## `BILLING_ARCHITECTURE.md`

- **Size:** 8.7 KB
- **Lines:** 207

```md
# Billing Architecture

Eunoia AI OS uses a Stripe-based subscription billing system designed for multi-tenant SaaS. This document describes every layer.

---

## Subscription Tiers

| Plan       | Monthly | Annual   | Members | Contacts | KB Docs | AI Queries/hr |
|------------|---------|----------|---------|----------|---------|---------------|
| Free       | —       | —        | 3       | 25       | 10      | 10            |
| Starter    | $99     | $990     | 5       | 500      | 50      | 50            |
| Pro        | $299    | $2,990   | 25      | Unlimited| 500     | Unlimited     |
| Enterprise | Custom  | Custom   | ∞       | ∞        | ∞       | ∞             |

All plans include a 14-day free trial with no credit card required.

---

## Database Schema (`supabase/migrations/0011_billing.sql`)

### `billing_subscriptions`
One row per organization. Created automatically by DB trigger on org creation.

| Column                | Type        | Notes                                    |
|-----------------------|-------------|------------------------------------------|
| `organization_id`     | uuid PK/FK  | One-to-one with organizations            |
| `stripe_customer_id`  | text        | Created on first checkout attempt        |
| `stripe_subscription_id` | text     | Set by webhook on checkout completion    |
| `plan_id`             | text        | `free\|starter\|pro\|enterprise`          |
| `status`              | text        | Mirrors Stripe: `trialing\|active\|past_due\|canceled` |
| `billing_interval`    | text        | `monthly\|annual\|null`                  |
| `trial_ends_at`       | timestamptz | Default: now() + 14 days                |
| `current_period_start`| timestamptz | From Stripe SubscriptionItem (SDK v22+)  |
| `current_period_end`  | timestamptz | From Stripe SubscriptionItem (SDK v22+)  |
| `cancel_at`           | timestamptz | Set if scheduled to cancel               |
| `canceled_at`         | timestamptz | Set when actually canceled               |

### `billing_events`
Idempotency log for Stripe webhook events.

| Column           | Type        | Notes                                   |
|------------------|-------------|-----------------------------------------|
| `stripe_event_id`| text UNIQUE | Stripe event ID, unique constraint       |
| `event_type`     | text        | e.g. `customer.subscription.updated`   |
| `processed_at`   | timestamptz | Server timestamp at processing time      |

### RLS Policies
- `billing_subscriptions`: members can SELECT their org's row; owners can UPDATE.
- `billing_events`: INSERT-only via SECURITY DEFINER RPC (no direct access).

---

## State Machine

```
[org created] → trialing (14 days)
    ↓ checkout.session.completed
active ←→ past_due (invoice.payment_failed)
    ↓ cancel_at_period_end / customer.subscription.deleted
canceled
```

`getEffectivePlan(billing)` resolves this state machine to a `PlanLimits` object:
- `trialing` → starter limits (trial gives full access)
- `active` → plan limits
- `past_due` → free limits (graceful degradation)
- `canceled` → free limits
- `null` (no row) → free limits

---

## Key Files

| File | Role |
|------|------|
| `supabase/migrations/0011_billing.sql` | Schema, RLS, trigger, SECURITY DEFINER RPC |
| `src/lib/stripe/client.ts` | Stripe singleton, anon Supabase client for webhooks |
| `src/lib/stripe/plans.ts` | Plan definitions, price IDs, `getEffectivePlan()` |
| `src/lib/stripe/quota.ts` | Per-org limit checks for contacts/docs/members/AI |
| `src/lib/env.ts` | Stripe env vars (secret key, webhook secret, price IDs) |
| `src/app/api/stripe/checkout/route.ts` | Creates Stripe Checkout Session |
| `src/app/api/stripe/portal/route.ts` | Creates Stripe Customer Portal Session |
| `src/app/api/stripe/webhook/route.ts` | Validates + processes Stripe events |
| `src/app/dashboard/billing/page.tsx` | Billing dashboard (RSC) |
| `src/app/dashboard/billing/upgrade-button.tsx` | UpgradeButton + ManageBillingButton (client

… [truncated — full file is 207 lines]
```

## `docs/17_DECISIONS.md`

- **Size:** 8.0 KB
- **Lines:** 176

```md
# 17 — Architecture Decision Records

Every major architectural decision, why it was made, and what alternatives were considered.

---

## ADR-001: Next.js 16 App Router

**Decision**: Use Next.js 16 App Router (not Pages Router).  
**Why**: App Router enables React Server Components which reduce client-side JavaScript bundle size and allow data fetching directly in components without useEffect. Server Actions replace traditional API routes for form handling.  
**Consequence**: All forms use `useActionState` (React 19 pattern). Server Components cannot use hooks or browser APIs. Client components are marked `"use client"`.  
**Note**: Next.js 16 uses `proxy.ts` not `middleware.ts`. The `proxy()` export replaces `middleware()`. This is a breaking change from training data.

---

## ADR-002: Supabase for Auth + Database

**Decision**: Use Supabase (managed PostgreSQL + GoTrue auth) instead of a custom auth layer or a separate auth service.  
**Why**:
- Single service for database + auth eliminates the auth–database join problem
- Row Level Security runs in PostgreSQL — data access and auth are co-located
- pgvector extension available natively for vector search
- Generous free tier for early-stage
- PKCE OAuth and magic links available without additional services

**Alternatives considered**: Auth.js (NextAuth) + separate DB, Clerk + Supabase, Firebase — all split auth from data or lacked pgvector.

---

## ADR-003: pgvector for Vector Search

**Decision**: Use pgvector (via Supabase) for embedding storage and similarity search instead of a dedicated vector database.  
**Why**:
- Eliminating a separate vector DB reduces infrastructure complexity
- RLS policies apply to vector search — chunks inherit the same per-org access control as all other data
- HNSW index in pgvector performs comparably to Pinecone/Weaviate at the scale of hospitality knowledge bases (<100K chunks per org)
- No data synchronization needed between vector store and relational store

**Alternatives considered**: Pinecone, Weaviate, Qdrant — all require a separate service + sync logic.

---

## ADR-004: HNSW Index over IVFFlat

**Decision**: Use HNSW (Hierarchical Navigable Small World) index instead of IVFFlat for vector search.  
**Why**:
- HNSW does not require knowing the number of clusters upfront (IVFFlat requires `nlist`)
- Better recall at high-dimensional spaces (1536 dims)
- No need to train the index before use
- Marginally higher memory usage but acceptable for the data volumes expected

---

## ADR-005: text-embedding-3-small for Embeddings

**Decision**: Use `text-embedding-3-small` (1536 dims) for embeddings instead of `text-embedding-3-large` (3072 dims) or `text-embedding-ada-002`.  
**Why**:
- 5x cheaper than `text-embedding-3-large`
- Adequate quality for hospitality FAQ/SOP content (well-structured, domain-specific)
- 1536 dimensions is the sweet spot — `ada-002` produces 1536 dims at higher cost with lower quality
- All benchmarks show `text-embedding-3-small` substantially outperforms `ada-002`

---

## ADR-006: GPT-4o-mini for Chat Completion

**Decision**: Use `gpt-4o-mini` instead of `gpt-4o` or `claude-sonnet-4-6`.  
**Why**:
- 15x cheaper than GPT-4o
- Adequate quality for grounded Q&A (the answer is given in context — model just needs to synthesize and cite)
- Faster response times
- 16K context window is ample for 6 chunks + system prompt

---

## ADR-007: 1000/150 Chunking Strategy

**Decision**: 1000-character chunks with 150-character overlap.  
**Why**:
- Character-based rather than token-based for simplicity (no tokenizer dependency)
- 1000 chars ≈ 200–250 tokens — comfortably fits within model limits
- 150-char overlap preserves sentence boundary context
- Simple sliding window with no semantic parsing — faster, deterministic

**Trade-off**: Misses paragraph-semantic boundaries. May split a policy procedure mid-point.  
**Alternative**: Semantic chunking (split on paragraph breaks + headers). More complex, deferred to Phase 2

… [truncated — full file is 176 lines]
```

## `docs/MULTITENANT_ARCHITECTURE.md`

- **Size:** 7.7 KB
- **Lines:** 243

```md
# Multi-Tenant Architecture — Eunoia AI OS

**Date**: 2026-06-29  
**Sprint**: 4 — Enterprise Multi-Tenant Core

---

## Tenant Model

Eunoia AI OS uses a **shared-database, shared-schema** multi-tenant architecture with strict row-level isolation enforced by PostgreSQL RLS.

```
Platform (Eunoia AI OS)
  └── Organization (Tenant)
        ├── Settings (branding, locale, AI config)
        ├── Members (users with roles)
        │     └── Member Permissions (overrides)
        ├── Invitations
        ├── CRM Contacts
        ├── Knowledge Base (documents + chunks + embeddings)
        ├── Audit Logs
        └── Usage Events
```

---

## Organization Lifecycle

```
[new user signs up]
       ↓
[onboarding: create_organization RPC]
  → INSERT organizations (status: active)
  → INSERT organization_members (role: owner)
       ↓
[active organization]
  → Members join via invite (accept_org_invite RPC)
  → Members are managed by admins/owners
  → Settings are updated via update_organization_settings RPC
       ↓
[optional: ownership transfer]
  → transfer_org_ownership(org_id, new_owner_id)
  → Caller demoted to admin; new owner promoted
       ↓
[optional: archive]
  → archive_organization(org_id)
  → status = 'archived', archived_at = now()
  → Org hidden from active switcher; data preserved
       ↓
[optional: restore]
  → restore_organization(org_id)
  → status = 'active', archived_at = NULL
```

---

## Tenant Isolation Strategy

**Layer 1: Database (RLS)**
Every table has RLS enabled. Every SELECT, INSERT, UPDATE, DELETE is gated by:
- `public.is_org_member(organization_id)` — user must be a member of that org
- `public.org_role(organization_id)` — role check for admin-level operations
- `public.is_super_admin()` — platform-level bypass

**Layer 2: DAL (Data Access Layer)**
`getActiveOrganization()` in `dal.ts` resolves the active org from:
1. Cookie `eunoia-active-org` (user's explicit selection, validated against memberships)
2. First active membership (fallback)

The DAL never accepts a caller-supplied `organization_id`. All org IDs come from the authenticated membership.

**Layer 3: Server Actions**
Every Server Action calls `verifySession()` + `getActiveOrganization()` before any DB operation. The `organization_id` used in queries is always `membership.organization.id`, never from `formData` or client input.

**Layer 4: Authorization**
`AuthorizationService.require(membership, permission)` enforces role-based + member-level permission checks before any business logic runs.

---

## Workspace Switching

Multi-org users can switch context without a full page reload:

```
User selects org from OrgSwitcher dropdown
  ↓
Client: onChange → startTransition(() => switchOrganization(orgId))
  ↓
Server Action: switchOrganization(orgId)
  → verifySession()
  → getMemberships()  (cached)
  → Validate orgId in memberships AND org is active
  → Set cookie: eunoia-active-org = orgId (httpOnly, secure, 30d)
  → revalidatePath('/dashboard', 'layout')
  → redirect('/dashboard')
  ↓
Next request: getActiveOrganization() reads cookie → returns new org
```

**Security properties**:
- Cookie is `httpOnly` (no JS access) + `secure` (HTTPS only in production)
- Cookie value is always validated against live DB memberships — a stale/forged value is silently ignored
- Archived orgs are never returned as active context

---

## Organization Settings Schema

Settings are stored as typed JSONB in `organizations.settings`:

```typescript
type OrgSettings = {
  branding?: {
    primaryColor?: string;   // e.g. "#4f46e5"
    logoUrl?: string | null;
  };
  locale?: {
    timezone?: string;       // e.g. "America/New_York"
    language?: string;       // e.g. "en"
    currency?: string;       // e.g. "USD"
    dateFormat?: string;     // e.g. "MM/DD/YYYY"
    numberFormat?: string;   // e.g. "1,234.56"
  };
  business?: {
    country?: string;        // ISO 3166-1 alpha-2
    businessType?: string;   // e.g. "hospitality"
    businessHours?: string | null;

… [truncated — full file is 243 lines]
```

## `docs/exhibition-final/10_ARCHITECTURE_REVIEW.md`

- **Size:** 7.3 KB
- **Lines:** 142

```md
# ARCHITECTURE REVIEW
**Date**: 2026-07-12  
**Perspective**: Principal Architect / CTO

---

## Stack Summary

| Layer | Technology | Version | Assessment |
|-------|-----------|---------|-----------|
| Framework | Next.js | 16.2.9 | Modern App Router; SSR + RSC + Server Actions |
| Runtime | React | 19.2.4 | useActionState (correct — not deprecated useFormState) |
| Language | TypeScript | 5.x | Strict mode; 0 errors |
| Styling | Tailwind CSS | v4 | @import syntax (correct — not v3 @tailwind) |
| Validation | Zod | v4.4.3 | issues[0] not errors[0] (correct) |
| Auth | Supabase GoTrue | — | JWT + HTTP-only cookies + PKCE |
| Database | Supabase Postgres | — | pgvector extension, Row-Level Security |
| Vector search | pgvector HNSW | — | Cosine similarity; no separate vector DB dependency |
| AI generation | OpenAI GPT-4o-mini | — | Streaming via openai SDK |
| AI embedding | OpenAI text-embedding-3-small | — | 1536-dim vectors |
| Email | Resend | — | Invite emails + demo requests |
| Payments | Stripe | ^22.3.0 | Checkout + Portal + Webhooks |
| Error tracking | Sentry | v10.62.0 | Client + server + edge configs |
| Metrics | Prometheus | — | `/api/metrics` with Bearer auth |
| Deployment | Vercel | — | Fluid Compute (serverless) |
| CI | GitHub Actions | — | lint + tsc + test |

---

## Architecture Strengths

### 1. Multi-Tenancy Done Right

The multi-tenant isolation model is the strongest part of this architecture. Every database table has an `organization_id` column. PostgreSQL Row-Level Security policies enforce that reads and writes are scoped to the authenticated user's org. The app layer adds `getActiveOrganization()` as a second layer of defense.

The result: a bug in the app layer (forgetting to filter by org_id) is caught by RLS at the database level. Data cannot leak between organizations even if the app code is wrong.

This is the correct model for SaaS. Many products get this wrong by trusting app-layer filtering alone.

### 2. Server Actions as the Security Boundary

All mutations go through Server Actions (Next.js 16). Every action calls `verifySession()` at the top, which calls Supabase's `auth.getUser()` and wraps in `cache()` for deduplication. This prevents unauthenticated mutations from a client that bypasses form submissions.

The pattern is consistent: action → verifySession() → getActiveOrganization() → Zod validate → DB query with org_id → audit log.

### 3. RAG Pipeline Quality

The RAG implementation is production-quality:
- Chunking with configurable overlap (not whole-document embedding)
- text-embedding-3-small (better multilingual than ada-002, cheaper than text-embedding-3-large)
- HNSW index for sub-10ms vector retrieval at millions of vectors
- 0.3 similarity threshold (prevents hallucionation from low-confidence retrievals)
- Citation markers `[SOURCE N]` in the prompt, extracted in response
- Streaming SSE: sources arrive before the first token

### 4. Proxy vs Middleware

The code correctly uses `proxy.ts` at the project root, exporting `proxy()` — consistent with Next.js 16 conventions. The public routes list is comprehensive and correct, including Stripe webhook and Sentry tunnel.

### 5. Request Correlation

Every response (page, API, SSE) includes `X-Request-ID`. The ID is either forwarded from an upstream header or generated fresh. This enables end-to-end tracing across logs.

---

## Architecture Concerns

### 1. Migration State Fragmentation

Four migration files for "0009" exist in the repo:
- `0009_enterprise_multitenant.sql` — original (deprecated)
- `0009_enterprise_multitenant_fixed.sql` — revision (deprecated)
- `0009a_enum_roles.sql` — current (correct)
- `0009b_enterprise_schema.sql` — current (correct)

And two for "0010":
- `0010_crm_platform.sql` — original (deprecated)
- `0010_crm_platform_fixed.sql` — current (correct)

This creates production deployment risk. An operator could apply the wrong file. The deprecated files should be moved to `supabase/migrations/depreca

… [truncated — full file is 142 lines]
```

## `docs/exhibition-final/13_POST_EXHIBITION_ROADMAP.md`

- **Size:** 6.2 KB
- **Lines:** 180

```md
# POST-EXHIBITION ROADMAP
**Date**: 2026-07-12  
**Horizon**: 90 days after Tuesday

---

## Immediate (Week 1: First customers close)

### TASK 1: Activate Billing
**Priority**: P0  
**Time**: 20 minutes  
**Why**: You have customers who want to pay. Don't make them wait.  

Actions:
1. Create Stripe products and price IDs
2. Set Stripe env vars in Vercel
3. Apply migration 0011
4. Test checkout with test card 4242 4242 4242 4242
5. Switch to live Stripe keys for actual payments

---

### TASK 2: Configure Email Delivery
**Priority**: P0  
**Time**: 5 minutes  

Actions:
1. Get Resend API key
2. Add to Vercel env vars
3. Test invite email delivery
4. Test demo request email delivery
5. Verify `FROM_EMAIL` domain is verified in Resend (or use provided resend.dev domain temporarily)

---

### TASK 3: Fix Sentry + Metrics Auth
**Priority**: P1  
**Time**: 10 minutes  

Actions:
1. Create Sentry project, copy DSN
2. Generate METRICS_TOKEN
3. Add both to Vercel
4. Trigger a test error to verify Sentry capture

---

### TASK 4: Apply All Pending Migrations
**Priority**: P0  
**Time**: 20 minutes  

Order:
```
supabase/migrations/0007_get_usage_totals.sql
supabase/migrations/0008_health_check.sql
supabase/migrations/0009a_enum_roles.sql
supabase/migrations/0009b_enterprise_schema.sql
supabase/migrations/0010_crm_platform_fixed.sql
supabase/migrations/0011_billing.sql
```

---

## Sprint 1 (Weeks 2-3: First 10 Customers Onboarded)

### TASK 5: PDF/Word File Upload for Knowledge Base
**Priority**: P1  
**Time**: 4-6 hours  
**Why**: The #1 objection at the exhibition will be "I can't upload my existing documents."  
**Implementation**: `mammoth` (already installed for .docx) + `pdf-parse` (already installed for .pdf) in the KB document form. Process the file, extract text, pass through existing `ingestDocument()` pipeline.

---

### TASK 6: Mobile Dashboard Navigation
**Priority**: P1  
**Time**: 3 hours  
**Why**: Any customer who accesses the dashboard from a phone sees no navigation.  
**Implementation**: Add hamburger button to dashboard header on mobile. Toggle a drawer with the sidebar nav items. Use existing Tailwind classes.

---

### TASK 7: Analytics Installation
**Priority**: P1  
**Time**: 1 hour  
**Why**: Without analytics, you have no idea what's happening after launch. You can't optimize what you can't measure.  
**Implementation**: Install Posthog (`@posthog/js`). Add `<PostHogProvider>` in `layout.tsx`. Track: page views, signup, org creation, first KB doc added, first AI query, invite sent, plan upgrade.

---

### TASK 8: Success Toast for CRM Quick-Add
**Priority**: P2  
**Time**: 30 minutes  
**Implementation**: In `quick-add-contact.tsx`, detect form action success and call `toast.success("Contact added!")`. Sonner is already installed.

---

## Sprint 2 (Weeks 4-6: Revenue Track)

### TASK 9: Edit Contact
**Priority**: P1  
**Time**: 4 hours  
**Why**: Contacts can be created and deleted but not edited. If a prospect changes their phone number, there's no way to update it except delete + recreate.  
**Implementation**: `updateContact()` action (already exists in `crm/actions.ts`). Add edit modal or inline editing to `ContactRow`. The backend is ready.

---

### TASK 10: Edit Knowledge Base Document + Re-Ingest
**Priority**: P1  
**Time**: 6 hours  
**Why**: Documents change. SOPs get updated. Menus change seasonally. Currently a user must delete and recreate to update a document.  
**Implementation**: `updateDocument(id, data)` Server Action → delete existing chunks → re-run `ingestDocument()` on new content.

---

### TASK 11: Chat History Persistence
**Priority**: P2  
**Time**: 2 days  
**Why**: Every page refresh loses conversation context. For a knowledge management product used daily, this is a UX problem that erodes trust.  
**Implementation**: New `chat_messages` table. Migration 0012. Save user + assistant messages per session. Load on mount. Add "New conversation" button.

---

### TASK 12: Quota Enfor

… [truncated — full file is 180 lines]
```

## `docs/README.md`

- **Size:** 6.0 KB
- **Lines:** 162

```md
# Eunoia AI OS — Engineering Knowledge Base

> **Single Source of Truth.** Every claim in this documentation is verified against source code, migrations, and git history as of 2026-06-28.

## Start Here

| Document | When to read it |
|----------|----------------|
| [MASTER_CTO_HANDBOOK.md](MASTER_CTO_HANDBOOK.md) | **New CTO / Lead Engineer** — complete project in one document (30 sections) |
| [QUICK_START_FOR_NEW_DEVELOPER.md](QUICK_START_FOR_NEW_DEVELOPER.md) | **New Developer** — productive in 60 minutes (5 pages) |
| [PROJECT_TIMELINE.md](PROJECT_TIMELINE.md) | **Status + Milestones** — what's done, what's next, effort estimates |

---

## Product & Business

| Document | Contents |
|----------|----------|
| [01_EXECUTIVE_SUMMARY.md](01_EXECUTIVE_SUMMARY.md) | Product + business in under 2 pages |
| [02_PRODUCT.md](02_PRODUCT.md) | Every feature, every page, every workflow |
| [03_BUSINESS.md](03_BUSINESS.md) | Vision, market, pricing strategy, growth model |
| [15_ROADMAP.md](15_ROADMAP.md) | Phase 2–6 feature roadmap |
| [FOUNDER_REPORT.md](FOUNDER_REPORT.md) | Plain English: stage, risks, strengths, revenue timeline |

---

## Architecture & Design

| Document | Contents |
|----------|----------|
| [04_ARCHITECTURE.md](04_ARCHITECTURE.md) | High-level architecture, component diagram, data flow |
| [05_SYSTEM_DESIGN.md](05_SYSTEM_DESIGN.md) | Sequence diagrams: RAG query, document ingestion, invite flow |
| [17_DECISIONS.md](17_DECISIONS.md) | Architecture Decision Records (ADRs) |
| [DEPENDENCY_GRAPH.md](DEPENDENCY_GRAPH.md) | Internal + external dependency map, circular dep check |

---

## Database

| Document | Contents |
|----------|----------|
| [06_DATABASE.md](06_DATABASE.md) | Every table, column, index, RLS policy, RPC, enum |
| [MASTER_FILE_INDEX.md](MASTER_FILE_INDEX.md) | Every file in both repos — verified row by row |

---

## AI & RAG

| Document | Contents |
|----------|----------|
| [07_AI.md](07_AI.md) | Embedding pipeline, chunking strategy, RAG, prompt design, limitations |

---

## Security

| Document | Contents |
|----------|----------|
| [08_SECURITY.md](08_SECURITY.md) | Auth, RLS, CSP, RBAC, threat model, known gaps |

---

## API & Integration

| Document | Contents |
|----------|----------|
| [19_API_REFERENCE.md](19_API_REFERENCE.md) | All routes, server actions, Supabase RPCs, table queries |
| [20_ENVIRONMENT.md](20_ENVIRONMENT.md) | Every environment variable — what it is, where it goes |

---

## Infrastructure & Deployment

| Document | Contents |
|----------|----------|
| [09_INFRASTRUCTURE.md](09_INFRASTRUCTURE.md) | Vercel, Supabase, logging, health check, CDN, backups |
| [10_DEPLOYMENT.md](10_DEPLOYMENT.md) | Step-by-step deploy guide |
| [11_DEVOPS.md](11_DEVOPS.md) | CI/CD, scripts, health checks |
| [24_RELEASE_PROCESS.md](24_RELEASE_PROCESS.md) | How to ship a release safely |

---

## Testing & Quality

| Document | Contents |
|----------|----------|
| [12_TESTING.md](12_TESTING.md) | Test suite, coverage, integration scripts |
| [13_PERFORMANCE.md](13_PERFORMANCE.md) | Query limits, O(N) bottlenecks, HNSW performance |

---

## Current Status & Tasks

| Document | Contents |
|----------|----------|
| [IMPLEMENTATION_MATRIX.md](IMPLEMENTATION_MATRIX.md) | Every feature: documented vs. implemented vs. status vs. confidence |
| [FEATURE_COMPLETENESS.md](FEATURE_COMPLETENESS.md) | % completion per feature across 9 dimensions |
| [MASTER_TODO.md](MASTER_TODO.md) | P0/P1/P2/P3 task list with hours, dependencies, risk, business value |
| [COMMERCIAL_READINESS.md](COMMERCIAL_READINESS.md) | Can this be sold today? Every blocker with effort + impact |
| [14_TECHNICAL_DEBT.md](14_TECHNICAL_DEBT.md) | All known technical debt, prioritized by risk |

---

## Audit & Verification

| Document | Contents |
|----------|----------|
| [FINAL_CTO_REPORT.md](FINAL_CTO_REPORT.md) | Complete audit report: 52 files read, 22 issues found |
| [CODE_DOC_DIFF.md](CODE_DOC_DIFF.md) | All discrepancies

… [truncated — full file is 162 lines]
```

## `audit/architecture.md`

- **Size:** 5.8 KB
- **Lines:** 151

```md
# Architecture Audit — Eunoia AI OS

---

## Architecture Score: 85 / 100

The architecture is genuinely strong for an early-stage SaaS. Core patterns are well-chosen and consistently applied.

---

## Stack (Verified)

| Layer | Technology | Version | Notes |
|-------|------------|---------|-------|
| Framework | Next.js | 16.2.9 | App Router, `proxy.ts` pattern ✅ |
| Runtime | React | 19.2.4 | `useActionState` ✅ |
| Database | Supabase (Postgres) | Latest | RLS + PostgREST + pgvector |
| Auth | Supabase GoTrue | Latest | HTTP-only cookies, PKCE |
| AI | OpenAI | SDK v6 | gpt-4o-mini + text-embedding-3-small |
| Email | Resend | v6 | Soft-fail if unconfigured |
| Error Tracking | Sentry | v10.62.0 | 3 configs (client/server/edge) |
| Validation | Zod | v4.4.3 | Correctly used |
| Styling | Tailwind | v4 | `@import "tailwindcss"` syntax ✅ |
| Testing | Vitest | v4.1.9 | 309 tests passing |
| Deployment | Vercel | — | Linked project |

---

## Architectural Patterns

### ✅ Server-First Architecture
- Server Components handle all data fetching
- Server Actions handle all mutations
- Client components scoped to interactive islands only
- Correct "zero client-side data fetching" approach for this use case

### ✅ Three-Layer Auth Guard
1. **Proxy (middleware)** — session cookie refresh + route protection
2. **DAL** — `verifySession()` + `getActiveOrganization()` in every Server Action
3. **Database** — RLS policies as final enforcement

### ✅ Separation of Concerns
| Layer | Files |
|-------|-------|
| Transport | `src/proxy.ts`, `src/lib/supabase/proxy.ts` |
| Data access | `src/lib/auth/dal.ts` |
| Business logic | `src/app/dashboard/*/actions.ts` |
| AI services | `src/lib/ai/openai.ts`, `src/lib/ai/ingest.ts` |
| Email | `src/lib/email.ts` |
| Observability | `src/lib/logger.ts`, `src/lib/health/` |

### ✅ Audit & Usage Logging
Fire-and-forget pattern with `void logAuditEvent({...})` — failures never surface to users. Logged to `audit_logs` and `usage_events` tables.

### ✅ Multi-tenancy
Full org-scoped data access. Every query includes `organization_id`. RLS enforces at DB level. Org switcher persists selection in cookie.

---

## Knowledge Brain Architecture

### What It Is
A **local file system** knowledge management system for the Eunoia agency itself (not a user-facing feature). It:
- Scans `knowledge/assets/raw/` for PDFs, DOCX, markdown files
- Parses them (pdf-parse, mammoth)
- Classifies by category (finance, HR, contracts, etc.)
- Extracts entities, keywords, relationships
- Builds an in-memory graph and CSV indexes
- Writes to `knowledge/index/*.csv`, `knowledge/graph/*.json`

### What It Is NOT
- Not connected to the RAG pipeline (Supabase KB)
- Not user-facing
- Not persisted to any database
- Not deployed (runs as local scripts)

### Architecture Assessment
The knowledge brain is a completely separate system that shares no runtime with the Next.js app. It's a developer/ops tool for ingesting the company's own documents into a structured format. Well-designed for its purpose but:
- The connection between this and the RAG pipeline is missing
- There's no importer that pushes knowledge/ data into Supabase KB
- Documents in `knowledge/assets/raw/` (including sensitive financial PDFs in Arabic) are committed to the repo

### ⚠️ Sensitive Documents in Repo
`knowledge/assets/raw/` contains:
- Arabic financial invoices (PDF)
- HR headcount/salary documents (PDF)
- Corporate registration documents (PDF)
- Client proposals and event budgets (PDF)

These are real business documents committed to the git repository. If this repo is ever made public or shared with contractors, this is a data leak risk.

---

## Layering Violations

### None Found
- `src/lib/` modules do not import from `src/app/`
- Server-only modules correctly use `import "server-only"`
- Client components do not import server modules

---

## Missing Architecture Components

| Component | Priority | Blocker For |
|-----------|----------|-------------|
| Billi

… [truncated — full file is 151 lines]
```

## `.github/workflows/ci.yml`

- **Size:** 5.7 KB
- **Lines:** 187

```yml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
    inputs:
      skip_security:
        description: "Skip security scan (emergency only)"
        required: false
        default: "false"

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

env:
  NODE_VERSION: "20"

jobs:
  # ── Quality Gate ─────────────────────────────────────────────────────────────

  quality:
    name: Lint · TypeScript · Tests
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: "npm"

      - name: Install dependencies
        run: npm ci

      - name: Lint
        run: npm run lint

      - name: Type check
        run: npx tsc --noEmit

      - name: Tests
        run: npm test

  # ── Security Scan ─────────────────────────────────────────────────────────────

  security:
    name: Security Scan
    runs-on: ubuntu-latest
    if: github.event.inputs.skip_security != 'true'
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: "npm"

      - name: Install dependencies
        run: npm ci

      - name: Dependency audit
        run: npm audit --audit-level=high
        continue-on-error: true

      - name: Secret scan
        run: |
          echo "Scanning for potential secrets in source code..."
          PATTERNS=(
            "sk-[a-zA-Z0-9]{32,}"
            "re_[a-zA-Z0-9]{24,}"
            "sntrys_"
          )
          FOUND=0
          for pattern in "${PATTERNS[@]}"; do
            if git grep -rE "$pattern" -- ':!.env.example' ':!node_modules' ':!package-lock.json' 2>/dev/null | grep -v "YOUR_\|changeme\|placeholder" | grep .; then
              echo "::warning::Potential secret pattern detected: $pattern"
              FOUND=$((FOUND+1))
            fi
          done
          echo "Secret scan complete. Patterns matched: $FOUND"

  # ── Build ─────────────────────────────────────────────────────────────────────

  build:
    name: Production Build
    runs-on: ubuntu-latest
    needs: [quality]
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: ${{ env.NODE_VERSION }}
          cache: "npm"

      - name: Install dependencies
        run: npm ci

      - name: Build
        env:
          BUILD_VERSION: ${{ github.sha }}
          NEXT_TELEMETRY_DISABLED: "1"
        run: npm run build
        continue-on-error: true

  # ── Operations Readiness ──────────────────────────────────────────────────────

  readiness:
    name: Operations Readiness
    runs-on: ubuntu-latest
    needs: [quality]
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v4

      - name: Verify ops scripts exist
        run: |
          MISSING=0
          for f in \
            ops/deploy/deploy.sh \
            ops/deploy/rollback.sh \
            ops/backup/backup.sh \
            ops/restore/restore.sh \
            ops/monitoring/healthcheck.sh \
            ops/monitoring/readiness.sh \
            ops/scripts/validate-env.sh \
            ecosystem.config.js \
            Dockerfile; do
            [ -f "$f" ] && echo "  ✓ $f" || { echo "  ✗ $f MISSING"; MISSING=$((MISSING+1)); }
          done
          [ "$MISSING" -gt 0 ] && echo "::warning::$MISSING ops file(s) missing" || echo "All ops files present."

      - name: Validate shell script syntax
        run: |
          ERRORS=0
          for script in \
            ops/deploy/deploy.sh \
            ops/deploy/rollback.sh \
            ops/backup/backup.sh \
            ops/restore/restore.sh \
            ops/monitoring/healthcheck.sh \
            ops/monitoring/readiness.sh \
            ops/scripts/validate-env.sh \
            ops/maintenance/maintenance.sh \
         

… [truncated — full file is 187 lines]
```

## `docs/KNOWLEDGE_ARCHITECTURE.md`

- **Size:** 4.7 KB
- **Lines:** 103

```md
# Knowledge Brain — Architecture

## Purpose

The Knowledge Brain is the single source of truth for all content ingested into Eunoia AI OS. It is a pure, stateless processing layer — no database calls, no external services, no embeddings. Every future AI system (RAG, agents, search, knowledge graph) reads from the normalised output it produces.

## Design Principles

1. **Asset-centric** — every piece of knowledge (document, SOP, email, invoice, video, workflow) is a `KnowledgeAsset`. `KnowledgeDocument` is a backwards-compatible alias.
2. **No external dependencies** — all extraction and scoring is deterministic, rule-based, and offline.
3. **Immutable outputs** — every function returns new values; nothing is mutated in place.
4. **Typed at the boundary** — `RawAssetInput` is the only untrusted entry point. All outputs are fully typed.
5. **Separation of concerns** — extraction, normalisation, scoring, and search are independent modules with no cross-dependencies beyond `types.ts`.
6. **Composable** — each sub-function can be called in isolation for testing or incremental pipeline construction.

## Module Map

```
src/lib/knowledge/
├── types.ts                  Domain models — all types exported here
├── knowledge.ts              Public API: processAsset, chunkAsset, findDuplicateAssets
│
├── extractors/
│   ├── entities.ts           Rule engine orchestrator — imports all rule sets
│   ├── keywords.ts           TF-IDF-inspired keyword extraction with synonym map
│   └── rules/
│       ├── index.ts          ExtractionRule interface + runRules() orchestrator
│       ├── pattern.ts        PatternRules — regex (Email, Phone, URL, Company+suffix)
│       ├── dictionary.ts     DictionaryRules — known companies + technology terms
│       └── heuristic.ts      HeuristicRules — Person two-cap-word heuristic
│
├── normalizers/
│   ├── text.ts               NFC, whitespace collapse, HTML stripping, language detection
│   └── duplicates.ts         Bigram+trigram Jaccard similarity, duplicate detection
│
├── relationships/
│   └── builder.ts            Co-occurrence rules → relationship inference
│
├── scoring/
│   └── scorer.ts             Per-category importance, freshness, verification scores
│
└── search/
    └── index.ts              Keyword-based full-text search with synonym expansion
```

## Data Flow

```
RawAssetInput
        │
        ▼
  normalizeWhitespace + stripHtml     ← text.ts
        │
        ├──► detectLanguage()         ← text.ts
        │
        ├──► nextCanonicalId()        ← knowledge.ts (KB-000001 counter)
        │
        ├──► extractEntities()        ← extractors/entities.ts
        │         │   PatternRules → DictionaryRules → HeuristicRules
        │         └──► buildRelationships()  ← relationships/builder.ts
        │
        ├──► extractKeywords()        ← extractors/keywords.ts
        │
        ├──► scoreDocument()          ← scoring/scorer.ts
        │
        └──► KnowledgeAsset  ◄─────── assembled in knowledge.ts
```

## Dependency Graph

```
knowledge.ts
  ├── extractors/entities.ts
  │     ├── extractors/rules/index.ts
  │     ├── extractors/rules/pattern.ts
  │     ├── extractors/rules/dictionary.ts
  │     └── extractors/rules/heuristic.ts
  ├── extractors/keywords.ts
  ├── relationships/builder.ts
  ├── scoring/scorer.ts
  ├── search/index.ts
  │     ├── normalizers/text.ts
  │     └── extractors/keywords.ts
  └── normalizers/
        ├── text.ts       (no deps)
        └── duplicates.ts → text.ts
```

## Extension Points

| Capability | Where to add |
|-----------|--------------|
| NLP-based NER | Add `MLRules` class in `extractors/rules/` implementing `ExtractionRule` |
| Embedding generation | New `extractors/embeddings.ts`, called after `processAsset` |
| Vector search | New `search/vector.ts`, parallel to `search/index.ts` |
| New entity types | Add to `KnowledgeEntityType` in `types.ts` + extend relevant rule |
| New known companies | Extend `KNOWN_COMPANIES` in `extractors/rules/dicti

… [truncated — full file is 103 lines]
```

## `knowledge/packs/demo-enterprise-v1/hotels/README.md`

- **Size:** 4.6 KB
- **Lines:** 145

```md
# Hotels Knowledge Pack

**Pack**: Demo Enterprise Pack v1 (`demo-enterprise-v1`)
**Industry ID**: `hotels`
**Industry Code**: `HTL`
**NAICS Code**: `721110`
**Domains**: `hospitality`, `accommodation`, `guest-services`, `revenue-management`

## Description

Hospitality and hotel management knowledge framework

## Departments

| Department | Schema Type | Document Types |
|------------|-------------|----------------|
| [`company`](./company/README.md) | `department` | profile, org-chart, mission-statement |
| [`operations`](./operations/README.md) | `playbook` | sop, workflow, procedure |
| [`sales`](./sales/README.md) | `offer` | pipeline, offer, script |
| [`marketing`](./marketing/README.md) | `campaign` | campaign, persona, brand-guide |
| [`support`](./support/README.md) | `playbook` | escalation, resolution-flow, script |
| [`faq`](./faq/README.md) | `faq` | faq-item, faq-category, faq-collection |
| [`templates`](./templates/README.md) | `template` | email, sms, letter |
| [`prompts`](./prompts/README.md) | `prompt` | system-prompt, user-prompt, chain |
| [`policies`](./policies/README.md) | `policy` | policy, procedure, compliance-rule |
| [`playbooks`](./playbooks/README.md) | `playbook` | runbook, decision-tree, scenario |
| [`training`](./training/README.md) | `document` | module, quiz, onboarding-plan |
| [`automation`](./automation/README.md) | `automation` | trigger, action, workflow-spec |
| [`analytics`](./analytics/README.md) | `kpi` | kpi, dashboard-spec, report-template |

## Structure

```
hotels/
├── company/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── operations/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── sales/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── marketing/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── support/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── faq/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── templates/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── prompts/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── policies/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── playbooks/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── training/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── automation/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
├── analytics/
│   ├── README.md
│   ├── schema.json
│   ├── metadata.json
│   ├── manifest.json
│   ├── example.json
│   └── validation.json
```

## Usage

1. Select the target department folder
2. Review `schema.json` to understand the expected document structure
3. Use `example.json` as the generation template for Gemini
4. Validate output against `validation.json` rules
5. Update `manifest.json` with generated document paths and checksums

## Naming Convention

See `knowledge/docs/NAMING_CONVENTION.md` for file naming rules.

## Content Population

This industry pack is a **framework shell**. All content must be populated by Gemini or authorized content teams.
Do not add business content, fake data, or placeholder text directly to this repository.


```

## `audit/roadmap.md`

- **Size:** 4.4 KB
- **Lines:** 126

```md
# Recommended Roadmap — Eunoia AI OS

---

## Immediate (This Week) — Unblock CI/CD

**Goal**: Restore build, lint, CI to green. Nothing else matters until this is done.

| # | Task | File | Effort | Owner |
|---|------|------|--------|-------|
| 1 | Fix TypeScript error: add `FileMetadata` import | `scripts/knowledge/quality-report.ts:58` | 1 min | Dev |
| 2 | Fix lint: unused vars + `any` types | `watch-assets.ts`, `parser/index.ts`, `validator/index.ts` | 30 min | Dev |
| 3 | Fix Dockerfile healthcheck string | `Dockerfile:84` | 1 min | Dev |
| 4 | Add `output: "standalone"` to next.config.ts | `next.config.ts` | 5 min | Dev |
| 5 | Archive orphan migration files | `supabase/migrations/` | 10 min | DBA |
| 6 | Update CURRENT_STATE.md + CI release summary | `.claude/`, `.github/` | 20 min | Dev |

**Total: ~70 minutes of actual work**

---

## Sprint 2 (Next 2 Weeks) — Revenue Foundation

**Goal**: Enable money collection.

| Priority | Feature | Effort | Notes |
|----------|---------|--------|-------|
| P0 | Stripe integration (checkout + webhooks) | 3 days | Vercel Marketplace integration |
| P0 | Subscription plan enforcement | 1 day | Check tier on feature access |
| P0 | Usage quota enforcement | 4 hours | Block RAG when quota exceeded |
| P0 | Set Vercel env vars (Resend, Sentry, Metrics) | 30 min manual | Ops task |
| P0 | Apply pending migrations (0007, 0008, 0009_fixed, 0010_fixed) | 30 min manual | DBA task |
| P1 | KB: Edit document + re-ingest | 6 hours | High user value |
| P1 | Streaming RAG responses | 1 day | Critical UX |
| P1 | Pagination (CRM, KB, audit) | 1 day | Scale blocker |

---

## Sprint 3 (Weeks 3–4) — Polish & Scale

| Priority | Feature | Effort | Notes |
|----------|---------|--------|-------|
| P1 | Chat history persistence | 2 days | New DB table |
| P1 | KB: File upload (PDF/DOCX) | 1 day | Vercel Blob + parse pipeline |
| P1 | Wire org AI settings to RAG | 4 hours | System prompt prefix, similarity |
| P2 | Profile management page | 4 hours | Avatar, display name |
| P2 | PWA icons + branded favicon | 2 hours | Design task |
| P2 | SQL aggregation for dashboards | 2 hours | Replace JS aggregation |
| P2 | Missing compound DB indexes | 2 hours | Performance |
| P2 | Mobile navigation (hamburger menu) | 4 hours | Mobile UX |
| P2 | Remove .DS_Store from git | 5 min | Cleanup |

---

## Sprint 4 (Month 2) — Enterprise Features

| Priority | Feature | Effort | Notes |
|----------|---------|--------|-------|
| P2 | Deal value tracking in CRM | 2 days | Pipeline value metric |
| P2 | Contact email sending (via Resend) | 1 day | CRM action → email |
| P2 | Bulk contact actions | 1 day | Select + bulk delete/archive |
| P2 | Redis-backed rate limiting | 4 hours | Replace DB count approach |
| P3 | SSO / SAML | 1 week | Enterprise requirement |
| P3 | 2FA | 2 days | Supabase feature |
| P3 | Multi-region deployment | 1 week | Latency for MENA users |

---

## Priority Matrix

```
HIGH IMPACT, LOW EFFORT (Do First):
  - Fix build (1 hour total)
  - Set Vercel env vars (30 min)
  - Apply migrations (30 min)

HIGH IMPACT, HIGH EFFORT (Plan):
  - Stripe billing
  - Streaming RAG
  - KB edit + re-ingest
  - Pagination

LOW IMPACT, LOW EFFORT (Fill Sprint):
  - PWA icons
  - .DS_Store cleanup
  - Orphan migration archive
  - Stale docs update

LOW IMPACT, HIGH EFFORT (Defer):
  - SSO/SAML
  - Multi-region
```

---

## What's Required to Reach Production-Ready (87→100)

1. ✅ Fix build (P0)
2. ✅ Fix lint (P0)  
3. ✅ Set all required Vercel env vars (P0)
4. ✅ Apply pending migrations (P0)
5. ✅ Fix Docker deployment (P0)
6. ✅ Stripe billing + quota enforcement (P0 business)
7. ✅ KB edit + re-ingest (P1)
8. ✅ Streaming RAG (P1)
9. ✅ Pagination (P2)
10. ✅ PWA icons (P3)

---

## Monetization Path

**Proposed Tiers** (from docs):
- Starter: $99/month — 5 users, 1000 RAG queries, 500 contacts
- Pro: $299/month — 25 users, 5000 RAG queries, unlimited contacts
- Enterprise: $499/month — unlimited users, custom limi

… [truncated — full file is 126 lines]
```
