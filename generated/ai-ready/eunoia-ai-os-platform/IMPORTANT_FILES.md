# Important Files — eunoia-ai-os-platform

_Generated: 2026-07-16 00:02 UTC_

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

## `docker-compose.production.yml`

- **Size:** 3.4 KB
- **Lines:** 118

```yml
# docker-compose.production.yml — Production deployment
#
# Usage:
#   docker compose -f docker-compose.production.yml up -d
#   docker compose -f docker-compose.production.yml down
#   docker compose -f docker-compose.production.yml logs -f app
#
# Prerequisites:
#   - .env.local with all required variables (see .env.example)
#   - docker and docker compose v2 installed
#   - Port 3000 available (or change APP_PORT)
#
# Environment variables:
#   All app secrets come from .env.local (passed via env_file).
#   BUILD_VERSION should be set at build time: git rev-parse --short HEAD

version: "3.8"

services:
  # ── Application ─────────────────────────────────────────────────────────────
  app:
    build:
      context: .
      dockerfile: Dockerfile
      target: runner
      args:
        BUILD_VERSION: "${BUILD_VERSION:-unknown}"

    image: eunoia-ai-os:${BUILD_VERSION:-latest}
    container_name: eunoia-app

    restart: unless-stopped

    ports:
      - "${APP_PORT:-3000}:3000"

    env_file:
      - .env.local

    environment:
      NODE_ENV: production
      PORT: 3000
      BUILD_VERSION: "${BUILD_VERSION:-unknown}"

    # Health check: maps to K8s livenessProbe
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:3000/api/live"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

    # Resource limits (adjust based on your server tier)
    deploy:
      resources:
        limits:
          cpus: "2.0"
          memory: 1G
        reservations:
          cpus: "0.25"
          memory: 256M

    volumes:
      - app-logs:/app/.next/server/logs

    logging:
      driver: json-file
      options:
        max-size: "100m"
        max-file: "5"

    networks:
      - eunoia-net

  # ── Prometheus ───────────────────────────────────────────────────────────────
  # Uncomment to run Prometheus alongside the app for local metrics collection.
  #
  # prometheus:
  #   image: prom/prometheus:latest
  #   container_name: eunoia-prometheus
  #   restart: unless-stopped
  #   ports:
  #     - "9090:9090"
  #   volumes:
  #     - ./ops/monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro
  #     - prometheus-data:/prometheus
  #   command:
  #     - "--config.file=/etc/prometheus/prometheus.yml"
  #     - "--storage.tsdb.retention.time=30d"
  #     - "--web.enable-lifecycle"
  #   networks:
  #     - eunoia-net

  # ── Grafana ───────────────────────────────────────────────────────────────────
  # grafana:
  #   image: grafana/grafana:latest
  #   container_name: eunoia-grafana
  #   restart: unless-stopped
  #   ports:
  #     - "3001:3000"
  #   environment:
  #     GF_SECURITY_ADMIN_PASSWORD: "${GRAFANA_PASSWORD:-changeme}"
  #     GF_USERS_ALLOW_SIGN_UP: "false"
  #   volumes:
  #     - grafana-data:/var/lib/grafana
  #     - ./docs/operations/grafana:/etc/grafana/provisioning/dashboards:ro
  #   networks:
  #     - eunoia-net

networks:
  eunoia-net:
    driver: bridge

volumes:
  app-logs:
  # prometheus-data:
  # grafana-data:

```

## `docker-compose.staging.yml`

- **Size:** 1.4 KB
- **Lines:** 65

```yml
# docker-compose.staging.yml — Staging deployment
#
# Usage:
#   docker compose -f docker-compose.staging.yml up -d
#
# Differences from production:
#   - Port 3001 (staging runs alongside production)
#   - LOG_LEVEL=debug for verbose output
#   - Relaxed resource limits
#   - Uses .env.staging for staging credentials

version: "3.8"

services:
  app-staging:
    build:
      context: .
      dockerfile: Dockerfile
      target: runner
      args:
        BUILD_VERSION: "${BUILD_VERSION:-staging}"

    image: eunoia-ai-os:${BUILD_VERSION:-staging}
    container_name: eunoia-app-staging

    restart: unless-stopped

    ports:
      - "${STAGING_PORT:-3001}:3000"

    env_file:
      - .env.staging  # or .env.local for single-server setups

    environment:
      NODE_ENV: production   # Next.js always needs "production" for optimised build
      PORT: 3000
      BUILD_VERSION: "${BUILD_VERSION:-staging}"
      LOG_LEVEL: debug       # verbose logging in staging

    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:3000/api/live"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M

    logging:
      driver: json-file
      options:
        max-size: "50m"
        max-file: "3"

    networks:
      - eunoia-staging-net

networks:
  eunoia-staging-net:
    driver: bridge

```
